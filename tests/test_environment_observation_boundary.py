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
from se.env.object_observation import (
    CARRIER_WIDTH,
    ENVIRONMENT_OBJECT_OBSERVATION_SCHEMA,
    ENVIRONMENT_TRANSDUCTION_SCHEMA,
    EnvironmentObjectObservationSystem,
)
from se.env.world import Environment
from se.runtime.sim import Simulation

ROOT = Path(__file__).resolve().parents[1]
ENV_C = ROOT / "configs/mvp_short_sparse_dirty_object_processes_v1.json"
ENV_D = ROOT / "configs/mvp_short_environment_observation_boundary_v1.json"
ENV_C_CHECKPOINT_SHA256 = "f2e297208ca66d61c06833f0c1188e1968a1b5737f20dd16cd450223e96a582f"
ENV_C_CANONICAL_SHA256 = "9e05d155b94de1f95b6a867744ed4f1b88d07bab9dfb74c101a04829b581c84c"


def _canonical_sha(cfg) -> str:
    payload = strip_inactive_extensions(asdict(cfg))
    return hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _small(cfg, *, ticks=4):
    return replace(cfg, world=replace(cfg.world, initial_entities=64, max_entities=128), run=replace(cfg.run, ticks=ticks, metrics_period=100, checkpoint_period=100))


def test_disabled_env_d_is_inert_and_stripped_from_env_c_identity() -> None:
    cfg = load_config(ENV_C)
    validate_config(cfg)
    payload = strip_inactive_extensions(asdict(cfg))["environment"]
    for key in (
        "environment_object_observation_schema",
        "environment_transduction_schema",
        "environment_object_observation_radius",
        "environment_object_observation_capacity",
        "environment_field_transduction_matrix",
        "environment_object_transduction_matrix",
    ):
        assert key not in payload
    assert cfg.environment.environment_object_observation_schema == "disabled"
    assert config_sha256(cfg) == ENV_C_CHECKPOINT_SHA256
    assert _canonical_sha(cfg) == ENV_C_CANONICAL_SHA256


def test_local_sparse_observation_hides_stable_id_and_orders_by_distance() -> None:
    cfg = load_config(ENV_D)
    validate_config(cfg)
    env = Environment(cfg)
    system = env.object_observation_system
    assert system.enabled
    # Place a subject close enough to object 101 only.
    batch = system.observe(
        env.object_store,
        subject_x=np.asarray([20.5], dtype=np.float32),
        subject_y=np.asarray([20.0], dtype=np.float32),
        sensor_quality=np.asarray([1.0], dtype=np.float32),
        field_features=np.asarray([[0.5, 0.2, 0.1, 0.9, 0.3]], dtype=np.float32),
    )
    assert batch is not None
    assert batch.schema == ENVIRONMENT_OBJECT_OBSERVATION_SCHEMA
    assert batch.transduction_schema == ENVIRONMENT_TRANSDUCTION_SCHEMA
    assert batch.encoded_object.shape == (1, 3, CARRIER_WIDTH)
    assert batch.object_mask[0, 0]
    assert int(batch.source_object_id[0, 0]) == 101
    # Stable ID is provenance only and is not represented in the encoded carrier.
    audit = system.audit_payload()
    assert audit["stable_object_id_subject_visible"] is False
    assert audit["slot_order"].startswith("distance")
    assert np.isclose(batch.relative_position[0, 0, 0], -0.5 / 18.0)


def test_subject_specific_sensor_quality_changes_radius_and_gain_without_changing_profile() -> None:
    cfg = load_config(ENV_D)
    env = Environment(cfg)
    fields = np.asarray([[0.5, 0.2, 0.1, 0.9, 0.3], [0.5, 0.2, 0.1, 0.9, 0.3]], dtype=np.float32)
    batch = env.object_observation_system.observe(
        env.object_store,
        subject_x=np.asarray([20.0, 20.0], dtype=np.float32),
        subject_y=np.asarray([20.0, 20.0], dtype=np.float32),
        sensor_quality=np.asarray([0.5, 1.5], dtype=np.float32),
        field_features=fields,
    )
    assert batch is not None
    assert np.allclose(batch.effective_radius, [9.0, 27.0])
    assert np.allclose(batch.field_carrier[1], batch.field_carrier[0] * 3.0)
    assert np.array_equal(batch.object_mask[:, 0], [True, True])


def test_transduction_matrix_is_replaceable_without_changing_world_state() -> None:
    cfg = load_config(ENV_D)
    env_a = Environment(cfg)
    swapped = tuple(reversed(cfg.environment.environment_field_transduction_matrix))
    cfg_b = replace(cfg, environment=replace(cfg.environment, environment_field_transduction_matrix=swapped))
    env_b = Environment(cfg_b)
    assert env_a.object_store.state_sha256() == env_b.object_store.state_sha256()
    fields = np.asarray([[0.5, 0.2, 0.1, 0.9, 0.3]], dtype=np.float32)
    kwargs = dict(subject_x=np.asarray([20.0], dtype=np.float32), subject_y=np.asarray([20.0], dtype=np.float32), sensor_quality=np.asarray([1.0], dtype=np.float32), field_features=fields)
    a = env_a.object_observation_system.observe(env_a.object_store, **kwargs)
    b = env_b.object_observation_system.observe(env_b.object_store, **kwargs)
    assert a is not None and b is not None
    assert np.array_equal(a.field_carrier[0], b.field_carrier[0][::-1])


def test_simulation_attaches_environment_observation_without_policy_or_graph_consumption(tmp_path: Path) -> None:
    cfg = _small(load_config(ENV_D), ticks=2)
    sim = Simulation(cfg, tmp_path / "run", backend="cpu")
    # Capture through the observation system while leaving policy/Subject Graph untouched.
    sim.step()
    accounting = sim.environment.object_observation_system.accounting
    assert accounting.batches == 1
    assert accounting.subject_rows > 0
    before = sim.environment.object_store.state_sha256()
    sim.step()
    assert sim.environment.object_store.state_sha256() != ""  # processes may change material
    assert sim.environment.object_observation_system.accounting.batches == 2
    assert sim.environment.object_observation_system.audit_payload()["policy_consumer"] is False
    assert sim.environment.object_observation_system.audit_payload()["subject_graph_consumer"] is False
    assert before != ""



def test_env_d_boundary_is_behaviorally_inert_without_subject_ingress(tmp_path: Path) -> None:
    enabled_cfg = _small(load_config(ENV_D), ticks=3)
    disabled_cfg = replace(
        enabled_cfg,
        environment=replace(
            enabled_cfg.environment,
            environment_object_observation_schema="disabled",
            environment_transduction_schema="disabled",
            environment_object_observation_radius=0.0,
            environment_object_observation_capacity=0,
            environment_field_transduction_matrix=(),
            environment_object_transduction_matrix=(),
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
    assert np.array_equal(enabled.action_counts, disabled.action_counts)
    assert enabled.environment.object_store.state_sha256() == disabled.environment.object_store.state_sha256()
    assert enabled.environment.object_observation_system.accounting.batches == 3
    assert disabled.environment.object_observation_system.accounting.batches == 0

def test_checkpoint_rebuilds_derived_object_spatial_index(tmp_path: Path) -> None:
    cfg = _small(load_config(ENV_D), ticks=3)
    sim = Simulation(cfg, tmp_path / "source", backend="cpu")
    sim.step()
    checkpoint = sim.save_full_checkpoint(tmp_path / "env-d.sechk")
    restored = Simulation.from_checkpoint(checkpoint, tmp_path / "restored", backend="cpu")
    system = restored.environment.object_observation_system
    assert system.enabled
    # Observation accounting is diagnostic and derived index is rebuilt; world/process state stays semantic.
    assert system.accounting.batches == 0
    restored.step()
    assert system.accounting.batches == 1


def test_run_manifest_records_environment_side_boundary_without_subject_ingress(tmp_path: Path) -> None:
    cfg = _small(load_config(ENV_D), ticks=2)
    sim = Simulation(cfg, tmp_path / "manifest", backend="cpu")
    sim.run(until_tick=2)
    manifest = json.loads((tmp_path / "manifest/run_manifest.json").read_text(encoding="utf-8"))
    obs = manifest["environment_object_observation"]
    assert obs["schema"] == ENVIRONMENT_OBJECT_OBSERVATION_SCHEMA
    assert obs["transduction_schema"] == ENVIRONMENT_TRANSDUCTION_SCHEMA
    assert obs["stable_object_id_subject_visible"] is False
    assert obs["representation_profile_replaceable"] is True
    assert obs["policy_consumer"] is False
    assert obs["subject_graph_consumer"] is False
    substrate = manifest["environment_object_substrate"]
    assert substrate["observation_boundary_consumer"] is True
    assert substrate["observation_consumer"] is False
    metadata = json.loads((tmp_path / "manifest/run_metadata.json").read_text(encoding="utf-8"))
    final_obs = metadata["environment_object_observation"]
    assert final_obs["accounting"]["batches"] == 2
    assert final_obs["subject_graph_consumer"] is False


@pytest.mark.parametrize("field,value", [
    ("environment_object_observation_radius", 0.0),
    ("environment_object_observation_capacity", 0),
])
def test_invalid_env_d_bounds_are_rejected(tmp_path: Path, field: str, value) -> None:
    raw = json.loads(ENV_D.read_text(encoding="utf-8"))
    raw["environment"][field] = value
    path = tmp_path / "bad.json"
    path.write_text(json.dumps(raw), encoding="utf-8")
    with pytest.raises(ValueError):
        load_config(path)


def test_env_d_decision_freezes_environment_side_boundary_only() -> None:
    path = ROOT / "protocols/decisions/environment_observation_boundary_v1.json"
    decision = json.loads(path.read_text(encoding="utf-8"))
    unsigned = dict(decision)
    recorded = unsigned.pop("decision_sha256")
    encoded = json.dumps(unsigned, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    assert recorded == hashlib.sha256(encoded).hexdigest()
    assert decision["environment_side_boundary"]["observation_encoding"] is True
    assert decision["environment_side_boundary"]["policy_ingress"] is False
    assert decision["environment_side_boundary"]["subject_graph_ingress"] is False
    assert decision["local_object_observation_contract"]["stable_object_id_subject_visible"] is False
    assert decision["local_object_observation_contract"]["material_state_directly_visible"] is False
    assert decision["representation_boundary"]["physical_domain_equals_subject_channel"] is False
    assert decision["representation_boundary"]["subject_channel_equals_graph_region"] is False
    assert decision["representation_boundary"]["cross_domain_window_experiment_started"] is False
    assert decision["formal_environment_plurality_audit_authorized"] is False
    assert decision["next_stage"].startswith("ENV-E Minimal Ecological Closure")
