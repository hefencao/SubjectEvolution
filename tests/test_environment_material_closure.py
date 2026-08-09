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
from se.env.material_closure import CLOSED_OBJECT_MATERIAL_CYCLE_SCHEMA
from se.env.world import Environment
from se.runtime.sim import Simulation


ROOT = Path(__file__).resolve().parents[1]
ENV_D = ROOT / "configs/mvp_short_environment_observation_boundary_v1.json"
ENV_E1 = ROOT / "configs/mvp_short_minimal_material_closure_v1.json"
ENV_D_CHECKPOINT_SHA256 = "eb56af7f1c416ea239094d4d730f0993d09a24cb95ee12369fd67817363b2d72"


def _small(cfg, *, ticks: int = 12):
    return replace(
        cfg,
        world=replace(cfg.world, initial_entities=32, max_entities=64),
        run=replace(cfg.run, ticks=ticks, metrics_period=100, checkpoint_period=100),
    )


def test_disabled_env_e1_is_inert_and_stripped_from_older_identity() -> None:
    cfg = load_config(ENV_D)
    validate_config(cfg)
    assert cfg.environment.environment_material_closure_schema == "disabled"
    payload = strip_inactive_extensions(asdict(cfg))["environment"]
    assert "environment_material_closure_schema" not in payload
    # The new disabled field must not enter frozen checkpoint identity.
    baseline_payload = asdict(cfg)
    baseline_payload["environment"].pop("environment_material_closure_schema", None)
    # strip_inactive_extensions already represents the old canonical surface.
    assert strip_inactive_extensions(asdict(cfg)) == strip_inactive_extensions(baseline_payload)
    assert config_sha256(cfg) == ENV_D_CHECKPOINT_SHA256


def test_env_e1_config_forms_one_world_only_strongly_connected_material_cycle() -> None:
    cfg = load_config(ENV_E1)
    validate_config(cfg)
    env = Environment(cfg)
    closure = env.material_closure_system
    assert closure.enabled
    assert closure.schema == CLOSED_OBJECT_MATERIAL_CYCLE_SCHEMA
    assert closure.participant_coordinates == (
        (101, 0),
        (205, 0),
        (205, 1),
        (309, 2),
        (309, 3),
    )
    audit = closure.audit_payload(env.object_store, env.object_process_system)
    assert audit["world_only"] is True
    assert audit["subject_interaction"] is False
    assert audit["population_feedback"] is False
    assert audit["alive_feedback"] is False
    assert audit["formal_environment_plurality_audit_authorized"] is False


def test_env_e1_long_world_only_run_closes_inventory_and_sustains_circulation() -> None:
    env = Environment(load_config(ENV_E1))
    closure = env.material_closure_system
    initial = closure.current_inventory(env.object_store)
    snapshots: list[np.ndarray] = []
    for tick in range(2048):
        env.update_object_processes(tick)
        if tick in {0, 1, 2, 4, 8}:
            snapshots.append(env.object_store.material_state.copy())
    audit = closure.audit_payload(env.object_store, env.object_process_system)
    assert np.isclose(initial, 2.0)
    assert abs(audit["closure_residual"]) < 2e-6
    assert abs((audit["current_inventory"] - audit["initial_inventory"]) - audit["material_roundoff_total"]) < 2e-6
    assert audit["settled_throughput_total"] > 100.0
    assert audit["ticks_settled"] == 2048
    assert any(not np.array_equal(snapshots[0], item) for item in snapshots[1:])
    env.validate_object_state()


def test_env_e1_open_chain_is_rejected(tmp_path: Path) -> None:
    raw = json.loads(ENV_E1.read_text(encoding="utf-8"))
    raw["environment"]["environment_object_processes"] = raw["environment"]["environment_object_processes"][:-1]
    path = tmp_path / "open-chain.json"
    path.write_text(json.dumps(raw), encoding="utf-8")
    with pytest.raises(ValueError, match="in/out flow|strongly connected"):
        load_config(path)


def test_env_e1_disconnected_cycles_are_rejected(tmp_path: Path) -> None:
    raw = json.loads(ENV_E1.read_text(encoding="utf-8"))
    env = raw["environment"]
    env["environment_objects"].append({
        "object_id": 401,
        "position": [200.0, 200.0],
        "material_state": [0.5, 0.0, 0.0, 0.0],
        "mass": 1.0,
        "temperature": 0.0,
        "integrity": 1.0,
        "mobility": 0.0,
    })
    env["environment_object_processes"].extend([
        {
            "process_id": 43,
            "operator": "transform",
            "source_object_id": 401,
            "source_material_channel": 0,
            "target_material_channel": 1,
            "amount_per_tick": 0.01,
        },
        {
            "process_id": 47,
            "operator": "transform",
            "source_object_id": 401,
            "source_material_channel": 1,
            "target_material_channel": 0,
            "amount_per_tick": 0.01,
        },
    ])
    path = tmp_path / "disconnected.json"
    path.write_text(json.dumps(raw), encoding="utf-8")
    with pytest.raises(ValueError, match="strongly connected"):
        load_config(path)


def test_env_e1_checkpoint_resume_preserves_closure_semantics(tmp_path: Path) -> None:
    cfg = _small(load_config(ENV_E1), ticks=12)
    source = Simulation(cfg, tmp_path / "source", backend="cpu")
    for _ in range(5):
        source.step()
    checkpoint = source.save_full_checkpoint(tmp_path / "env-e1.sechk")
    restored = Simulation.from_checkpoint(checkpoint, tmp_path / "restored", backend="cpu")
    assert restored.environment.material_closure_system.enabled
    for _ in range(4):
        source.step()
        restored.step()
        assert source.environment.object_store.state_sha256() == restored.environment.object_store.state_sha256()
        a = source.environment.material_closure_system.audit_payload(
            source.environment.object_store, source.environment.object_process_system
        )
        b = restored.environment.material_closure_system.audit_payload(
            restored.environment.object_store, restored.environment.object_process_system
        )
        assert a == b


def test_env_e1_run_metadata_reports_world_only_closure(tmp_path: Path) -> None:
    cfg = _small(load_config(ENV_E1), ticks=6)
    sim = Simulation(cfg, tmp_path / "run", backend="cpu")
    sim.run(until_tick=6)
    manifest = json.loads((tmp_path / "run/run_manifest.json").read_text(encoding="utf-8"))
    metadata = json.loads((tmp_path / "run/run_metadata.json").read_text(encoding="utf-8"))
    initial = manifest["environment_material_closure"]
    final = metadata["environment_material_closure"]
    assert initial["schema"] == CLOSED_OBJECT_MATERIAL_CYCLE_SCHEMA
    assert initial["ticks_settled"] == 0
    assert final["ticks_settled"] == 6
    assert final["settled_throughput_total"] > 0.0
    assert abs(final["closure_residual"]) < 2e-6
    assert final["subject_interaction"] is False
    assert final["population_feedback"] is False


def test_env_e1_decision_freezes_world_only_closure() -> None:
    path = ROOT / "protocols/decisions/environment_minimal_material_closure_v1.json"
    decision = json.loads(path.read_text(encoding="utf-8"))
    unsigned = dict(decision)
    recorded = unsigned.pop("decision_sha256")
    encoded = json.dumps(unsigned, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    assert recorded == hashlib.sha256(encoded).hexdigest()
    assert decision["closure_contract"]["new_material_operator_added"] is False
    assert decision["closure_contract"]["external_source_or_sink"] is False
    assert decision["closure_contract"]["population_feedback"] is False
    assert decision["closure_contract"]["subject_interaction"] is False
    assert decision["runtime_boundary"]["closure_drives_subject_policy"] is False
    assert decision["runtime_boundary"]["closure_drives_subject_graph"] is False
    assert decision["runtime_boundary"]["subject_stage_dependent_ecological_participation_implemented"] is False
    assert decision["deferred_tip"]["current_action"] == "record-only-no-new-experiment"
    assert decision["simulation_orchestration_refactor"]["sim_py_after_lines"] <= 2250
    assert decision["simulation_orchestration_refactor"]["package_architecture_limit_changed"] is False
    assert decision["formal_environment_plurality_audit_authorized"] is False
    assert decision["next_stage"].startswith("ENV-F Spatial Niche Composition")
