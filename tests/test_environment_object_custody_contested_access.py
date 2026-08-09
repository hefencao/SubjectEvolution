from __future__ import annotations

from dataclasses import asdict, replace
from pathlib import Path

import numpy as np
import pytest

from se.cfg import load_config, validate_config
from se.checkpointing import config_sha256
from se.config_identity import strip_inactive_extensions
from se.env.object_custody import ObjectCustodyMode
from se.runtime.sim import Simulation
from se.runtime.subject_object_interaction import (
    SubjectObjectInteractionFailure,
    SubjectObjectInteractionKind,
    build_subject_object_interaction_intents,
)

ROOT = Path(__file__).resolve().parents[1]
SUBJ_OM1 = ROOT / "configs/mvp_short_subject_object_observation_movement_v1.json"
ENV_E3 = ROOT / "configs/mvp_short_object_custody_contested_access_v1.json"
SUBJ_OM1_CONFIG_SHA256 = "a73268f05a74ace335d6364e50d24b0c1750704a9b11b83b85464738fdaac369"


def _small(cfg):
    return replace(cfg, world=replace(cfg.world, initial_entities=32, max_entities=64), run=replace(cfg.run, ticks=4))


def _intent(sim: Simulation, row: int, object_id: int, kind: SubjectObjectInteractionKind, amount: float = 0.1):
    return build_subject_object_interaction_intents(
        entity_ids=sim.entities.entity_id,
        subject_indices=np.asarray([row], dtype=np.int32),
        object_ids=np.asarray([object_id], dtype=np.uint64),
        kinds=np.asarray([kind], dtype=np.int16),
        material_channels=np.asarray([0], dtype=np.int16),
        requested_amounts=np.asarray([amount], dtype=np.float32),
        tick=sim.tick,
    )


def test_disabled_env_e3_is_identity_inert() -> None:
    cfg = load_config(SUBJ_OM1)
    validate_config(cfg)
    assert config_sha256(cfg) == SUBJ_OM1_CONFIG_SHA256
    payload = strip_inactive_extensions(asdict(cfg))["environment"]
    for key in (
        "environment_object_custody_schema",
        "environment_object_contested_access_schema",
        "environment_object_contained_emission_scale",
        "environment_object_contained_structure_scale",
        "environment_object_detection_threshold",
        "environment_object_contained_access_base_probability",
        "environment_object_contested_agility_scale",
    ):
        assert key not in payload


def test_identity_preserving_custody_follows_carrier_and_release_is_explicit(tmp_path: Path) -> None:
    sim = Simulation(_small(load_config(ENV_E3)), tmp_path / "sim", backend="cpu")
    store = sim.environment.object_store
    custody = sim.environment.object_custody_system
    carrier = 0
    oid = int(store.object_id[0])
    carrier_id = int(sim.entities.entity_id[carrier])
    original_identity = oid
    custody.stage_attach(store, object_id=oid, carrier_entity_id=carrier_id, contained=False)
    sim.entities.x[carrier] = np.float32(51.25)
    sim.entities.y[carrier] = np.float32(63.5)
    sim.environment.sync_object_custody(sim.entities)
    assert int(store.object_id[0]) == original_identity
    assert int(store.carrier_entity_id[0]) == carrier_id
    assert int(store.custody_mode[0]) == int(ObjectCustodyMode.ATTACHED_EXPOSED)
    assert float(store.x[0]) == pytest.approx(51.25)
    assert float(store.y[0]) == pytest.approx(63.5)
    custody.stage_set_contained(store, object_id=oid, contained=True)
    assert int(store.custody_mode[0]) == int(ObjectCustodyMode.ATTACHED_CONTAINED)
    custody.stage_release(store, object_id=oid)
    assert int(store.carrier_entity_id[0]) == 0
    assert int(store.custody_mode[0]) == int(ObjectCustodyMode.FREE)
    assert sim.scientific_validity()["strict_unintervened_baseline"] is False


def test_containment_changes_detection_and_signal_without_exposing_custody_identity(tmp_path: Path) -> None:
    sim = Simulation(_small(load_config(ENV_E3)), tmp_path / "sim", backend="cpu")
    store = sim.environment.object_store
    custody = sim.environment.object_custody_system
    carrier = 0
    oid = int(store.object_id[0])
    carrier_id = int(sim.entities.entity_id[carrier])
    store.emission_state[0] = np.asarray([1.0, 0.5, 0.25, 0.0], dtype=np.float32)
    custody.stage_attach(store, object_id=oid, carrier_entity_id=carrier_id, contained=False)
    sim.environment.sync_object_custody(sim.entities)
    sx = np.asarray([store.x[0], store.x[0]], dtype=np.float32)
    sy = np.asarray([store.y[0], store.y[0]], dtype=np.float32)
    fields = np.zeros((2, 5), dtype=np.float32)
    exposed = sim.environment.object_observation_system.observe(
        store, subject_x=sx, subject_y=sy,
        sensor_quality=np.asarray([1.0, 2.0], dtype=np.float32), field_features=fields,
    )
    assert exposed is not None and exposed.object_mask[:, 0].tolist() == [True, True]
    exposed_norm = float(np.linalg.norm(exposed.encoded_object[1, 0]))

    custody.stage_set_contained(store, object_id=oid, contained=True)
    contained = sim.environment.object_observation_system.observe(
        store, subject_x=sx, subject_y=sy,
        sensor_quality=np.asarray([1.0, 2.0], dtype=np.float32), field_features=fields,
    )
    assert contained is not None
    assert contained.object_mask[0, 0] == False  # low-quality observer does not discover it
    assert contained.object_mask[1, 0] == True   # high-quality observer still can
    assert float(np.linalg.norm(contained.encoded_object[1, 0])) < exposed_norm
    audit = sim.environment.object_observation_system.audit_payload()
    assert audit["custody_carrier_id_subject_visible"] is False
    assert audit["custody_mode_subject_visible"] is False


def test_contested_access_separates_detection_from_agility_and_dead_defense(tmp_path: Path) -> None:
    sim = Simulation(_small(load_config(ENV_E3)), tmp_path / "sim", backend="cpu")
    store = sim.environment.object_store
    custody = sim.environment.object_custody_system
    actor, carrier = 0, 1
    oid = int(store.object_id[0])
    custody.stage_attach(store, object_id=oid, carrier_entity_id=int(sim.entities.entity_id[carrier]), contained=True)
    sim.entities.x[[actor, carrier]] = np.float32(40.0)
    sim.entities.y[[actor, carrier]] = np.float32(40.0)
    sim.environment.sync_object_custody(sim.entities)

    # Detection is a separate physical gate.  Low sensor quality cannot discover contained custody.
    sim.entities.genotype[actor, 0] = np.float32(-1.0)
    sim.entities.information_store[actor] = np.float32(0.0)
    assert not custody.detected(sensor_quality=float(sim.entities.sensor_quality()[actor]), mode=int(ObjectCustodyMode.ATTACHED_CONTAINED))
    sim.entities.genotype[actor, 0] = np.float32(1.0)
    sim.entities.information_store[actor] = np.float32(1.0)
    assert custody.detected(sensor_quality=float(sim.entities.sensor_quality()[actor]), mode=int(ObjectCustodyMode.ATTACHED_CONTAINED))

    # Once discovered, relative locomotor capability changes contest probability.
    sim.entities.genotype[actor, 5] = np.float32(1.0)
    sim.entities.genotype[carrier, 5] = np.float32(-1.0)
    sim.entities.energy[actor] = np.float32(sim.cfg.entities.max_energy)
    sim.entities.energy[carrier] = np.float32(sim.cfg.entities.max_energy)
    sim.entities.integrity[[actor, carrier]] = np.float32(1.0)
    high = custody.contested_access(
        cfg=sim.cfg, entities=sim.entities, actor_row=actor, carrier_row=carrier,
        object_id=oid, mode=int(ObjectCustodyMode.ATTACHED_CONTAINED), tick=5,
    )
    sim.entities.genotype[actor, 5] = np.float32(-1.0)
    sim.entities.genotype[carrier, 5] = np.float32(1.0)
    low = custody.contested_access(
        cfg=sim.cfg, entities=sim.entities, actor_row=actor, carrier_row=carrier,
        object_id=oid, mode=int(ObjectCustodyMode.ATTACHED_CONTAINED), tick=5,
    )
    assert high.detected and low.detected
    assert high.probability > low.probability

    # A dead carrier keeps physical custody at the last body position, but contributes zero defense.
    sim.entities.alive[carrier] = False
    dead = custody.contested_access(
        cfg=sim.cfg, entities=sim.entities, actor_row=actor, carrier_row=carrier,
        object_id=oid, mode=int(ObjectCustodyMode.ATTACHED_CONTAINED), tick=5,
    )
    assert dead.carrier_alive is False
    assert dead.carrier_agility == 0.0
    assert dead.probability > low.probability
    sim.environment.sync_object_custody(sim.entities)
    assert int(store.carrier_entity_id[0]) == int(sim.entities.entity_id[carrier])
    assert int(store.custody_mode[0]) == int(ObjectCustodyMode.ATTACHED_CONTAINED)


def test_env_e2_resolver_reports_detection_failure_for_hidden_carried_object(tmp_path: Path) -> None:
    sim = Simulation(_small(load_config(ENV_E3)), tmp_path / "sim", backend="cpu")
    store = sim.environment.object_store
    actor, carrier = 0, 1
    oid = int(store.object_id[0])
    sim.environment.object_custody_system.stage_attach(
        store, object_id=oid, carrier_entity_id=int(sim.entities.entity_id[carrier]), contained=True
    )
    sim.entities.x[[actor, carrier]] = np.float32(44.0)
    sim.entities.y[[actor, carrier]] = np.float32(44.0)
    sim.entities.genotype[actor, 0] = np.float32(-1.0)
    sim.entities.information_store[actor] = np.float32(0.0)
    sim.environment.sync_object_custody(sim.entities)
    result = sim.settle_subject_object_interactions(
        _intent(sim, actor, oid, SubjectObjectInteractionKind.TRANSFER)
    )
    assert not bool(result.success[0])
    assert int(result.failure_reason[0]) == int(SubjectObjectInteractionFailure.OBJECT_NOT_DETECTED)


def test_checkpoint_and_clone_preserve_custody_relation(tmp_path: Path) -> None:
    sim = Simulation(_small(load_config(ENV_E3)), tmp_path / "source", backend="cpu")
    store = sim.environment.object_store
    oid = int(store.object_id[0])
    carrier_id = int(sim.entities.entity_id[0])
    sim.environment.object_custody_system.stage_attach(store, object_id=oid, carrier_entity_id=carrier_id, contained=True)
    sim.environment.sync_object_custody(sim.entities)
    checkpoint = sim.save_full_checkpoint(tmp_path / "custody.sechk")
    restored = Simulation.from_checkpoint(checkpoint, tmp_path / "restored", backend="cpu")
    clone = sim.clone(tmp_path / "clone")
    for other in (restored, clone):
        assert np.array_equal(other.environment.object_store.carrier_entity_id, store.carrier_entity_id)
        assert np.array_equal(other.environment.object_store.custody_mode, store.custody_mode)
        assert other.environment.object_custody_system.audit_payload() == sim.environment.object_custody_system.audit_payload()


def test_normal_run_has_no_hidden_custody_transition_and_keeps_strict_provenance(tmp_path: Path) -> None:
    cfg = _small(load_config(ENV_E3))
    sim = Simulation(cfg, tmp_path / "run", backend="cpu")
    sim.run(until_tick=3)
    audit = sim.environment.object_custody_system.audit_payload()
    assert audit["explicit_staging_transitions"] == 0
    assert np.count_nonzero(sim.environment.object_store.custody_mode) == 0
    assert sim.scientific_validity()["strict_unintervened_baseline"] is True


def test_contained_access_probability_is_lower_than_exposed_at_same_state(tmp_path: Path) -> None:
    sim = Simulation(_small(load_config(ENV_E3)), tmp_path / "sim", backend="cpu")
    custody = sim.environment.object_custody_system
    actor, carrier = 0, 1
    sim.entities.genotype[actor, 0] = np.float32(1.0)
    sim.entities.information_store[actor] = np.float32(1.0)
    sim.entities.genotype[[actor, carrier], 5] = np.float32(0.0)
    sim.entities.energy[[actor, carrier]] = np.float32(sim.cfg.entities.max_energy)
    sim.entities.integrity[[actor, carrier]] = np.float32(1.0)
    kwargs = dict(
        cfg=sim.cfg, entities=sim.entities, actor_row=actor, carrier_row=carrier,
        object_id=int(sim.environment.object_store.object_id[0]), tick=9,
    )
    exposed = custody.contested_access(mode=int(ObjectCustodyMode.ATTACHED_EXPOSED), **kwargs)
    contained = custody.contested_access(mode=int(ObjectCustodyMode.ATTACHED_CONTAINED), **kwargs)
    assert exposed.detected and contained.detected
    assert exposed.probability > contained.probability


def test_env_e3_and_sg11_decision_identities_are_canonical() -> None:
    import hashlib
    import json
    for name in (
        "environment_object_custody_contested_access_v1.json",
        "subject_vm_thought_event_causal_attribution_behavioral_rewrite_design_v1.json",
    ):
        path = ROOT / "protocols/decisions" / name
        payload = json.loads(path.read_text(encoding="utf-8"))
        recorded = payload.pop("decision_sha256")
        encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
        assert hashlib.sha256(encoded).hexdigest() == recorded
