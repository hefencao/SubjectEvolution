from __future__ import annotations

import numpy as np

from se.intents import FailureReason
from se.policy import Action
from studies.cognition_current_observed_entity_targeted_movement_preflight_v1.prototype import (
    plan_current_observed_entity_targeted_move_social,
)


def fixture(*, periodic=True):
    return dict(
        active_indices=np.asarray([0,1,2],dtype=np.int32),
        carrier_indices=np.asarray([0,1,2],dtype=np.int32),
        actions=np.asarray([Action.MOVE_SOCIAL,Action.MOVE_SOCIAL,Action.MOVE_RESOURCE],dtype=np.int16),
        candidate_route=np.asarray([True,False,True],dtype=bool),
        target_entity_ids=np.asarray([202,0,201],dtype=np.uint64),
        target_indices=np.asarray([1,-1,0],dtype=np.int32),
        partner_entity_ids=np.asarray([[202,202,0],[101,0,0],[101,0,0]],dtype=np.uint64),
        partner_mask=np.asarray([[True,True,False],[True,False,False],[True,False,False]],dtype=bool),
        world_entity_ids=np.asarray([101,202,303,0],dtype=np.uint64),
        world_alive=np.asarray([True,True,True,False]),
        world_x=np.asarray([0.5,99.5,50.0,0.0]),
        world_y=np.asarray([10.0,10.0,50.0,0.0]),
        base_direction_x=np.asarray([0.25,0.5,0.75],dtype=np.float32),
        base_direction_y=np.asarray([0.75,0.5,0.25],dtype=np.float32),
        world_width=100.0,world_height=100.0,periodic=periodic,
    )


def test_valid_current_observed_target_uses_minimum_image_bearing_without_action_resampling():
    f=fixture(); p=plan_current_observed_entity_targeted_move_social(**f)
    assert p.requested.tolist()==[True,False,False]
    assert p.valid.tolist()==[True,False,False]
    assert p.applied.tolist()==[True,False,False]
    assert p.direction_x[0]==np.float32(-1.0) and p.direction_y[0]==np.float32(0.0)
    assert np.array_equal(p.direction_x[1:],f['base_direction_x'][1:])
    assert np.array_equal(p.direction_y[1:],f['base_direction_y'][1:])


def test_not_currently_detected_target_fails_closed_even_if_live_world_identity_exists():
    f=fixture(); f['partner_mask']=f['partner_mask'].copy(); f['partner_mask'][0,:]=False
    p=plan_current_observed_entity_targeted_move_social(**f)
    assert p.requested[0] and not p.current_observed[0] and not p.valid[0]
    assert not p.success[0] and p.failure_reason[0]==int(FailureReason.INVALID_TARGET)
    movable=(f['actions']==int(Action.MOVE_SOCIAL)) & p.success
    assert not movable[0]


def test_dead_remapped_self_and_missing_targets_fail_closed_without_alternate_partner():
    cases=[]
    dead=fixture(); dead['world_alive']=dead['world_alive'].copy(); dead['world_alive'][1]=False; cases.append(dead)
    remap=fixture(); remap['world_entity_ids']=remap['world_entity_ids'].copy(); remap['world_entity_ids'][1]=999; cases.append(remap)
    selfcase=fixture(); selfcase['target_entity_ids']=selfcase['target_entity_ids'].copy(); selfcase['target_entity_ids'][0]=101; selfcase['target_indices']=selfcase['target_indices'].copy(); selfcase['target_indices'][0]=0; selfcase['partner_entity_ids']=selfcase['partner_entity_ids'].copy(); selfcase['partner_entity_ids'][0,0]=101; cases.append(selfcase)
    missing=fixture(); missing['target_indices']=missing['target_indices'].copy(); missing['target_indices'][0]=-1; cases.append(missing)
    for f in cases:
        p=plan_current_observed_entity_targeted_move_social(**f)
        assert p.requested[0] and not p.valid[0] and not p.success[0]
        assert p.failure_reason[0]==int(FailureReason.INVALID_TARGET)
        assert np.array_equal(p.direction_x[1:],f['base_direction_x'][1:])


def test_duplicate_detected_slots_are_membership_not_exact_one_gate():
    p=plan_current_observed_entity_targeted_move_social(**fixture())
    assert p.current_observed[0] and p.valid[0]


def test_nonperiodic_bearing_is_direct_and_colocated_target_is_paid_zero_translation_attempt():
    f=fixture(periodic=False); p=plan_current_observed_entity_targeted_move_social(**f)
    assert p.direction_x[0]==np.float32(1.0) and p.direction_y[0]==np.float32(0.0)
    f=fixture(); f['world_x']=f['world_x'].copy(); f['world_y']=f['world_y'].copy(); f['world_x'][1]=f['world_x'][0]; f['world_y'][1]=f['world_y'][0]
    p=plan_current_observed_entity_targeted_move_social(**f)
    assert p.valid[0] and p.success[0] and p.at_target[0] and p.applied[0]
    assert p.direction_x[0]==0 and p.direction_y[0]==0
    # Existing world semantics charge successful locomotor attempts via moved_now;
    # preflight deliberately preserves that accounting rather than making co-location free.
    moved_now=(f['actions']==int(Action.MOVE_SOCIAL)) & p.success
    assert moved_now[0]


def test_batch_permutation_is_exact_after_inverse_reindex():
    f=fixture(); base=plan_current_observed_entity_targeted_move_social(**f)
    perm=np.asarray([2,0,1]); inv=np.argsort(perm)
    g=dict(f)
    for k in ['carrier_indices','actions','candidate_route','target_entity_ids','target_indices','base_direction_x','base_direction_y']:
        g[k]=f[k][perm]
    # active observation rows are independently permuted and stay tied to active identity.
    aperm=np.asarray([1,2,0]); g['active_indices']=f['active_indices'][aperm]; g['partner_entity_ids']=f['partner_entity_ids'][aperm]; g['partner_mask']=f['partner_mask'][aperm]
    got=plan_current_observed_entity_targeted_move_social(**g)
    for name in ['requested','current_observed','valid','applied','at_target','success','failure_reason','direction_x','direction_y']:
        assert np.array_equal(getattr(got,name)[inv],getattr(base,name))


def test_pure_preflight_has_no_simulation_owner_or_step_call():
    from pathlib import Path
    text=Path(__file__).with_name('prototype.py').read_text()
    assert 'Simulation(' not in text and '.step(' not in text


def test_first_version_bearing_mediators_are_explicitly_mutually_exclusive():
    import pytest
    from studies.cognition_current_observed_entity_targeted_movement_preflight_v1.prototype import validate_mediator_compatibility
    validate_mediator_compatibility(entity_target_schema='disabled',object_movement_schema='inherited-linear-object-bearing-direction-v1')
    validate_mediator_compatibility(entity_target_schema='current-observed-entity-targeted-move-social-v1',object_movement_schema='disabled')
    with pytest.raises(ValueError,match='mutually exclusive'):
        validate_mediator_compatibility(entity_target_schema='current-observed-entity-targeted-move-social-v1',object_movement_schema='inherited-linear-object-bearing-direction-v1')


def test_frozen_preflight_report_rebuilds_exact_and_admits_only_engineering():
    import importlib.util, json
    from pathlib import Path
    path=Path(__file__).with_name('run_preflight.py')
    spec=importlib.util.spec_from_file_location('targeted_movement_preflight_runner',path)
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    frozen=json.loads(Path(__file__).with_name('preflight.json').read_text())
    rebuilt=mod.build_preflight()
    assert rebuilt==frozen
    assert rebuilt['classification']=='MECHANICAL_PREFLIGHT_QUALIFIED_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_DEFAULT_OFF_ENGINEERING_ADMITTED_SELECTION_HOLD'
    assert rebuilt['next_p0']=='ENGINEER_DEFAULT_OFF_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_MEDIATION'
    assert rebuilt['claim_boundary']['simulation_step_calls']==0
    assert rebuilt['claim_boundary']['selection_qualification'] is False
    assert rebuilt['admitted_engineering_contract']['shared_runtime_implementation_in_this_preflight'] is False


def test_preflight_runner_contains_no_simulation_execution():
    from pathlib import Path
    text=Path(__file__).with_name('run_preflight.py').read_text()
    assert 'Simulation(' not in text and '.step(' not in text
