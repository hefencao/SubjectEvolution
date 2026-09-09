from dataclasses import replace

import numpy as np
import pytest

from se.policy import Action
from se.random_api import RandomContext, Stream, categorical_from_logits_with_trace
from se.subject_vm.config import (
    SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA,
    SUBJECT_VM_STRUCTURED_OPERATION_FIELD_READOUT_SCHEMA,
    SubjectVMStructuredOperationFieldReadoutConfig,
    validate_subject_vm_config,
)
from se.subject_vm.entity_relation_working_set import SubjectVMEntityRelationWorkingSetOwner
from se.subject_vm.profiles import unified_subject_vm_capability_config
from se.subject_vm.storage import STORAGE_SCHEMA, STORAGE_SCHEMA_V15, SubjectVMStorage
from se.subject_vm.structured_operation_field_readout import materialize_structured_operation_fields


def _enabled_cfg():
    cfg=unified_subject_vm_capability_config()
    cfg=replace(
        cfg,
        eligibility=replace(
            cfg.eligibility,
            policy_decision_schema=SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA,
        ),
        structured_operation_field_readout=SubjectVMStructuredOperationFieldReadoutConfig(
            schema=SUBJECT_VM_STRUCTURED_OPERATION_FIELD_READOUT_SCHEMA,
            enabled=True,
            scalar_clip=0.5,
        ),
    )
    validate_subject_vm_config(cfg)
    return cfg


def _owner_and_view(cfg=None):
    cfg=_enabled_cfg() if cfg is None else cfg
    owner=SubjectVMEntityRelationWorkingSetOwner(
        entity_capacity=cfg.activation.entity_reference_capacity,
        relation_capacity=cfg.activation.relation_reference_capacity,
        retention_ticks=cfg.activation.reference_retention_ticks,
        row_capacity=1,
        objective_item_capacity=cfg.activation.objective_item_capacity,
    )
    rows=np.array([0],np.int32)
    owner.initialize_rows(rows,np.array([100],np.uint64),np.array([200],np.uint64))
    view=owner.refresh_observations(
        rows=rows,
        owner_entity_ids=np.array([100],np.uint64),owner_subject_ids=np.array([200],np.uint64),
        owner_energy_ratio=np.array([0.8],np.float32),
        observed_entity_ids=np.array([[101,102,0,0]],np.uint64),
        observed_energy_ratio=np.array([[0.3,0.6,0,0]],np.float32),
        observed_mask=np.array([[True,True,False,False]],bool),
        alive=np.array([True,True,True],bool),
        world_entity_ids=np.array([100,101,102],np.uint64),
        world_subject_ids=np.array([200,201,202],np.uint64),tick=3,
    )
    return owner,view


def _storage_with_graph(cfg=None):
    cfg=_enabled_cfg() if cfg is None else cfg
    st=SubjectVMStorage(cfg,1)
    st.initialize_rows(np.array([0],np.int32),np.array([100],np.uint64),np.array([200],np.uint64))
    st.node_expressed[0,:2]=True
    st.node_state[0,0,0]=0.7
    st.node_state[0,1,0]=-0.2
    return st


def _materialize(st,view,*,enum_mask=None):
    if enum_mask is None:
        enum_mask=np.ones((1,5),bool)
    return materialize_structured_operation_fields(
        st,
        rows=np.array([0],np.int32),working_set=view,
        requested=np.array([True]),enum_valid_mask=np.asarray(enum_mask,bool),
        subject_ids=np.array([200],np.uint64),run_seed=123,tick=3,temperature=1.0,
    )


def test_storage_is_zero_payload_when_disabled_and_full_width_when_enabled():
    disabled=SubjectVMStorage(unified_subject_vm_capability_config(),2)
    assert disabled.node_structured_operation_field_readout_coeff.shape==(2,16,0)
    assert disabled.node_structured_operation_field_readout_coeff.nbytes==0
    enabled=SubjectVMStorage(_enabled_cfg(),2)
    assert enabled.node_structured_operation_field_readout_coeff.shape==(2,16,12)
    assert enabled.node_structured_operation_field_readout_coeff[0].nbytes==768


def test_materialization_uses_exact_existing_six_neutral_reference_facts():
    st=_storage_with_graph(); _,view=_owner_and_view()
    st.node_structured_operation_field_readout_coeff[0,0,5:11]=np.array([.2,-.1,.3,.4,-.2,.1])
    batch=_materialize(st,view)
    descriptors=view.entity_reference_neural_values()
    query=np.einsum('bn,bnd->bd',st.node_state[[0],:,0],st.node_structured_operation_field_readout_coeff[[0],:,5:11])
    expected=np.einsum('bod,bd->bo',descriptors,query)
    np.testing.assert_allclose(batch.target_scores,expected,rtol=0,atol=2e-7)
    assert descriptors.shape==(1,5,6)


def test_zero_scores_explore_only_physical_valid_enum_options():
    st=_storage_with_graph(); _,view=_owner_and_view()
    energy_only=np.array([[True,False,False,False,False]])
    only=_materialize(st,view,enum_mask=energy_only)
    assert only.argument_coordinates[0]==0
    assert only.reference_option_count.tolist() == [2]
    assert only.enum_option_count.tolist() == [1]
    np.testing.assert_array_equal(only.argument_probabilities[0],[1,0,0,0,0])
    full=_materialize(st,view)
    assert full.reference_option_count.tolist() == [2]
    assert full.enum_option_count.tolist() == [5]
    np.testing.assert_allclose(full.argument_probabilities[0],np.full(5,.2),rtol=0,atol=1e-7)


def test_reference_sample_is_pathwise_stable_id_invariant_under_slot_permutation():
    st=_storage_with_graph(); _,view=_owner_and_view()
    st.node_structured_operation_field_readout_coeff[0,0,5:11]=np.array([.2,-.1,.3,.4,-.2,.1])
    a=_materialize(st,view)
    perm=np.array([0,3,1,2,4])
    bview=replace(
        view,
        entity_ids=view.entity_ids[:,perm],subject_ids=view.subject_ids[:,perm],
        entity_observed=view.entity_observed[:,perm],entity_fact_present=view.entity_fact_present[:,perm],
        entity_energy_ratio=view.entity_energy_ratio[:,perm],entity_last_seen_ticks=view.entity_last_seen_ticks[:,perm],
    )
    b=_materialize(st,bview)
    assert a.target_entity_ids[0]==b.target_entity_ids[0]
    np.testing.assert_allclose(a.target_probabilities[0],b.target_probabilities[0,np.argsort(perm)],rtol=0,atol=1e-7)


def test_field_sampling_does_not_change_ordinary_action_rng_identity():
    st=_storage_with_graph(); _,view=_owner_and_view()
    ids=np.array([200],np.uint64); logits=np.array([[.2,-.1,.7,0,.5,-.4,.1,-.2]])
    mask=np.ones((1,len(Action)),bool); ctx=RandomContext(123,3,0,Stream.POLICY_ACTION)
    before=categorical_from_logits_with_trace(ctx,ids,logits,1.0,mask,draw_index=0)
    _materialize(st,view)
    after=categorical_from_logits_with_trace(ctx,ids,logits,1.0,mask,draw_index=0)
    assert np.array_equal(before[0],after[0])
    assert np.array_equal(before[3].random_key,after[3].random_key)


def test_scalar_projection_is_bounded_and_keeps_provenance_without_credit_claim():
    st=_storage_with_graph(); _,view=_owner_and_view()
    st.node_structured_operation_field_readout_coeff[0,0,11]=2.0
    batch=_materialize(st,view)
    assert batch.scalar_values[0]==pytest.approx(0.5)
    assert batch.scalar_clip_derivative[0]==0.0
    assert np.all(batch.scalar_node_state_derivative[0]==0.0)


def test_storage_v15_restore_is_compatible_only_while_field_readout_disabled():
    disabled_cfg=unified_subject_vm_capability_config()
    original=SubjectVMStorage(disabled_cfg,1)
    original.initialize_rows(np.array([0],np.int32),np.array([11],np.uint64),np.array([22],np.uint64))
    payload=original.snapshot_state(); assert payload['schema']==STORAGE_SCHEMA
    payload['schema']=STORAGE_SCHEMA_V15
    payload['arrays'].pop('node_structured_operation_field_readout_coeff')
    restored=SubjectVMStorage.from_snapshot(disabled_cfg,1,payload)
    assert restored.node_structured_operation_field_readout_coeff.shape==(1,16,0)
    with pytest.raises(ValueError,match='v16 checkpoint'):
        SubjectVMStorage.from_snapshot(_enabled_cfg(),1,payload)


def test_single_parent_inheritance_copies_full_node_readout_allele():
    cfg=_enabled_cfg(); st=SubjectVMStorage(cfg,2)
    st.initialize_rows(np.array([0],np.int32),np.array([101],np.uint64),np.array([201],np.uint64))
    st.node_expressed[0,3]=True
    st.node_structured_operation_field_readout_coeff[0,3]=np.arange(12,dtype=np.float32)/10
    st.inherit_structure(
        np.array([0],np.int32),np.array([1],np.int32),
        np.array([102],np.uint64),np.array([202],np.uint64),
    )
    np.testing.assert_array_equal(
        st.node_structured_operation_field_readout_coeff[1,3],
        st.node_structured_operation_field_readout_coeff[0,3],
    )
    assert not np.any(st.node_state[1])


def test_final_share_intent_uses_structured_fields_and_clears_legacy_candidate_provenance():
    from types import SimpleNamespace

    from se.intents import ActionIntentBatch
    from se.runtime.subject_vm_activation import (
        apply_subject_vm_structured_operation_fields_to_intents,
    )

    storage = _storage_with_graph()
    _, view = _owner_and_view()
    storage.node_structured_operation_field_readout_coeff[0, 0, 0] = np.float32(0.5)
    storage.node_structured_operation_field_readout_coeff[0, 0, 5:11] = np.asarray(
        [0.2, -0.1, 0.3, 0.4, -0.2, 0.1], dtype=np.float32
    )
    storage.node_structured_operation_field_readout_coeff[0, 0, 11] = np.float32(0.4)
    batch = _materialize(storage, view)

    intents = ActionIntentBatch(
        intent_id=np.asarray([777], dtype=np.uint64),
        carrier_index=np.asarray([0], dtype=np.int32),
        carrier_id=np.asarray([100], dtype=np.uint64),
        action=np.asarray([Action.SHARE], dtype=np.int16),
        target_index=np.asarray([2], dtype=np.int32),
        direction_x=np.zeros(1, dtype=np.float32),
        direction_y=np.zeros(1, dtype=np.float32),
        sampled_probability=np.ones(1, dtype=np.float32),
        submit_tick=3,
        target_entity_id=np.asarray([999], dtype=np.uint64),
        argument_coordinates=np.asarray([[4, -1]], dtype=np.int16),
        argument_values=np.asarray([[9.0, 0.0]], dtype=np.float32),
        cognition_ordinal=np.asarray([7], dtype=np.int32),
        candidate_action_id=np.asarray([Action.SHARE], dtype=np.int16),
        candidate_route=np.asarray([True], dtype=bool),
        policy_intent_id=np.asarray([777], dtype=np.uint64),
        relation_reference_slots=np.asarray([3], dtype=np.int16),
        relation_reference_event_ids=np.asarray([88], dtype=np.uint64),
        relation_source_entity_ids=np.asarray([101], dtype=np.uint64),
        relation_target_entity_ids=np.asarray([102], dtype=np.uint64),
        relation_source_subject_ids=np.asarray([201], dtype=np.uint64),
        relation_target_subject_ids=np.asarray([202], dtype=np.uint64),
    )
    runtime = SimpleNamespace(
        structured_operation_field_readout_enabled=True,
        last_structured_operation_field_readout_batch=batch,
    )
    simulation = SimpleNamespace(subject_vm=runtime)

    result = apply_subject_vm_structured_operation_fields_to_intents(
        simulation, intents
    )

    assert result.intent_id.tolist() == [777]
    assert result.action.tolist() == [int(Action.SHARE)]
    assert result.target_index.tolist() == [-1]
    assert result.target_entity_id.tolist() == batch.target_entity_ids.tolist()
    assert result.argument_coordinates[0, 0] == batch.argument_coordinates[0]
    assert result.argument_values[0, 0] == pytest.approx(float(batch.scalar_values[0]))
    assert np.all(result.argument_coordinates[0, 1:] == -1)
    assert np.all(result.argument_values[0, 1:] == 0.0)
    assert result.cognition_ordinal.tolist() == [0]
    assert result.candidate_action_id.tolist() == [-1]
    assert result.candidate_route.tolist() == [False]
    assert result.relation_reference_slots.tolist() == [-1]
    assert result.relation_reference_event_ids.tolist() == [0]
    assert result.relation_source_entity_ids.tolist() == [0]
    assert result.relation_target_entity_ids.tolist() == [0]
    assert result.relation_source_subject_ids.tolist() == [0]
    assert result.relation_target_subject_ids.tolist() == [0]


def test_runtime_canonical_ancestry_contains_action_reference_and_enum_marks():
    from types import SimpleNamespace

    from se.policy import PolicyDecision
    from se.runtime.subject_vm_activation import (
        commit_subject_vm_policy_decision_eligibility,
    )
    from se.subject_vm.config import (
        SUBJECT_VM_CANONICAL_DECISION_ANCESTRY_CARRIER_SCHEMA,
        subject_vm_input_port_width,
    )
    from se.subject_vm.runtime import SubjectVMRuntime
    from se.subject_vm.storage import LOCAL_ELIGIBILITY_FLAG

    cfg = _enabled_cfg()
    cfg = replace(
        cfg,
        eligibility=replace(
            cfg.eligibility,
            canonical_decision_ancestry_carrier_schema=(
                SUBJECT_VM_CANONICAL_DECISION_ANCESTRY_CARRIER_SCHEMA
            ),
        ),
    )
    validate_subject_vm_config(cfg)
    rows = np.asarray([0], dtype=np.int32)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=3,
        active_rows=rows,
        entity_ids=np.asarray([100, 101, 102], dtype=np.uint64),
        subject_ids=np.asarray([200, 201, 202], dtype=np.uint64),
        run_seed=123,
    )
    storage = runtime.storage
    assert storage is not None
    storage.node_expressed[0, 0] = True
    storage.node_operator_id[0, 0] = 0
    storage.node_activation_period[0, 0] = 1
    storage.node_activation_phase[0, 0] = 0
    storage.node_bias[0, 0] = np.float32(0.7)
    storage.node_output_port[0, 0] = np.int16(Action.SHARE)
    storage.node_output_gate[0, 0] = np.float32(1.0)
    storage.node_plasticity_flags[0, 0] = LOCAL_ELIGIBILITY_FLAG
    storage.node_eligibility_gate[0, 0] = np.float32(1.0)
    storage.node_structured_operation_field_readout_coeff[0, 0] = np.asarray(
        [
            0.2,
            0.1,
            -0.1,
            0.3,
            -0.2,
            0.1,
            0.2,
            -0.1,
            0.3,
            0.2,
            0.1,
            0.4,
        ],
        dtype=np.float32,
    )

    owner = runtime.entity_relation_working_set_owner
    assert owner is not None
    view = owner.refresh_observations(
        rows=rows,
        owner_entity_ids=np.asarray([100], dtype=np.uint64),
        owner_subject_ids=np.asarray([200], dtype=np.uint64),
        owner_energy_ratio=np.asarray([0.8], dtype=np.float32),
        observed_entity_ids=np.asarray([[101, 102, 0, 0]], dtype=np.uint64),
        observed_energy_ratio=np.asarray([[0.3, 0.6, 0.0, 0.0]], dtype=np.float32),
        observed_mask=np.asarray([[True, True, False, False]], dtype=bool),
        alive=np.asarray([True, True, True], dtype=bool),
        world_entity_ids=np.asarray([100, 101, 102], dtype=np.uint64),
        world_subject_ids=np.asarray([200, 201, 202], dtype=np.uint64),
        tick=0,
    )
    activation = runtime.activate(
        rows=rows,
        input_values=np.zeros(
            (1, subject_vm_input_port_width(cfg.activation)), dtype=np.float32
        ),
        tick=0,
        output_width=len(Action),
        entity_relation_working_set=view,
    )
    runtime.last_structured_operation_field_working_set = view
    decision = PolicyDecision(
        action=np.asarray([Action.SHARE], dtype=np.int16),
        probability=np.ones(1, dtype=np.float32),
        entropy=np.zeros(1, dtype=np.float32),
        direction_x=np.zeros(1, dtype=np.float32),
        direction_y=np.zeros(1, dtype=np.float32),
        selected_partner=np.asarray([1], dtype=np.int32),
        logits=activation.action_potentials.copy(),
        action_mask=np.ones((1, len(Action)), dtype=bool),
    )
    simulation = SimpleNamespace(
        subject_vm=runtime,
        tick=0,
        cfg=SimpleNamespace(
            policy=SimpleNamespace(temperature=1.0),
            social=SimpleNamespace(
                share_schema="energy-and-raw-resource-need-balanced-v1"
            ),
            run=SimpleNamespace(seed=123),
        ),
    )
    before = storage.node_policy_eligibility_value[rows].copy()

    pending = commit_subject_vm_policy_decision_eligibility(
        simulation, rows, decision
    )

    assert pending is not None
    action_batch = runtime.last_policy_decision_eligibility_batch
    target_batch = runtime.last_structured_operation_field_target_eligibility_batch
    argument_batch = runtime.last_structured_operation_field_argument_eligibility_batch
    assert action_batch is not None
    assert target_batch is not None
    assert argument_batch is not None
    assert float(action_batch.mark_abs_sum[0]) > 0.0
    assert float(target_batch.mark_abs_sum[0]) > 0.0
    assert float(argument_batch.mark_abs_sum[0]) > 0.0
    np.testing.assert_array_equal(
        pending.node_marks,
        storage.node_policy_eligibility_value[rows] - before,
    )
    assert runtime._pending_policy_causal_trace is None
    assert runtime.last_structured_operation_field_working_set is None
    field_batch = runtime.last_structured_operation_field_readout_batch
    assert field_batch is not None
    assert int(field_batch.target_entity_ids[0]) in {101, 102}
    assert 0 <= int(field_batch.argument_coordinates[0]) <= 4
    assert abs(float(field_batch.scalar_values[0])) <= 0.5


def test_runtime_v31_checkpoint_restores_only_with_structured_field_readout_disabled():
    from se.subject_vm.runtime import RUNTIME_SCHEMA, RUNTIME_SCHEMA_V31, SubjectVMRuntime

    disabled_cfg = unified_subject_vm_capability_config()
    rows = np.asarray([0], dtype=np.int32)
    entity_ids = np.asarray([11], dtype=np.uint64)
    subject_ids = np.asarray([22], dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        disabled_cfg,
        entity_capacity=1,
        active_rows=rows,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
        run_seed=7,
    )
    payload = runtime.snapshot_state()
    assert payload is not None
    assert payload["schema"] == RUNTIME_SCHEMA == "se-subject-vm-runtime-v32"
    legacy = dict(payload)
    legacy["schema"] = RUNTIME_SCHEMA_V31
    legacy.pop("structured_operation_field_readout_accounting")
    legacy_storage = dict(legacy["storage"])
    legacy_storage["schema"] = STORAGE_SCHEMA_V15
    legacy_arrays = dict(legacy_storage["arrays"])
    legacy_arrays.pop("node_structured_operation_field_readout_coeff")
    legacy_storage["arrays"] = legacy_arrays
    legacy["storage"] = legacy_storage

    restored = SubjectVMRuntime.restore(
        disabled_cfg,
        entity_capacity=1,
        payload=legacy,
        alive=np.asarray([True], dtype=bool),
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    assert restored.storage is not None
    assert restored.storage.node_structured_operation_field_readout_coeff.shape == (1, 16, 0)
    assert restored.structured_operation_field_readout_accounting.materialization_batches == 0
    assert restored.structured_operation_field_readout_accounting.enum_options_considered == 0

    current_missing_accounting = dict(payload)
    current_missing_accounting.pop("structured_operation_field_readout_accounting")
    with pytest.raises(ValueError, match="missing structured_operation_field_readout_accounting"):
        SubjectVMRuntime.restore(
            disabled_cfg,
            entity_capacity=1,
            payload=current_missing_accounting,
            alive=np.asarray([True], dtype=bool),
            entity_ids=entity_ids,
            subject_ids=subject_ids,
        )

    with pytest.raises(ValueError, match="v32 runtime checkpoint"):
        SubjectVMRuntime.restore(
            _enabled_cfg(),
            entity_capacity=1,
            payload=legacy,
            alive=np.asarray([True], dtype=bool),
            entity_ids=entity_ids,
            subject_ids=subject_ids,
        )


def test_structured_readout_usage_accounting_roundtrips_without_behavioral_semantics():
    from se.subject_vm.runtime import SubjectVMRuntime

    cfg = _enabled_cfg()
    rows = np.asarray([0], dtype=np.int32)
    entity_ids = np.asarray([100], dtype=np.uint64)
    subject_ids = np.asarray([200], dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=1,
        active_rows=rows,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
        run_seed=17,
    )
    storage = _storage_with_graph(cfg)
    _, view = _owner_and_view(cfg)
    batch = _materialize(storage, view)
    runtime.structured_operation_field_readout_accounting.record(batch)
    accounting = runtime.structured_operation_field_readout_accounting
    assert accounting.materialization_batches == 1
    assert accounting.rows_seen == 1
    assert accounting.applied_rows == 1
    assert accounting.reference_available_rows == 1
    assert accounting.reference_options_considered == 2
    assert accounting.enum_available_rows == 1
    assert accounting.enum_options_considered == 5
    assert accounting.scalar_projection_rows == 1

    payload = runtime.snapshot_state()
    assert payload is not None
    restored = SubjectVMRuntime.restore(
        cfg,
        entity_capacity=1,
        payload=payload,
        alive=np.asarray([True], dtype=bool),
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    assert restored.structured_operation_field_readout_accounting == accounting
