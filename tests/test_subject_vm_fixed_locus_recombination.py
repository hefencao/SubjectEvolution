from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest

from se.evolution.recombination import (
    FIXED_LOCUS_RECOMBINATION_SCHEMA,
    FixedLocusRecombinationConfig,
)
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
    SubjectVMStorage,
    SubjectVMTopologyEvolutionConfig,
    compile_recombined_subject_vm_structure,
    recombine_subject_vm_fixed_loci,
    unified_subject_vm_capability_config,
    validate_subject_vm_config,
)


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=2, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _cfg(*, max_nodes: int = 4, max_edges: int = 4) -> SubjectVMConfig:
    cfg = SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE2_SCHEMA,
        node_state_width=3,
        regions=_regions(),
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
            mutation_probability=0.1,
            node_expression_probability=0.1,
            node_operator_probability=0.1,
            node_phase_probability=0.1,
            node_period_probability=0.1,
            node_bias_probability=0.1,
            node_input_probability=0.1,
            node_output_probability=0.1,
            node_modulation_probability=0.1,
            node_retention_probability=0.1,
            edge_expression_probability=0.1,
            edge_routing_probability=0.1,
            edge_parameter_probability=0.1,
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
            max_expressed_nodes=max_nodes,
            max_expressed_edges=max_edges,
        ),
    )
    validate_subject_vm_config(cfg)
    return cfg


def _recomb_cfg() -> FixedLocusRecombinationConfig:
    return FixedLocusRecombinationConfig(
        schema=FIXED_LOCUS_RECOMBINATION_SCHEMA,
        enabled=True,
    )


def _parent_storage(cfg: SubjectVMConfig, entity: int, subject: int) -> SubjectVMStorage:
    storage = SubjectVMStorage(cfg, 1)
    storage.initialize_rows(
        np.asarray([0], dtype=np.int32),
        np.asarray([entity], dtype=np.uint64),
        np.asarray([subject], dtype=np.uint64),
    )
    return storage


def _seed_distinct_valid_graph(storage: SubjectVMStorage, *, offset: float) -> None:
    row = 0
    storage.node_expressed[row, :4] = True
    storage.node_operator_id[row, :4] = np.asarray([0, 1, 2, 3], dtype=np.uint16)
    storage.node_activation_phase[row, :4] = np.asarray([0, 1, 2, 3], dtype=np.uint16)
    storage.node_activation_period[row, :4] = np.asarray([1, 2, 3, 4], dtype=np.uint16)
    storage.node_bias[row, :4] = np.asarray([0.1, 0.2, 0.3, 0.4], dtype=np.float32) + np.float32(offset)
    storage.node_retention[row, :4] = np.asarray([0.1, 0.2, 0.3, 0.4], dtype=np.float32)
    storage.node_input_port[row, :4] = np.asarray([0, 1, 2, 3], dtype=np.int16)
    storage.node_input_gate[row, :4] = np.asarray([0.2, 0.3, 0.4, 0.5], dtype=np.float32) + np.float32(offset)
    storage.node_output_port[row, :4] = np.asarray([0, 1, 2, 3], dtype=np.int16)
    storage.node_output_gate[row, :4] = np.asarray([0.4, 0.5, 0.6, 0.7], dtype=np.float32) + np.float32(offset)
    storage.node_modulation_gate[row, :4] = np.asarray([0.15, 0.25, 0.35, 0.45], dtype=np.float32) + np.float32(offset)

    storage.edge_expressed[row, :3] = True
    storage.edge_source[row, :3] = np.asarray([0, 1, 2], dtype=np.int32)
    storage.edge_target[row, :3] = np.asarray([1, 2, 3], dtype=np.int32)
    storage.edge_forward_gate[row, :3] = np.asarray([0.5, 0.6, 0.7], dtype=np.float32) + np.float32(offset)
    storage.edge_delay[row, :3] = np.asarray([1, 1, 1], dtype=np.uint16)
    storage.edge_bandwidth[row, :3] = np.asarray([0.8, 0.9, 1.0], dtype=np.float32)
    storage.edge_phase_mask[row, :3] = ACTIVATION_PHASE_MASK
    storage.validate_internal()


def _snapshot_structure(storage: SubjectVMStorage, row: int) -> dict[str, np.ndarray]:
    return {
        name: getattr(storage, name)[row].copy()
        for name in storage.structural_array_names()
    }


def test_subject_vm_recombination_preserves_whole_alleles_and_resets_dynamic_state() -> None:
    cfg = _cfg()
    a = _parent_storage(cfg, 101, 501)
    b = _parent_storage(cfg, 202, 602)
    _seed_distinct_valid_graph(a, offset=0.0)
    _seed_distinct_valid_graph(b, offset=0.5)
    child = SubjectVMStorage(cfg, 1)
    result = recombine_subject_vm_fixed_loci(
        cfg=_recomb_cfg(),
        parent_a_storage=a,
        parent_a_row=0,
        parent_b_storage=b,
        parent_b_row=0,
        child_storage=child,
        child_row=0,
        child_entity_id=9001,
        child_subject_id=9901,
        run_seed=73,
    )
    assert set(np.unique(result.node_origin_parent_index).tolist()) == {0, 1}
    assert set(np.unique(result.edge_origin_parent_index).tolist()) == {0, 1}
    assert result.load.total_neutralizations == 0

    canonical = (a, b)
    for locus, origin in enumerate(result.node_origin_parent_index.tolist()):
        parent = canonical[int(origin)]
        for name in child.node_structural_array_names():
            np.testing.assert_array_equal(
                getattr(child, name)[0, locus], getattr(parent, name)[0, locus]
            )
    for locus, origin in enumerate(result.edge_origin_parent_index.tolist()):
        parent = canonical[int(origin)]
        for name in child.edge_structural_array_names():
            np.testing.assert_array_equal(
                getattr(child, name)[0, locus], getattr(parent, name)[0, locus]
            )

    # Dynamic/acquired state is never copied into the recombinant newborn.
    assert not np.any(child.node_state[0])
    assert not np.any(child.node_learned_bias_delta[0])
    assert not np.any(child.edge_learned_forward_gate_delta[0])
    assert not np.any(child.node_eligibility_value[0])
    assert not np.any(child.eligibility_value[0])
    assert child.feedback_valid[0] is np.bool_(False)
    child.validate_internal()


def test_subject_vm_recombination_is_caller_swap_exact() -> None:
    cfg = _cfg()
    a = _parent_storage(cfg, 101, 501)
    b = _parent_storage(cfg, 202, 602)
    _seed_distinct_valid_graph(a, offset=0.0)
    _seed_distinct_valid_graph(b, offset=0.5)

    def run(first: SubjectVMStorage, second: SubjectVMStorage) -> tuple[dict[str, np.ndarray], dict[str, object]]:
        child = SubjectVMStorage(cfg, 1)
        result = recombine_subject_vm_fixed_loci(
            cfg=_recomb_cfg(),
            parent_a_storage=first,
            parent_a_row=0,
            parent_b_storage=second,
            parent_b_row=0,
            child_storage=child,
            child_row=0,
            child_entity_id=9002,
            child_subject_id=9902,
            run_seed=17,
        )
        return _snapshot_structure(child, 0), result.provenance_dict()

    ab_structure, ab_provenance = run(a, b)
    ba_structure, ba_provenance = run(b, a)
    assert ab_structure.keys() == ba_structure.keys()
    for name in ab_structure:
        np.testing.assert_array_equal(ab_structure[name], ba_structure[name])
    assert ab_provenance == ba_provenance


def test_identical_parent_structure_recombines_exact_without_load() -> None:
    cfg = _cfg()
    a = _parent_storage(cfg, 101, 501)
    b = _parent_storage(cfg, 202, 602)
    _seed_distinct_valid_graph(a, offset=0.0)
    for name in b.structural_array_names():
        getattr(b, name)[0] = getattr(a, name)[0]
    expected = _snapshot_structure(a, 0)
    child = SubjectVMStorage(cfg, 1)
    result = recombine_subject_vm_fixed_loci(
        cfg=_recomb_cfg(),
        parent_a_storage=a,
        parent_a_row=0,
        parent_b_storage=b,
        parent_b_row=0,
        child_storage=child,
        child_row=0,
        child_entity_id=9003,
        child_subject_id=9903,
        run_seed=23,
    )
    for name, values in expected.items():
        np.testing.assert_array_equal(getattr(child, name)[0], values)
    assert result.load.total_neutralizations == 0


def test_subject_vm_recombination_fails_closed_on_cross_config() -> None:
    cfg = _cfg()
    other = _cfg(max_nodes=3)
    a = _parent_storage(cfg, 101, 501)
    b = _parent_storage(other, 202, 602)
    child = SubjectVMStorage(cfg, 1)
    with pytest.raises(ValueError, match="same config"):
        recombine_subject_vm_fixed_loci(
            cfg=_recomb_cfg(),
            parent_a_storage=a,
            parent_a_row=0,
            parent_b_storage=b,
            parent_b_row=0,
            child_storage=child,
            child_row=0,
            child_entity_id=9004,
            child_subject_id=9904,
            run_seed=29,
        )


def test_compatibility_compiler_bounds_recombinant_candidate_and_accounts_load() -> None:
    cfg = _cfg(max_nodes=2, max_edges=2)
    child = SubjectVMStorage(cfg, 1)
    child.initialize_rows(
        np.asarray([0], dtype=np.int32),
        np.asarray([10_001], dtype=np.uint64),
        np.asarray([20_001], dtype=np.uint64),
    )
    # Deliberately construct a pre-compile recombinant candidate that combines
    # individually plausible loci into four expressed nodes. The compiler test
    # must not depend on a lucky random origin mask to create this condition.
    child.node_expressed[0, :4] = True
    child.node_activation_phase[0, :4] = np.asarray([0, 1, 0, 1], dtype=np.uint16)
    child.edge_expressed[0, :2] = True
    child.edge_source[0, :2] = np.asarray([0, 2], dtype=np.int32)
    child.edge_target[0, :2] = np.asarray([1, 3], dtype=np.int32)
    child.edge_forward_gate[0, :2] = np.float32(0.5)
    child.edge_delay[0, :2] = np.uint16(0)
    child.edge_bandwidth[0, :2] = np.float32(1.0)
    child.edge_phase_mask[0, :2] = ACTIVATION_PHASE_MASK

    load = compile_recombined_subject_vm_structure(
        child,
        row=0,
        run_seed=31,
        child_entity_id=10_001,
        child_subject_id=20_001,
    )
    assert load.neutralized_excess_nodes == 2
    assert load.neutralized_incident_edges >= 1
    assert np.count_nonzero(child.node_expressed[0]) == 2
    assert np.count_nonzero(child.edge_expressed[0]) <= 2
    assert load.total_neutralizations == (
        load.neutralized_excess_nodes + load.neutralized_edges + load.neutralized_paths
    )
    child.validate_internal()


def test_compatibility_compiler_neutralizes_broken_edge_endpoint() -> None:
    cfg = _cfg(max_nodes=4, max_edges=4)
    child = SubjectVMStorage(cfg, 1)
    child.initialize_rows(
        np.asarray([0], dtype=np.int32),
        np.asarray([10_002], dtype=np.uint64),
        np.asarray([20_002], dtype=np.uint64),
    )
    child.node_expressed[0, 0] = True
    child.edge_expressed[0, 0] = True
    child.edge_source[0, 0] = np.int32(0)
    child.edge_target[0, 0] = np.int32(1)  # valid locus, unexpressed endpoint
    child.edge_forward_gate[0, 0] = np.float32(0.5)
    child.edge_delay[0, 0] = np.uint16(1)
    child.edge_bandwidth[0, 0] = np.float32(1.0)
    child.edge_phase_mask[0, 0] = ACTIVATION_PHASE_MASK

    load = compile_recombined_subject_vm_structure(
        child,
        row=0,
        run_seed=32,
        child_entity_id=10_002,
        child_subject_id=20_002,
    )
    assert load.neutralized_invalid_endpoint_edges == 1
    assert load.neutralized_edges == 1
    assert not child.edge_expressed[0, 0]
    child.validate_internal()


def test_compatibility_compiler_uses_existing_zero_delay_phase_rule_even_without_phase_mask() -> None:
    cfg = _cfg()
    storage = SubjectVMStorage(cfg, 1)
    storage.initialize_rows(
        np.asarray([0], dtype=np.int32),
        np.asarray([25_001], dtype=np.uint64),
        np.asarray([26_001], dtype=np.uint64),
    )
    storage.node_expressed[0, :2] = True
    storage.node_activation_phase[0, :2] = np.asarray([2, 1], dtype=np.uint16)
    storage.edge_expressed[0, 0] = True
    storage.edge_source[0, 0] = np.int32(0)
    storage.edge_target[0, 0] = np.int32(1)
    storage.edge_forward_gate[0, 0] = np.float32(0.5)
    storage.edge_delay[0, 0] = np.uint16(0)
    storage.edge_bandwidth[0, 0] = np.float32(1.0)
    storage.edge_phase_mask[0, 0] = np.uint8(0)
    load = compile_recombined_subject_vm_structure(
        storage,
        row=0,
        run_seed=37,
        child_entity_id=25_001,
        child_subject_id=26_001,
    )
    assert load.neutralized_zero_delay_phase_edges == 1
    assert not storage.edge_expressed[0, 0]
    storage.validate_internal()


def test_compatibility_compiler_caps_recall_and_feedback_paths_without_semantic_ranking() -> None:
    cfg = unified_subject_vm_capability_config()
    storage = SubjectVMStorage(cfg, 1)
    storage.initialize_rows(
        np.asarray([0], dtype=np.int32),
        np.asarray([30_001], dtype=np.uint64),
        np.asarray([40_001], dtype=np.uint64),
    )
    storage.node_expressed[0, :4] = True
    storage.node_recall_port[0, :4] = np.asarray([0, 1, 2, 3], dtype=np.int16)
    storage.node_recall_gate[0, :4] = np.float32(0.5)
    storage.node_feedback_port[0, :4] = np.asarray([0, 1, 2, 3], dtype=np.int16)
    storage.node_feedback_gate[0, :4] = np.float32(0.5)
    load = compile_recombined_subject_vm_structure(
        storage,
        row=0,
        run_seed=41,
        child_entity_id=30_001,
        child_subject_id=40_001,
    )
    assert load.neutralized_recall_paths == 2
    assert load.neutralized_feedback_paths == 2
    assert np.count_nonzero(storage.node_expressed[0] & (storage.node_recall_port[0] >= 0)) == 2
    assert np.count_nonzero(storage.node_expressed[0] & (storage.node_feedback_port[0] >= 0)) == 2
    storage.validate_internal()


def test_recombinant_storage_snapshot_clone_and_replay_are_exact() -> None:
    cfg = _cfg()
    a = _parent_storage(cfg, 101, 501)
    b = _parent_storage(cfg, 202, 602)
    _seed_distinct_valid_graph(a, offset=0.0)
    _seed_distinct_valid_graph(b, offset=0.5)

    def build() -> tuple[SubjectVMStorage, dict[str, object]]:
        child = SubjectVMStorage(cfg, 1)
        result = recombine_subject_vm_fixed_loci(
            cfg=_recomb_cfg(),
            parent_a_storage=a,
            parent_a_row=0,
            parent_b_storage=b,
            parent_b_row=0,
            child_storage=child,
            child_row=0,
            child_entity_id=90_005,
            child_subject_id=99_005,
            run_seed=43,
        )
        return child, result.provenance_dict()

    child, provenance = build()
    replay, replay_provenance = build()
    restored = SubjectVMStorage.from_snapshot(cfg, 1, child.snapshot_state())
    cloned = child.clone()
    assert provenance == replay_provenance
    for name in child.snapshot_array_names():
        np.testing.assert_array_equal(getattr(child, name), getattr(replay, name))
        np.testing.assert_array_equal(getattr(child, name), getattr(restored, name))
        np.testing.assert_array_equal(getattr(child, name), getattr(cloned, name))
