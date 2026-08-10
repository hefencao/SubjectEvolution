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
from se.env.objects import MATERIAL_CHANNELS, SPARSE_MULTI_AXIS_OBJECT_SCHEMA
from se.runtime.sim import Simulation

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "configs/mvp_small.json"
OBJECTS = ROOT / "configs/mvp_short_sparse_multi_axis_objects_v1.json"
LEGACY_MVP_SMALL_CHECKPOINT_CONFIG_SHA256 = "48b69bdc4969cda87359ca1f49d4127ddf5467c4b3b7a66047bb72c1984e922b"
LEGACY_MVP_SMALL_CANONICAL_SHA256 = "df60bc2336a749edf1280fc44d0f63ac4f62d9854bcf2f152a73a27d65586b86"


def _canonical_sha(cfg) -> str:
    payload = strip_inactive_extensions(asdict(cfg))
    return hashlib.sha256(
        json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def test_disabled_substrate_is_inert_and_preserves_frozen_identities() -> None:
    cfg = load_config(BASE)
    validate_config(cfg)
    assert cfg.environment.environment_object_schema == "disabled"
    assert cfg.environment.environment_objects == ()
    assert config_sha256(cfg) == LEGACY_MVP_SMALL_CHECKPOINT_CONFIG_SHA256
    assert _canonical_sha(cfg) == LEGACY_MVP_SMALL_CANONICAL_SHA256
    payload = strip_inactive_extensions(asdict(cfg))["environment"]
    assert "environment_object_schema" not in payload
    assert "environment_objects" not in payload


def test_enabled_store_is_sparse_multi_axis_and_canonical_by_stable_id(tmp_path: Path) -> None:
    cfg = load_config(OBJECTS)
    validate_config(cfg)
    sim = Simulation(cfg, tmp_path / "objects", backend="cpu")
    store = sim.environment.object_store
    assert store.enabled is True
    assert store.schema == SPARSE_MULTI_AXIS_OBJECT_SCHEMA
    assert store.count == 3
    assert store.material_state.shape == (3, MATERIAL_CHANNELS)
    assert store.object_id.tolist() == [101, 205, 309]
    assert np.allclose(store.x, [20.0, 60.0, 45.0])
    assert np.allclose(store.y, [20.0, 25.0, 70.0])
    assert np.allclose(store.material_state[0], [2.0, 0.5, 0.0, 0.1])
    assert np.allclose(store.mass, [1.5, 3.0, 0.8])
    assert np.allclose(store.temperature, [0.25, -0.1, 0.6])
    assert np.allclose(store.integrity, [0.9, 1.0, 0.65])
    assert np.allclose(store.mobility, [0.4, 0.0, 0.85])


def test_source_object_order_is_not_semantic(tmp_path: Path) -> None:
    raw = json.loads(OBJECTS.read_text(encoding="utf-8"))
    reversed_raw = copy.deepcopy(raw)
    reversed_raw["environment"]["environment_objects"] = list(
        reversed(reversed_raw["environment"]["environment_objects"])
    )
    a = tmp_path / "a.json"
    b = tmp_path / "b.json"
    a.write_text(json.dumps(raw), encoding="utf-8")
    b.write_text(json.dumps(reversed_raw), encoding="utf-8")
    cfg_a = load_config(a)
    cfg_b = load_config(b)
    validate_config(cfg_a)
    validate_config(cfg_b)
    assert cfg_a.environment.environment_objects == cfg_b.environment.environment_objects
    assert config_sha256(cfg_a) == config_sha256(cfg_b)
    assert _canonical_sha(cfg_a) == _canonical_sha(cfg_b)


def test_object_store_is_runtime_inert_across_ticks(tmp_path: Path) -> None:
    enabled_cfg = load_config(OBJECTS)
    base_cfg = load_config(BASE)
    # Match the short run controls while changing only the opt-in object substrate.
    base_cfg = replace(base_cfg, run=enabled_cfg.run)
    enabled = Simulation(enabled_cfg, tmp_path / "enabled", backend="cpu")
    disabled = Simulation(base_cfg, tmp_path / "disabled", backend="cpu")
    before = enabled.environment.object_store.state_sha256()
    for _ in range(3):
        enabled.step()
        disabled.step()
    assert enabled.environment.object_store.state_sha256() == before
    for name, value in vars(enabled.entities).items():
        if name == "cfg":
            continue
        other = getattr(disabled.entities, name)
        if isinstance(value, np.ndarray):
            assert np.array_equal(value, other), name
        else:
            assert value == other, name
    for name in ("resources", "hazard", "mortality_trace", "oxygen", "terrain", "wear", "signal_openness"):
        assert np.array_equal(getattr(enabled.environment, name), getattr(disabled.environment, name)), name
    assert np.array_equal(enabled.action_counts, disabled.action_counts)
    assert enabled.tick == disabled.tick == 3


def test_checkpoint_clone_and_legacy_missing_store_compatibility(tmp_path: Path) -> None:
    cfg = load_config(OBJECTS)
    sim = Simulation(cfg, tmp_path / "source", backend="cpu")
    source_sha = sim.environment.object_store.state_sha256()
    checkpoint = sim.save_full_checkpoint(tmp_path / "objects.sechk")
    restored = Simulation.from_checkpoint(checkpoint, tmp_path / "restored", backend="cpu")
    clone = restored.clone(tmp_path / "clone")
    assert restored.environment.object_store.state_sha256() == source_sha
    assert clone.environment.object_store.state_sha256() == source_sha
    clone.environment.object_store.material_state[0, 0] += 1.0
    assert clone.environment.object_store.state_sha256() != restored.environment.object_store.state_sha256()

    legacy_cfg = replace(cfg, environment=replace(cfg.environment, environment_object_schema="disabled", environment_objects=()))
    legacy = Simulation(legacy_cfg, tmp_path / "legacy", backend="cpu")
    state = legacy._full_checkpoint_state()
    delattr(state["environment"], "object_store")
    compatibility = Simulation(legacy_cfg, tmp_path / "compat", backend="cpu")
    compatibility._restore_full_checkpoint_state(state)
    assert compatibility.environment.object_store.count == 0
    assert compatibility.environment.object_store.enabled is False
    compatibility._validate_invariants()



def test_custody_provenance_roundtrips_without_entering_semantic_state(tmp_path: Path) -> None:
    cfg = load_config(OBJECTS)
    sim = Simulation(cfg, tmp_path / "provenance-roundtrip", backend="cpu")
    store = sim.environment.object_store
    before = store.state_sha256()
    store.custody_source_event_id[0] = np.uint64(123456)
    store.custody_source_event_tick[0] = np.int64(17)
    store.custody_source_actor_entity_id[0] = np.uint64(41)
    store.custody_source_actor_subject_id[0] = np.uint64(51)
    assert store.state_sha256() == before
    restored = type(store).restore_state(store.snapshot_state())
    restored.validate(world_width=cfg.world.width, world_height=cfg.world.height)
    assert int(restored.custody_source_event_id[0]) == 123456
    assert int(restored.custody_source_event_tick[0]) == 17
    assert int(restored.custody_source_actor_entity_id[0]) == 41
    assert int(restored.custody_source_actor_subject_id[0]) == 51
    assert restored.state_sha256() == before


def test_full_checkpoint_legacy_store_backfills_empty_custody_provenance(tmp_path: Path) -> None:
    cfg = load_config(OBJECTS)
    source = Simulation(cfg, tmp_path / "legacy-provenance-source", backend="cpu")
    state = source._full_checkpoint_state()
    store = state["environment"].object_store
    for name in (
        "custody_source_event_id", "custody_source_event_tick",
        "custody_source_actor_entity_id", "custody_source_actor_subject_id",
    ):
        delattr(store, name)
    restored = Simulation(cfg, tmp_path / "legacy-provenance-restored", backend="cpu")
    restored._restore_full_checkpoint_state(state)
    backfilled = restored.environment.object_store
    assert np.all(backfilled.custody_source_event_id == 0)
    assert np.all(backfilled.custody_source_event_tick == -1)
    assert np.all(backfilled.custody_source_actor_entity_id == 0)
    assert np.all(backfilled.custody_source_actor_subject_id == 0)
    restored._validate_invariants()

def test_env_a_decision_freezes_substrate_only_claim() -> None:
    decision_path = ROOT / "protocols/decisions/environment_sparse_multi_axis_object_substrate_v1.json"
    decision = json.loads(decision_path.read_text(encoding="utf-8"))
    unsigned = dict(decision)
    recorded = unsigned.pop("decision_sha256")
    encoded = json.dumps(unsigned, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    assert recorded == hashlib.sha256(encoded).hexdigest()
    assert decision["runtime_default_enabled"] is False
    assert decision["current_consumers"] == {
        "action": False,
        "process": False,
        "observation": False,
        "subject_graph": False,
    }
    assert decision["formal_environment_plurality_audit_authorized"] is False
    assert "environmental plurality" in decision["not_qualified"]
    assert decision["next_stage"].startswith("ENV-B Generic Process Operators")


def test_run_manifest_exposes_substrate_without_consumers(tmp_path: Path) -> None:
    cfg = load_config(OBJECTS)
    sim = Simulation(cfg, tmp_path / "manifest", backend="cpu")
    expected_sha = sim.environment.object_store.state_sha256()
    sim.run(until_tick=2)
    manifest = json.loads((tmp_path / "manifest/run_manifest.json").read_text(encoding="utf-8"))
    substrate = manifest["environment_object_substrate"]
    assert substrate["schema"] == SPARSE_MULTI_AXIS_OBJECT_SCHEMA
    assert substrate["object_count"] == 3
    assert substrate["material_channels"] == MATERIAL_CHANNELS
    assert substrate["configured_state_sha256"] == expected_sha
    assert substrate["source_json_order_semantic"] is False
    assert substrate["action_consumer"] is False
    assert substrate["observation_consumer"] is False
    assert substrate["process_consumer"] is False
    assert substrate["subject_value_semantics"] is False
    assert substrate["formal_environment_plurality_audit_authorized"] is False


@pytest.mark.parametrize(
    ("mutator", "message"),
    [
        (lambda raw: raw["environment"]["environment_objects"].append(copy.deepcopy(raw["environment"]["environment_objects"][0])), "IDs must be unique"),
        (lambda raw: raw["environment"]["environment_objects"][0].__setitem__("object_id", 1.5), "object_id must be an integer"),
        (lambda raw: raw["environment"]["environment_objects"][0].__setitem__("position", [-1.0, 2.0]), "inside world bounds"),
        (lambda raw: raw["environment"]["environment_objects"][0].__setitem__("material_state", [1.0, -0.1, 0.0, 0.0]), "finite non-negative"),
        (lambda raw: raw["environment"]["environment_objects"][0].__setitem__("integrity", 1.5), "integrity must be in"),
    ],
)
def test_invalid_object_contracts_are_rejected(tmp_path: Path, mutator, message: str) -> None:
    raw = json.loads(OBJECTS.read_text(encoding="utf-8"))
    mutator(raw)
    path = tmp_path / "invalid.json"
    path.write_text(json.dumps(raw), encoding="utf-8")
    with pytest.raises(ValueError, match=message):
        load_config(path)
