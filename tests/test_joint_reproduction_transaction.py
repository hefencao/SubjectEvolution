from __future__ import annotations

import copy
from dataclasses import asdict, replace
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from se.cfg import (
    REPRODUCTION_GENETIC_EXCHANGE_LOCAL_RECIPROCAL_SCHEMA,
    REPRODUCTION_TRANSACTION_INDEPENDENT_SCHEMA,
    REPRODUCTION_TRANSACTION_LOCAL_RECIPROCAL_JOINT_SCHEMA,
    load_config,
    validate_config,
)
from se.config_identity import strip_inactive_extensions
from se.evolution.lifecycle import plan_birth_allocations
from se.intents import FailureReason
from se.runtime.reproduction import (
    offspring_energy_endowment,
    reproduction_energy_cost,
)
from se.runtime.reproduction_transaction import (
    plan_joint_reproduction_birth_requests,
    settle_reproduction_parent_debits,
)
from se.runtime.state import EntityState

ROOT = Path(__file__).resolve().parents[1]


def _cfg(*, max_entities: int = 3):
    base = load_config(ROOT / "configs" / "mvp_small.json")
    cfg = replace(
        base,
        world=replace(base.world, initial_entities=2, max_entities=max_entities),
        entities=replace(
            base.entities,
            reproduction_transaction_schema=REPRODUCTION_TRANSACTION_LOCAL_RECIPROCAL_JOINT_SCHEMA,
        ),
        policy=replace(base.policy, mutation_probability=0.0, mutation_std=0.0),
        differentiation=replace(base.differentiation, mutation_probability=0.0, mutation_std=0.0),
        functional_modules=replace(base.functional_modules, mutation_probability=0.0, mutation_std=0.0),
        physiology=replace(base.physiology, gene_mutation_probability=0.0, gene_mutation_std=0.0),
    )
    validate_config(cfg)
    return cfg


def _planner_fixture(cfg, *, free_slots: int):
    state = EntityState(cfg)
    state.primary_subject_id[:2] = np.asarray([1001, 1002], dtype=np.uint64)
    state.energy[:2] = np.float32(cfg.entities.max_energy)
    state.fertility[:2] = np.float32(1.0)
    active = np.asarray([0, 1], dtype=np.int32)
    snapshot = SimpleNamespace(
        active=active,
        cells=np.asarray([0, 0], dtype=np.int32),
        entity_id=state.entity_id.copy(),
        primary_subject_id=state.primary_subject_id.copy(),
        genotype=state.genotype.copy(),
        free_slot_count=int(free_slots),
    )
    intents = SimpleNamespace(
        carrier_index=active.copy(),
        carrier_id=state.entity_id[active].copy(),
        submit_tick=7,
    )
    resolutions = SimpleNamespace(
        success=np.ones(2, dtype=bool),
        failure_reason=np.full(2, FailureReason.NONE, dtype=np.uint8),
        energy_cost=np.zeros(2, dtype=np.float32),
    )
    request = plan_joint_reproduction_birth_requests(
        snapshot,
        intents,
        np.asarray([0, 1], dtype=np.int32),
        resolutions,
        cfg=cfg,
    )
    return state, request, resolutions


def test_joint_schema_is_default_off_and_mutually_exclusive_with_old_exchange() -> None:
    base = load_config(ROOT / "configs" / "mvp_small.json")
    assert base.entities.reproduction_transaction_schema == REPRODUCTION_TRANSACTION_INDEPENDENT_SCHEMA
    stripped = strip_inactive_extensions(asdict(base))
    assert "reproduction_transaction_schema" not in stripped["entities"]

    enabled = replace(
        base,
        entities=replace(
            base.entities,
            reproduction_transaction_schema=REPRODUCTION_TRANSACTION_LOCAL_RECIPROCAL_JOINT_SCHEMA,
        ),
    )
    assert strip_inactive_extensions(asdict(enabled))["entities"]["reproduction_transaction_schema"] == REPRODUCTION_TRANSACTION_LOCAL_RECIPROCAL_JOINT_SCHEMA
    validate_config(enabled)

    invalid = replace(
        enabled,
        entities=replace(
            enabled.entities,
            reproduction_genetic_exchange_schema=REPRODUCTION_GENETIC_EXCHANGE_LOCAL_RECIPROCAL_SCHEMA,
        ),
    )
    with pytest.raises(ValueError, match="requires reproduction_genetic_exchange_schema='disabled'"):
        validate_config(invalid)


def test_one_free_slot_accepts_one_joint_event_and_both_acting_intents() -> None:
    cfg = _cfg(max_entities=3)
    state, request, resolutions = _planner_fixture(cfg, free_slots=1)
    assert request.size == 1
    assert request.capacity_candidate_count == 1
    assert request.capacity_available_slots == 1
    assert request.joint_participation is not None
    assert request.genetic_parentage is not None
    assert request.joint_participation.birth_request_indices.tolist() == [0]
    assert set(request.joint_participation.participant_a_entity_ids.tolist() + request.joint_participation.participant_b_entity_ids.tolist()) == {1, 2}
    assert int(request.parent_entity_ids[0]) in {1, 2}
    assert resolutions.success.tolist() == [True, True]
    np.testing.assert_allclose(resolutions.energy_cost, [0.7, 0.7], rtol=0, atol=1e-6)

    before_energy = state.energy[:2].copy()
    before_fertility = state.fertility[:2].copy()
    allocation = plan_birth_allocations(
        request, state.free_slots, int(state.next_entity_id), state.free_slot_version
    )
    accepted_physical, newborns = state.commit_births(allocation)
    assert newborns.size == accepted_physical.size == 1
    child = int(newborns[0])
    assert int(state.genetic_parent_count[child]) == 2
    assert set(state.genetic_parent_entity_ids[child].tolist()) == {1, 2}
    np.testing.assert_allclose(state.energy[child], 0.63, rtol=0, atol=1e-6)
    settle_reproduction_parent_debits(state, allocation, accepted_physical, cfg)
    np.testing.assert_allclose(before_energy - state.energy[:2], [0.7, 0.7], rtol=0, atol=1e-6)
    np.testing.assert_allclose(before_fertility - state.fertility[:2], [0.25, 0.25], rtol=0, atol=1e-6)


def test_zero_free_slots_capacity_fails_both_joint_participants_without_fallback() -> None:
    cfg = _cfg(max_entities=2)
    _, request, resolutions = _planner_fixture(cfg, free_slots=0)
    assert request.size == 0
    assert request.capacity_candidate_count == 1
    assert request.joint_participation is None
    assert request.genetic_parentage is None
    assert resolutions.success.tolist() == [False, False]
    assert resolutions.failure_reason.tolist() == [
        int(FailureReason.INSUFFICIENT_CAPACITY),
        int(FailureReason.INSUFFICIENT_CAPACITY),
    ]
    np.testing.assert_array_equal(resolutions.energy_cost, np.zeros(2, dtype=np.float32))


def test_far_apart_candidates_remain_independent_birth_events() -> None:
    cfg = _cfg(max_entities=3)
    state = EntityState(cfg)
    state.primary_subject_id[:2] = np.asarray([1001, 1002], dtype=np.uint64)
    active = np.asarray([0, 1], dtype=np.int32)
    # On the 32x32 periodic mvp grid these cells are outside radius one.
    snapshot = SimpleNamespace(
        active=active,
        cells=np.asarray([0, 16 * cfg.world.grid_x + 16], dtype=np.int32),
        entity_id=state.entity_id.copy(),
        primary_subject_id=state.primary_subject_id.copy(),
        genotype=state.genotype.copy(),
        free_slot_count=1,
    )
    intents = SimpleNamespace(carrier_index=active, carrier_id=state.entity_id[active], submit_tick=9)
    resolutions = SimpleNamespace(
        success=np.ones(2, dtype=bool),
        failure_reason=np.full(2, FailureReason.NONE, dtype=np.uint8),
        energy_cost=np.zeros(2, dtype=np.float32),
    )
    request = plan_joint_reproduction_birth_requests(
        snapshot, intents, np.asarray([0, 1], dtype=np.int32), resolutions, cfg=cfg
    )
    assert request.capacity_candidate_count == 2
    assert request.size == 1
    assert request.joint_participation is None
    assert request.genetic_parentage is None
    assert resolutions.success.tolist().count(True) == 1
    assert resolutions.success.tolist().count(False) == 1


def test_contribution_weighting_conserves_fixed_conservative_child_budget() -> None:
    base = _cfg(max_entities=3)
    cfg = replace(
        base,
        entities=replace(
            base.entities,
            reproduction_schema="fixed-conservative-offspring-investment-v3",
            reproduction_cost=0.1,
            reproduction_parent_reserve=0.8,
            reproduction_investment_levels=(0.9,),
            reproduction_threshold=1.8,
        ),
    )
    validate_config(cfg)
    state, request, resolutions = _planner_fixture(cfg, free_slots=1)
    np.testing.assert_allclose(resolutions.energy_cost, [0.5, 0.5], rtol=0, atol=1e-6)
    ordinary_cost = reproduction_energy_cost(state.genotype[:2], cfg)
    ordinary_endowment = offspring_energy_endowment(state.genotype[:2], cfg)
    np.testing.assert_allclose(float(resolutions.energy_cost.sum()), float(ordinary_cost.mean()), rtol=0, atol=1e-6)
    allocation = plan_birth_allocations(request, state.free_slots, int(state.next_entity_id), state.free_slot_version)
    _, newborns = state.commit_births(allocation)
    np.testing.assert_allclose(state.energy[int(newborns[0])], float(ordinary_endowment.mean()), rtol=0, atol=1e-6)


def test_joint_sidecar_deepcopy_preserves_acting_participation_separate_from_parentage() -> None:
    cfg = _cfg(max_entities=3)
    _, request, _ = _planner_fixture(cfg, free_slots=1)
    cloned = copy.deepcopy(request)
    assert cloned.joint_participation is not None and cloned.genetic_parentage is not None
    assert cloned.joint_participation is not cloned.genetic_parentage
    np.testing.assert_array_equal(
        cloned.joint_participation.participant_a_entity_ids,
        cloned.genetic_parentage.parent_a_entity_ids,
    )
    np.testing.assert_array_equal(
        cloned.joint_participation.participant_b_entity_ids,
        cloned.genetic_parentage.parent_b_entity_ids,
    )


def test_reference_resolver_uses_birth_events_as_capacity_unit() -> None:
    from se.execution import ActionResolutionSnapshot, DeterministicActionConflictResolver
    from se.intents import ActionIntentBatch
    from se.policy import Action

    cfg = _cfg(max_entities=3)
    state = EntityState(cfg)
    state.primary_subject_id[:2] = np.asarray([1001, 1002], dtype=np.uint64)
    state.energy[:2] = np.float32(cfg.entities.max_energy)
    state.fertility[:2] = np.float32(1.0)
    active = np.asarray([0, 1], dtype=np.int32)
    snapshot = ActionResolutionSnapshot(
        active=active,
        cells=np.asarray([0, 0], dtype=np.int32),
        entity_id=state.entity_id,
        alive=state.alive,
        energy=state.energy,
        fertility=state.fertility,
        primary_subject_id=state.primary_subject_id,
        free_slot_count=1,
        genotype=state.genotype,
    )
    intents = ActionIntentBatch(
        intent_id=np.asarray([11, 12], dtype=np.uint64),
        carrier_index=active,
        carrier_id=state.entity_id[active].copy(),
        action=np.full(2, int(Action.REPRODUCE), dtype=np.int16),
        target_index=np.full(2, -1, dtype=np.int32),
        direction_x=np.zeros(2, dtype=np.float32),
        direction_y=np.zeros(2, dtype=np.float32),
        sampled_probability=np.ones(2, dtype=np.float32),
        submit_tick=11,
    )
    plan = DeterministicActionConflictResolver(cfg).resolve(
        snapshot,
        intents,
        lambda *_: (_ for _ in ()).throw(AssertionError("harvest allocator should not run")),
    )
    assert plan.birth_requests.size == 1
    assert plan.birth_requests.capacity_candidate_count == 1
    assert plan.birth_requests.joint_participation is not None
    assert plan.resolutions.success.tolist() == [True, True]
    np.testing.assert_allclose(plan.resolutions.energy_cost, [0.7, 0.7], rtol=0, atol=1e-6)


def test_joint_last_birth_allocation_survives_clone_and_checkpoint(tmp_path: Path) -> None:
    from se.runtime.sim import Simulation

    cfg = replace(
        _cfg(max_entities=3),
        run=replace(_cfg(max_entities=3).run, ticks=2, metrics_period=100, checkpoint_period=100),
    )
    sim = Simulation(cfg, tmp_path / "source", backend="cpu")
    try:
        sim.entities.primary_subject_id[:2] = np.asarray([1001, 1002], dtype=np.uint64)
        state, request, _ = _planner_fixture(cfg, free_slots=1)
        # Rebind fixture identities to this Simulation's exact current rows.
        request = replace(
            request,
            parent_entity_ids=sim.entities.entity_id[request.parent_indices].copy(),
            parent_subject_ids=sim.entities.primary_subject_id[request.parent_indices].copy(),
            genetic_parentage=replace(
                request.genetic_parentage,
                parent_a_entity_ids=sim.entities.entity_id[request.genetic_parentage.parent_a_indices].copy(),
                parent_a_subject_ids=sim.entities.primary_subject_id[request.genetic_parentage.parent_a_indices].copy(),
                parent_b_entity_ids=sim.entities.entity_id[request.genetic_parentage.parent_b_indices].copy(),
                parent_b_subject_ids=sim.entities.primary_subject_id[request.genetic_parentage.parent_b_indices].copy(),
            ),
            joint_participation=replace(
                request.joint_participation,
                participant_a_entity_ids=sim.entities.entity_id[request.joint_participation.participant_a_indices].copy(),
                participant_a_subject_ids=sim.entities.primary_subject_id[request.joint_participation.participant_a_indices].copy(),
                participant_b_entity_ids=sim.entities.entity_id[request.joint_participation.participant_b_indices].copy(),
                participant_b_subject_ids=sim.entities.primary_subject_id[request.joint_participation.participant_b_indices].copy(),
            ),
        )
        allocation = plan_birth_allocations(
            request, sim.entities.free_slots, int(sim.entities.next_entity_id), sim.entities.free_slot_version
        )
        sim.last_birth_allocation = allocation
        branch = sim.clone(tmp_path / "branch")
        try:
            assert branch.last_birth_allocation.requests.joint_participation is not None
            np.testing.assert_array_equal(
                branch.last_birth_allocation.requests.joint_participation.birth_request_indices,
                [0],
            )
        finally:
            branch.metrics.close(); branch.evolution_progress.close(); branch.knowledge.close()
        checkpoint = sim.save_full_checkpoint(tmp_path / "joint.sechk")
    finally:
        sim.metrics.close(); sim.evolution_progress.close(); sim.knowledge.close()

    restored = Simulation.from_checkpoint(
        checkpoint, tmp_path / "restored", backend="cpu", until_tick=2
    )
    try:
        joint = restored.last_birth_allocation.requests.joint_participation
        assert joint is not None
        np.testing.assert_array_equal(joint.birth_request_indices, [0])
        assert restored.cfg.entities.reproduction_transaction_schema == REPRODUCTION_TRANSACTION_LOCAL_RECIPROCAL_JOINT_SCHEMA
    finally:
        restored.metrics.close(); restored.evolution_progress.close(); restored.knowledge.close()


def test_full_simulation_step_reports_two_successful_actors_for_one_joint_birth(tmp_path: Path) -> None:
    from se.policy import Action, PolicyDecision
    from se.runtime.sim import Simulation

    base = _cfg(max_entities=3)
    cfg = replace(
        base,
        run=replace(
            base.run, ticks=1, metrics_period=100, checkpoint_period=100,
            evolution_evaluation_period=1,
        ),
    )
    sim = Simulation(cfg, tmp_path / "joint-step", backend="cpu")
    try:
        sim.entities.energy[:2] = np.float32(cfg.entities.max_energy)
        sim.entities.fertility[:2] = np.float32(1.0)
        sim.entities.x[:2] = np.float32(1.0)
        sim.entities.y[:2] = np.float32(1.0)

        def decide(**kwargs):
            n = len(kwargs["active"])
            return PolicyDecision(
                action=np.full(n, int(Action.REPRODUCE), dtype=np.int16),
                probability=np.ones(n, dtype=np.float32),
                entropy=np.zeros(n, dtype=np.float32),
                direction_x=np.zeros(n, dtype=np.float32),
                direction_y=np.zeros(n, dtype=np.float32),
                selected_partner=np.full(n, -1, dtype=np.int32),
                logits=np.zeros((n, len(Action)), dtype=np.float32),
            )

        sim.policy.decide = decide
        stats = sim.step()
        assert stats.reproduction_proposals == 2
        assert stats.reproduction_accepted == 2
        assert stats.births == 1
        assert stats.reproduction_rejected_capacity == 0
        assert stats.reproduction_rejected_resource == 0
        assert stats.reproduction_rejected_other == 0
        assert sim.last_birth_allocation.size == 1
        assert sim.last_birth_allocation.requests.joint_participation is not None
        assert sim.last_birth_ancestry_events.genetic_parent_count.tolist() == [2]
        assert sim.last_resolutions is not None
        assert sim.last_resolutions.success.tolist() == [True, True]
        np.testing.assert_allclose(sim.last_resolutions.energy_cost, [0.7, 0.7], rtol=0, atol=1e-6)
        progress = sim.evolution_progress.records[-1]
        assert progress["births_window"] == 1
        assert progress["reproduction_accepted_window"] == 2
        assert progress["reproduction_accounting_residual_window"] == 0
    finally:
        sim.metrics.close(); sim.evolution_progress.close(); sim.knowledge.close()


def test_stale_joint_participant_fails_before_slot_or_identity_mutation() -> None:
    cfg = _cfg(max_entities=3)
    state, request, _ = _planner_fixture(cfg, free_slots=1)
    assert request.joint_participation is not None
    allocation = plan_birth_allocations(
        request, state.free_slots, int(state.next_entity_id), state.free_slot_version
    )
    stale_row = int(request.joint_participation.participant_b_indices[0])
    state.primary_subject_id[stale_row] += np.uint64(99)
    before_slots = list(state.free_slots)
    before_next = int(state.next_entity_id)
    before_alive = state.alive.copy()
    with pytest.raises(ValueError, match="participant B subject IDs are stale"):
        state.commit_births(allocation)
    assert state.free_slots == before_slots
    assert int(state.next_entity_id) == before_next
    np.testing.assert_array_equal(state.alive, before_alive)


def test_joint_participation_cannot_diverge_from_genetic_parentage() -> None:
    cfg = _cfg(max_entities=3)
    state, request, _ = _planner_fixture(cfg, free_slots=1)
    assert request.genetic_parentage is not None
    mismatched = replace(
        request.genetic_parentage,
        parent_b_subject_ids=request.genetic_parentage.parent_b_subject_ids + np.uint64(1),
    )
    with pytest.raises(ValueError, match="participants must match genetic parentage exactly"):
        plan_birth_allocations(
            replace(request, genetic_parentage=mismatched),
            state.free_slots,
            int(state.next_entity_id),
            state.free_slot_version,
        )


def test_compatibility_carrier_is_pair_order_invariant() -> None:
    cfg = _cfg(max_entities=3)
    state = EntityState(cfg)
    state.primary_subject_id[:2] = np.asarray([1001, 1002], dtype=np.uint64)
    active = np.asarray([0, 1], dtype=np.int32)
    snapshot = SimpleNamespace(
        active=active,
        cells=np.asarray([0, 0], dtype=np.int32),
        entity_id=state.entity_id.copy(),
        primary_subject_id=state.primary_subject_id.copy(),
        genotype=state.genotype.copy(),
        free_slot_count=1,
    )
    intents = SimpleNamespace(carrier_index=active, carrier_id=state.entity_id[active], submit_tick=17)
    carriers = []
    for order in (np.asarray([0, 1], dtype=np.int32), np.asarray([1, 0], dtype=np.int32)):
        resolutions = SimpleNamespace(
            success=np.ones(2, dtype=bool),
            failure_reason=np.full(2, FailureReason.NONE, dtype=np.uint8),
            energy_cost=np.zeros(2, dtype=np.float32),
        )
        request = plan_joint_reproduction_birth_requests(
            snapshot, intents, order, resolutions, cfg=cfg
        )
        carriers.append(int(request.parent_entity_ids[0]))
    assert carriers[0] == carriers[1]
