from __future__ import annotations

from dataclasses import asdict, replace
import hashlib
import json
from pathlib import Path

import numpy as np
import pytest

from se.cfg import load_config, validate_config
from se.checkpointing import config_sha256
from se.config_identity import strip_inactive_extensions
from se.env.object_process_opportunity import ABIOTIC_PROCESS_WINDOW_GATE_SCHEMA
from se.env.object_process_scheduler import EAGER_PROCESS_EXECUTION_SCHEMA
from se.env.world import Environment
from se.runtime.sim import Simulation


ROOT = Path(__file__).resolve().parents[1]
ENV_E1 = ROOT / "configs/mvp_short_minimal_material_closure_v1.json"
ENV_F = ROOT / "configs/mvp_short_spatial_niche_composition_v1.json"
ENV_E1_CHECKPOINT_SHA256 = "efd316f96dfe989faa8b3723f4c0cffafebc51740e85fe1e42dbfcd2d5b97ee7"


def _small(cfg, *, ticks: int = 16):
    return replace(
        cfg,
        world=replace(cfg.world, initial_entities=32, max_entities=64),
        run=replace(cfg.run, ticks=ticks, metrics_period=100, checkpoint_period=100),
    )


def _as_eager(cfg):
    return replace(
        cfg,
        environment=replace(
            cfg.environment,
            environment_object_process_execution_schema=EAGER_PROCESS_EXECUTION_SCHEMA,
        ),
    )


def test_disabled_env_f_is_inert_and_preserves_env_e1_identity() -> None:
    cfg = load_config(ENV_E1)
    validate_config(cfg)
    assert cfg.environment.environment_object_process_gate_schema == "disabled"
    assert cfg.environment.environment_object_process_gates == ()
    payload = strip_inactive_extensions(asdict(cfg))["environment"]
    assert "environment_object_process_gate_schema" not in payload
    assert "environment_object_process_gates" not in payload
    assert config_sha256(cfg) == ENV_E1_CHECKPOINT_SHA256


def test_env_f_config_builds_objective_abiotic_opportunity_windows() -> None:
    cfg = load_config(ENV_F)
    env = Environment(cfg)
    system = env.object_process_opportunity_system
    assert system.schema == ABIOTIC_PROCESS_WINDOW_GATE_SCHEMA
    assert system.enabled
    assert len(system.gate_specs) == 5
    assert len(system.gated_process_indices) == 5
    audit = system.audit_payload()
    assert audit["sampling_contract"] == "object-cell-sample-of-composable-abiotic-field-at-current-tick-v1"
    assert audit["material_creation"] is False
    assert audit["material_destruction"] is False
    assert audit["subject_state_feedback"] is False
    assert audit["population_feedback"] is False
    assert audit["alive_feedback"] is False
    assert audit["formal_environment_plurality_audit_authorized"] is False


def test_env_f_world_only_cycle_is_conserved_while_opportunities_open_and_close() -> None:
    env = Environment(load_config(ENV_F))
    closure = env.material_closure_system
    initial = closure.current_inventory(env.object_store)
    for tick in range(256):
        env.update_object_processes(tick)
    opportunity = env.object_process_opportunity_system.audit_payload()
    closure_audit = closure.audit_payload(env.object_store, env.object_process_system)
    assert np.isclose(initial, 2.0)
    assert abs(closure_audit["closure_residual"]) < 2e-6
    assert closure_audit["settled_throughput_total"] > 5.0
    assert opportunity["ticks_evaluated"] == 256
    assert sum(opportunity["process_open_evaluations"].values()) > 0
    assert sum(opportunity["process_closed_evaluations"].values()) > 0
    assert any(v > 0 for v in opportunity["process_closed_evaluations"].values())
    process = env.object_process_system.audit_payload()
    assert process["eligible_requested_material_by_operator"]["transfer"] < process["requested_material_by_operator"]["transfer"]
    env.validate_object_state()


def test_env_f_sparse_scheduler_remains_tick_exact_with_eager_under_gates() -> None:
    sparse_cfg = load_config(ENV_F)
    eager = Environment(_as_eager(sparse_cfg))
    sparse = Environment(sparse_cfg)
    for tick in range(96):
        eager.update_object_processes(tick)
        sparse.update_object_processes(tick)
        assert np.array_equal(eager.object_store.material_state, sparse.object_store.material_state)
        assert np.array_equal(eager.object_store.emission_state, sparse.object_store.emission_state)
        assert np.array_equal(
            eager.object_process_opportunity_system.last_open_mask,
            sparse.object_process_opportunity_system.last_open_mask,
        )
        for key in (
            "requested_material_by_operator",
            "eligible_requested_material_by_operator",
            "settled_material_by_operator",
            "material_roundoff_total",
        ):
            assert eager.object_process_system.audit_payload()[key] == sparse.object_process_system.audit_payload()[key]
    assert eager.object_process_opportunity_system.audit_payload() == sparse.object_process_opportunity_system.audit_payload()


def test_env_f_target_gate_samples_transfer_target_cell() -> None:
    env = Environment(load_config(ENV_F))
    opportunity = env.object_process_opportunity_system
    process_index = int(np.flatnonzero(env.object_process_system.process_id == 23)[0])
    gate = next(g for g in opportunity.gate_specs if int(g.process_id) == 23)
    assert gate.sample_at == "target"
    source_row = int(env.object_process_system.source_index[process_index])
    target_row = int(env.object_process_system.target_index[process_index])
    witnessed_distinct = False
    for tick in range(128):
        grid = opportunity._field_grid(env.cfg, field=gate.field, tick=tick)
        source_value = float(grid[opportunity.object_cell_y[source_row], opportunity.object_cell_x[source_row]])
        target_value = float(grid[opportunity.object_cell_y[target_row], opportunity.object_cell_x[target_row]])
        if (gate.lower_bound <= target_value <= gate.upper_bound) != (gate.lower_bound <= source_value <= gate.upper_bound):
            mask = opportunity.evaluate(env.cfg, env.object_store, env.object_process_system, tick=tick)
            assert bool(mask[process_index]) == (gate.lower_bound <= target_value <= gate.upper_bound)
            witnessed_distinct = True
            break
    assert witnessed_distinct



def test_env_f_gated_emit_refreshes_when_abiotic_window_changes() -> None:
    cfg = load_config(ENV_F)
    from se.cfg import EnvironmentObjectProcessConfig, EnvironmentObjectProcessGateConfig

    emit = EnvironmentObjectProcessConfig(
        process_id=41,
        operator="emit",
        source_object_id=101,
        source_material_channel=0,
        emission_channel=0,
        emission_gain=1.0,
    )
    gate = EnvironmentObjectProcessGateConfig(
        process_id=41,
        field="terrain",
        sample_at="source",
        lower_bound=0.45,
        upper_bound=1.0,
    )
    cfg = replace(
        cfg,
        environment=replace(
            cfg.environment,
            environment_object_processes=tuple(sorted(cfg.environment.environment_object_processes + (emit,), key=lambda item: item.process_id)),
            environment_object_process_gates=tuple(sorted(cfg.environment.environment_object_process_gates + (gate,), key=lambda item: (item.process_id, item.field, item.sample_at))),
        ),
    )
    validate_config(cfg)
    env = Environment(cfg)
    values = []
    states = []
    process_index = int(np.flatnonzero(env.object_process_system.process_id == 41)[0])
    for tick in range(96):
        env.update_object_processes(tick)
        states.append(bool(env.object_process_opportunity_system.last_open_mask[process_index]))
        values.append(float(env.object_store.emission_state[0, 0]))
    assert any(states) and not all(states)
    assert all(value > 0.0 for value, opened in zip(values, states, strict=True) if opened)
    assert all(value == 0.0 for value, opened in zip(values, states, strict=True) if not opened)


def test_env_f_checkpoint_resume_preserves_gate_history_and_world_state(tmp_path: Path) -> None:
    cfg = _small(load_config(ENV_F), ticks=18)
    source = Simulation(cfg, tmp_path / "source", backend="cpu")
    for _ in range(7):
        source.step()
    checkpoint = source.save_full_checkpoint(tmp_path / "env-f.sechk")
    restored = Simulation.from_checkpoint(checkpoint, tmp_path / "restored", backend="cpu")
    assert restored.environment.object_process_opportunity_system.audit_payload() == source.environment.object_process_opportunity_system.audit_payload()
    for _ in range(5):
        source.step()
        restored.step()
        assert restored.environment.object_store.state_sha256() == source.environment.object_store.state_sha256()
        assert restored.environment.object_process_system.audit_payload() == source.environment.object_process_system.audit_payload()
        assert restored.environment.object_process_opportunity_system.audit_payload() == source.environment.object_process_opportunity_system.audit_payload()


def test_env_f_invalid_gate_contracts_are_rejected(tmp_path: Path) -> None:
    raw = json.loads(ENV_F.read_text(encoding="utf-8"))
    raw["environment"]["environment_object_process_gates"][0]["field"] = "population"
    path = tmp_path / "bad-field.json"
    path.write_text(json.dumps(raw), encoding="utf-8")
    with pytest.raises(ValueError, match="field must be"):
        load_config(path)

    raw = json.loads(ENV_F.read_text(encoding="utf-8"))
    transform_gate = next(g for g in raw["environment"]["environment_object_process_gates"] if g["process_id"] == 17)
    transform_gate["sample_at"] = "target"
    path = tmp_path / "bad-target.json"
    path.write_text(json.dumps(raw), encoding="utf-8")
    with pytest.raises(ValueError, match="target sampling"):
        load_config(path)

    raw = json.loads(ENV_F.read_text(encoding="utf-8"))
    raw["environment"]["abiotic_field_schema"] = "disabled"
    raw["environment"]["terrain_field_baseline"] = 0.0
    raw["environment"]["hazard_field_baseline"] = 0.5
    raw["environment"].pop("terrain_field_components", None)
    raw["environment"].pop("hazard_field_components", None)
    path = tmp_path / "no-abiotic.json"
    path.write_text(json.dumps(raw), encoding="utf-8")
    with pytest.raises(ValueError, match="require composable abiotic"):
        load_config(path)


def test_env_f_run_manifest_and_metadata_record_opportunity_without_subject_feedback(tmp_path: Path) -> None:
    cfg = _small(load_config(ENV_F), ticks=8)
    sim = Simulation(cfg, tmp_path / "run", backend="cpu")
    sim.run(until_tick=8)
    manifest = json.loads((tmp_path / "run/run_manifest.json").read_text(encoding="utf-8"))
    metadata = json.loads((tmp_path / "run/run_metadata.json").read_text(encoding="utf-8"))
    initial = manifest["environment_object_process_opportunity"]
    final = metadata["environment_object_process_opportunity"]
    assert initial["schema"] == ABIOTIC_PROCESS_WINDOW_GATE_SCHEMA
    assert initial["ticks_evaluated"] == 0
    assert final["ticks_evaluated"] == 8
    assert final["gate_evaluations"] == 40
    assert final["population_feedback"] is False
    assert final["alive_feedback"] is False
    assert metadata["environment_material_closure"]["closure_residual"] == pytest.approx(0.0, abs=2e-6)


def test_env_f_decision_freezes_spatial_opportunity_only_claim() -> None:
    path = ROOT / "protocols/decisions/environment_spatial_niche_composition_v1.json"
    decision = json.loads(path.read_text(encoding="utf-8"))
    unsigned = dict(decision)
    recorded = unsigned.pop("decision_sha256")
    encoded = json.dumps(unsigned, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    assert recorded == hashlib.sha256(encoded).hexdigest()
    assert decision["opportunity_contract"]["material_created_by_gate"] is False
    assert decision["opportunity_contract"]["population_feedback"] is False
    assert decision["opportunity_contract"]["alive_feedback"] is False
    assert decision["opportunity_contract"]["subject_stage_dependent_participation"] is False
    assert decision["scientific_boundary"]["niche_qualification_claim"] is False
    assert decision["formal_environment_plurality_audit_authorized"] is False
