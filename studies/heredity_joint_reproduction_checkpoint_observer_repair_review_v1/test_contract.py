from __future__ import annotations
import importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('review',HERE/'run_review.py'); assert spec and spec.loader
M=importlib.util.module_from_spec(spec); spec.loader.exec_module(M)

def test_halt_is_mechanical_and_unassessed() -> None:
    r=M.build_review(); h=r['halt_provenance']
    assert r['simulation_runs']==r['simulation_step_calls']==r['fresh_supply_runs']==0
    assert r['partial_scientific_raw_interpreted'] is False
    assert h['started_seed_count']==h['partial_seed_count']==16
    assert h['final_seed_count']==h['seed_result_count']==0
    assert h['assessment_exists'] is False
    assert h['identical_failure_across_started_children'] is True
    assert h['scientific_verdict']=='NONE_MECHANICAL_HALT_BEFORE_FIRST_WORLD_STEP'

def test_localization_is_custom_resolver_checkpoint_compatibility_not_science() -> None:
    s=M.build_review()['source_localization']
    assert s['failure_is_shared_runtime_bug'] is False
    assert s['failure_is_scientific_negative'] is False
    assert s['failure_is_study_observer_checkpoint_compatibility_bug'] is True
    assert 'built-in DeterministicActionConflictResolver' in s['checkpoint_owner_rule']

def test_only_ephemeral_builtin_resolver_observer_is_admitted() -> None:
    r=M.build_review(); decisions={x['id']:x['decision'] for x in r['candidate_repairs']}
    assert decisions['built-in-resolver-with-ephemeral-study-recording-wrapper']=='ADMIT_STUDY_LOCAL_REPAIR'
    assert all(v=='REJECT' for k,v in decisions.items() if k!='built-in-resolver-with-ephemeral-study-recording-wrapper')
    a=r['admitted_repair_contract']; p=a['ephemeral_wrapper_identity_probe']
    assert a['shared_runtime_change'] is a['science_contract_change'] is False
    assert a['resolver_resolve_restored_before_save_full_checkpoint'] is True
    assert p['before_builtin_identity'] is p['during_ephemeral_wrapper_builtin_identity'] is p['after_restore_builtin_identity'] is True
    assert p['original_bound_method_restored'] is True and p['simulation_constructed'] is False

def test_fresh_replacement_requires_preflight_and_new_identity() -> None:
    r=M.build_review(); p=r['required_repair_preflight_before_fresh_freeze']; f=r['fresh_replacement_boundary']
    assert p['historical_nonfresh_source_only'] is True and p['fresh_seed_selection_before_preflight'] is False
    assert p['must_save_initial_tick0_full_checkpoint'] is True
    assert p['must_verify_prospective_scratch_joint_plan_equals_enabled_landmark_plan'] is True
    assert f['410xxx_permanently_retired'] is True and f['old_result_root_permanently_consumed'] is True
    assert f['new_target_required'] is f['new_fresh_family_required'] is f['new_result_root_required'] is f['new_log_dir_required'] is True

def test_claim_boundary_keeps_selection_v7_hold() -> None:
    d=M.build_review()['decision']
    assert d['admit_shared_runtime_change'] is False and d['admit_study_local_repair'] is True
    assert d['scientific_result_from_410xxx'] is False
    assert d['selection_qualification'] is d['V7_authorized'] is False
    assert d['next_component']==M.NEXT
