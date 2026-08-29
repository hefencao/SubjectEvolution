from __future__ import annotations

from pathlib import Path
import copy
import pytest

from contract import (
    ARM_SCHEMA, COHORTS, CONDITIONS, IDENTIFIED_LABEL, PANEL_SEEDS, PANEL_TICKS,
    SUCCESS_LABEL, assemble_panel, assess_pair, build_target, verify_target,
)
from run_panel import resolve_max_workers

OWNER=(101,1001)
OTHER=(202,2002)

def _owner(entity:int,subject:int,*,pre='z',post='z',action=0,success=True,eligible=False,prob=0.05,accepted=False,policy_action=None,controller=0,energy=2.0,fertility=.4):
    if policy_action is None: policy_action=action
    return {
        'entity_id':entity,'subject_id':subject,'lineage_id':entity,'generation':0,
        'pre_learned_state_sha256':pre,'pre_learned_l1':0.0 if pre=='z' else 1.0,
        'post_learned_state_sha256':post,'post_learned_l1':0.0 if post=='z' else 1.0,
        'beginning_energy':energy,'beginning_fertility':fertility,'reproduction_requirement':2.8,
        'policy_energy':energy,'policy_fertility':fertility,'reproduction_eligible':eligible,'reproduction_probability':prob,'policy_selected_action':policy_action,
        'intent_id':entity*100+1,'final_action':action,'controller_kind':controller,'target_index':-1,'target_entity_id':0,'direction_x':0,'direction_y':0,'argument_coordinates':None,'argument_values':None,
        'resolution_success':success,'failure_reason':0 if success else 1,'resource_delta':[0,0,0,0],'internal_resource_delta':[0,0,0,0],'energy_cost':0.0,
        'policy_selected_matches_final_intent':policy_action==action,
        'post_energy':energy,'post_fertility':fertility,'accepted_reproduction':accepted,
    }

def _record(i:int,owner:dict,other:dict|None=None,sig:str='same'):
    owners=[owner] + ([] if other is None else [other]); owners.sort(key=lambda x:(x['entity_id'],x['subject_id']))
    return {'record_index':i,'tick':i+1,'ordinary_world_signature_sha256':sig,'owners':owners}

def _neutral_records()->list[dict]:
    return [_record(i,_owner(*OWNER),_owner(*OTHER),sig=f's{i}') for i in range(PANEL_TICKS)]

def _identified_reports(seed:int=97801, *, indirect=True):
    intact=_neutral_records();cut=copy.deepcopy(intact)
    # Pair-identical signatures through M0 write record inclusive.
    for i in range(PANEL_TICKS):
        intact[i]['ordinary_world_signature_sha256']=cut[i]['ordinary_world_signature_sha256']=f'base{i}'
    # M0 first write at record 2 on OWNER.
    intact[2]['owners'][0]=_owner(*OWNER,pre='z',post='a')
    # Persistent intact-vs-cut learned-state difference from strict-later record 3 onward.
    for i in range(3,PANEL_TICKS):
        intact[i]['owners'][0]=_owner(*OWNER,pre='a',post='a')
        cut[i]['owners'][0]=_owner(*OWNER,pre='z',post='z')
    # M2 first ordinary divergence at 5; HARVEST-like action (3) proves direct REPRODUCE is not required.
    action=3 if indirect else 6
    intact[5]['owners'][0]=_owner(*OWNER,pre='a',post='a',action=action,eligible=False,prob=.05)
    cut[5]['owners'][0]=_owner(*OWNER,pre='z',post='z',action=0,eligible=False,prob=.05)
    intact[5]['ordinary_world_signature_sha256']='div-intact-5';cut[5]['ordinary_world_signature_sha256']='div-cut-5'
    # Once trajectories diverge, signatures may remain different.
    for i in range(6,PANEL_TICKS):
        intact[i]['ordinary_world_signature_sha256']=f'intact-{i}';cut[i]['ordinary_world_signature_sha256']=f'cut-{i}'
    # M3 same owner becomes reproduction-eligible only in intact at record 7.
    intact[7]['owners'][0]=_owner(*OWNER,pre='a',post='a',action=0,eligible=True,prob=.25,energy=3.2,fertility=.8)
    cut[7]['owners'][0]=_owner(*OWNER,pre='z',post='z',action=0,eligible=False,prob=.0,energy=2.0,fertility=.4)
    # M4 exact accepted reproduction differs at record 8.
    intact[8]['owners'][0]=_owner(*OWNER,pre='a',post='a',action=6,eligible=True,prob=.4,accepted=True,energy=3.2,fertility=.8)
    cut[8]['owners'][0]=_owner(*OWNER,pre='z',post='z',action=0,eligible=False,prob=0.0,accepted=False,energy=2.0,fertility=.4)
    return _arm(seed,'intact',intact,updated=2,l1=1.0),_arm(seed,'feedback_plasticity_write_cut',cut,updated=0,l1=0.0)

def _arm(seed,condition,records,*,updated,l1):
    return {'schema':ARM_SCHEMA,'seed':seed,'condition':condition,'ticks_recorded':PANEL_TICKS,'initial_world_sha256':f'w{seed}','initial_graph_sha256':f'g{seed}','feedback_plasticity_write_cut':condition!='intact','cumulative_updated_targets':updated,'cumulative_applied_l1_delta':l1,'observer_feedback_to_subject':False,'designer_fitness_or_reward':False,'tick_records':records}

def test_budget_cohorts_and_workers():
    assert PANEL_SEEDS==tuple(range(97801,97817));assert COHORTS['A']==tuple(range(97801,97809));assert COHORTS['B']==tuple(range(97809,97817));assert len(PANEL_SEEDS)*len(CONDITIONS)==32
    assert resolve_max_workers(16)==16;assert 1<=resolve_max_workers(0)<=16
    with pytest.raises(ValueError):resolve_max_workers(8)

def test_indirect_ordinary_action_can_complete_m0_m4():
    intact,cut=_identified_reports(indirect=True);p=assess_pair(intact,cut)
    assert p['identified'] is True and p['status']==IDENTIFIED_LABEL
    assert p['first_write_record']==2 and p['first_divergence_record']==5
    assert p['witnesses'][0]['owner_key']=='101:1001';assert p['witnesses'][0]['M3_record']==7 and p['witnesses'][0]['M4_record']==8

def test_direct_reproduce_path_can_also_complete_m0_m4():
    p=assess_pair(*_identified_reports(indirect=False));assert p['identified'] is True

def test_no_write_is_opportunity_censor():
    records=_neutral_records();p=assess_pair(_arm(97801,'intact',records,updated=0,l1=0),_arm(97801,'feedback_plasticity_write_cut',copy.deepcopy(records),updated=0,l1=0))
    assert p['evaluable'] is False and p['status']=='CENSOR_NO_WRITE_OPPORTUNITY'

def test_no_strict_later_owner_reentry_is_censor():
    intact,cut=_identified_reports();
    for i in range(3,PANEL_TICKS):
        intact['tick_records'][i]['owners']=[x for x in intact['tick_records'][i]['owners'] if x['entity_id']!=OWNER[0]];cut['tick_records'][i]['owners']=[x for x in cut['tick_records'][i]['owners'] if x['entity_id']!=OWNER[0]]
    p=assess_pair(intact,cut);assert p['evaluable'] is False and p['status']=='CENSOR_NO_OWNER_REENTRY'

def test_prewrite_world_divergence_invalidates_pair():
    intact,cut=_identified_reports();cut['tick_records'][1]['ordinary_world_signature_sha256']='bad'
    p=assess_pair(intact,cut);assert p['valid'] is False and p['status']=='INVALID_PREWRITE_WORLD_DIVERGENCE'

def test_first_divergence_cannot_be_stitched_from_other_owner():
    intact,cut=_identified_reports()
    # Keep written owner canonical tuple equal at first divergence; make OTHER differ instead.
    intact['tick_records'][5]['owners'][0]=_owner(*OWNER,pre='a',post='a',action=0);cut['tick_records'][5]['owners'][0]=_owner(*OWNER,pre='z',post='z',action=0)
    intact['tick_records'][5]['owners'][1]=_owner(*OTHER,action=3);cut['tick_records'][5]['owners'][1]=_owner(*OTHER,action=0)
    p=assess_pair(intact,cut);assert p['valid'] is False and p['status']=='FIRST_DIVERGENCE_OWNER_MISMATCH'

def test_owner_loss_before_m4_cannot_identify():
    intact,cut=_identified_reports()
    for i in range(8,PANEL_TICKS):cut['tick_records'][i]['owners']=[x for x in cut['tick_records'][i]['owners'] if x['entity_id']!=OWNER[0]]
    p=assess_pair(intact,cut);assert p['valid'] is True and p['evaluable'] is True and p['identified'] is False

def test_write_cut_nonzero_fails_closed():
    intact,cut=_identified_reports();cut['cumulative_updated_targets']=1
    with pytest.raises(ValueError):assess_pair(intact,cut)

def test_policy_final_intent_mismatch_prevents_m2_owner():
    intact,cut=_identified_reports();intact['tick_records'][5]['owners'][0]['policy_selected_matches_final_intent']=False
    p=assess_pair(intact,cut);assert p['status']=='FIRST_DIVERGENCE_OWNER_MISMATCH'

def test_panel_requires_both_fresh_cohorts():
    pairs=[]
    for seed in PANEL_SEEDS:
        p=assess_pair(*_identified_reports(seed));
        if seed in COHORTS['B']:p={**p,'identified':False,'status':'EVALUABLE_NO_COMPLETE_M0_M4_BRIDGE'}
        pairs.append(p)
    panel=assemble_panel(pairs);assert panel['repeatable_across_fresh_cohorts'] is False;assert panel['cohorts']['A']['supported'] is True;assert panel['cohorts']['B']['supported'] is False

def test_panel_success_requires_recurrence_not_rate_threshold():
    pairs=[]
    for seed in PANEL_SEEDS:
        p=assess_pair(*_identified_reports(seed));
        if seed not in (97801,97809):p={**p,'identified':False,'status':'EVALUABLE_NO_COMPLETE_M0_M4_BRIDGE'}
        pairs.append(p)
    panel=assemble_panel(pairs);assert panel['status']==SUCCESS_LABEL;assert panel['identified_pair_count']==2;assert panel['historical_rate_threshold_applied'] is False

def test_invalid_pair_fails_panel_closed():
    pairs=[assess_pair(*_identified_reports(seed)) for seed in PANEL_SEEDS];pairs[0]={**pairs[0],'valid':False,'identified':False}
    panel=assemble_panel(pairs);assert panel['status']=='INVALID_FAIL_CLOSED' and panel['repeatable_across_fresh_cohorts'] is False

def test_target_build_and_roundtrip_when_frozen():
    root=Path(__file__).resolve().parents[2];payload=build_target(project=root);assert payload['panel']['planned_arm_runs']==32;assert payload['owner_contract']['different_owner_stitching_forbidden'] is True;assert payload['execution_contract']['max_workers_allowed']==[0,16]
    target=Path(__file__).with_name('target.json')
    if target.exists():assert verify_target(project=root,target=target)['target_sha256']==payload['canonical_sha256']
