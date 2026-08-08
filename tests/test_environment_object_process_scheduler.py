from __future__ import annotations

from dataclasses import asdict, replace
import hashlib
import json
from pathlib import Path

import numpy as np
import pytest

from se.cfg import EnvironmentObjectConfig, EnvironmentObjectProcessConfig, load_config, validate_config
from se.checkpointing import config_sha256
from se.config_identity import strip_inactive_extensions
from se.env.object_process_scheduler import (
    EAGER_PROCESS_EXECUTION_SCHEMA,
    SPARSE_DIRTY_PROCESS_EXECUTION_SCHEMA,
)
from se.env.world import Environment
from se.runtime.sim import Simulation


ROOT = Path(__file__).resolve().parents[1]
ENV_B = ROOT / "configs/mvp_short_generic_object_process_operators_v1.json"
ENV_C = ROOT / "configs/mvp_short_sparse_dirty_object_processes_v1.json"
ENV_B_CHECKPOINT_SHA256 = "5a876b176bd9d2b53b79150c4ad6e7787211b28e0ef23acba4b25f21daecb749"
ENV_B_CANONICAL_SHA256 = "393931424e83fd71ad1fa24fc6aca7e9ee425fe97d213e211d5a5f5a08a463ad"


def _canonical_sha(cfg) -> str:
    payload = strip_inactive_extensions(asdict(cfg))
    return hashlib.sha256(
        json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _small_sim_cfg(cfg, *, ticks: int = 16):
    return replace(
        cfg,
        world=replace(cfg.world, initial_entities=64, max_entities=128),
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


def _semantic_audit(system) -> dict[str, object]:
    payload = system.audit_payload()
    return {
        key: value
        for key, value in payload.items()
        if key not in {"execution_schema", "scheduler"}
    }


def test_env_c_default_execution_preserves_env_b_identity() -> None:
    cfg = load_config(ENV_B)
    validate_config(cfg)
    assert cfg.environment.environment_object_process_execution_schema == EAGER_PROCESS_EXECUTION_SCHEMA
    assert config_sha256(cfg) == ENV_B_CHECKPOINT_SHA256
    assert _canonical_sha(cfg) == ENV_B_CANONICAL_SHA256
    payload = strip_inactive_extensions(asdict(cfg))["environment"]
    assert "environment_object_process_execution_schema" not in payload


def test_sparse_scheduler_is_tick_exact_with_eager_reference() -> None:
    sparse_cfg = load_config(ENV_C)
    validate_config(sparse_cfg)
    eager = Environment(_as_eager(sparse_cfg))
    sparse = Environment(sparse_cfg)

    for tick in range(20):
        eager.update_object_processes(tick)
        sparse.update_object_processes(tick)
        assert np.array_equal(eager.object_store.material_state, sparse.object_store.material_state)
        assert np.array_equal(eager.object_store.emission_state, sparse.object_store.emission_state)
        assert _semantic_audit(eager.object_process_system) == _semantic_audit(
            sparse.object_process_system
        )

    eager_scheduler = eager.object_process_system.audit_payload()["scheduler"]
    sparse_scheduler = sparse.object_process_system.audit_payload()["scheduler"]
    assert eager_scheduler["skipped_material_process_evaluations"] == 0
    assert sparse_scheduler["skipped_material_process_evaluations"] > 0
    assert (
        sparse_scheduler["material_process_evaluations"]
        < sparse_scheduler["reference_material_process_evaluations"]
    )
    assert sparse_scheduler["source_group_sleep_transitions"] >= 1
    assert sparse_scheduler["source_group_wake_transitions"] >= 1
    assert sparse_scheduler["emission_group_recomputations"] == 1
    assert eager_scheduler["emission_group_recomputations"] == 20


def test_dormant_group_wakes_only_after_upstream_delta() -> None:
    env = Environment(load_config(ENV_C))
    system = env.object_process_system
    scheduler = system.scheduler
    # Object 205 / material channel 0 starts empty but is the source of process 29.
    row = int(np.flatnonzero(env.object_store.object_id == 205)[0])
    group_id = int(scheduler.source_group_index[row, 0])
    assert group_id not in scheduler.active_source_groups

    env.update_object_processes(0)
    # Tick 0 transfer reaches the dormant source; synchronous semantics mean
    # process 29 did not consume it until tick 1, but it is now awake.
    assert np.isclose(env.object_store.material_state[row, 0], 0.25)
    assert group_id in scheduler.active_source_groups
    assert scheduler.source_group_wake_transitions == 1

    env.update_object_processes(1)
    assert np.isclose(env.object_store.material_state[row, 0], 0.4)



def test_sparse_scheduler_evaluations_scale_with_active_groups_not_total_processes() -> None:
    cfg = load_config(ENV_C)
    objects = tuple(
        EnvironmentObjectConfig(
            object_id=index + 1,
            position=(float(index % 16), float(index // 16)),
            material_state=((1.0, 0.0, 0.0, 0.0) if index == 0 else (0.0, 0.0, 0.0, 0.0)),
        )
        for index in range(64)
    )
    processes = tuple(
        EnvironmentObjectProcessConfig(
            process_id=index,
            operator="transfer",
            source_object_id=index,
            source_material_channel=0,
            target_object_id=64,
            target_material_channel=1,
            amount_per_tick=0.1,
        )
        for index in range(1, 64)
    )
    cfg = replace(
        cfg,
        environment=replace(
            cfg.environment,
            environment_objects=objects,
            environment_object_processes=processes,
            environment_object_process_execution_schema=SPARSE_DIRTY_PROCESS_EXECUTION_SCHEMA,
        ),
    )
    validate_config(cfg)
    env = Environment(cfg)
    env.update_object_processes(0)
    scheduler = env.object_process_system.audit_payload()["scheduler"]
    assert scheduler["source_group_count"] == 63
    assert scheduler["reference_material_process_evaluations"] == 63
    assert scheduler["material_process_evaluations"] == 1
    assert scheduler["skipped_material_process_evaluations"] == 62


def test_sparse_scheduler_checkpoint_resume_preserves_sleep_wake_state(tmp_path: Path) -> None:
    cfg = _small_sim_cfg(load_config(ENV_C), ticks=16)
    sim = Simulation(cfg, tmp_path / "source", backend="cpu")
    for _ in range(10):
        sim.step()
    checkpoint = sim.save_full_checkpoint(tmp_path / "env-c.sechk")
    restored = Simulation.from_checkpoint(checkpoint, tmp_path / "restored", backend="cpu")

    assert restored.environment.object_process_system.execution_schema == SPARSE_DIRTY_PROCESS_EXECUTION_SCHEMA
    assert restored.environment.object_process_system.audit_payload() == sim.environment.object_process_system.audit_payload()
    assert restored.environment.object_store.state_sha256() == sim.environment.object_store.state_sha256()

    for _ in range(4):
        sim.step()
        restored.step()
        assert restored.environment.object_store.state_sha256() == sim.environment.object_store.state_sha256()
        assert restored.environment.object_process_system.audit_payload() == sim.environment.object_process_system.audit_payload()


def test_legacy_eager_process_checkpoint_runtime_state_is_upgraded(tmp_path: Path) -> None:
    cfg = _small_sim_cfg(load_config(ENV_B), ticks=5)
    sim = Simulation(cfg, tmp_path / "source", backend="cpu")
    sim.step()
    sim.step()
    # Emulate an ENV-B checkpoint object that predates ENV-C runtime fields.
    delattr(sim.environment.object_process_system, "execution_schema")
    delattr(sim.environment.object_process_system, "requested_per_tick_by_operator")
    delattr(sim.environment.object_process_system, "scheduler")
    checkpoint = sim.save_full_checkpoint(tmp_path / "env-b-legacy.sechk")

    restored = Simulation.from_checkpoint(checkpoint, tmp_path / "restored", backend="cpu")
    system = restored.environment.object_process_system
    assert system.execution_schema == EAGER_PROCESS_EXECUTION_SCHEMA
    assert system.scheduler.material_process_evaluations == system.ticks_settled * system.material_process_count
    restored.step()
    assert system.ticks_settled == 3


def test_sparse_execution_requires_checkpointed_scheduler_history(tmp_path: Path) -> None:
    cfg = _small_sim_cfg(load_config(ENV_C), ticks=3)
    sim = Simulation(cfg, tmp_path / "source", backend="cpu")
    sim.step()
    delattr(sim.environment.object_process_system, "scheduler")
    checkpoint = sim.save_full_checkpoint(tmp_path / "invalid-sparse.sechk")
    with pytest.raises(ValueError, match="predates enabled sparse"):
        Simulation.from_checkpoint(checkpoint, tmp_path / "restored", backend="cpu")


def test_invalid_execution_schema_is_rejected(tmp_path: Path) -> None:
    raw = json.loads(ENV_C.read_text(encoding="utf-8"))
    raw["environment"]["environment_object_process_execution_schema"] = "unknown"
    path = tmp_path / "invalid.json"
    path.write_text(json.dumps(raw), encoding="utf-8")
    with pytest.raises(ValueError, match="execution_schema"):
        load_config(path)


def test_run_manifest_records_sparse_execution_contract(tmp_path: Path) -> None:
    cfg = _small_sim_cfg(load_config(ENV_C), ticks=3)
    sim = Simulation(cfg, tmp_path / "manifest", backend="cpu")
    sim.run(until_tick=3)
    manifest = json.loads((tmp_path / "manifest/run_manifest.json").read_text(encoding="utf-8"))
    process = manifest["environment_object_processes"]
    assert process["execution_schema"] == SPARSE_DIRTY_PROCESS_EXECUTION_SCHEMA
    assert process["settlement"] == "synchronous-prestep-source-scaling-v1"
    assert process["scheduler"]["time_skipping"] is False
    assert process["scheduler"]["wake_contract"] == "material-delta-reactivates-dormant-source-group-v1"
    metadata = json.loads((tmp_path / "manifest/run_metadata.json").read_text(encoding="utf-8"))
    scheduler = metadata["environment_object_processes"]["scheduler"]
    assert scheduler["reference_material_process_evaluations"] > 0
    assert scheduler["material_process_evaluations"] < scheduler["reference_material_process_evaluations"]


def test_env_c_decision_freezes_execution_only_claim() -> None:
    path = ROOT / "protocols/decisions/environment_sparse_dirty_process_execution_v1.json"
    decision = json.loads(path.read_text(encoding="utf-8"))
    unsigned = dict(decision)
    recorded = unsigned.pop("decision_sha256")
    encoded = json.dumps(unsigned, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    assert recorded == hashlib.sha256(encoded).hexdigest()
    assert decision["execution_schemas"]["runtime_default"] == EAGER_PROCESS_EXECUTION_SCHEMA
    assert decision["semantic_equivalence_contract"]["material_state"] == "tick-exact"
    assert decision["scheduler_contract"]["time_skipping"] is False
    assert decision["scaling_boundary"]["all_object_tick_scan_added"] is False
    assert decision["formal_environment_plurality_audit_authorized"] is False
    assert decision["next_stage"].startswith("ENV-D Observation Boundary")
