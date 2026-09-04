from __future__ import annotations
import importlib.util, json, sys
from pathlib import Path
STUDY=Path(__file__).resolve().parent
PROJECT=STUDY.parents[1]
sys.path.insert(0,str(STUDY)); sys.path.insert(0,str(PROJECT/'src'))
from recorder import STAGES

def load_report(): return json.loads((STUDY/'preflight.json').read_text())

def test_preflight_pass_and_no_fresh_science():
    r=load_report(); assert r['status']=='PASS'; assert r['mechanical_seed']==5330001
    assert r['mechanical_seed_is_419_panel_seed'] is False
    assert r['fresh_scientific_runs']==r['fresh_scientific_world_steps']==0
    assert r['frozen_419_source_rerun'] is False and r['scientific_assessment_performed'] is False
    assert r['shared_runtime_or_config_change'] is False and r['future_seed_family_selected'] is False

def test_no_hit_1024_funnel_is_persisted():
    r=load_report(); p=r['no_hit_payload']; assert p['calls']==1024 and p['steering_effective'] is False
    assert p['stage_counts']=={'requested':1024,'current_observed':0,'valid_target':0,'would_be_applied':0,'steering_changed':0,'invalid_target':1024}
    assert p['first_hit_tick']['requested']==0 and p['first_hit_tick']['steering_changed'] is None
    assert set(p['stage_counts'])==set(STAGES)

def test_real_sim_recorder_is_semantically_neutral():
    r=load_report(); x=r['integration']
    assert x['checkpoint_authoritative_state_exact'] and x['intent_exact'] and x['resolution_exact'] and x['bearing_cut_restore_exact']
    assert x['mechanical_simulation_instances']==3 and x['mechanical_world_step_calls']==2
    assert x['stable_target_pair_exact'] and x['structural_stratum_observer_only']
    assert x['recorder_payload']['stage_counts']=={'requested':1,'current_observed':1,'valid_target':1,'would_be_applied':1,'steering_changed':1,'invalid_target':0}

def test_scientific_contract_not_rescued():
    r=load_report(); assert r['exposure_window_steps']==1024
    assert r['future_primary_changed'] is False and r['future_gate_changed'] is False
    assert 'does not measure natural 419/any fresh supply' in r['claim_boundary']
