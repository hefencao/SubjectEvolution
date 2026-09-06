from __future__ import annotations

from dataclasses import asdict, replace
from types import SimpleNamespace

import numpy as np
import pytest

import se.runtime.subject_vm_activation as activation_adapter
from se.cfg import load_config, validate_config
from se.experiments import subject_vm_prediction_query_emission as qe0
from se.policy import Action
from se.subject_vm import (
    ENTITY_REFERENCE_FEATURE_NAMES,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_BASE_INPUT_PORT_WIDTH,
    SUBJECT_VM_COGNITION_OPERATION_SCHEMA,
    SUBJECT_VM_COGNITIVE_MICROSTEP_ORDERED_BUDGET_SCHEMA,
    SUBJECT_VM_ENTITY_RELATION_WORKING_SET_INPUT_PORT_SCHEMA,
    SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH,
    SUBJECT_VM_ENTITY_REFERENCE_FEATURE_WIDTH,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_OPERATION_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMCognitionOperationBatch,
    SubjectVMCognitiveMicrostepConfig,
    SubjectVMEntityRelationWorkingSetAccounting,
    SubjectVMEntityRelationWorkingSetOwner,
    SubjectVMRecallRequestEmissionConfig,
    SubjectVMRuntime,
    bind_operation_references,
    build_objective_input_ports,
    load_subject_vm_config,
    subject_vm_input_port_names,
    subject_vm_input_port_width,
    strip_disabled_subject_vm_section,
    validate_subject_vm_config,
)


def _r2_config(*, max_microsteps: int = 2):
    base = qe0._config(qe0.Parameters())
    activation = SubjectVMActivationConfig(
        schema=SUBJECT_VM_ACTIVATION_SCHEMA,
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_WORKING_SET_INPUT_PORT_SCHEMA,
        output_port_schema=SUBJECT_VM_OUTPUT_PORT_SCHEMA,
        activation_clip=16.0,
        output_clip=16.0,
        entity_reference_capacity=3,
        relation_reference_capacity=1,
        reference_retention_ticks=4,
        entity_reference_token_ports=(0, 1, 2),
        relation_reference_token_ports=(3,),
    )
    emission = SubjectVMRecallRequestEmissionConfig(
        schema=SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_OPERATION_SCHEMA,
        enabled=True,
        request_token_port=-1,
        request_threshold=0.0,
        query_token_ports=(4,),
    )
    microstep = SubjectVMCognitiveMicrostepConfig(
        schema=SUBJECT_VM_COGNITIVE_MICROSTEP_ORDERED_BUDGET_SCHEMA,
        enabled=True,
        max_microsteps=max_microsteps,
        exclude_previous_recalled_event=True,
    )
    result = replace(
        base,
        activation=activation,
        thought_event=replace(
            base.thought_event,
            recall=replace(
                base.thought_event.recall,
                request_emission=emission,
                cognitive_microstep=microstep,
            ),
        ),
    )
    validate_subject_vm_config(result)
    return result


def _world() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    return (
        np.asarray([True, True, True, False], dtype=bool),
        np.asarray([101, 201, 301, 0], dtype=np.uint64),
        np.asarray([1101, 1201, 1301, 0], dtype=np.uint64),
    )


def _populated_owner() -> tuple[
    SubjectVMEntityRelationWorkingSetOwner,
    object,
]:
    alive, entity_ids, subject_ids = _world()
    owner = SubjectVMEntityRelationWorkingSetOwner(
        entity_capacity=4,
        relation_capacity=2,
        retention_ticks=3,
        row_capacity=4,
    )
    owner.initialize_rows(
        np.asarray([0], dtype=np.int32),
        entity_ids[:1],
        subject_ids[:1],
    )
    view = owner.refresh_observations(
        rows=np.asarray([0], dtype=np.int32),
        owner_entity_ids=entity_ids[:1],
        owner_subject_ids=subject_ids[:1],
        owner_energy_ratio=np.asarray([0.4], dtype=np.float32),
        observed_entity_ids=np.asarray([[201, 201, 301]], dtype=np.uint64),
        observed_energy_ratio=np.asarray([[0.25, 0.75, 0.8]], dtype=np.float32),
        observed_mask=np.asarray([[True, True, True]], dtype=bool),
        alive=alive,
        world_entity_ids=entity_ids,
        world_subject_ids=subject_ids,
        tick=5,
    )
    owner.record_relation_references(
        rows=np.asarray([0], dtype=np.int32),
        event_ids=np.asarray([9001], dtype=np.uint64),
        event_ticks=np.asarray([4], dtype=np.int64),
        source_entity_ids=np.asarray([201], dtype=np.uint64),
        target_entity_ids=np.asarray([301], dtype=np.uint64),
        present=np.asarray([True], dtype=bool),
        tick=5,
    )
    return owner, owner.view(np.asarray([0], dtype=np.int32), tick=5)


def test_r2_config_is_default_off_versioned_and_separate_from_legacy() -> None:
    cfg = _r2_config()
    assert load_subject_vm_config(asdict(cfg)) == cfg
    assert subject_vm_input_port_width(cfg.activation) == 42
    names = subject_vm_input_port_names(cfg.activation)
    assert len(names) == 42
    assert names[:SUBJECT_VM_BASE_INPUT_PORT_WIDTH] == subject_vm_input_port_names(
        qe0._config(qe0.Parameters()).activation
    )
    assert "entity-reference-1-energy-ratio" in names
    assert "relation-reference-0-source-slot-2" in names

    base = qe0._config(qe0.Parameters())
    legacy_payload = {"subject_vm": asdict(base)}
    strip_disabled_subject_vm_section(legacy_payload)
    assert (
        "entity_reference_capacity"
        not in legacy_payload["subject_vm"]["activation"]
    )
    r2_payload = {"subject_vm": asdict(cfg)}
    strip_disabled_subject_vm_section(r2_payload)
    assert r2_payload["subject_vm"]["activation"]["entity_reference_capacity"] == 3
    with pytest.raises(
        ValueError, match="legacy subject_vm input ports require disabled"
    ):
        validate_subject_vm_config(
            replace(
                base,
                activation=replace(
                    base.activation,
                    entity_reference_capacity=3,
                ),
            )
        )
    with pytest.raises(ValueError, match="requires ordered cognition"):
        validate_subject_vm_config(
            replace(base, activation=cfg.activation)
        )


def test_working_set_exposes_neutral_facts_without_float_stable_ids() -> None:
    owner, raw_view = _populated_owner()
    view = raw_view.normalized()
    assert len(ENTITY_REFERENCE_FEATURE_NAMES) == SUBJECT_VM_ENTITY_REFERENCE_FEATURE_WIDTH
    assert view.entity_ids.tolist() == [[101, 201, 301, 0]]
    # Duplicate partner observations are deduplicated without creating a new slot.
    assert view.entity_energy_ratio[0, 1] == pytest.approx(0.25)
    assert view.entity_energy_ratio[0, 2] == pytest.approx(0.8)

    neural = view.neural_input_values()
    assert neural.dtype == np.float32
    assert neural.shape == (1, 4 * 6 + 2 * (2 + 2 * 4))
    assert float(np.max(np.abs(neural))) <= 1.0
    assert not np.any(np.isin(neural, view.entity_ids[view.entity_ids != 0]))

    entity_features = neural[:, : 4 * 6].reshape(1, 4, 6)
    assert entity_features[0, 1].tolist() == pytest.approx(
        [1.0, 1.0, 1.0, 0.25, 0.0, 0.0]
    )
    relation_features = neural[:, 4 * 6 :].reshape(1, 2, 10)
    source_slot = int(view.relation_source_slots[0, 0])
    target_slot = int(view.relation_target_slots[0, 0])
    assert relation_features[0, 0, 0] == 1.0
    assert relation_features[0, 0, 2 + source_slot] == 1.0
    assert relation_features[0, 0, 2 + 4 + target_slot] == 1.0
    assert owner.diagnostics()["stable_ids_in_neural_features"] is False
    assert owner.diagnostics()["adapter_candidate_ranking"] is False


def test_recalled_identity_and_relation_retain_b_without_inventing_energy_fact() -> None:
    cfg = _r2_config()
    alive, entity_ids, subject_ids = _world()
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=4,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    rows = np.asarray([0], dtype=np.int32)
    runtime.refresh_entity_relation_working_set(
        rows=rows,
        owner_entity_ids=entity_ids[:1],
        owner_subject_ids=subject_ids[:1],
        owner_energy_ratio=np.asarray([0.4], dtype=np.float32),
        observed_entity_ids=np.asarray([[201]], dtype=np.uint64),
        observed_energy_ratio=np.asarray([[0.25]], dtype=np.float32),
        observed_mask=np.asarray([[True]], dtype=bool),
        alive=alive,
        world_entity_ids=entity_ids,
        world_subject_ids=subject_ids,
        tick=5,
    )
    # A recalled A--B provenance may make B addressable even though B is not
    # one of this tick's sampled partners.  Identity alone is not an energy fact.
    runtime.record_entity_references(
        rows=rows,
        entity_ids=np.asarray([301], dtype=np.uint64),
        subject_ids=np.asarray([1301], dtype=np.uint64),
        present=np.asarray([True], dtype=bool),
        alive=alive,
        world_entity_ids=entity_ids,
        world_subject_ids=subject_ids,
        tick=5,
    )
    runtime.record_relation_references(
        rows=rows,
        event_ids=np.asarray([9001], dtype=np.uint64),
        event_ticks=np.asarray([4], dtype=np.int64),
        source_entity_ids=np.asarray([201], dtype=np.uint64),
        target_entity_ids=np.asarray([301], dtype=np.uint64),
        present=np.asarray([True], dtype=bool),
        tick=5,
    )
    owner = runtime.entity_relation_working_set_owner
    assert owner is not None
    view = owner.view(rows, tick=5)
    a_slot = int(np.flatnonzero(view.entity_ids[0] == np.uint64(201))[0])
    b_slot = int(np.flatnonzero(view.entity_ids[0] == np.uint64(301))[0])
    assert view.entity_observed[0, a_slot]
    assert view.entity_fact_present[0, a_slot]
    assert not view.entity_observed[0, b_slot]
    assert not view.entity_fact_present[0, b_slot]
    assert view.entity_energy_ratio[0, b_slot] == 0.0
    assert view.relation_source_slots.tolist() == [[a_slot]]
    assert view.relation_target_slots.tolist() == [[b_slot]]

    # With one current partner sample, capacity three leaves one bounded slot
    # for the recalled entity and preserves it across the next world view.
    retained = runtime.refresh_entity_relation_working_set(
        rows=rows,
        owner_entity_ids=entity_ids[:1],
        owner_subject_ids=subject_ids[:1],
        owner_energy_ratio=np.asarray([0.4], dtype=np.float32),
        observed_entity_ids=np.asarray([[201]], dtype=np.uint64),
        observed_energy_ratio=np.asarray([[0.2]], dtype=np.float32),
        observed_mask=np.asarray([[True]], dtype=bool),
        alive=alive,
        world_entity_ids=entity_ids,
        world_subject_ids=subject_ids,
        tick=6,
    )
    assert retained.entity_ids[0, b_slot] == np.uint64(301)
    assert not retained.entity_observed[0, b_slot]
    assert not retained.entity_fact_present[0, b_slot]
    assert retained.relation_target_slots.tolist() == [[b_slot]]


def test_candidate_target_persistence_is_identity_only_and_survives_refresh() -> None:
    alive, entity_ids, subject_ids = _world()
    owner = SubjectVMEntityRelationWorkingSetOwner(
        entity_capacity=3,
        relation_capacity=1,
        retention_ticks=3,
        row_capacity=4,
    )
    rows = np.asarray([0], dtype=np.int32)
    owner.initialize_rows(rows, entity_ids[:1], subject_ids[:1])
    owner.refresh_observations(
        rows=rows,
        owner_entity_ids=entity_ids[:1],
        owner_subject_ids=subject_ids[:1],
        owner_energy_ratio=np.asarray([0.4], dtype=np.float32),
        observed_entity_ids=np.zeros((1, 2), dtype=np.uint64),
        observed_energy_ratio=np.zeros((1, 2), dtype=np.float32),
        observed_mask=np.zeros((1, 2), dtype=bool),
        alive=alive,
        world_entity_ids=entity_ids,
        world_subject_ids=subject_ids,
        tick=4,
    )

    owner.record_candidate_references(
        rows=rows,
        target_entity_ids=np.asarray([301], dtype=np.uint64),
        target_subject_ids=np.asarray([1301], dtype=np.uint64),
        present=np.asarray([True], dtype=bool),
        alive=alive,
        world_entity_ids=entity_ids,
        world_subject_ids=subject_ids,
        tick=5,
    )
    view = owner.view(rows, tick=5).normalized()
    target_slot = int(np.flatnonzero(view.entity_ids[0] == np.uint64(301))[0])
    assert not bool(view.entity_observed[0, target_slot])
    assert not bool(view.entity_fact_present[0, target_slot])
    assert view.entity_energy_ratio[0, target_slot] == 0.0
    assert owner.accounting.candidate_reference_writes == 1

    # A normal next-tick observation refresh keeps the candidate address but
    # does not promote it to a current observation or fabricate an energy fact.
    refreshed = owner.refresh_observations(
        rows=rows,
        owner_entity_ids=entity_ids[:1],
        owner_subject_ids=subject_ids[:1],
        owner_energy_ratio=np.asarray([0.4], dtype=np.float32),
        observed_entity_ids=np.asarray([[201]], dtype=np.uint64),
        observed_energy_ratio=np.asarray([[0.25]], dtype=np.float32),
        observed_mask=np.asarray([[True]], dtype=bool),
        alive=alive,
        world_entity_ids=entity_ids,
        world_subject_ids=subject_ids,
        tick=6,
    ).normalized()
    retained_slot = int(np.flatnonzero(refreshed.entity_ids[0] == np.uint64(301))[0])
    assert retained_slot == target_slot
    assert not bool(refreshed.entity_observed[0, retained_slot])
    assert not bool(refreshed.entity_fact_present[0, retained_slot])
    assert refreshed.entity_energy_ratio[0, retained_slot] == 0.0


def test_candidate_target_lifecycle_fail_closed_and_eviction_clears_links() -> None:
    alive, entity_ids, subject_ids = _world()
    rows = np.asarray([0], dtype=np.int32)

    def initialized(*, entity_capacity: int = 3) -> SubjectVMEntityRelationWorkingSetOwner:
        result = SubjectVMEntityRelationWorkingSetOwner(
            entity_capacity=entity_capacity,
            relation_capacity=1,
            retention_ticks=3,
            row_capacity=4,
        )
        result.initialize_rows(rows, entity_ids[:1], subject_ids[:1])
        result.refresh_observations(
            rows=rows,
            owner_entity_ids=entity_ids[:1],
            owner_subject_ids=subject_ids[:1],
            owner_energy_ratio=np.asarray([0.4], dtype=np.float32),
            observed_entity_ids=np.zeros((1, 2), dtype=np.uint64),
            observed_energy_ratio=np.zeros((1, 2), dtype=np.float32),
            observed_mask=np.zeros((1, 2), dtype=bool),
            alive=alive,
            world_entity_ids=entity_ids,
            world_subject_ids=subject_ids,
            tick=4,
        )
        return result

    # Dead, unknown and remapped identities are dropped and never rebound.
    owner = initialized()
    for target_id, target_subject, world_alive, world_subjects in (
        (301, 1301, np.asarray([True, True, False, False], dtype=bool), subject_ids),
        (999, 1999, alive, subject_ids),
        (201, 1201, alive, np.asarray([1101, 9999, 1301, 0], dtype=np.uint64)),
    ):
        owner.record_candidate_references(
            rows=rows,
            target_entity_ids=np.asarray([target_id], dtype=np.uint64),
            target_subject_ids=np.asarray([target_subject], dtype=np.uint64),
            present=np.asarray([True], dtype=bool),
            alive=world_alive,
            world_entity_ids=entity_ids,
            world_subject_ids=world_subjects,
            tick=5,
        )
    assert owner.view(rows, tick=5).entity_ids.tolist() == [[101, 0, 0]]
    assert owner.accounting.candidate_reference_drops == 3

    # A self-target is valid input but is not an external addressable slot.
    owner.record_candidate_references(
        rows=rows,
        target_entity_ids=np.asarray([101], dtype=np.uint64),
        target_subject_ids=np.asarray([1101], dtype=np.uint64),
        present=np.asarray([True], dtype=bool),
        alive=alive,
        world_entity_ids=entity_ids,
        world_subject_ids=subject_ids,
        tick=5,
    )
    assert owner.view(rows, tick=5).entity_ids.tolist() == [[101, 0, 0]]

    # With one external slot, replacing a linked recalled target must clear the
    # relation rather than leave an endpoint pointing at the evicted slot.
    owner = initialized(entity_capacity=2)
    owner.record_entity_references(
        rows=rows,
        entity_ids=np.asarray([201], dtype=np.uint64),
        subject_ids=np.asarray([1201], dtype=np.uint64),
        present=np.asarray([True], dtype=bool),
        alive=alive,
        world_entity_ids=entity_ids,
        world_subject_ids=subject_ids,
        tick=5,
    )
    owner.record_relation_references(
        rows=rows,
        event_ids=np.asarray([9002], dtype=np.uint64),
        event_ticks=np.asarray([5], dtype=np.int64),
        source_entity_ids=np.asarray([101], dtype=np.uint64),
        target_entity_ids=np.asarray([201], dtype=np.uint64),
        present=np.asarray([True], dtype=bool),
        tick=5,
    )
    owner.record_candidate_references(
        rows=rows,
        target_entity_ids=np.asarray([301], dtype=np.uint64),
        target_subject_ids=np.asarray([1301], dtype=np.uint64),
        present=np.asarray([True], dtype=bool),
        alive=alive,
        world_entity_ids=entity_ids,
        world_subject_ids=subject_ids,
        tick=6,
    )
    view = owner.view(rows, tick=6).normalized()
    assert view.entity_ids.tolist() == [[101, 301]]
    assert not np.any(view.relation_event_ids)

    with pytest.raises(ValueError, match="owner is stale"):
        owner.record_candidate_references(
            rows=rows,
            target_entity_ids=np.asarray([301], dtype=np.uint64),
            target_subject_ids=np.asarray([1301], dtype=np.uint64),
            present=np.asarray([True], dtype=bool),
            alive=np.asarray([False, True, True, False], dtype=bool),
            world_entity_ids=entity_ids,
            world_subject_ids=subject_ids,
            tick=7,
        )


def test_global_config_allows_bounded_recall_headroom_and_rejects_shortfall() -> None:
    base = load_config("configs/mvp_small.json")
    cfg = replace(
        base,
        policy=replace(base.policy, partner_samples=1),
        subject_vm=_r2_config(),
    )
    validate_config(cfg)
    with pytest.raises(
        ValueError,
        match=r"entity reference capacity must cover policy\.partner_samples \+ 1",
    ):
        validate_config(
            replace(
                cfg,
                policy=replace(cfg.policy, partner_samples=3),
            )
        )


def test_working_set_lifecycle_clears_stale_remapped_and_linked_relations() -> None:
    owner, _ = _populated_owner()
    clone = owner.clone()
    for name in owner.snapshot_array_names():
        assert np.array_equal(getattr(owner, name), getattr(clone, name))

    alive, entity_ids, subject_ids = _world()
    empty_ids = np.zeros((1, 3), dtype=np.uint64)
    empty_energy = np.zeros((1, 3), dtype=np.float32)
    empty_mask = np.zeros((1, 3), dtype=bool)
    expired = owner.refresh_observations(
        rows=np.asarray([0], dtype=np.int32),
        owner_entity_ids=entity_ids[:1],
        owner_subject_ids=subject_ids[:1],
        owner_energy_ratio=np.asarray([0.4], dtype=np.float32),
        observed_entity_ids=empty_ids,
        observed_energy_ratio=empty_energy,
        observed_mask=empty_mask,
        alive=alive,
        world_entity_ids=entity_ids,
        world_subject_ids=subject_ids,
        tick=8,
    )
    assert expired.entity_ids.tolist() == [[101, 0, 0, 0]]
    assert not np.any(expired.relation_event_ids)
    assert owner.accounting.expired_references == 2

    # Re-observe one entity, then reuse its world row with a different subject.
    owner.refresh_observations(
        rows=np.asarray([0], dtype=np.int32),
        owner_entity_ids=entity_ids[:1],
        owner_subject_ids=subject_ids[:1],
        owner_energy_ratio=np.asarray([0.4], dtype=np.float32),
        observed_entity_ids=np.asarray([[201, 0, 0]], dtype=np.uint64),
        observed_energy_ratio=np.asarray([[0.2, 0.0, 0.0]], dtype=np.float32),
        observed_mask=np.asarray([[True, False, False]], dtype=bool),
        alive=alive,
        world_entity_ids=entity_ids,
        world_subject_ids=subject_ids,
        tick=9,
    )
    remapped_subjects = subject_ids.copy()
    remapped_subjects[1] = np.uint64(2201)
    remapped = owner.refresh_observations(
        rows=np.asarray([0], dtype=np.int32),
        owner_entity_ids=entity_ids[:1],
        owner_subject_ids=subject_ids[:1],
        owner_energy_ratio=np.asarray([0.4], dtype=np.float32),
        observed_entity_ids=empty_ids,
        observed_energy_ratio=empty_energy,
        observed_mask=empty_mask,
        alive=alive,
        world_entity_ids=entity_ids,
        world_subject_ids=remapped_subjects,
        tick=10,
    )
    assert 201 not in remapped.entity_ids[0].tolist()
    assert owner.accounting.dead_or_remapped_references >= 1

    owner.move_rows(
        np.asarray([0], dtype=np.int32), np.asarray([3], dtype=np.int32)
    )
    moved_alive = np.asarray([False, False, False, True], dtype=bool)
    moved_entities = np.asarray([0, 0, 0, 101], dtype=np.uint64)
    moved_subjects = np.asarray([0, 0, 0, 1101], dtype=np.uint64)
    owner.validate_owners(moved_alive, moved_entities, moved_subjects)


def test_operation_references_use_exact_one_structural_emission_and_fail_closed() -> None:
    owner, raw_view = _populated_owner()
    view = raw_view.normalized()
    activation_cfg = SubjectVMActivationConfig(
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_WORKING_SET_INPUT_PORT_SCHEMA,
        entity_reference_capacity=4,
        relation_reference_capacity=2,
        reference_retention_ticks=3,
        entity_reference_token_ports=(0, 1, 2, 3),
        relation_reference_token_ports=(4, 5),
    )
    entity_slot = int(np.flatnonzero(view.entity_ids[0] == np.uint64(301))[0])
    tokens = np.zeros((1, 8), dtype=np.float32)
    tokens[0, activation_cfg.entity_reference_token_ports[entity_slot]] = 1.0
    tokens[0, activation_cfg.relation_reference_token_ports[0]] = 1.0
    mask = np.zeros_like(tokens, dtype=bool)
    mask[:, 7] = True
    operation = SubjectVMCognitionOperationBatch(
        schema=SUBJECT_VM_COGNITION_OPERATION_SCHEMA,
        operation_source="unit-graph-emission",
        tick=5,
        rows=np.asarray([0], dtype=np.int32),
        cognition_ordinals=np.asarray([2], dtype=np.int64),
        emitted=np.asarray([True], dtype=bool),
        operation_tokens=tokens,
        query_coordinate_mask=mask,
    )
    accounting = SubjectVMEntityRelationWorkingSetAccounting()
    bound = bind_operation_references(
        operation,
        view,
        activation_cfg=activation_cfg,
        accounting=accounting,
    )
    assert bound.entity_reference_slots.tolist() == [entity_slot]
    assert bound.entity_reference_entity_ids.tolist() == [301]
    assert bound.relation_reference_event_ids.tolist() == [9001]
    assert bound.relation_source_entity_ids.tolist() == [201]
    assert bound.relation_target_entity_ids.tolist() == [301]
    # Shared Recall consumes only the latent query; structural sidecars do not leak.
    recall = bound.as_recall_request()
    assert not hasattr(recall, "entity_reference_entity_ids")

    ambiguous_tokens = tokens.copy()
    ambiguous_tokens[0, 1] = 1.0
    ambiguous_tokens[0, 5] = 1.0
    ambiguous = bind_operation_references(
        replace(operation, operation_tokens=ambiguous_tokens),
        view,
        activation_cfg=activation_cfg,
        accounting=accounting,
    )
    assert ambiguous.entity_reference_slots.tolist() == [-1]
    assert ambiguous.entity_reference_entity_ids.tolist() == [0]
    assert ambiguous.relation_reference_slots.tolist() == [-1]
    assert ambiguous.relation_reference_event_ids.tolist() == [0]
    assert accounting.ambiguous_entity_operations == 1
    assert accounting.ambiguous_relation_operations == 1
    assert owner.diagnostics()["adapter_candidate_ranking"] is False


def test_entity_permutation_and_availability_reversal_follow_slot_facts() -> None:
    alive, entity_ids, subject_ids = _world()
    activation_cfg = SubjectVMActivationConfig(
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_WORKING_SET_INPUT_PORT_SCHEMA,
        entity_reference_capacity=3,
        relation_reference_capacity=1,
        reference_retention_ticks=3,
        entity_reference_token_ports=(0, 1, 2),
        relation_reference_token_ports=(3,),
    )

    def selected_entity(order: tuple[int, int], energies: tuple[float, float]) -> int:
        owner = SubjectVMEntityRelationWorkingSetOwner(
            entity_capacity=3,
            relation_capacity=1,
            retention_ticks=3,
            row_capacity=4,
        )
        owner.initialize_rows(
            np.asarray([0], dtype=np.int32), entity_ids[:1], subject_ids[:1]
        )
        view = owner.refresh_observations(
            rows=np.asarray([0], dtype=np.int32),
            owner_entity_ids=entity_ids[:1],
            owner_subject_ids=subject_ids[:1],
            owner_energy_ratio=np.asarray([0.2], dtype=np.float32),
            observed_entity_ids=np.asarray([order], dtype=np.uint64),
            observed_energy_ratio=np.asarray([energies], dtype=np.float32),
            observed_mask=np.asarray([[True, True]], dtype=bool),
            alive=alive,
            world_entity_ids=entity_ids,
            world_subject_ids=subject_ids,
            tick=1,
        )
        external = np.arange(1, view.entity_capacity, dtype=np.int32)
        slot = int(external[np.argmax(view.entity_energy_ratio[0, external])])
        tokens = np.zeros((1, 5), dtype=np.float32)
        tokens[0, activation_cfg.entity_reference_token_ports[slot]] = 1.0
        mask = np.zeros_like(tokens, dtype=bool)
        mask[:, 4] = True
        operation = SubjectVMCognitionOperationBatch(
            schema=SUBJECT_VM_COGNITION_OPERATION_SCHEMA,
            operation_source="fact-responsive-test-graph",
            tick=1,
            rows=np.asarray([0], dtype=np.int32),
            cognition_ordinals=np.asarray([1], dtype=np.uint8),
            emitted=np.asarray([True], dtype=bool),
            operation_tokens=tokens,
            query_coordinate_mask=mask,
        )
        return int(
            bind_operation_references(
                operation, view, activation_cfg=activation_cfg
            ).entity_reference_entity_ids[0]
        )

    assert selected_entity((201, 301), (0.1, 0.9)) == 301
    assert selected_entity((301, 201), (0.9, 0.1)) == 301
    assert selected_entity((301, 201), (0.1, 0.9)) == 201


def test_relation_endpoint_permutation_follows_working_set_slots() -> None:
    alive, entity_ids, subject_ids = _world()
    activation_cfg = SubjectVMActivationConfig(
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_WORKING_SET_INPUT_PORT_SCHEMA,
        entity_reference_capacity=3,
        relation_reference_capacity=1,
        reference_retention_ticks=3,
        entity_reference_token_ports=(0, 1, 2),
        relation_reference_token_ports=(3,),
    )

    def resolve(order: tuple[int, int]) -> tuple[tuple[int, int], tuple[int, int]]:
        owner = SubjectVMEntityRelationWorkingSetOwner(
            entity_capacity=3,
            relation_capacity=1,
            retention_ticks=3,
            row_capacity=4,
        )
        rows = np.asarray([0], dtype=np.int32)
        owner.initialize_rows(rows, entity_ids[:1], subject_ids[:1])
        owner.refresh_observations(
            rows=rows,
            owner_entity_ids=entity_ids[:1],
            owner_subject_ids=subject_ids[:1],
            owner_energy_ratio=np.asarray([0.2], dtype=np.float32),
            observed_entity_ids=np.asarray([order], dtype=np.uint64),
            observed_energy_ratio=np.asarray([[0.4, 0.6]], dtype=np.float32),
            observed_mask=np.asarray([[True, True]], dtype=bool),
            alive=alive,
            world_entity_ids=entity_ids,
            world_subject_ids=subject_ids,
            tick=2,
        )
        owner.record_relation_references(
            rows=rows,
            event_ids=np.asarray([9001], dtype=np.uint64),
            event_ticks=np.asarray([1], dtype=np.int64),
            source_entity_ids=np.asarray([201], dtype=np.uint64),
            target_entity_ids=np.asarray([301], dtype=np.uint64),
            present=np.asarray([True], dtype=bool),
            tick=2,
        )
        view = owner.view(rows, tick=2)
        tokens = np.zeros((1, 5), dtype=np.float32)
        tokens[0, 3] = 1.0
        query_mask = np.zeros_like(tokens, dtype=bool)
        query_mask[0, 4] = True
        operation = SubjectVMCognitionOperationBatch(
            schema=SUBJECT_VM_COGNITION_OPERATION_SCHEMA,
            operation_source="relation-permutation-test-graph",
            tick=2,
            rows=rows,
            cognition_ordinals=np.asarray([1], dtype=np.uint8),
            emitted=np.asarray([True], dtype=bool),
            operation_tokens=tokens,
            query_coordinate_mask=query_mask,
        )
        bound = bind_operation_references(
            operation,
            view,
            activation_cfg=activation_cfg,
        )
        assert bound.relation_source_subject_ids.tolist() == [1201]
        assert bound.relation_target_subject_ids.tolist() == [1301]
        endpoints = (
            int(bound.relation_source_entity_ids[0]),
            int(bound.relation_target_entity_ids[0]),
        )
        slots = (
            int(view.relation_source_slots[0, 0]),
            int(view.relation_target_slots[0, 0]),
        )
        return endpoints, slots

    forward_endpoints, forward_slots = resolve((201, 301))
    reverse_endpoints, reverse_slots = resolve((301, 201))
    assert forward_endpoints == reverse_endpoints == (201, 301)
    assert forward_slots == (1, 2)
    assert reverse_slots == (2, 1)


def test_dynamic_ingress_and_same_working_set_are_reused_across_ordinals(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    cfg = _r2_config(max_microsteps=2)
    entity_ids = np.asarray([101, 201, 301], dtype=np.uint64)
    subject_ids = np.asarray([1101, 1201, 1301], dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=3,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    storage = runtime.storage
    assert storage is not None
    storage.node_expressed[0, 0] = True
    storage.node_operator_id[0, 0] = 0
    storage.node_activation_period[0, 0] = 1
    storage.node_activation_phase[0, 0] = 0
    partner_slot_one_energy_port = (
        SUBJECT_VM_BASE_INPUT_PORT_WIDTH
        + SUBJECT_VM_ENTITY_REFERENCE_FEATURE_WIDTH
        + 3
    )
    storage.node_input_port[0, 0] = np.int16(partner_slot_one_energy_port)
    storage.node_input_gate[0, 0] = 1.0
    storage.node_trace_port[0, 0] = 1
    storage.node_trace_gate[0, 0] = 1.0
    storage.validate_internal()

    simulation = SimpleNamespace(
        subject_vm=runtime,
        tick=1,
        execution_backend="cpu",
        requested_backend="cpu",
        cfg=SimpleNamespace(
            entities=SimpleNamespace(max_energy=10.0),
            environment=SimpleNamespace(
                resource_capacity=np.ones(4, dtype=np.float32) * 10.0
            ),
        ),
        entities=SimpleNamespace(
            alive=np.ones(3, dtype=bool),
            entity_id=entity_ids,
            primary_subject_id=subject_ids,
            integrity=np.ones(3, dtype=np.float32),
            fertility=np.ones(3, dtype=np.float32),
            memory=np.zeros((3, 4), dtype=np.float32),
        ),
        knowledge=SimpleNamespace(observation=None),
        _stage_subject_vm_activation_contribution_trace=lambda _value: None,
        _subject_vm_activation_contribution_rows=lambda active: np.asarray(
            active, dtype=np.int32
        ),
    )
    information = SimpleNamespace(
        signals=np.zeros((1, 3), dtype=np.float32),
        subject_vm_signals=None,
        uncertainty=np.zeros((1, 3), dtype=np.float32),
        partner_energy=np.asarray([[8.0, 2.0]], dtype=np.float32),
        partner_mask=np.asarray([[True, True]], dtype=bool),
        partner_entity_id=np.asarray([[201, 301]], dtype=np.uint64),
    )
    seen_views: list[object] = []
    original_activate = runtime.activate

    def capture_activate(**kwargs):
        seen_views.append(kwargs.get("entity_relation_working_set"))
        return original_activate(**kwargs)

    monkeypatch.setattr(runtime, "activate", capture_activate)
    result = activation_adapter.subject_vm_action_potentials(
        simulation,
        np.asarray([0], dtype=np.int32),
        np.asarray([4.0], dtype=np.float32),
        np.zeros((1, 4), dtype=np.float32),
        information,
    )
    assert result is not None
    assert len(seen_views) == 3
    assert seen_views[0] is seen_views[1] is seen_views[2]
    operation = runtime.last_emitted_cognition_operation
    assert operation is not None
    assert operation.cognition_ordinals.tolist() == [3]
    assert operation.entity_reference_slots.tolist() == [1]
    assert operation.entity_reference_entity_ids.tolist() == [201]
    trace = runtime.last_cognitive_microstep_trace
    assert trace is not None
    assert trace["operation_ordinals_by_step"] == (1, 2)
    assert trace["stopped_no_request"] is False
    assert trace["budget_exhausted"] is True
    runtime.discard_pending_activation_metadata()

    payload = runtime.snapshot_state()
    assert payload is not None
    assert payload["entity_relation_working_set"]["schema"].endswith("v1")
    missing_working_set = dict(payload)
    missing_working_set.pop("entity_relation_working_set")
    with pytest.raises(
        ValueError,
        match="entity/relation working-set checkpoint must be an object",
    ):
        SubjectVMRuntime.restore(
            cfg,
            entity_capacity=3,
            payload=missing_working_set,
            alive=np.asarray([True, False, False], dtype=bool),
            entity_ids=entity_ids,
            subject_ids=subject_ids,
        )
    restored = SubjectVMRuntime.restore(
        cfg,
        entity_capacity=3,
        payload=payload,
        alive=np.asarray([True, False, False], dtype=bool),
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    assert restored.entity_relation_working_set_owner is not None
    assert np.array_equal(
        restored.entity_relation_working_set_owner.entity_id,
        runtime.entity_relation_working_set_owner.entity_id,
    )


def test_build_objective_ports_rejects_working_set_legacy_crossing() -> None:
    _, view = _populated_owner()
    kwargs = dict(
        energy=np.asarray([4.0], dtype=np.float32),
        max_energy=10.0,
        integrity=np.asarray([1.0], dtype=np.float32),
        fertility=np.asarray([1.0], dtype=np.float32),
        local_resources=np.zeros((1, 4), dtype=np.float32),
        resource_capacity=(10.0, 10.0, 10.0, 10.0),
        signals=np.zeros((1, 3), dtype=np.float32),
        uncertainty=np.zeros((1, 3), dtype=np.float32),
        retained_policy_state=np.zeros((1, 4), dtype=np.float32),
    )
    legacy = qe0._config(qe0.Parameters()).activation
    with pytest.raises(ValueError, match="legacy subject_vm inputs cannot consume"):
        build_objective_input_ports(
            **kwargs,
            activation_config=legacy,
            entity_relation_working_set=view,
        )


def test_item_continuation_keeps_address_unbound_on_invalid_entity_row() -> None:
    """v0.279: an entity-invalid row must not gain an item-continuation address.

    Sequence reproduced from the field diagnostic: the emitted entity port
    points at a slot without a live entity (entity_invalid=True, address
    unbound), while a retained ObjectiveItem whose target matches another live
    slot would previously overwrite the address and trip the normalized()
    fail-closed cross-check.
    """
    owner = SubjectVMEntityRelationWorkingSetOwner(
        entity_capacity=3,
        relation_capacity=1,
        retention_ticks=4,
        row_capacity=4,
        objective_item_capacity=2,
    )
    alive = np.asarray([True, True, True, False], dtype=bool)
    entity_ids = np.asarray([101, 201, 301, 0], dtype=np.uint64)
    subject_ids = np.asarray([1101, 1201, 1301, 0], dtype=np.uint64)
    rows = np.asarray([0], dtype=np.int32)
    owner.initialize_rows(rows, entity_ids[:1], subject_ids[:1])
    # Slot 1 holds live partner 201; slot 2 stays empty.
    view_raw = owner.refresh_observations(
        rows=rows,
        owner_entity_ids=entity_ids[:1],
        owner_subject_ids=subject_ids[:1],
        owner_energy_ratio=np.asarray([0.3], dtype=np.float32),
        observed_entity_ids=np.asarray([[201]], dtype=np.uint64),
        observed_energy_ratio=np.asarray([[0.6]], dtype=np.float32),
        observed_mask=np.asarray([[True]]),
        alive=alive,
        world_entity_ids=entity_ids,
        world_subject_ids=subject_ids,
        tick=2,
    )
    coordinates = np.full((1, 8), -1, dtype=np.int16)
    assigned = owner.record_objective_items(
        rows=rows,
        item_ids=np.zeros(1, dtype=np.uint64),
        parent_item_ids=np.zeros(1, dtype=np.uint64),
        item_kinds=np.zeros(1, dtype=np.int16),
        target_entity_ids=np.asarray([201], dtype=np.uint64),
        target_subject_ids=np.asarray([1201], dtype=np.uint64),
        present=np.asarray([True], dtype=bool),
        feasible=np.asarray([False], dtype=bool),
        residuals=np.asarray([-0.2], dtype=np.float32),
        action_ids=np.asarray([6], dtype=np.int16),
        argument_coordinates=coordinates,
        argument_values=np.zeros((1, 8), dtype=np.float32),
        cognition_ordinals=np.asarray([1], dtype=np.int32),
        alive=alive,
        world_entity_ids=entity_ids,
        world_subject_ids=subject_ids,
        tick=2,
    )
    view = owner.view(rows, tick=2).normalized()
    activation_cfg = SubjectVMActivationConfig(
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_WORKING_SET_INPUT_PORT_SCHEMA,
        entity_reference_capacity=3,
        relation_reference_capacity=1,
        reference_retention_ticks=4,
        objective_item_capacity=2,
        entity_reference_token_ports=(0, 1, 2),
        relation_reference_token_ports=(3,),
        objective_item_reference_token_ports=(4, 5),
    )
    tokens = np.zeros((1, 8), dtype=np.float32)
    tokens[0, 2] = 1.0  # single positive entity port on the EMPTY slot 2
    tokens[0, 4] = 1.0  # single positive ObjectiveItem logical port
    operation = SubjectVMCognitionOperationBatch(
        schema=SUBJECT_VM_COGNITION_OPERATION_SCHEMA,
        operation_source="unit-graph-emission",
        tick=2,
        rows=rows.copy(),
        cognition_ordinals=np.asarray([2], dtype=np.int64),
        emitted=np.asarray([True], dtype=bool),
        operation_tokens=tokens,
        query_coordinate_mask=np.ones_like(tokens, dtype=bool),
    )
    bound = bind_operation_references(operation, view, activation_cfg=activation_cfg)

    assert bound.entity_reference_invalid.tolist() == [True]
    assert bound.entity_reference_slots.tolist() == [-1]
    assert bound.entity_reference_entity_ids.tolist() == [0]
    # Item sidecar is retained for audit even though the address stays unbound.
    assert bound.objective_item_reference_ids.tolist() == [int(assigned[0])]
    assert bound.objective_item_target_entity_ids.tolist() == [201]
    bound.normalized(row_count=view.row_count, token_width=int(tokens.shape[1]))



def test_dead_target_invalidation_uses_exact_stable_pair_and_cascades_children() -> None:
    alive, entity_ids, subject_ids = _world()
    owner = SubjectVMEntityRelationWorkingSetOwner(
        entity_capacity=3,
        relation_capacity=1,
        retention_ticks=8,
        row_capacity=4,
        objective_item_capacity=4,
    )
    rows = np.asarray([0], dtype=np.int32)
    owner.initialize_rows(rows, entity_ids[:1], subject_ids[:1])
    coordinates = np.full(
        (1, SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH), -1, dtype=np.int16
    )
    values = np.zeros_like(coordinates, dtype=np.float32)
    root = owner.record_objective_items(
        rows=rows,
        item_ids=np.zeros(1, dtype=np.uint64),
        parent_item_ids=np.zeros(1, dtype=np.uint64),
        item_kinds=np.zeros(1, dtype=np.int16),
        target_entity_ids=np.asarray([201], dtype=np.uint64),
        target_subject_ids=np.asarray([1201], dtype=np.uint64),
        present=np.asarray([True]),
        feasible=np.asarray([True]),
        residuals=np.asarray([0.1], dtype=np.float32),
        action_ids=np.asarray([0], dtype=np.int16),
        argument_coordinates=coordinates,
        argument_values=values,
        cognition_ordinals=np.asarray([1], dtype=np.int32),
        alive=alive,
        world_entity_ids=entity_ids,
        world_subject_ids=subject_ids,
        tick=1,
    )[0]
    child = owner.record_objective_items(
        rows=rows,
        item_ids=np.zeros(1, dtype=np.uint64),
        parent_item_ids=np.asarray([root], dtype=np.uint64),
        item_kinds=np.zeros(1, dtype=np.int16),
        target_entity_ids=np.asarray([301], dtype=np.uint64),
        target_subject_ids=np.asarray([1301], dtype=np.uint64),
        present=np.asarray([True]),
        feasible=np.asarray([True]),
        residuals=np.asarray([0.2], dtype=np.float32),
        action_ids=np.asarray([1], dtype=np.int16),
        argument_coordinates=coordinates,
        argument_values=values,
        cognition_ordinals=np.asarray([2], dtype=np.int32),
        alive=alive,
        world_entity_ids=entity_ids,
        world_subject_ids=subject_ids,
        tick=1,
    )[0]
    unrelated = owner.record_objective_items(
        rows=rows,
        item_ids=np.zeros(1, dtype=np.uint64),
        parent_item_ids=np.zeros(1, dtype=np.uint64),
        item_kinds=np.zeros(1, dtype=np.int16),
        target_entity_ids=np.asarray([301], dtype=np.uint64),
        target_subject_ids=np.asarray([1301], dtype=np.uint64),
        present=np.asarray([True]),
        feasible=np.asarray([True]),
        residuals=np.asarray([0.3], dtype=np.float32),
        action_ids=np.asarray([2], dtype=np.int16),
        argument_coordinates=coordinates,
        argument_values=values,
        cognition_ordinals=np.asarray([3], dtype=np.int32),
        alive=alive,
        world_entity_ids=entity_ids,
        world_subject_ids=subject_ids,
        tick=1,
    )[0]

    # Same entity id but a different stable subject identity is not this death.
    owner.invalidate_dead_objective_item_targets(
        np.asarray([201], dtype=np.uint64), np.asarray([9999], dtype=np.uint64)
    )
    assert np.count_nonzero(owner.objective_item_valid[0]) == 3

    owner.invalidate_dead_objective_item_targets(
        np.asarray([201], dtype=np.uint64), np.asarray([1201], dtype=np.uint64)
    )
    remaining = owner.objective_item_identity[0, owner.objective_item_valid[0]]
    assert remaining.tolist() == [int(unrelated)]
    assert int(root) not in remaining.tolist()
    assert int(child) not in remaining.tolist()
    assert owner.accounting.objective_item_drops == 1
    assert owner.accounting.objective_item_parent_drops == 1


def test_runtime_release_deaths_invalidates_cross_owner_objective_target_before_validation() -> None:
    base = _r2_config()
    activation = replace(
        base.activation,
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_INPUT_PORT_SCHEMA,
        objective_item_capacity=2,
    )
    cfg = replace(base, activation=activation)
    validate_subject_vm_config(cfg)
    alive = np.asarray([True, True, True, False], dtype=bool)
    entity_ids = np.asarray([101, 201, 301, 0], dtype=np.uint64)
    subject_ids = np.asarray([1101, 1201, 1301, 0], dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=4,
        active_rows=np.asarray([0, 1, 2], dtype=np.int32),
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    coordinates = np.full(
        (1, SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH), -1, dtype=np.int16
    )
    runtime.record_objective_items(
        rows=np.asarray([0], dtype=np.int32),
        item_ids=np.zeros(1, dtype=np.uint64),
        parent_item_ids=np.zeros(1, dtype=np.uint64),
        item_kinds=np.zeros(1, dtype=np.int16),
        target_entity_ids=np.asarray([201], dtype=np.uint64),
        target_subject_ids=np.asarray([1201], dtype=np.uint64),
        present=np.asarray([True]),
        feasible=np.asarray([True]),
        residuals=np.asarray([0.1], dtype=np.float32),
        action_ids=np.asarray([0], dtype=np.int16),
        argument_coordinates=coordinates,
        argument_values=np.zeros_like(coordinates, dtype=np.float32),
        cognition_ordinals=np.asarray([1], dtype=np.int32),
        alive=alive,
        world_entity_ids=entity_ids,
        world_subject_ids=subject_ids,
        tick=1,
    )
    owner = runtime.entity_relation_working_set_owner
    assert owner is not None
    assert np.count_nonzero(owner.objective_item_valid[0]) == 1

    runtime.release_deaths(
        np.asarray([1], dtype=np.int32), entity_ids, subject_ids
    )
    alive_after = alive.copy()
    alive_after[1] = False
    assert not np.any(owner.objective_item_valid[0])
    runtime.validate_owners(alive_after, entity_ids, subject_ids)
