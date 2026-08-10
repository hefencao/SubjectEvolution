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



def test_runtime_owner_records_canonical_action_event_provenance(tmp_path: Path) -> None:
    cfg = _enabled_cfg()
    sim = Simulation(cfg, tmp_path / "sim-provenance", backend="cpu")
    row = 0
    store = sim.environment.object_store
    oid = int(store.object_id[0])
    sim.entities.x[row] = store.x[0]
    sim.entities.y[row] = store.y[0]
    sim.last_active = np.asarray([row], dtype=np.int32)
    obs = _observation(object_ids=(oid,), distances=(0.0,), radius=1.0)
    event_id = np.asarray([987654321], dtype=np.uint64)
    sim._settle_subject_object_custody_actions(
        info=SimpleNamespace(environment_observation=obs),
        decision=_decision(Action.REST),
        resolutions=SimpleNamespace(success=np.asarray([True], dtype=bool)),
        action_event_ids=event_id,
    )
    assert int(store.custody_source_event_id[0]) == int(event_id[0])
    assert int(store.custody_source_event_tick[0]) == int(sim.tick)
    assert int(store.custody_source_actor_entity_id[0]) == int(sim.entities.entity_id[row])
    assert int(store.custody_source_actor_subject_id[0]) == int(sim.entities.primary_subject_id[row])
    assert sim.environment.object_store.state_sha256() == sim.environment.object_store.clone().state_sha256()


def test_staging_custody_transition_clears_endogenous_event_provenance(tmp_path: Path) -> None:
    cfg = _enabled_cfg()
    sim = Simulation(cfg, tmp_path / "sim-staging-clear", backend="cpu")
    store = sim.environment.object_store
    custody = sim.environment.object_custody_system
    row = 0
    oid = int(store.object_id[0])
    sim.entities.x[row] = store.x[0]
    sim.entities.y[row] = store.y[0]
    result = custody.settle_transition(
        cfg=cfg, store=store, entities=sim.entities, actor_row=row, object_id=oid,
        transition=int(ObjectCustodyTransition.ATTACHED_CONTAINED), tick=7,
        contact_radius=float(cfg.environment.environment_subject_object_contact_radius),
        source_action_event_id=12345, source_action_event_tick=7,
    )
    assert result.success
    assert int(store.custody_source_event_id[0]) == 12345
    custody.stage_set_contained(store, object_id=oid, contained=False)
    assert int(store.custody_source_event_id[0]) == 0
    assert int(store.custody_source_event_tick[0]) == -1
    assert int(store.custody_source_actor_entity_id[0]) == 0
    assert int(store.custody_source_actor_subject_id[0]) == 0

def test_subj_oa1_decision_identity_is_canonical() -> None:
    path = ROOT / "protocols/decisions/subject_object_custody_action_owner_v1.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    recorded = payload.pop("decision_sha256")
    encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    assert hashlib.sha256(encoded).hexdigest() == recorded


def test_batch_free_object_contest_is_invariant_to_request_row_order(tmp_path: Path) -> None:
    cfg = _enabled_cfg()

    def run(order: tuple[int, int]):
        sim = Simulation(cfg, tmp_path / f"sim-{order[0]}-{order[1]}", backend="cpu")
        store = sim.environment.object_store
        oid = int(store.object_id[0])
        sim.entities.x[[0, 1]] = store.x[0]
        sim.entities.y[[0, 1]] = store.y[0]
        transition_by_actor = {
            0: int(ObjectCustodyTransition.ATTACHED_EXPOSED),
            1: int(ObjectCustodyTransition.ATTACHED_CONTAINED),
        }
        results = sim.environment.object_custody_system.settle_transition_batch(
            cfg=cfg,
            store=store,
            entities=sim.entities,
            actor_rows=np.asarray(order, dtype=np.int32),
            object_ids=np.asarray([oid, oid], dtype=np.uint64),
            transitions=np.asarray([transition_by_actor[row] for row in order], dtype=np.int16),
            tick=17,
            contact_radius=cfg.environment.environment_subject_object_contact_radius,
        )
        by_actor = {
            int(result.actor_entity_id): (bool(result.success), int(result.failure), int(result.resulting_mode))
            for result in results
        }
        return int(store.carrier_entity_id[0]), int(store.custody_mode[0]), by_actor

    forward = run((0, 1))
    reverse = run((1, 0))
    assert forward == reverse


def test_batch_single_challenger_matches_pairwise_contest_contract(tmp_path: Path) -> None:
    cfg = _enabled_cfg()

    def prepare(name: str):
        sim = Simulation(cfg, tmp_path / name, backend="cpu")
        store = sim.environment.object_store
        custody = sim.environment.object_custody_system
        actor, carrier = 0, 1
        oid = int(store.object_id[0])
        custody.stage_attach(store, object_id=oid, carrier_entity_id=int(sim.entities.entity_id[carrier]), contained=True)
        sim.entities.x[[actor, carrier]] = np.float32(40.0)
        sim.entities.y[[actor, carrier]] = np.float32(40.0)
        sim.entities.genotype[actor, 0] = np.float32(1.0)
        sim.entities.information_store[actor] = np.float32(1.0)
        sim.entities.genotype[actor, 5] = np.float32(-0.25)
        sim.entities.genotype[carrier, 5] = np.float32(0.25)
        sim.entities.energy[[actor, carrier]] = np.float32(cfg.entities.max_energy)
        sim.entities.integrity[[actor, carrier]] = np.float32(1.0)
        sim.environment.sync_object_custody(sim.entities)
        return sim, actor, carrier, oid

    single, actor, _carrier, oid = prepare("single")
    pair = single.environment.object_custody_system.settle_transition(
        cfg=cfg,
        store=single.environment.object_store,
        entities=single.entities,
        actor_row=actor,
        object_id=oid,
        transition=int(ObjectCustodyTransition.ATTACHED_EXPOSED),
        tick=23,
        contact_radius=cfg.environment.environment_subject_object_contact_radius,
    )
    batch, actor, _carrier, oid = prepare("batch")
    result = batch.environment.object_custody_system.settle_transition_batch(
        cfg=cfg,
        store=batch.environment.object_store,
        entities=batch.entities,
        actor_rows=np.asarray([actor], dtype=np.int32),
        object_ids=np.asarray([oid], dtype=np.uint64),
        transitions=np.asarray([int(ObjectCustodyTransition.ATTACHED_EXPOSED)], dtype=np.int16),
        tick=23,
        contact_radius=cfg.environment.environment_subject_object_contact_radius,
    )[0]
    assert result.success == pair.success
    assert result.failure == pair.failure
    assert result.resulting_carrier_entity_id == pair.resulting_carrier_entity_id
    assert result.resulting_mode == pair.resulting_mode
    assert result.energy_cost == pytest.approx(pair.energy_cost)
    assert result.integrity_damage == pytest.approx(pair.integrity_damage)
