from __future__ import annotations
import json, sys
from pathlib import Path
STUDY=Path(__file__).resolve().parent; PROJECT=STUDY.parents[1]
sys.path[:0]=[str(STUDY),str(PROJECT/'src')]
from recorder import STAGES

def r(): return json.loads((STUDY/'preflight.json').read_text())

def test_pass_and_no_fresh_science():
    x=r(); assert x['status']=='PASS' and x['mechanical_seed']==5380001 and x['mechanical_seed_is_420_panel_seed'] is False
    assert x['fresh_scientific_runs']==x['fresh_scientific_world_steps']==0 and x['frozen_420_source_rerun'] is False
    assert x['shared_runtime_or_config_change'] is False and x['future_seed_family_selected'] is False

def test_synthetic_stage_separation():
    x=r()['synthetic_contract']; expected={
      'matched':[1,1,1,1,1,1,1],'action_mismatch':[1,1,1,1,0,0,0],'unbound_target':[1,1,1,0,0,0,0],
      'non_move_candidate':[1,1,0,0,0,0,0],'ambiguous_action':[1,0,0,0,0,0,0],'no_operation':[0,0,0,0,0,0,0]}
    for name,values in expected.items(): assert [x[name]['stage_counts'][k] for k in STAGES]==values
    assert x['ambiguous_action']['payload']['accounting_totals']['ambiguous_action_rows']==1
    assert x['unbound_target']['payload']['candidate_route_any_rows']==1 and x['unbound_target']['stage_counts']['requested']==0

def test_no_operation_does_not_repeat_prior_tick():
    x=r()['synthetic_contract']['matched_then_no_operation']; assert x['after']['calls']==2
    assert x['after']['stage_counts']==x['before']['stage_counts']; assert x['after']['accounting_totals']==x['before']['accounting_totals']

def test_real_observer_is_two_step_state_neutral():
    x=r()['integration']; assert x['checkpoint_prestate_exact'] and x['two_step_state_exact'] and x['same_frozen_bearing_cut_both_branches']
    assert x['mechanical_simulation_instances']==3 and x['mechanical_world_step_calls']==4
    assert len(x['step_reports'])==2 and all(v['intent_exact'] and v['resolution_exact'] and v['bearing_cut_audit_exact'] for v in x['step_reports'])

def test_claim_boundary():
    x=r(); assert 'does not measure fresh natural request supply' in x['claim_boundary']; assert 'Selection/V7' in x['claim_boundary']
