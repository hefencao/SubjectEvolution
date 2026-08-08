from __future__ import annotations

from dataclasses import asdict, replace
import copy
import hashlib
import json
from pathlib import Path

import numpy as np
import pytest

from se.cfg import load_config, validate_config
from se.checkpointing import config_sha256
from se.config_identity import strip_inactive_extensions
from se.env.object_processes import GENERIC_OBJECT_PROCESS_SCHEMA
from se.env.world import Environment
from se.runtime.sim import Simulation

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "configs/mvp_small.json"
OBJECTS = ROOT / "configs/mvp_short_sparse_multi_axis_objects_v1.json"
PROCESSES = ROOT / "configs/mvp_short_generic_object_process_operators_v1.json"
ENV_A_CHECKPOINT_SHA256 = "ad44fc6d0f3307f97cb656435d5ea17271d6aad01cf555203b9473796500ab35"
ENV_A_CANONICAL_SHA256 = "8c583f5186dfb2beaba51d3eb036bc93b847cec93839a83dd317d0ddd1534bdb"


def _canonical_sha(cfg) -> str:
    payload = strip_inactive_extensions(asdict(cfg))
    return hashlib.sha256(
        json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _small_sim_cfg(cfg):
    return replace(
        cfg,
        world=replace(cfg.world, initial_entities=64, max_entities=128),
        run=replace(cfg.run, ticks=4, metrics_period=100, checkpoint_period=100),
    )


def test_disabled_process_extension_preserves_env_a_identity() -> None:
    cfg = load_config(OBJECTS)
    validate_config(cfg)
    assert cfg.environment.environment_object_process_schema == "disabled"
    assert cfg.environment.environment_object_processes == ()
    assert config_sha256(cfg) == ENV_A_CHECKPOINT_SHA256
    assert _canonical_sha(cfg) == ENV_A_CANONICAL_SHA256
    payload = strip_inactive_extensions(asdict(cfg))["environment"]
    assert "environment_object_process_schema" not in payload
    assert "environment_object_processes" not in payload


def test_generic_processes_settle_expected_material_and_emission() -> None:
    cfg = load_config(PROCESSES)
    validate_config(cfg)
    env = Environment(cfg)
    system = env.object_process_system
    store = env.object_store
    assert system.enabled is True
    assert system.schema == GENERIC_OBJECT_PROCESS_SCHEMA
    assert system.process_id.tolist() == [11, 23, 37, 41]
    initial_total = float(store.material_state.sum(dtype=np.float64))

    env.update_object_processes(0)

    assert np.allclose(store.material_state[0], [1.75, 0.5, 0.0, 0.1])
    assert np.allclose(store.material_state[1], [0.25, 1.05, 0.95, 0.0])
    assert np.allclose(store.material_state[2], [0.3, 0.0, 0.5, 1.5])
    assert np.allclose(store.emission_state[0], [0.75, 0.0, 0.0, 0.0])
    assert np.count_nonzero(store.emission_state[1:]) == 0
    final_total = float(store.material_state.sum(dtype=np.float64))
    assert abs((final_total - initial_total) - system.material_roundoff_total) < 1e-12
    assert abs(final_total - initial_total) < 2e-7
    assert system.ticks_settled == 1
    assert system.last_tick == 0


def test_oversubscribed_source_is_scaled_synchronously_and_order_independent(tmp_path: Path) -> None:
    raw = json.loads(PROCESSES.read_text(encoding="utf-8"))
    raw["environment"]["environment_object_processes"] = [
        {
            "process_id": 7,
            "operator": "transfer",
            "source_object_id": 101,
            "source_material_channel": 0,
            "target_object_id": 205,
            "target_material_channel": 0,
            "amount_per_tick": 1.0,
        },
        {
            "process_id": 19,
            "operator": "transfer",
            "source_object_id": 101,
            "source_material_channel": 0,
            "target_object_id": 309,
            "target_material_channel": 0,
            "amount_per_tick": 2.0,
        },
    ]
    swapped = copy.deepcopy(raw)
    swapped["environment"]["environment_object_processes"][0]["process_id"] = 19
    swapped["environment"]["environment_object_processes"][1]["process_id"] = 7
    a = tmp_path / "a.json"
    b = tmp_path / "b.json"
    a.write_text(json.dumps(raw), encoding="utf-8")
    b.write_text(json.dumps(swapped), encoding="utf-8")
    env_a = Environment(load_config(a))
    env_b = Environment(load_config(b))
    env_a.update_object_processes(0)
    env_b.update_object_processes(0)

    assert np.allclose(env_a.object_store.material_state, env_b.object_store.material_state)
    assert np.allclose(env_a.object_store.material_state[0, 0], 0.0)
    assert np.allclose(env_a.object_store.material_state[1, 0], 2.0 / 3.0)
    assert np.allclose(env_a.object_store.material_state[2, 0], 0.3 + 4.0 / 3.0)
    assert np.all(env_a.object_store.material_state >= 0.0)


def test_processes_deplete_without_negative_stock_and_emit_does_not_accumulate() -> None:
    cfg = load_config(PROCESSES)
    env = Environment(cfg)
    initial_total = float(env.object_store.material_state.sum(dtype=np.float64))
    for tick in range(24):
        env.update_object_processes(tick)
        assert np.all(env.object_store.material_state >= 0.0)
        assert np.allclose(
            env.object_store.emission_state[0, 0],
            env.object_store.material_state[0, 1] * 1.5,
        )
    final_total = float(env.object_store.material_state.sum(dtype=np.float64))
    assert abs((final_total - initial_total) - env.object_process_system.material_roundoff_total) < 1e-12
    assert abs(final_total - initial_total) < 5e-7
    assert env.object_process_system.ticks_settled == 24


def test_process_checkpoint_clone_resume_is_exact(tmp_path: Path) -> None:
    cfg = _small_sim_cfg(load_config(PROCESSES))
    sim = Simulation(cfg, tmp_path / "source", backend="cpu")
    sim.step()
    sim.step()
    checkpoint = sim.save_full_checkpoint(tmp_path / "env-b.sechk")
    restored = Simulation.from_checkpoint(checkpoint, tmp_path / "restored", backend="cpu")
    clone = restored.clone(tmp_path / "clone")

    assert restored.environment.object_store.state_sha256() == sim.environment.object_store.state_sha256()
    assert clone.environment.object_store.state_sha256() == sim.environment.object_store.state_sha256()
    assert restored.environment.object_process_system.last_tick == 1
    assert restored.environment.object_process_system.ticks_settled == 2
    assert np.array_equal(
        restored.environment.object_process_system.settled_material_by_operator,
        sim.environment.object_process_system.settled_material_by_operator,
    )

    sim.step()
    restored.step()
    assert restored.environment.object_store.state_sha256() == sim.environment.object_store.state_sha256()
    assert restored.environment.object_process_system.audit_payload() == sim.environment.object_process_system.audit_payload()
    clone.environment.object_store.material_state[0, 0] += np.float32(0.125)
    assert clone.environment.object_store.state_sha256() != restored.environment.object_store.state_sha256()


def test_process_layer_is_not_a_subject_or_existing_field_consumer(tmp_path: Path) -> None:
    enabled_cfg = _small_sim_cfg(load_config(PROCESSES))
    disabled_cfg = replace(
        enabled_cfg,
        environment=replace(
            enabled_cfg.environment,
            environment_object_process_schema="disabled",
            environment_object_processes=(),
        ),
    )
    enabled = Simulation(enabled_cfg, tmp_path / "enabled", backend="cpu")
    disabled = Simulation(disabled_cfg, tmp_path / "disabled", backend="cpu")
    for _ in range(3):
        enabled.step()
        disabled.step()
    for name, value in vars(enabled.entities).items():
        if name == "cfg":
            continue
        other = getattr(disabled.entities, name)
        if isinstance(value, np.ndarray):
            assert np.array_equal(value, other), name
        else:
            assert value == other, name
    for name in (
        "resources",
        "hazard",
        "mortality_trace",
        "oxygen",
        "terrain",
        "wear",
        "signal_openness",
    ):
        assert np.array_equal(getattr(enabled.environment, name), getattr(disabled.environment, name)), name
    assert np.array_equal(enabled.action_counts, disabled.action_counts)
    assert enabled.environment.object_store.state_sha256() != disabled.environment.object_store.state_sha256()


def test_run_manifest_exposes_process_contract(tmp_path: Path) -> None:
    cfg = _small_sim_cfg(load_config(PROCESSES))
    sim = Simulation(cfg, tmp_path / "manifest", backend="cpu")
    configured_sha = sim.environment.object_store_configured_sha256
    sim.run(until_tick=2)
    manifest = json.loads((tmp_path / "manifest/run_manifest.json").read_text(encoding="utf-8"))
    substrate = manifest["environment_object_substrate"]
    process = manifest["environment_object_processes"]
    assert substrate["configured_state_sha256"] == configured_sha
    assert substrate["initial_runtime_state_sha256"] == configured_sha
    assert substrate["process_consumer"] is True
    assert substrate["action_consumer"] is False
    assert substrate["observation_consumer"] is False
    assert process["schema"] == GENERIC_OBJECT_PROCESS_SCHEMA
    assert process["process_count"] == 4
    assert process["settlement"] == "synchronous-prestep-source-scaling-v1"
    assert process["subject_state_feedback"] is False
    assert process["lineage_feedback"] is False
    assert process["group_feedback"] is False
    assert process["outcome_feedback"] is False
    metadata = json.loads((tmp_path / "manifest/run_metadata.json").read_text(encoding="utf-8"))
    final_process = metadata["environment_object_processes"]
    assert final_process["ticks_settled"] == 2
    assert final_process["settled_material_by_operator"]["transfer"] > 0.0
    assert final_process["settled_material_by_operator"]["transform"] > 0.0
    assert final_process["settled_material_by_operator"]["decay"] > 0.0


def test_env_b_decision_freezes_process_only_claim() -> None:
    decision_path = ROOT / "protocols/decisions/environment_generic_object_process_operators_v1.json"
    decision = json.loads(decision_path.read_text(encoding="utf-8"))
    unsigned = dict(decision)
    recorded = unsigned.pop("decision_sha256")
    encoded = json.dumps(unsigned, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    assert recorded == hashlib.sha256(encoded).hexdigest()
    assert decision["runtime_default_enabled"] is False
    assert decision["current_consumers"]["world_object_process"] is True
    assert decision["current_consumers"]["subject_action"] is False
    assert decision["current_consumers"]["observation"] is False
    assert decision["current_consumers"]["subject_graph"] is False
    assert decision["formal_environment_plurality_audit_authorized"] is False
    assert "environmental plurality" in decision["not_qualified"]
    assert decision["next_stage"].startswith("ENV-C Sparse / Lazy Execution")


@pytest.mark.parametrize(
    ("mutator", "message"),
    [
        (lambda raw: raw["environment"]["environment_object_processes"].append(copy.deepcopy(raw["environment"]["environment_object_processes"][0])), "process IDs must be unique"),
        (lambda raw: raw["environment"]["environment_object_processes"][0].__setitem__("process_id", 1.5), "process_id must be an integer"),
        (lambda raw: raw["environment"]["environment_object_processes"][0].__setitem__("source_object_id", 9999), "source_object_id must reference"),
        (lambda raw: raw["environment"]["environment_object_processes"][0].__setitem__("amount_per_tick", -1.0), "positive finite amount_per_tick"),
        (lambda raw: raw["environment"]["environment_object_processes"][1].__setitem__("target_material_channel", 1), "different channel"),
        (lambda raw: raw["environment"]["environment_object_processes"][3].__setitem__("amount_per_tick", 0.1), "emit does not consume material"),
        (lambda raw: raw["environment"]["environment_object_processes"][3].__setitem__("target_material_channel", 2), "emit requires target_material_channel=0"),
        (lambda raw: raw["environment"]["environment_object_processes"][0].__setitem__("emission_channel", 2), "non-emit object processes require emission_channel=0"),
        (lambda raw: raw["environment"]["environment_object_processes"][0].__setitem__("source_material_channel", 1.5), "source_material_channel must be an integer"),
    ],
)
def test_invalid_process_contracts_are_rejected(tmp_path: Path, mutator, message: str) -> None:
    raw = json.loads(PROCESSES.read_text(encoding="utf-8"))
    mutator(raw)
    path = tmp_path / "invalid.json"
    path.write_text(json.dumps(raw), encoding="utf-8")
    with pytest.raises(ValueError, match=message):
        cfg = load_config(path)
        validate_config(cfg)
