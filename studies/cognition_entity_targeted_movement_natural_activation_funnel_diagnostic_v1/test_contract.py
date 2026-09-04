from __future__ import annotations
import json,subprocess,sys,tempfile
from pathlib import Path
import pytest
STUDY=Path(__file__).resolve().parent; PROJECT=STUDY.parents[1]; sys.path.insert(0,str(STUDY)); sys.path.insert(0,str(PROJECT/'src'))
from contract import ALL_STAGE_ORDER,EXPOSURE_WINDOW_STEPS,LOG_ROOT,MAXIMUM_TOTAL_WORLD_STEPS,RESULT_ROOT,SEEDS,file_sha256,verify_target

def test_frozen_family_window_and_budget():
    assert SEEDS==tuple(range(420101,420133)); assert EXPOSURE_WINDOW_STEPS==1024; assert MAXIMUM_TOTAL_WORLD_STEPS==32768; assert ALL_STAGE_ORDER==('all_sources','requested','current_observed','valid_target','would_be_applied','steering_changed')
def test_fresh_audit_and_roots_absent():
    a=json.loads((STUDY/'fresh_seed_audit.json').read_text()); assert a['selected_family']=='420xxx' and a['candidate_seeds']==list(SEEDS); assert a['git_independent_selected_family_hits']==a['external_bounded_selected_family_hits']==0; assert a['simulation_step_calls_during_audit']==0; assert not RESULT_ROOT.exists() and not LOG_ROOT.exists()
def test_design_is_recording_only_no_rescue():
    d=json.loads((STUDY/'design_contract.json').read_text()); assert d['recording_only'] is True and d['exposure_window_steps']==1024 and d['maximum_total_world_steps']==32768; assert d['source_replacement'] is d['window_extension'] is d['run_until_hit'] is d['parameter_changes'] is False; assert d['structural_strata_observer_only'] is True and d['contact_effect_requalification'] is False
def test_target_immutable_and_source_bound():
    target=STUDY/'target.json'
    if not target.exists(): pytest.skip('target not frozen yet')
    info=verify_target(target); assert info['source_identity_count']>=40; before=file_sha256(target); p=subprocess.run([sys.executable,str(STUDY/'contract.py'),'write-target','--target',str(target)],cwd=PROJECT,capture_output=True,text=True); assert p.returncode!=0 and file_sha256(target)==before
def test_runner_assessor_single_use_text_contracts():
    r=(STUDY/'run_panel.py').read_text(); a=(STUDY/'independent_assessment.py').read_text(); assert 'formal result/log root exists; no rerun' in r and 'panel halted; no automatic rerun' in r; assert 'independent assessment is single-use' in a and 'dominant_source_support_loss_transition' in a
