from __future__ import annotations

from dataclasses import asdict, fields, is_dataclass, replace

import numpy as np
import pytest

from se.evolution.recombination import canonicalize_two_parentage
from se.subject_vm.config import (
    subject_vm_input_port_width,
    SUBJECT_VM_GENOME_ORGANIZATION_SCHEMA,
    SubjectVMGenomeOrganizationConfig,
    SubjectVMGenomeOrganizationMutationConfig,
    SubjectVMGenomeOrganizationPlaneConfig,
    load_subject_vm_config,
    strip_disabled_subject_vm_section,
    validate_subject_vm_config,
)
from se.subject_vm.genome_organization import (
    GENOME_ORGANIZATION_SNAPSHOT_SCHEMA,
    SubjectVMGenomeOrganization,
)
from se.subject_vm.profiles import unified_subject_vm_capability_config
from se.subject_vm.storage import SubjectVMStorage


def _plane(*, enabled: bool, mutation: bool = False, probability: float = 0.0) -> SubjectVMGenomeOrganizationPlaneConfig:
    return SubjectVMGenomeOrganizationPlaneConfig(
        enabled=enabled,
        mutation=SubjectVMGenomeOrganizationMutationConfig(
            enabled=mutation, mutation_probability=probability
        ),
    )


def _cfg(*, linkage: bool = True, ownership: bool = True, mutation: bool = False):
    base = unified_subject_vm_capability_config()
    cfg = replace(
        base,
        genome_organization=SubjectVMGenomeOrganizationConfig(
            schema=SUBJECT_VM_GENOME_ORGANIZATION_SCHEMA,
            enabled=True,
            linkage=_plane(
                enabled=linkage, mutation=(mutation and linkage),
                probability=1.0 if mutation and linkage else 0.0,
            ),
            ownership=_plane(
                enabled=ownership, mutation=(mutation and ownership),
                probability=1.0 if mutation and ownership else 0.0,
            ),
        ),
    )
    validate_subject_vm_config(cfg)
    return cfg


def _storage(cfg, *, entity_capacity: int = 4) -> SubjectVMStorage:
    storage = SubjectVMStorage(cfg, entity_capacity)
    storage.initialize_rows(
        np.asarray([0, 1], dtype=np.int32),
        np.asarray([101, 202], dtype=np.uint64),
        np.asarray([1001, 2002], dtype=np.uint64),
    )
    storage.node_expressed[0, :3] = True
    storage.node_expressed[1, :3] = True
    return storage


def test_genome_organization_config_is_exact_default_off_and_strippable() -> None:
    base = unified_subject_vm_capability_config()
    assert base.genome_organization == SubjectVMGenomeOrganizationConfig()
    roundtrip = load_subject_vm_config(asdict(base))
    assert roundtrip == base

    payload = {"subject_vm": asdict(base)}
    stripped = strip_disabled_subject_vm_section(payload)
    assert "genome_organization" not in stripped["subject_vm"]

    with pytest.raises(ValueError, match="requires linkage or ownership plane"):
        validate_subject_vm_config(
            replace(
                base,
                genome_organization=SubjectVMGenomeOrganizationConfig(
                    schema=SUBJECT_VM_GENOME_ORGANIZATION_SCHEMA, enabled=True
                ),
            )
        )
    with pytest.raises(ValueError, match="requires exact defaults"):
        validate_subject_vm_config(
            replace(
                base,
                genome_organization=SubjectVMGenomeOrganizationConfig(
                    schema=SUBJECT_VM_GENOME_ORGANIZATION_SCHEMA,
                    enabled=True,
                    linkage=SubjectVMGenomeOrganizationPlaneConfig(
                        enabled=False,
                        mutation=SubjectVMGenomeOrganizationMutationConfig(
                            enabled=False, mutation_probability=0.5
                        ),
                    ),
                    ownership=_plane(enabled=True),
                ),
            )
        )


def test_generef_codec_founder_manifest_and_snapshot_authority() -> None:
    cfg = _cfg()
    storage = _storage(cfg)
    sidecar = SubjectVMGenomeOrganization(
        cfg.genome_organization,
        entity_capacity=storage.entity_capacity,
        node_capacity=storage.node_capacity,
        edge_capacity=storage.edge_capacity,
    )
    sidecar.initialize_rows(np.asarray([0, 1], dtype=np.int32), storage)

    assert sidecar.decode_gene_code(0) is None
    assert sidecar.decode_gene_code(1) == ("node", 0)
    first_edge = sidecar.gene_code_for_edge(0)
    assert sidecar.decode_gene_code(first_edge) == ("edge", 0)
    with pytest.raises(ValueError, match="outside"):
        sidecar.decode_gene_code(sidecar.gene_count + 1)

    plan = sidecar.plan_for_row(0)
    assert plan.components == ((1,), (2,), (3,))
    assert plan.node_worklists == ((0,), (1,), (2,))
    snapshot = sidecar.snapshot_state()
    assert snapshot["schema"] == GENOME_ORGANIZATION_SNAPSHOT_SCHEMA
    assert set(snapshot["arrays"]) == {"link_neighbor_a", "link_neighbor_b", "organization_ref"}
    assert "manifest" not in snapshot and "plans" not in snapshot

    clone_storage = storage.clone()
    cloned = sidecar.clone(storage=clone_storage)
    assert cloned.plan_for_row(0).components == plan.components
    for name in snapshot["arrays"]:
        assert np.array_equal(getattr(cloned, name), getattr(sidecar, name))


def test_shared_linkage_changes_origin_covariance_and_organization_follows_origin() -> None:
    cfg = _cfg(mutation=False)
    storage = _storage(cfg)
    sidecar = SubjectVMGenomeOrganization(
        cfg.genome_organization,
        entity_capacity=storage.entity_capacity,
        node_capacity=storage.node_capacity,
        edge_capacity=storage.edge_capacity,
    )
    sidecar.initialize_rows(np.asarray([0, 1], dtype=np.int32), storage)
    # Shared cross-family block node1--edge1 and parent-specific extra bond.
    edge1 = sidecar.gene_code_for_edge(0)
    sidecar._write_bonds(0, {(1, edge1), (2, 3)})
    sidecar._write_bonds(1, {(1, edge1), (4, 5)})
    sidecar.organization_ref[0, 0] = np.uint32(2)
    sidecar.organization_ref[1, 0] = np.uint32(3)

    parentage = canonicalize_two_parentage(
        parent_a_entity_id=101, parent_a_subject_id=1001,
        parent_b_entity_id=202, parent_b_subject_id=2002,
    )
    node_origins = np.asarray([0, 1] + [0] * (storage.node_capacity - 2), dtype=np.uint8)
    edge_origins = np.asarray([1] + [0] * (storage.edge_capacity - 1), dtype=np.uint8)
    plan = sidecar.linked_origin_plan(
        parent_a_row=0, parent_b_row=1, parentage=parentage,
        node_origin_parent_index=node_origins,
        edge_origin_parent_index=edge_origins,
    )
    # min code node1 anchors the shared node1--edge1 block at parent 0.
    assert int(plan.node_origin_parent_index[0]) == 0
    assert int(plan.edge_origin_parent_index[0]) == 0
    assert plan.origin_override_count == 1

    child = 2
    sidecar.inherit_recombined(
        parent_a_row=0, parent_b_row=1, child_row=child, parentage=parentage,
        node_origin_parent_index=plan.node_origin_parent_index,
        edge_origin_parent_index=plan.edge_origin_parent_index,
    )
    assert int(sidecar.organization_ref[child, 0]) == 2
    assert (1, edge1) in sidecar._bonds(child)


def test_relation_mutation_planes_are_independent_and_batch_order_invariant() -> None:
    cfg = _cfg(mutation=True)
    storage = _storage(cfg)
    storage.initialize_rows(
        np.asarray([2, 3], dtype=np.int32),
        np.asarray([303, 404], dtype=np.uint64),
        np.asarray([3003, 4004], dtype=np.uint64),
    )
    storage.node_expressed[2, :2] = True
    storage.node_expressed[3, :2] = True

    def run(order: list[int]):
        sidecar = SubjectVMGenomeOrganization(
            cfg.genome_organization,
            entity_capacity=storage.entity_capacity,
            node_capacity=storage.node_capacity,
            edge_capacity=storage.edge_capacity,
        )
        sidecar.initialize_rows(np.asarray([0, 1, 2, 3], dtype=np.int32), storage)
        sidecar.mutate_birth_rows(
            np.asarray(order, dtype=np.int32), run_seed=73, tick=11,
            entity_ids=storage.owner_entity_id, subject_ids=storage.owner_subject_id,
        )
        return (
            sidecar.link_neighbor_a.copy(), sidecar.link_neighbor_b.copy(), sidecar.organization_ref.copy(),
            sidecar.linkage_accounting.snapshot_state(), sidecar.ownership_accounting.snapshot_state(),
        )

    forward = run([2, 3])
    reverse = run([3, 2])
    for left, right in zip(forward[:3], reverse[:3], strict=True):
        assert np.array_equal(left, right)
    assert forward[3:] == reverse[3:]

    ownership_only_cfg = replace(
        cfg,
        genome_organization=replace(cfg.genome_organization, linkage=SubjectVMGenomeOrganizationPlaneConfig()),
    )
    ownership_only = SubjectVMGenomeOrganization(
        ownership_only_cfg.genome_organization,
        entity_capacity=storage.entity_capacity,
        node_capacity=storage.node_capacity,
        edge_capacity=storage.edge_capacity,
    )
    ownership_only.initialize_rows(np.asarray([0, 1, 2, 3], dtype=np.int32), storage)
    ownership_only.mutate_birth_rows(
        np.asarray([2], dtype=np.int32), run_seed=73, tick=11,
        entity_ids=storage.owner_entity_id, subject_ids=storage.owner_subject_id,
    )
    assert ownership_only.linkage_accounting.draw_count == 0
    assert ownership_only.ownership_accounting.draw_count == 3


def test_compaction_and_inactive_row_validation_preserve_single_authority() -> None:
    cfg = _cfg()
    storage = _storage(cfg)
    sidecar = SubjectVMGenomeOrganization(
        cfg.genome_organization,
        entity_capacity=storage.entity_capacity,
        node_capacity=storage.node_capacity,
        edge_capacity=storage.edge_capacity,
    )
    sidecar.initialize_rows(np.asarray([0, 1], dtype=np.int32), storage)
    sidecar.organization_ref[1, 1] = np.uint32(1)
    sidecar.rebuild_plans(np.asarray([1], dtype=np.int32), storage)

    storage.move_rows(np.asarray([1], dtype=np.int32), np.asarray([2], dtype=np.int32))
    sidecar.move_rows(np.asarray([1], dtype=np.int32), np.asarray([2], dtype=np.int32), storage)
    sidecar.validate_against_storage(storage)
    assert int(sidecar.organization_ref[2, 1]) == 1
    assert not np.any(sidecar.organization_ref[1])

    sidecar.organization_ref[3, 0] = np.uint32(1)
    with pytest.raises(ValueError, match="inactive"):
        sidecar.validate_against_storage(storage)


def _assert_nested_exact(left, right) -> None:
    if is_dataclass(left):
        assert is_dataclass(right) and type(left) is type(right)
        for field in fields(left):
            _assert_nested_exact(getattr(left, field.name), getattr(right, field.name))
        return
    if isinstance(left, np.ndarray):
        assert isinstance(right, np.ndarray)
        assert left.dtype == right.dtype
        np.testing.assert_array_equal(left, right)
        return
    if isinstance(left, dict):
        assert isinstance(right, dict)
        assert set(left) == set(right)
        for key in left:
            _assert_nested_exact(left[key], right[key])
        return
    if isinstance(left, (list, tuple)):
        assert type(left) is type(right)
        assert len(left) == len(right)
        for a, b in zip(left, right, strict=True):
            _assert_nested_exact(a, b)
        return
    assert left == right


def test_runtime_checkpoint_clone_and_legacy_feature_gate_are_exact() -> None:
    from se.subject_vm.runtime import RUNTIME_SCHEMA, RUNTIME_SCHEMA_V27, SubjectVMRuntime

    cfg = _cfg()
    entity_ids = np.asarray([11, 22, 33], dtype=np.uint64)
    subject_ids = np.asarray([111, 222, 333], dtype=np.uint64)
    alive = np.asarray([True, True, False])
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=3,
        active_rows=np.asarray([0, 1], dtype=np.int32),
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    assert runtime.genome_organization is not None
    runtime.storage.node_expressed[0, :2] = True
    runtime.genome_organization.organization_ref[0, 1] = np.uint32(1)
    runtime.genome_organization.rebuild_plans(np.asarray([0, 1], dtype=np.int32), runtime.storage)

    payload = runtime.snapshot_state()
    assert payload is not None and payload["schema"] == RUNTIME_SCHEMA
    assert "genome_organization" in payload
    assert "manifest" not in payload["genome_organization"]
    restored = SubjectVMRuntime.restore(
        cfg,
        entity_capacity=3,
        payload=payload,
        alive=alive,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    cloned = runtime.clone()
    _assert_nested_exact(
        runtime.genome_organization.snapshot_state(),
        restored.genome_organization.snapshot_state(),
    )
    _assert_nested_exact(
        runtime.genome_organization.snapshot_state(),
        cloned.genome_organization.snapshot_state(),
    )
    assert restored.genome_organization.plan_for_row(0).components == ((1, 2),)

    base_cfg = unified_subject_vm_capability_config()
    base = SubjectVMRuntime.initialize(
        base_cfg,
        entity_capacity=3,
        active_rows=np.asarray([0, 1], dtype=np.int32),
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    legacy = base.snapshot_state()
    assert legacy is not None and "genome_organization" not in legacy
    legacy["schema"] = RUNTIME_SCHEMA_V27
    compat = SubjectVMRuntime.restore(
        base_cfg,
        entity_capacity=3,
        payload=legacy,
        alive=alive,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    assert compat.genome_organization is None
    with pytest.raises(ValueError, match="requires a checkpoint carrying hereditary relation state"):
        SubjectVMRuntime.restore(
            cfg,
            entity_capacity=3,
            payload=legacy,
            alive=alive,
            entity_ids=entity_ids,
            subject_ids=subject_ids,
        )


def test_runtime_single_birth_relation_mutation_and_lifecycle_rows() -> None:
    from se.subject_vm.runtime import SubjectVMRuntime

    cfg = _cfg(mutation=True)
    entity_ids = np.asarray([11, 22, 33, 44], dtype=np.uint64)
    subject_ids = np.asarray([111, 222, 333, 444], dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=4,
        active_rows=np.asarray([0, 1], dtype=np.int32),
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    runtime.storage.node_expressed[0, :2] = True
    runtime.genome_organization.rebuild_plans(np.asarray([0, 1], dtype=np.int32), runtime.storage)
    runtime.inherit_births(
        np.asarray([0], dtype=np.int32),
        np.asarray([2], dtype=np.int32),
        entity_ids,
        subject_ids,
        run_seed=7,
        tick=9,
    )
    assert runtime.storage.occupied[2]
    assert runtime.genome_organization.plan_for_row(2) is not None
    assert runtime.genome_organization.linkage_accounting.draw_count == 4
    assert runtime.genome_organization.ownership_accounting.draw_count == 3

    runtime.release_deaths(np.asarray([2], dtype=np.int32), entity_ids, subject_ids)
    assert not runtime.storage.occupied[2]
    assert not np.any(runtime.genome_organization.link_neighbor_a[2])
    assert not np.any(runtime.genome_organization.organization_ref[2])

    # Move parent row 1 to a fresh destination and keep relation/plan ownership aligned.
    runtime.compact_rows(np.asarray([1], dtype=np.int32), np.asarray([3], dtype=np.int32))
    runtime.genome_organization.validate_against_storage(runtime.storage)
    assert runtime.genome_organization.plan_for_row(3) is not None


def test_runtime_two_parent_linkage_changes_real_structural_origin_without_second_kernel() -> None:
    from se.evolution.recombination import FIXED_LOCUS_RECOMBINATION_SCHEMA, FixedLocusRecombinationConfig
    from se.subject_vm.recombination import subject_vm_fixed_locus_origin_masks
    from se.subject_vm.runtime import SubjectVMRuntime

    cfg = _cfg(mutation=False)
    entity_ids = np.asarray([101, 202, 303], dtype=np.uint64)
    subject_ids = np.asarray([1001, 2002, 3003], dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=3,
        active_rows=np.asarray([0, 1], dtype=np.int32),
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    parentage = canonicalize_two_parentage(
        parent_a_entity_id=101, parent_a_subject_id=1001,
        parent_b_entity_id=202, parent_b_subject_id=2002,
    )
    rcfg = FixedLocusRecombinationConfig(schema=FIXED_LOCUS_RECOMBINATION_SCHEMA, enabled=True)
    base_node, _ = subject_vm_fixed_locus_origin_masks(
        cfg=rcfg, parentage=parentage, run_seed=77,
        child_entity_id=303, child_subject_id=3003,
        node_count=runtime.storage.node_capacity, edge_count=runtime.storage.edge_capacity,
    )
    zero_nodes = np.flatnonzero(base_node == 0)
    one_nodes = np.flatnonzero(base_node == 1)
    assert zero_nodes.size and one_nodes.size
    a = int(zero_nodes[0]); b = int(one_nodes[0])
    code_a = runtime.genome_organization.gene_code_for_node(a)
    code_b = runtime.genome_organization.gene_code_for_node(b)
    runtime.genome_organization._write_bonds(0, {(min(code_a, code_b), max(code_a, code_b))})
    runtime.genome_organization._write_bonds(1, {(min(code_a, code_b), max(code_a, code_b))})
    runtime.storage.node_bias[0, [a, b]] = np.asarray([0.75, 0.8], dtype=np.float32)
    runtime.storage.node_bias[1, [a, b]] = np.asarray([-0.75, -0.8], dtype=np.float32)

    runtime.inherit_recombined_births(
        np.asarray([0], dtype=np.int32),
        np.asarray([1], dtype=np.int32),
        np.asarray([2], dtype=np.int32),
        entity_ids,
        subject_ids,
        run_seed=77,
        tick=5,
    )
    anchor_origin = int(base_node[min(a, b)])
    expected_parent = 0 if anchor_origin == 0 else 1
    expected = runtime.storage.node_bias[expected_parent, [a, b]]
    np.testing.assert_array_equal(runtime.storage.node_bias[2, [a, b]], expected)
    assert (min(code_a, code_b), max(code_a, code_b)) in runtime.genome_organization._bonds(2)


def test_runtime_two_parent_sidecar_failure_does_not_publish_child() -> None:
    from se.subject_vm.runtime import SubjectVMRuntime

    cfg = _cfg(mutation=False)
    entity_ids = np.asarray([101, 202, 303], dtype=np.uint64)
    subject_ids = np.asarray([1001, 2002, 3003], dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=3,
        active_rows=np.asarray([0, 1], dtype=np.int32),
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    runtime.genome_organization.organization_ref[0, 0] = np.uint32(runtime.genome_organization.gene_count + 1)
    with pytest.raises(ValueError, match="outside GeneRef universe"):
        runtime.inherit_recombined_births(
            np.asarray([0], dtype=np.int32),
            np.asarray([1], dtype=np.int32),
            np.asarray([2], dtype=np.int32),
            entity_ids,
            subject_ids,
            run_seed=77,
            tick=5,
        )
    assert not runtime.storage.occupied[2]
    assert not np.any(runtime.genome_organization.organization_ref[2])
    runtime.genome_organization.organization_ref[0, 0] = np.uint32(0)
    runtime.genome_organization.rebuild_plans(np.asarray([0, 1], dtype=np.int32), runtime.storage)


def test_real_execute_activation_owner_plan_is_byte_exact_to_dense_path() -> None:
    from se.subject_vm.activation import execute_activation
    from se.subject_vm.storage import ACTIVATION_PHASE_MASK

    cfg = _cfg(mutation=False)
    dense = SubjectVMStorage(cfg, 1)
    dense.initialize_rows(
        np.asarray([0], dtype=np.int32),
        np.asarray([101], dtype=np.uint64),
        np.asarray([1001], dtype=np.uint64),
    )
    dense.node_expressed[0, :2] = True
    dense.node_operator_id[0, :2] = np.uint16(0)
    dense.node_activation_period[0, :2] = np.uint16(1)
    dense.node_activation_phase[0, :2] = np.asarray([0, 1], dtype=np.uint16)
    dense.node_bias[0, :2] = np.asarray([0.2, -0.1], dtype=np.float32)
    dense.node_input_port[0, 0] = np.int16(0)
    dense.node_input_gate[0, 0] = np.float32(0.5)
    dense.node_output_port[0, 1] = np.int16(0)
    dense.node_output_gate[0, 1] = np.float32(0.75)
    dense.node_trace_port[0, 0] = np.int16(0)
    dense.node_trace_gate[0, 0] = np.float32(0.25)
    dense.edge_expressed[0, 0] = True
    dense.edge_source[0, 0] = np.int32(0)
    dense.edge_target[0, 0] = np.int32(1)
    dense.edge_forward_gate[0, 0] = np.float32(0.4)
    dense.edge_delay[0, 0] = np.uint16(0)
    dense.edge_bandwidth[0, 0] = np.float32(64.0)
    dense.edge_phase_mask[0, 0] = ACTIVATION_PHASE_MASK
    dense.validate_internal()

    owner_storage = dense.clone()
    sidecar = SubjectVMGenomeOrganization(
        cfg.genome_organization,
        entity_capacity=1,
        node_capacity=dense.node_capacity,
        edge_capacity=dense.edge_capacity,
    )
    sidecar.organization_ref[0, 1] = np.uint32(1)
    sidecar.organization_ref[0, sidecar.gene_code_for_edge(0) - 1] = np.uint32(2)
    sidecar.rebuild_plans(np.asarray([0], dtype=np.int32), owner_storage)
    sidecar.validate_against_storage(owner_storage)

    inputs = np.zeros((1, subject_vm_input_port_width(cfg.activation)), dtype=np.float32)
    inputs[0, 0] = np.float32(0.6)
    dense_result = execute_activation(
        dense, rows=np.asarray([0], dtype=np.int32), input_values=inputs,
        tick=0, output_width=8, contribution_trace_rows=np.asarray([0], dtype=np.int32),
    )
    owner_result = execute_activation(
        owner_storage, rows=np.asarray([0], dtype=np.int32), input_values=inputs,
        tick=0, output_width=8, contribution_trace_rows=np.asarray([0], dtype=np.int32),
        ownership_plan_by_row={0: sidecar.plan_for_row(0)},
    )
    _assert_nested_exact(dense.snapshot_state(), owner_storage.snapshot_state())
    _assert_nested_exact(dense_result.action_potentials, owner_result.action_potentials)
    _assert_nested_exact(dense_result.usage, owner_result.usage)
    _assert_nested_exact(dense_result.contribution_trace, owner_result.contribution_trace)
    _assert_nested_exact(dense_result.thought_tokens, owner_result.thought_tokens)
    _assert_nested_exact(dense_result.policy_causal_trace, owner_result.policy_causal_trace)


def test_single_parent_missing_relation_mutation_identity_fails_before_child_publish() -> None:
    from se.subject_vm.runtime import SubjectVMRuntime

    cfg = _cfg(mutation=True)
    entity_ids = np.asarray([11, 22], dtype=np.uint64)
    subject_ids = np.asarray([111, 222], dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=2,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    before = runtime.storage.snapshot_state()
    with pytest.raises(ValueError, match="requires birth run_seed and tick"):
        runtime.inherit_births(
            np.asarray([0], dtype=np.int32),
            np.asarray([1], dtype=np.int32),
            entity_ids,
            subject_ids,
        )
    assert not runtime.storage.occupied[1]
    assert not np.any(runtime.genome_organization.organization_ref[1])
    _assert_nested_exact(before, runtime.storage.snapshot_state())


def test_production_linkage_invalid_proposal_is_one_noop_without_retry_draws() -> None:
    cfg = _cfg(mutation=False)
    storage = _storage(cfg)
    sidecar = SubjectVMGenomeOrganization(
        cfg.genome_organization,
        entity_capacity=storage.entity_capacity,
        node_capacity=storage.node_capacity,
        edge_capacity=storage.edge_capacity,
    )
    sidecar.initialize_rows(np.asarray([0, 1], dtype=np.int32), storage)
    before = sidecar.linkage_accounting.draw_count
    sidecar._apply_linkage_proposal(0, ("FORM", 1, 1, None))
    assert sidecar.linkage_accounting.draw_count == before
    assert sidecar.linkage_accounting.applied == 0
    assert sidecar.linkage_accounting.no_op == {"SELF_FORM": 1}
    assert not sidecar._bonds(0)


def test_production_relation_enable_planes_have_independent_exact_outputs() -> None:
    storage_cfg = _cfg(mutation=False)
    storage = _storage(storage_cfg)
    storage.initialize_rows(
        np.asarray([2], dtype=np.int32),
        np.asarray([303], dtype=np.uint64),
        np.asarray([3003], dtype=np.uint64),
    )
    storage.node_expressed[2, :2] = True

    def run(linkage: bool, ownership: bool):
        cfg = _cfg(linkage=linkage, ownership=ownership, mutation=True)
        sidecar = SubjectVMGenomeOrganization(
            cfg.genome_organization,
            entity_capacity=storage.entity_capacity,
            node_capacity=storage.node_capacity,
            edge_capacity=storage.edge_capacity,
        )
        sidecar.initialize_rows(np.asarray([0, 1, 2], dtype=np.int32), storage)
        sidecar.mutate_birth_rows(
            np.asarray([2], dtype=np.int32), run_seed=73, tick=11,
            entity_ids=storage.owner_entity_id, subject_ids=storage.owner_subject_id,
        )
        return (
            sidecar.link_neighbor_a[2].copy(), sidecar.link_neighbor_b[2].copy(),
            sidecar.organization_ref[2].copy(),
            sidecar.linkage_accounting.snapshot_state(),
            sidecar.ownership_accounting.snapshot_state(),
        )

    l0o1 = run(False, True)
    l1o0 = run(True, False)
    l1o1 = run(True, True)
    np.testing.assert_array_equal(l1o0[0], l1o1[0])
    np.testing.assert_array_equal(l1o0[1], l1o1[1])
    np.testing.assert_array_equal(l0o1[2], l1o1[2])
    assert l0o1[3]["draw_count"] == 0 and l0o1[4]["draw_count"] == 3
    assert l1o0[3]["draw_count"] == 4 and l1o0[4]["draw_count"] == 0
    assert l1o1[3]["draw_count"] == 4 and l1o1[4]["draw_count"] == 3


def test_runtime_diagnostics_exposes_read_only_organization_identity_not_manifest_payload() -> None:
    from se.subject_vm.runtime import SubjectVMRuntime

    cfg = _cfg()
    entity_ids = np.asarray([11], dtype=np.uint64)
    subject_ids = np.asarray([111], dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=1,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    runtime.storage.node_expressed[0, :2] = True
    runtime.genome_organization.organization_ref[0, 1] = np.uint32(1)
    runtime.genome_organization.rebuild_plans(np.asarray([0], dtype=np.int32), runtime.storage)
    diag = runtime.diagnostics()["genome_organization"]
    assert diag["active_row_count"] == 1
    assert diag["owner_component_count"] == 1
    assert diag["derived_manifest_checkpointed"] is False
    assert diag["dense_owner_handle_cross_generation_identity"] is False
    snapshot = runtime.snapshot_state()["genome_organization"]
    assert "components" not in snapshot and "owner_component_count" not in snapshot


def test_enabled_empty_genome_organization_is_exact_historical_two_parent_graph_parity() -> None:
    from se.subject_vm.runtime import SubjectVMRuntime

    enabled_cfg = _cfg(linkage=True, ownership=True, mutation=False)
    disabled_cfg = unified_subject_vm_capability_config()
    entity_ids = np.asarray([101, 202, 303], dtype=np.uint64)
    subject_ids = np.asarray([1001, 2002, 3003], dtype=np.uint64)

    enabled = SubjectVMRuntime.initialize(
        enabled_cfg, entity_capacity=3, active_rows=np.asarray([0, 1], dtype=np.int32),
        entity_ids=entity_ids, subject_ids=subject_ids,
    )
    disabled = SubjectVMRuntime.initialize(
        disabled_cfg, entity_capacity=3, active_rows=np.asarray([0, 1], dtype=np.int32),
        entity_ids=entity_ids, subject_ids=subject_ids,
    )
    # Give the two parent rows nontrivial but identical-across-runtimes structural alleles.
    for runtime in (enabled, disabled):
        runtime.storage.node_expressed[0, :3] = True
        runtime.storage.node_expressed[1, :3] = True
        runtime.storage.node_bias[0, :3] = np.asarray([0.2, 0.4, 0.6], dtype=np.float32)
        runtime.storage.node_bias[1, :3] = np.asarray([-0.2, -0.4, -0.6], dtype=np.float32)
        runtime.storage.node_retention[0, :3] = np.asarray([0.1, 0.2, 0.3], dtype=np.float32)
        runtime.storage.node_retention[1, :3] = np.asarray([0.7, 0.8, 0.9], dtype=np.float32)
    enabled.genome_organization.rebuild_plans(np.asarray([0, 1], dtype=np.int32), enabled.storage)

    kwargs = dict(
        parent_a_rows=np.asarray([0], dtype=np.int32),
        parent_b_rows=np.asarray([1], dtype=np.int32),
        child_rows=np.asarray([2], dtype=np.int32),
        entity_ids=entity_ids,
        subject_ids=subject_ids,
        run_seed=91,
        tick=7,
    )
    enabled.inherit_recombined_births(**kwargs)
    disabled.inherit_recombined_births(**kwargs)
    for name in enabled.storage.structural_array_names():
        np.testing.assert_array_equal(
            getattr(enabled.storage, name)[2], getattr(disabled.storage, name)[2]
        )
    assert not enabled.genome_organization._bonds(2)
    assert not np.any(enabled.genome_organization.organization_ref[2])
