from __future__ import annotations
import importlib.util,json,math,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent

def load_contract():
    spec=importlib.util.spec_from_file_location('three_arm_structural_contract',HERE/'contract.py'); module=importlib.util.module_from_spec(spec); assert spec and spec.loader; sys.modules[spec.name]=module; spec.loader.exec_module(module); return module
C=load_contract()

def test_fresh_family_is_complete_outcome_independent_and_zero_simulation():
    a=json.loads((HERE/'fresh_seed_audit.json').read_text()); assert C.SEEDS==tuple(range(413101,413133)); assert a['candidate_seeds']==list(C.SEEDS) and a['selected_family']=='413xxx' and a['status']=='PASS'; assert a['all_candidate_seeds_unused'] is True and a['collisions']==[]; assert a['git_independent_selected_family_hits']==a['external_bounded_selected_family_hits']==0; assert a['candidate_outcome_data_read_for_selection'] is False and a['simulation_runs_during_audit']==a['simulation_step_calls_during_audit']==0 and a['prior_412xxx_reuse'] is False

def test_all_source_structural_direction_contract_and_budget():
    assert C.EXPOSURE_WINDOW_STEPS==C.POST_LANDMARK_FOLLOWUP_STEPS==1024; assert C.MAXIMUM_TOTAL_WORLD_STEPS==131168; assert C.REQUIRED_POSITIVE_ALL_SOURCE_COUNT==24
    insufficient=C.classify_structural_deltas([1.0]*32,effective_exposure_source_count=7); assert insufficient['direction_evaluated'] is False
    positive=C.classify_structural_deltas([1.0]*24+[0.0]*8,effective_exposure_source_count=8); assert positive['development_grade_positive_structural_composition_effect'] is True and positive['required_positive_all_source_D_SG_count']==24 and positive['effect_size_floor'] is None
    not_enough=C.classify_structural_deltas([1.0]*23+[0.0]*9,effective_exposure_source_count=32); assert not_enough['development_grade_positive_structural_composition_effect'] is False

def test_runner_has_three_arms_same_joint_runtime_and_post_birth_cut():
    text=(HERE/'run_panel.py').read_text(); assert "ARM_I='I'; ARM_J='J'; ARM_J_SH0='J_SH0'" in text; assert "arm_j,jmeta=RC.restore_branch" in text and "arm_h,hmeta=RC.restore_branch" in text; assert "schema=TRANSACTION_JOINT_SCHEMA" in text; assert 'CUT.snapshot_alive_structures' in text and 'CUT.apply_joint_newborn_structural_neutralization' in text; assert "arm_j.cfg!=arm_h.cfg" in text; assert 'J_SH0_production_landmark_exact_to_J_before_cut' in text; assert 'hidden_contrast_used_for_treatment_selection' in text

def test_runner_all_source_zero_rule_and_decomposition_are_explicit():
    text=(HERE/'run_panel.py').read_text(); assert "deltas={'D_full':0.0,'D_SG':0.0,'D_remaining':0.0,'identity_residual':0.0}" in text; assert "d_full=vj-vi; d_sg=vj-vh; d_remaining=vh-vi" in text; assert "abs(residual)>1e-12" in text; assert "'primary_delta':d_sg" in text

def test_assessor_uses_all_32_D_SG_and_never_cut_effectiveness_as_gate():
    text=(HERE/'independent_assessment.py').read_text(); assert "all_sg=[float(r['deltas']['D_SG']) for r in records]" in text; assert 'classify_structural_deltas(all_sg,effective_exposure_source_count=len(exposed))' in text; assert "'post_treatment_cut_effectiveness_used_as_censor_or_gate':False" in text; assert "'hidden_contrast_used_for_source_or_treatment_selection':False" in text; assert 'independent assessment is single-use' in text

def test_prefreeze_source_identity_surface_exists_unique_and_result_root_absent():
    paths=C._source_paths(); assert len(paths)==len(set(paths)); assert [p for p in paths if not (C.PROJECT/p).is_file()]==[]; assert not C.RESULT_ROOT.exists()

def test_parent_estimand_and_cut_preflight_are_frozen_mechanical_inputs_only():
    C._verify_parent_contracts(); assert C.ESTIMAND_REVIEW_CANONICAL_SHA256=='7da123622ea7648ac4e65e2ed565e43fba217afce3335de388135ced9208e367'; assert C.STRUCTURAL_CUT_PREFLIGHT_CANONICAL_SHA256=='8660fc1d18072426de0cd3b941d6a9c0727d37691e31790f3b6e4331059246aa'

def test_target_when_frozen_is_zero_execution_single_use_and_exact_primary():
    p=HERE/'target.json'
    if not p.exists(): return
    info=C.verify_target(p); t=json.loads(p.read_text()); assert info['source_count']==32; assert t['preregistration_execution']['fresh_simulation_runs']==t['preregistration_execution']['fresh_simulation_step_calls']==0; assert t['preregistration_execution']['fresh_execution_authorized_in_this_unit'] is False; assert t['estimands']['primary_all_source']=={'name':'D_SG','formula':'J - J_SH0','all_predeclared_sources':True,'no_exposure_source_delta':0.0,'meaning':'SubjectVM two-parent structural-composition causal contribution'}; assert t['branch_contract']['J_and_J_SH0_runtime_config_exact'] is True; assert t['execution_contract']['single_use_result_root'] is True and t['selection_qualification'] is t['V7_authorized'] is False
