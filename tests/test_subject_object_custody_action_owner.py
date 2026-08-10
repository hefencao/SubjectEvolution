from __future__ import annotations

from dataclasses import asdict, replace
from pathlib import Path
from types import SimpleNamespace
import hashlib
import json

import numpy as np
import pytest

from se.cfg import load_config, validate_config
from se.checkpointing import config_sha256
from se.config_identity import strip_inactive_extensions
from se.env.object_custody import ObjectCustodyMode, ObjectCustodyTransition
from se.env.object_observation import EncodedSensoryObservationBatch
from se.policy import Action, PolicyDecision
from se.runtime.sim import Simulation
from se.subjects.object_custody_action import (
    SUBJECT_OBJECT_CUSTODY_ACTION_SCHEMA,
    SubjectObjectCustodyActionSystem,
    build_subject_object_custody_action_request,
)

ROOT = Path(__file__).resolve().parents[1]
ENV_E3 = ROOT / "configs/mvp_short_object_custody_contested_access_v1.json"


def _enabled_cfg(*, action_map=None, attempt_cost=0.02, loss_cost=0.03):
    base = load_config(ENV_E3)
    if action_map is None:
        action_map = [0] * len(Action)
        action_map[int(Action.REST)] = int(ObjectCustodyTransition.ATTACHED_EXPOSED)
        action_map[int(Action.MOVE_RESOURCE)] = int(ObjectCustodyTransition.ATTACHED_CONTAINED)
        action_map[int(Action.FLEE)] = int(ObjectCustodyTransition.RELEASE)
    cfg = replace(
        base,
        world=replace(base.world, initial_entities=16, max_entities=32),
        run=replace(base.run, ticks=4),
        environment=replace(
            base.environment,
            environment_object_custody_transition_energy_cost=attempt_cost,
            environment_object_contested_failure_integrity_cost=loss_cost,
        ),
        policy=replace(
            base.policy,
            subject_object_custody_action_schema=SUBJECT_OBJECT_CUSTODY_ACTION_SCHEMA,
            subject_object_custody_action_map=tuple(action_map),
        ),
    )
    validate_config(cfg)
    return cfg


def _decision(action: Action) -> PolicyDecision:
    return PolicyDecision(
        action=np.asarray([int(action)], dtype=np.int16),
        probability=np.ones(1, dtype=np.float32),
        entropy=np.zeros(1, dtype=np.float32),
        direction_x=np.zeros(1, dtype=np.float32),
        direction_y=np.zeros(1, dtype=np.float32),
        selected_partner=np.asarray([-1], dtype=np.int32),
        logits=np.zeros((1, len(Action)), dtype=np.float32),
    )


def _observation(object_ids=(101, 202), distances=(0.1, 0.2), *, radius=10.0):
    n = len(object_ids)
    return EncodedSensoryObservationBatch(
        schema="partial-object-field-observation-v1",
        transduction_schema="configurable-linear-carrier-transduction-v1",
        field_carrier=np.zeros((1, 4), dtype=np.float32),
        encoded_object=np.zeros((1, n, 4), dtype=np.float32),
        relative_position=np.zeros((1, n, 2), dtype=np.float32),
        relative_distance=np.asarray([distances], dtype=np.float32),
        object_mask=np.ones((1, n), dtype=bool),
        source_object_id=np.asarray([object_ids], dtype=np.uint64),
        effective_radius=np.asarray([radius], dtype=np.float32),
    )


def test_disabled_owner_is_identity_inert() -> None:
    cfg = load_config(ENV_E3)
    before = config_sha256(cfg)
    validate_config(cfg)
    assert config_sha256(cfg) == before
    policy = strip_inactive_extensions(asdict(cfg))["policy"]
    assert "subject_object_custody_action_schema" not in policy
    assert "subject_object_custody_action_map" not in policy


def test_enabled_owner_requires_nonzero_map_and_env_e3_contract() -> None:
    base = load_config(ENV_E3)
    bad = replace(
        base,
        policy=replace(
            base.policy,
            subject_object_custody_action_schema=SUBJECT_OBJECT_CUSTODY_ACTION_SCHEMA,
            subject_object_custody_action_map=(0,) * len(Action),
        ),
    )
    with pytest.raises(ValueError, match="at least one mapped transition"):
        validate_config(bad)


def test_nearest_contact_slot_selection_does_not_read_stable_object_id() -> None:
    cfg = _enabled_cfg()
    system = SubjectObjectCustodyActionSystem.from_config(cfg)
    first = build_subject_object_custody_action_request(
        system=system,
        decision=_decision(Action.REST),
        base_action_success=np.asarray([True]),
        observation=_observation(object_ids=(999, 1), distances=(0.1, 0.2)),
        contact_radius=2.5,
    )
    second = build_subject_object_custody_action_request(
        system=SubjectObjectCustodyActionSystem.from_config(cfg),
        decision=_decision(Action.REST),
        base_action_success=np.asarray([True]),
        observation=_observation(object_ids=(1, 999), distances=(0.1, 0.2)),
        contact_radius=2.5,
    )
    assert int(first.selected_slot[0]) == int(second.selected_slot[0]) == 0
    assert int(first.transition[0]) == int(second.transition[0]) == int(ObjectCustodyTransition.ATTACHED_EXPOSED)
    # IDs are materialized only after the observable slot is fixed.
    assert int(first.target_object_id[0]) == 999
    assert int(second.target_object_id[0]) == 1


def test_base_action_resolution_gate_blocks_world_mutation_attempt() -> None:
    cfg = _enabled_cfg()
    system = SubjectObjectCustodyActionSystem.from_config(cfg)
    request = build_subject_object_custody_action_request(
        system=system,
        decision=_decision(Action.REST),
        base_action_success=np.asarray([False]),
        observation=_observation(distances=(0.1, 0.2)),
        contact_radius=2.5,
    )
    assert bool(request.mapped[0])
    assert bool(request.contact_available[0])
    assert not bool(request.settlement_eligible[0])
    assert system.audit_payload()["base_action_resolution_gate"] is True


def test_action_recode_plus_map_permutation_preserves_physical_transition() -> None:
    map_a = [0] * len(Action)
    map_a[int(Action.REST)] = int(ObjectCustodyTransition.ATTACHED_CONTAINED)
    map_b = [0] * len(Action)
    map_b[int(Action.SIGNAL)] = int(ObjectCustodyTransition.ATTACHED_CONTAINED)
    req_a = build_subject_object_custody_action_request(
        system=SubjectObjectCustodyActionSystem.from_config(_enabled_cfg(action_map=map_a)),
        decision=_decision(Action.REST),
        base_action_success=np.asarray([True]),
        observation=_observation(),
        contact_radius=2.5,
    )
    req_b = build_subject_object_custody_action_request(
        system=SubjectObjectCustodyActionSystem.from_config(_enabled_cfg(action_map=map_b)),
        decision=_decision(Action.SIGNAL),
        base_action_success=np.asarray([True]),
        observation=_observation(),
        contact_radius=2.5,
    )
    assert int(req_a.transition[0]) == int(req_b.transition[0]) == int(ObjectCustodyTransition.ATTACHED_CONTAINED)
    assert int(req_a.selected_slot[0]) == int(req_b.selected_slot[0]) == 0


def test_runtime_owner_settles_objective_transition_and_keeps_scientific_provenance(tmp_path: Path) -> None:
    cfg = _enabled_cfg()
    sim = Simulation(cfg, tmp_path / "sim", backend="cpu")
    row = 0
    store = sim.environment.object_store
    oid = int(store.object_id[0])
    sim.entities.x[row] = store.x[0]
    sim.entities.y[row] = store.y[0]
    sim.last_active = np.asarray([row], dtype=np.int32)
    obs = _observation(object_ids=(oid,), distances=(0.0,), radius=1.0)
    before = float(sim.entities.energy[row])
    sim._settle_subject_object_custody_actions(
        info=SimpleNamespace(environment_observation=obs),
        decision=_decision(Action.REST),
        resolutions=SimpleNamespace(success=np.asarray([True], dtype=bool)),
    )
    assert int(store.carrier_entity_id[0]) == int(sim.entities.entity_id[row])
    assert int(store.custody_mode[0]) == int(ObjectCustodyMode.ATTACHED_EXPOSED)
    assert float(sim.entities.energy[row]) == pytest.approx(before - 0.02, abs=1e-6)
    audit = sim.subject_object_custody_action_system.audit_payload()
    assert audit["settlement_attempt_rows"] == 1
    assert audit["settlement_success_rows"] == 1
    assert audit["subject_graph_direct_consumer"] is False
    assert audit["reward_or_utility_input"] is False
    assert sim.scientific_validity()["strict_unintervened_baseline"] is True


def test_checkpoint_and_clone_preserve_owner_contract_and_counters(tmp_path: Path) -> None:
    cfg = _enabled_cfg()
    sim = Simulation(cfg, tmp_path / "source", backend="cpu")
    system = sim.subject_object_custody_action_system
    system.batches = 3
    system.mapped_rows = 7
    system.settlement_success_rows = 2
    checkpoint = sim.save_full_checkpoint(tmp_path / "owner.sechk")
    restored = Simulation.from_checkpoint(checkpoint, tmp_path / "restored", backend="cpu")
    clone = sim.clone(tmp_path / "clone")
    for other in (restored, clone):
        assert other.subject_object_custody_action_system.snapshot_state() == system.snapshot_state()


def test_subj_oa1_decision_identity_is_canonical() -> None:
    path = ROOT / "protocols/decisions/subject_object_custody_action_owner_v1.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    recorded = payload.pop("decision_sha256")
    encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    assert hashlib.sha256(encoded).hexdigest() == recorded
