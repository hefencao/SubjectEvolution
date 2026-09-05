from __future__ import annotations

import copy
from dataclasses import asdict, replace
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from se.cfg import load_config
from se.evolution.lifecycle import (
    BirthAllocationPlan,
    BirthRequestPlan,
    GeneticParentagePlan,
    canonical_genetic_parentage_plan,
    plan_birth_allocations,
)
from se.runtime.birth_ancestry import materialize_birth_ancestry_events
from se.runtime.birth_heredity import inherit_subject_vm_births_from_allocation
from se.runtime.sim import Simulation
from se.runtime.state import EntityState
from se.subject_vm import (
    ACTIVATION_PHASE_MASK,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE2_SCHEMA,
    SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    SubjectVMTopologyEvolutionConfig,
    validate_subject_vm_config,
)
from se.subject_vm.runtime import RUNTIME_SCHEMA, RUNTIME_SCHEMA_V26

ROOT = Path(__file__).resolve().parents[1]


def _entity_cfg():
    base = load_config(ROOT / "configs" / "mvp_short_k1_compat.json")
    return replace(
        base,
        world=replace(base.world, initial_entities=3, max_entities=6),
        policy=replace(base.policy, mutation_probability=0.0, mutation_std=0.0),
        differentiation=replace(
            base.differentiation, mutation_probability=0.0, mutation_std=0.0
        ),
        functional_modules=replace(
            base.functional_modules, mutation_probability=0.0, mutation_std=0.0
        ),
        physiology=replace(
            base.physiology, gene_mutation_probability=0.0, gene_mutation_std=0.0
        ),
    )


def _entity_state() -> EntityState:
    state = EntityState(_entity_cfg())
    state.primary_subject_id[:3] = np.asarray([1001, 1002, 1003], dtype=np.uint64)
    state.genotype[0] = np.float32(0.125)
    state.genotype[1] = np.float32(-0.75)
    state.genotype[2] = np.float32(0.75)
    return state


def _birth_request(
    state: EntityState,
    genetic_parentage: GeneticParentagePlan | None,
) -> BirthRequestPlan:
    return BirthRequestPlan(
        source_rows=np.asarray([0], dtype=np.int32),
        parent_indices=np.asarray([0], dtype=np.int32),
        parent_entity_ids=state.entity_id[[0]].copy(),
        parent_subject_ids=state.primary_subject_id[[0]].copy(),
        tick=1,
        genetic_parentage=genetic_parentage,
        capacity_arbitration=state.cfg.entities.reproduction_capacity_arbitration,
        capacity_candidate_count=1,
        capacity_available_slots=len(state.free_slots),
    )


def _two_parent_plan(state: EntityState, *, swapped: bool = False) -> GeneticParentagePlan:
    first, second = ((2, 1) if swapped else (1, 2))
    return canonical_genetic_parentage_plan(
        parent_a_indices=np.asarray([first], dtype=np.int32),
        parent_b_indices=np.asarray([second], dtype=np.int32),
        parent_a_entity_ids=state.entity_id[[first]],
        parent_a_subject_ids=state.primary_subject_id[[first]],
        parent_b_entity_ids=state.entity_id[[second]],
        parent_b_subject_ids=state.primary_subject_id[[second]],
    )


def _allocate(state: EntityState, request: BirthRequestPlan) -> BirthAllocationPlan:
    return plan_birth_allocations(
        request,
        state.free_slots,
        int(state.next_entity_id),
        state.free_slot_version,
    )


def _vm_cfg() -> SubjectVMConfig:
    cfg = SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE2_SCHEMA,
        node_state_width=3,
        regions=tuple(
            SubjectVMRegionConfig(
                name=name,
                node_capacity=2,
                edge_capacity=2,
                update_period=1,
            )
            for name in SUBJECT_VM_REGION_NAMES
        ),
        activation=SubjectVMActivationConfig(
            schema=SUBJECT_VM_ACTIVATION_SCHEMA,
            input_port_schema=SUBJECT_VM_INPUT_PORT_SCHEMA,
            output_port_schema=SUBJECT_VM_OUTPUT_PORT_SCHEMA,
            activation_clip=8.0,
            output_clip=8.0,
        ),
        topology_evolution=SubjectVMTopologyEvolutionConfig(
            schema=SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
            enabled=True,
            mutation_probability=0.45,
            node_expression_probability=0.2,
            node_operator_probability=0.2,
            node_phase_probability=0.2,
            node_period_probability=0.2,
            node_bias_probability=0.2,
            node_input_probability=0.2,
            node_output_probability=0.2,
            node_modulation_probability=0.2,
            node_retention_probability=0.2,
            edge_expression_probability=0.2,
            edge_routing_probability=0.2,
            edge_parameter_probability=0.2,
            gate_mutation_std=0.25,
            gate_min=-1.5,
            gate_max=1.5,
            bandwidth_mutation_std=0.25,
            bandwidth_min=0.25,
            bandwidth_max=2.0,
            max_activation_phase=3,
            max_activation_period=4,
            retention_min=0.0,
            retention_max=1.0,
            retention_mutation_std=0.1,
            bias_min=-1.0,
            bias_max=1.0,
            bias_mutation_std=0.1,
            max_expressed_nodes=8,
            max_expressed_edges=8,
        ),
    )
    validate_subject_vm_config(cfg)
    return cfg


def _seed_vm_parent(runtime: SubjectVMRuntime, row: int, offset: float) -> None:
    assert runtime.storage is not None
    s = runtime.storage
    s.node_expressed[row, :4] = True
    s.node_operator_id[row, :4] = np.asarray([0, 1, 2, 3], dtype=np.uint16)
    s.node_activation_phase[row, :4] = np.asarray([0, 1, 2, 3], dtype=np.uint16)
    s.node_activation_period[row, :4] = np.asarray([1, 2, 3, 4], dtype=np.uint16)
    s.node_bias[row, :4] = np.asarray([0.1, 0.2, 0.3, 0.4], dtype=np.float32) + np.float32(offset)
    s.node_retention[row, :4] = np.asarray([0.1, 0.2, 0.3, 0.4], dtype=np.float32)
    s.node_input_port[row, :4] = np.asarray([0, 1, 2, 3], dtype=np.int16)
    s.node_input_gate[row, :4] = np.asarray([0.2, 0.3, 0.4, 0.5], dtype=np.float32) + np.float32(offset)
    s.node_output_port[row, :4] = np.asarray([0, 1, 2, 3], dtype=np.int16)
    s.node_output_gate[row, :4] = np.asarray([0.4, 0.5, 0.6, 0.7], dtype=np.float32) + np.float32(offset)
    s.node_modulation_gate[row, :4] = np.asarray([0.15, 0.25, 0.35, 0.45], dtype=np.float32) + np.float32(offset)
    s.edge_expressed[row, :3] = True
    s.edge_source[row, :3] = np.asarray([0, 1, 2], dtype=np.int32)
    s.edge_target[row, :3] = np.asarray([1, 2, 3], dtype=np.int32)
    s.edge_forward_gate[row, :3] = np.asarray([0.5, 0.6, 0.7], dtype=np.float32) + np.float32(offset)
    s.edge_delay[row, :3] = np.asarray([1, 1, 1], dtype=np.uint16)
    s.edge_bandwidth[row, :3] = np.asarray([0.8, 0.9, 1.0], dtype=np.float32)
    s.edge_phase_mask[row, :3] = ACTIVATION_PHASE_MASK
    s.validate_internal()


def _vm_runtime() -> tuple[SubjectVMRuntime, np.ndarray, np.ndarray]:
    cfg = _vm_cfg()
    entity_ids = np.asarray([101, 202, 9001], dtype=np.uint64)
    subject_ids = np.asarray([501, 602, 9901], dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=3,
        active_rows=np.asarray([0, 1], dtype=np.int32),
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    _seed_vm_parent(runtime, 0, 0.0)
    _seed_vm_parent(runtime, 1, 0.5)
    return runtime, entity_ids, subject_ids


def test_genetic_parentage_canonicalizes_complete_identity_with_rows() -> None:
    plan = canonical_genetic_parentage_plan(
        parent_a_indices=np.asarray([9], dtype=np.int32),
        parent_b_indices=np.asarray([4], dtype=np.int32),
        parent_a_entity_ids=np.asarray([20], dtype=np.uint64),
        parent_a_subject_ids=np.asarray([100], dtype=np.uint64),
        parent_b_entity_ids=np.asarray([10], dtype=np.uint64),
        parent_b_subject_ids=np.asarray([900], dtype=np.uint64),
    )
    assert plan.parent_a_indices.tolist() == [4]
    assert plan.parent_b_indices.tolist() == [9]
    assert plan.parent_a_entity_ids.tolist() == [10]
    assert plan.parent_a_subject_ids.tolist() == [900]
    assert plan.parent_b_entity_ids.tolist() == [20]
    assert plan.parent_b_subject_ids.tolist() == [100]


def test_entity_birth_keeps_physical_parent_separate_from_two_genetic_parents() -> None:
    state = _entity_state()
    request = _birth_request(state, _two_parent_plan(state))
    _, newborns = state.commit_births(_allocate(state, request))
    child = int(newborns[0])

    # The physical actor remains row 0 for legacy lineage/placement semantics,
    # while genotype material comes only from genetic rows 1 and 2.
    assert int(state.lineage_id[child]) == int(state.lineage_id[0])
    assert int(state.genetic_parent_count[child]) == 2
    assert state.genetic_parent_entity_ids[child].tolist() == [2, 3]
    assert state.genetic_parent_subject_ids[child].tolist() == [1002, 1003]
    assert np.all(np.isin(state.genotype[child], np.asarray([-0.75, 0.75], dtype=np.float32)))
    assert not np.any(state.genotype[child] == np.float32(0.125))


def test_entity_two_parent_birth_is_caller_swap_exact() -> None:
    first = _entity_state()
    second = _entity_state()
    _, first_newborns = first.commit_births(
        _allocate(first, _birth_request(first, _two_parent_plan(first, swapped=False)))
    )
    _, second_newborns = second.commit_births(
        _allocate(second, _birth_request(second, _two_parent_plan(second, swapped=True)))
    )
    a = int(first_newborns[0])
    b = int(second_newborns[0])
    np.testing.assert_array_equal(first.genotype[a], second.genotype[b])
    np.testing.assert_array_equal(
        first.genetic_parent_entity_ids[a], second.genetic_parent_entity_ids[b]
    )
    np.testing.assert_array_equal(
        first.genetic_parent_subject_ids[a], second.genetic_parent_subject_ids[b]
    )


def test_stale_second_parent_fails_before_consuming_birth_slot() -> None:
    state = _entity_state()
    good = _two_parent_plan(state)
    stale = GeneticParentagePlan(
        parent_a_indices=good.parent_a_indices.copy(),
        parent_b_indices=good.parent_b_indices.copy(),
        parent_a_entity_ids=good.parent_a_entity_ids.copy(),
        parent_a_subject_ids=good.parent_a_subject_ids.copy(),
        parent_b_entity_ids=np.asarray([999], dtype=np.uint64),
        parent_b_subject_ids=good.parent_b_subject_ids.copy(),
    )
    request = _birth_request(state, stale)
    allocation = _allocate(state, request)
    before = {
        "alive": state.alive.copy(),
        "entity_id": state.entity_id.copy(),
        "genotype": state.genotype.copy(),
        "parent_count": state.genetic_parent_count.copy(),
        "parent_entities": state.genetic_parent_entity_ids.copy(),
        "free_slots": list(state.free_slots),
        "free_slot_version": int(state.free_slot_version),
        "next_entity_id": int(state.next_entity_id),
    }
    with pytest.raises(ValueError, match="parent B entity IDs are stale"):
        state.commit_births(allocation)
    np.testing.assert_array_equal(state.alive, before["alive"])
    np.testing.assert_array_equal(state.entity_id, before["entity_id"])
    np.testing.assert_array_equal(state.genotype, before["genotype"])
    np.testing.assert_array_equal(state.genetic_parent_count, before["parent_count"])
    np.testing.assert_array_equal(
        state.genetic_parent_entity_ids, before["parent_entities"]
    )
    assert state.free_slots == before["free_slots"]
    assert int(state.free_slot_version) == before["free_slot_version"]
    assert int(state.next_entity_id) == before["next_entity_id"]


def test_subject_vm_recombined_birth_and_mutation_are_parent_swap_exact() -> None:
    left, entity_ids, subject_ids = _vm_runtime()
    right, entity_ids_2, subject_ids_2 = _vm_runtime()
    left.inherit_recombined_births(
        np.asarray([0], dtype=np.int32),
        np.asarray([1], dtype=np.int32),
        np.asarray([2], dtype=np.int32),
        entity_ids,
        subject_ids,
        run_seed=73,
    )
    right.inherit_recombined_births(
        np.asarray([1], dtype=np.int32),
        np.asarray([0], dtype=np.int32),
        np.asarray([2], dtype=np.int32),
        entity_ids_2,
        subject_ids_2,
        run_seed=73,
    )
    assert left.storage is not None and right.storage is not None
    for name in left.storage.structural_array_names():
        np.testing.assert_array_equal(
            getattr(left.storage, name)[2], getattr(right.storage, name)[2]
        )
    assert asdict(left.recombination_accounting) == asdict(right.recombination_accounting)
    assert left.recombination_accounting.recombinant_births == 1


def test_subject_vm_recombination_accounting_snapshot_clone_restore_is_exact() -> None:
    runtime, entity_ids, subject_ids = _vm_runtime()
    # Default-off/single-parent-compatible snapshot carries no zero accounting field.
    initial = runtime.snapshot_state()
    assert initial is not None
    assert initial["schema"] == RUNTIME_SCHEMA
    assert "recombination_accounting" not in initial

    runtime.inherit_recombined_births(
        np.asarray([0], dtype=np.int32),
        np.asarray([1], dtype=np.int32),
        np.asarray([2], dtype=np.int32),
        entity_ids,
        subject_ids,
        run_seed=89,
    )
    payload = runtime.snapshot_state()
    assert payload is not None
    assert payload["recombination_accounting"]["recombinant_births"] == 1

    cloned = runtime.clone()
    restored = SubjectVMRuntime.restore(
        runtime.cfg,
        entity_capacity=3,
        payload=copy.deepcopy(payload),
        alive=np.asarray([True, True, True]),
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    assert asdict(cloned.recombination_accounting) == asdict(runtime.recombination_accounting)
    assert asdict(restored.recombination_accounting) == asdict(runtime.recombination_accounting)
    assert cloned.storage is not None and restored.storage is not None and runtime.storage is not None
    for name in runtime.storage.structural_array_names():
        np.testing.assert_array_equal(
            getattr(cloned.storage, name)[2], getattr(runtime.storage, name)[2]
        )
        np.testing.assert_array_equal(
            getattr(restored.storage, name)[2], getattr(runtime.storage, name)[2]
        )


def test_subject_vm_v26_checkpoint_restores_with_zero_e2_accounting() -> None:
    runtime, entity_ids, subject_ids = _vm_runtime()
    payload = runtime.snapshot_state()
    assert payload is not None
    payload = copy.deepcopy(payload)
    payload["schema"] = RUNTIME_SCHEMA_V26
    payload.pop("recombination_accounting", None)
    restored = SubjectVMRuntime.restore(
        runtime.cfg,
        entity_capacity=3,
        payload=payload,
        alive=np.asarray([True, True, False]),
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    assert asdict(restored.recombination_accounting) == asdict(type(restored.recombination_accounting)())


class _FakeSubjectVM:
    def __init__(self) -> None:
        self.calls: list[tuple[str, tuple, dict]] = []

    def inherit_births(self, *args, **kwargs) -> None:
        self.calls.append(("single", args, kwargs))

    def inherit_recombined_births(self, *args, **kwargs) -> None:
        self.calls.append(("two", args, kwargs))


def test_simulation_birth_dispatch_reads_sidecar_without_choosing_mates() -> None:
    entity_ids = np.asarray([10, 20, 30, 40], dtype=np.uint64)
    subject_ids = np.asarray([110, 120, 130, 140], dtype=np.uint64)
    fake = _FakeSubjectVM()
    sim = object.__new__(Simulation)
    sim.subject_vm = fake
    sim.entities = SimpleNamespace(entity_id=entity_ids, primary_subject_id=subject_ids)
    sim.cfg = SimpleNamespace(run=SimpleNamespace(seed=77))

    genetic = canonical_genetic_parentage_plan(
        parent_a_indices=np.asarray([1], dtype=np.int32),
        parent_b_indices=np.asarray([2], dtype=np.int32),
        parent_a_entity_ids=entity_ids[[1]],
        parent_a_subject_ids=subject_ids[[1]],
        parent_b_entity_ids=entity_ids[[2]],
        parent_b_subject_ids=subject_ids[[2]],
    )
    request = BirthRequestPlan(
        source_rows=np.asarray([0], dtype=np.int32),
        parent_indices=np.asarray([0], dtype=np.int32),
        parent_entity_ids=entity_ids[[0]],
        parent_subject_ids=subject_ids[[0]],
        tick=5,
        genetic_parentage=genetic,
    )
    allocation = BirthAllocationPlan(
        requests=request,
        slots=np.asarray([3], dtype=np.int32),
        offspring_entity_ids=entity_ids[[3]],
        free_pool_version=0,
    )
    inherit_subject_vm_births_from_allocation(
        sim,
        allocation,
        np.asarray([0], dtype=np.int32),
        np.asarray([3], dtype=np.int32),
    )
    assert len(fake.calls) == 1
    kind, args, kwargs = fake.calls[0]
    assert kind == "two"
    np.testing.assert_array_equal(args[0], np.asarray([1], dtype=np.int32))
    np.testing.assert_array_equal(args[1], np.asarray([2], dtype=np.int32))
    assert kwargs == {"run_seed": 77, "tick": 5}


def test_entity_genetic_ancestry_survives_full_checkpoint_and_clone(tmp_path: Path) -> None:
    cfg = load_config(ROOT / "configs" / "mvp_short_k1_compat.json")
    cfg = replace(
        cfg,
        run=replace(cfg.run, ticks=1, metrics_period=1, checkpoint_period=1),
    )
    sim = Simulation(cfg, tmp_path / "source", backend="cpu")
    try:
        sim.entities.genetic_parent_count[2] = np.uint8(2)
        sim.entities.genetic_parent_entity_ids[2] = sim.entities.entity_id[[0, 1]]
        sim.entities.genetic_parent_subject_ids[2] = sim.entities.primary_subject_id[[0, 1]]
        expected_count = sim.entities.genetic_parent_count.copy()
        expected_entities = sim.entities.genetic_parent_entity_ids.copy()
        expected_subjects = sim.entities.genetic_parent_subject_ids.copy()
        checkpoint = sim.save_full_checkpoint(tmp_path / "ancestry.sechk")
        branch = sim.clone(tmp_path / "branch")
        try:
            np.testing.assert_array_equal(branch.entities.genetic_parent_count, expected_count)
            np.testing.assert_array_equal(
                branch.entities.genetic_parent_entity_ids, expected_entities
            )
            np.testing.assert_array_equal(
                branch.entities.genetic_parent_subject_ids, expected_subjects
            )
        finally:
            branch.metrics.close()
            branch.evolution_progress.close()
            branch.knowledge.close()
    finally:
        sim.metrics.close()
        sim.evolution_progress.close()
        sim.knowledge.close()

    restored = Simulation.from_checkpoint(
        checkpoint,
        tmp_path / "restored",
        backend="cpu",
        until_tick=1,
    )
    try:
        np.testing.assert_array_equal(restored.entities.genetic_parent_count, expected_count)
        np.testing.assert_array_equal(
            restored.entities.genetic_parent_entity_ids, expected_entities
        )
        np.testing.assert_array_equal(
            restored.entities.genetic_parent_subject_ids, expected_subjects
        )
    finally:
        restored.metrics.close()
        restored.evolution_progress.close()
        restored.knowledge.close()


def test_subject_vm_recombined_batch_failure_does_not_publish_earlier_child() -> None:
    cfg = _vm_cfg()
    entity_ids = np.asarray([101, 202, 9001, 9002], dtype=np.uint64)
    subject_ids = np.asarray([501, 602, 9901, 9902], dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=4,
        active_rows=np.asarray([0, 1], dtype=np.int32),
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    _seed_vm_parent(runtime, 0, 0.0)
    _seed_vm_parent(runtime, 1, 0.5)
    assert runtime.storage is not None
    before_parent_structure = {
        name: getattr(runtime.storage, name)[:2].copy()
        for name in runtime.storage.structural_array_names()
    }
    before_owner_entity = runtime.storage.owner_entity_id.copy()
    before_owner_subject = runtime.storage.owner_subject_id.copy()
    before_occupied = runtime.storage.occupied.copy()
    before_accounting = asdict(runtime.recombination_accounting)

    with pytest.raises(ValueError, match="parent row is outside storage capacity"):
        runtime.inherit_recombined_births(
            np.asarray([0, 0], dtype=np.int32),
            np.asarray([1, 99], dtype=np.int32),
            np.asarray([2, 3], dtype=np.int32),
            entity_ids,
            subject_ids,
            run_seed=101,
        )

    assert not runtime.storage.occupied[2]
    assert not runtime.storage.occupied[3]
    assert asdict(runtime.recombination_accounting) == before_accounting
    np.testing.assert_array_equal(runtime.storage.owner_entity_id, before_owner_entity)
    np.testing.assert_array_equal(runtime.storage.owner_subject_id, before_owner_subject)
    np.testing.assert_array_equal(runtime.storage.occupied, before_occupied)
    for name, expected in before_parent_structure.items():
        np.testing.assert_array_equal(getattr(runtime.storage, name)[:2], expected)



def _mixed_birth_request(state: EntityState) -> BirthRequestPlan:
    physical = np.asarray([0, 1, 2], dtype=np.int32)
    genetic = canonical_genetic_parentage_plan(
        parent_a_indices=np.asarray([2], dtype=np.int32),
        parent_b_indices=np.asarray([0], dtype=np.int32),
        parent_a_entity_ids=state.entity_id[[2]],
        parent_a_subject_ids=state.primary_subject_id[[2]],
        parent_b_entity_ids=state.entity_id[[0]],
        parent_b_subject_ids=state.primary_subject_id[[0]],
        birth_request_indices=np.asarray([1], dtype=np.int32),
    )
    return BirthRequestPlan(
        source_rows=np.asarray([10, 11, 12], dtype=np.int32),
        parent_indices=physical,
        parent_entity_ids=state.entity_id[physical].copy(),
        parent_subject_ids=state.primary_subject_id[physical].copy(),
        tick=7,
        genetic_parentage=genetic,
        capacity_arbitration=state.cfg.entities.reproduction_capacity_arbitration,
        capacity_candidate_count=3,
        capacity_available_slots=len(state.free_slots),
    )


def test_sparse_parentage_canonicalizes_request_rows_with_complete_parent_pairs() -> None:
    plan = canonical_genetic_parentage_plan(
        parent_a_indices=np.asarray([8, 6], dtype=np.int32),
        parent_b_indices=np.asarray([7, 5], dtype=np.int32),
        parent_a_entity_ids=np.asarray([80, 60], dtype=np.uint64),
        parent_a_subject_ids=np.asarray([800, 600], dtype=np.uint64),
        parent_b_entity_ids=np.asarray([70, 50], dtype=np.uint64),
        parent_b_subject_ids=np.asarray([700, 500], dtype=np.uint64),
        birth_request_indices=np.asarray([2, 0], dtype=np.int32),
    )
    assert plan.birth_request_indices is not None
    assert plan.birth_request_indices.tolist() == [0, 2]
    # Request-row sorting and within-pair stable-ID canonicalization move the
    # dense parent row and both stable identity fields together.
    assert plan.parent_a_indices.tolist() == [5, 7]
    assert plan.parent_b_indices.tolist() == [6, 8]
    assert plan.parent_a_entity_ids.tolist() == [50, 70]
    assert plan.parent_a_subject_ids.tolist() == [500, 700]
    assert plan.parent_b_entity_ids.tolist() == [60, 80]
    assert plan.parent_b_subject_ids.tolist() == [600, 800]


def test_entity_mixed_birth_batch_overrides_only_sparse_recombinant_request() -> None:
    state = _entity_state()
    allocation = _allocate(state, _mixed_birth_request(state))
    parents, newborns = state.commit_births(allocation)
    assert parents.tolist() == [0, 1, 2]
    assert newborns.size == 3
    first, recombinant, last = [int(row) for row in newborns.tolist()]

    assert state.genetic_parent_count[newborns].tolist() == [1, 2, 1]
    assert state.genetic_parent_entity_ids[first].tolist() == [1, 0]
    assert state.genetic_parent_subject_ids[first].tolist() == [1001, 0]
    assert state.genetic_parent_entity_ids[recombinant].tolist() == [1, 3]
    assert state.genetic_parent_subject_ids[recombinant].tolist() == [1001, 1003]
    assert state.genetic_parent_entity_ids[last].tolist() == [3, 0]
    assert state.genetic_parent_subject_ids[last].tolist() == [1003, 0]

    np.testing.assert_array_equal(
        state.genotype[first], np.full(state.genotype_size, 0.125, dtype=np.float32)
    )
    np.testing.assert_array_equal(
        state.genotype[last], np.full(state.genotype_size, 0.75, dtype=np.float32)
    )
    assert np.all(
        np.isin(
            state.genotype[recombinant],
            np.asarray([0.125, 0.75], dtype=np.float32),
        )
    )
    assert not np.any(state.genotype[recombinant] == np.float32(-0.75))
    np.testing.assert_array_equal(state.lineage_id[newborns], state.lineage_id[parents])


def test_sparse_parentage_duplicate_and_out_of_range_request_indices_fail_before_world_mutation() -> None:
    state = _entity_state()
    before_alive = state.alive.copy()
    before_free_slots = list(state.free_slots)
    before_next_id = int(state.next_entity_id)

    with pytest.raises(ValueError, match="unique and canonical ascending"):
        canonical_genetic_parentage_plan(
            parent_a_indices=np.asarray([0, 0], dtype=np.int32),
            parent_b_indices=np.asarray([2, 2], dtype=np.int32),
            parent_a_entity_ids=state.entity_id[[0, 0]],
            parent_a_subject_ids=state.primary_subject_id[[0, 0]],
            parent_b_entity_ids=state.entity_id[[2, 2]],
            parent_b_subject_ids=state.primary_subject_id[[2, 2]],
            birth_request_indices=np.asarray([1, 1], dtype=np.int32),
        )

    invalid = canonical_genetic_parentage_plan(
        parent_a_indices=np.asarray([0], dtype=np.int32),
        parent_b_indices=np.asarray([2], dtype=np.int32),
        parent_a_entity_ids=state.entity_id[[0]],
        parent_a_subject_ids=state.primary_subject_id[[0]],
        parent_b_entity_ids=state.entity_id[[2]],
        parent_b_subject_ids=state.primary_subject_id[[2]],
        birth_request_indices=np.asarray([3], dtype=np.int32),
    )
    physical = np.asarray([0, 1, 2], dtype=np.int32)
    request = BirthRequestPlan(
        source_rows=np.asarray([0, 1, 2], dtype=np.int32),
        parent_indices=physical,
        parent_entity_ids=state.entity_id[physical].copy(),
        parent_subject_ids=state.primary_subject_id[physical].copy(),
        tick=9,
        genetic_parentage=invalid,
        capacity_arbitration=state.cfg.entities.reproduction_capacity_arbitration,
        capacity_candidate_count=3,
        capacity_available_slots=len(state.free_slots),
    )
    with pytest.raises(ValueError, match="outside the birth-request batch"):
        _allocate(state, request)
    np.testing.assert_array_equal(state.alive, before_alive)
    assert state.free_slots == before_free_slots
    assert int(state.next_entity_id) == before_next_id


def test_dense_compatibility_parentage_matches_explicit_full_override() -> None:
    dense = _entity_state()
    explicit = _entity_state()
    dense_plan = _two_parent_plan(dense)
    explicit_base = _two_parent_plan(explicit)
    explicit_plan = canonical_genetic_parentage_plan(
        parent_a_indices=explicit_base.parent_a_indices,
        parent_b_indices=explicit_base.parent_b_indices,
        parent_a_entity_ids=explicit_base.parent_a_entity_ids,
        parent_a_subject_ids=explicit_base.parent_a_subject_ids,
        parent_b_entity_ids=explicit_base.parent_b_entity_ids,
        parent_b_subject_ids=explicit_base.parent_b_subject_ids,
        birth_request_indices=np.asarray([0], dtype=np.int32),
    )
    _, dense_children = dense.commit_births(
        _allocate(dense, _birth_request(dense, dense_plan))
    )
    _, explicit_children = explicit.commit_births(
        _allocate(explicit, _birth_request(explicit, explicit_plan))
    )
    a, b = int(dense_children[0]), int(explicit_children[0])
    np.testing.assert_array_equal(dense.genotype[a], explicit.genotype[b])
    np.testing.assert_array_equal(
        dense.genetic_parent_entity_ids[a], explicit.genetic_parent_entity_ids[b]
    )
    np.testing.assert_array_equal(
        dense.genetic_parent_subject_ids[a], explicit.genetic_parent_subject_ids[b]
    )


def test_subject_vm_mixed_dispatch_uses_sparse_request_rows_without_choosing_mates() -> None:
    entity_ids = np.asarray([10, 20, 30, 40, 50, 60], dtype=np.uint64)
    subject_ids = np.asarray([110, 120, 130, 140, 150, 160], dtype=np.uint64)
    fake = _FakeSubjectVM()
    sim = object.__new__(Simulation)
    sim.subject_vm = fake
    sim.entities = SimpleNamespace(entity_id=entity_ids, primary_subject_id=subject_ids)
    sim.cfg = SimpleNamespace(run=SimpleNamespace(seed=77))
    genetic = canonical_genetic_parentage_plan(
        parent_a_indices=np.asarray([2], dtype=np.int32),
        parent_b_indices=np.asarray([0], dtype=np.int32),
        parent_a_entity_ids=entity_ids[[2]],
        parent_a_subject_ids=subject_ids[[2]],
        parent_b_entity_ids=entity_ids[[0]],
        parent_b_subject_ids=subject_ids[[0]],
        birth_request_indices=np.asarray([1], dtype=np.int32),
    )
    request = BirthRequestPlan(
        source_rows=np.asarray([0, 1, 2], dtype=np.int32),
        parent_indices=np.asarray([0, 1, 2], dtype=np.int32),
        parent_entity_ids=entity_ids[[0, 1, 2]],
        parent_subject_ids=subject_ids[[0, 1, 2]],
        tick=5,
        genetic_parentage=genetic,
    )
    allocation = BirthAllocationPlan(
        requests=request,
        slots=np.asarray([3, 4, 5], dtype=np.int32),
        offspring_entity_ids=entity_ids[[3, 4, 5]],
        free_pool_version=0,
    )
    inherit_subject_vm_births_from_allocation(
        sim,
        allocation,
        np.asarray([0, 1, 2], dtype=np.int32),
        np.asarray([3, 4, 5], dtype=np.int32),
    )
    assert [call[0] for call in fake.calls] == ["two", "single"]
    _, two_args, two_kwargs = fake.calls[0]
    np.testing.assert_array_equal(two_args[0], np.asarray([0], dtype=np.int32))
    np.testing.assert_array_equal(two_args[1], np.asarray([2], dtype=np.int32))
    np.testing.assert_array_equal(two_args[2], np.asarray([4], dtype=np.int32))
    assert two_kwargs == {"run_seed": 77, "tick": 5}
    _, single_args, single_kwargs = fake.calls[1]
    np.testing.assert_array_equal(single_args[0], np.asarray([0, 2], dtype=np.int32))
    np.testing.assert_array_equal(single_args[1], np.asarray([3, 5], dtype=np.int32))
    assert single_kwargs == {"run_seed": 77, "tick": 5}


def test_birth_ancestry_event_materializes_mixed_provenance_without_lineage_owner() -> None:
    entity_ids = np.asarray([10, 20, 30, 40, 50, 60], dtype=np.uint64)
    subject_ids = np.asarray([110, 120, 130, 140, 150, 160], dtype=np.uint64)
    genetic = canonical_genetic_parentage_plan(
        parent_a_indices=np.asarray([2], dtype=np.int32),
        parent_b_indices=np.asarray([0], dtype=np.int32),
        parent_a_entity_ids=entity_ids[[2]],
        parent_a_subject_ids=subject_ids[[2]],
        parent_b_entity_ids=entity_ids[[0]],
        parent_b_subject_ids=subject_ids[[0]],
        birth_request_indices=np.asarray([1], dtype=np.int32),
    )
    request = BirthRequestPlan(
        source_rows=np.asarray([0, 1, 2], dtype=np.int32),
        parent_indices=np.asarray([0, 1, 2], dtype=np.int32),
        parent_entity_ids=entity_ids[[0, 1, 2]],
        parent_subject_ids=subject_ids[[0, 1, 2]],
        tick=19,
        genetic_parentage=genetic,
    )
    allocation = BirthAllocationPlan(
        requests=request,
        slots=np.asarray([3, 4, 5], dtype=np.int32),
        offspring_entity_ids=entity_ids[[3, 4, 5]],
        free_pool_version=0,
    )
    event = materialize_birth_ancestry_events(
        allocation, subject_ids[[3, 4, 5]]
    )
    assert event.tick == 19 and event.size == 3
    assert event.child_entity_ids.tolist() == [40, 50, 60]
    assert event.child_subject_ids.tolist() == [140, 150, 160]
    assert event.genetic_parent_count.tolist() == [1, 2, 1]
    assert event.genetic_parent_entity_ids.tolist() == [[10, 0], [10, 30], [30, 0]]
    assert event.genetic_parent_subject_ids.tolist() == [[110, 0], [110, 130], [130, 0]]
