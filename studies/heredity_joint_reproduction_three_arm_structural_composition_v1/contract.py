from __future__ import annotations
import argparse, hashlib, json, math, statistics
from pathlib import Path
from typing import Any, Iterable
PROJECT=Path(__file__).resolve().parents[2]
STUDY=Path(__file__).resolve().parent
STUDY_ID='JOINT_REPRODUCTION_THREE_ARM_SUBJECTVM_STRUCTURAL_COMPOSITION_V1'
TARGET_SCHEMA='subjectevolution-joint-reproduction-three-arm-structural-composition-target-v1'
SEED_RESULT_SCHEMA='subjectevolution-joint-reproduction-three-arm-structural-composition-seed-result-v1'
EXECUTION_SCHEMA='subjectevolution-joint-reproduction-three-arm-structural-composition-execution-v1'
ASSESSMENT_SCHEMA='subjectevolution-joint-reproduction-three-arm-structural-composition-assessment-v1'
ARTIFACT_MANIFEST_SCHEMA='subjectevolution-joint-reproduction-three-arm-structural-composition-artifact-manifest-v1'
SEEDS=tuple(range(413101,413133))
EXPOSURE_WINDOW_STEPS=1024
POST_LANDMARK_FOLLOWUP_STEPS=1024
MINIMUM_EFFECTIVE_EXPOSURE_SOURCES=8
POSITIVE_SOURCE_FRACTION_REQUIRED=0.75
REQUIRED_POSITIVE_ALL_SOURCE_COUNT=24
MAXIMUM_TOTAL_WORLD_STEPS=131_168
TRANSACTION_INDEPENDENT_SCHEMA='independent-birth-v1'
TRANSACTION_JOINT_SCHEMA='local-reciprocal-joint-birth-v1'
RESULT_ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/heredity_joint_reproduction_three_arm_structural_composition_v1')
FRESH_AUDIT_FILE_SHA256='9137827cfdf703fd8356f8ea3b2bc7c49713c375068194508ca5fe201a63ae9d'
V3_TARGET_CANONICAL_SHA256='8fd01b8fa9771b1066be1a92aa8562448372c19b905d6e9186b2bb873798217a'
V3_TARGET_FILE_SHA256='b44d3df8a2d45342cd6af154a696d423b1e7c746f3189451f45c8e96fd06ba59'
ESTIMAND_REVIEW_CANONICAL_SHA256='7da123622ea7648ac4e65e2ed565e43fba217afce3335de388135ced9208e367'
ESTIMAND_REVIEW_FILE_SHA256='8a61df1b797f086d375914ca9654f9785ada5b2c152843ed3f5f04b831871ced'
STRUCTURAL_CUT_PREFLIGHT_CANONICAL_SHA256='8660fc1d18072426de0cd3b941d6a9c0727d37691e31790f3b6e4331059246aa'
STRUCTURAL_CUT_PREFLIGHT_FILE_SHA256='3b04022224b6454beb8ed04a0e4e301732493beabcf3d40b65b8750724617eab'
STRUCTURAL_CUT_SOURCE_FILE_SHA256='b9feb713ece55545998a1ac3d0a6b68637da2c3745dac810903dfd94ecbf29bd'

def canonical_sha256(value:Any)->str: return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def file_sha256(path:Path)->str: return hashlib.sha256(path.read_bytes()).hexdigest()
def classify_structural_deltas(values:Iterable[float],*,effective_exposure_source_count:int)->dict[str,Any]:
    vals=[float(v) for v in values]
    if len(vals)!=len(SEEDS) or any(not math.isfinite(v) for v in vals): raise ValueError('primary must contain all 32 finite source deltas')
    if effective_exposure_source_count<0 or effective_exposure_source_count>len(SEEDS): raise ValueError('effective exposure count outside panel')
    pos=sum(v>0 for v in vals); med=float(statistics.median(vals)); req=REQUIRED_POSITIVE_ALL_SOURCE_COUNT
    if effective_exposure_source_count<MINIMUM_EFFECTIVE_EXPOSURE_SOURCES:
        status='INSUFFICIENT_EFFECTIVE_JOINT_EXPOSURE_SUPPORT_NO_STRUCTURAL_EFFECT_SIGN_CLAIM'; evaluated=False; qualified=False
    else:
        evaluated=True; qualified=pos>=req and med>0
        status='DEVELOPMENT_GRADE_POSITIVE_SUBJECTVM_STRUCTURAL_COMPOSITION_DESCENDANT_ANCESTRY_EFFECT' if qualified else 'COMMON_EXPOSURE_SUPPORTED_POSITIVE_SUBJECTVM_STRUCTURAL_COMPOSITION_EFFECT_NOT_QUALIFIED'
    return {'status':status,'all_source_count':len(vals),'effective_exposure_source_count':effective_exposure_source_count,'minimum_effective_exposure_sources':MINIMUM_EFFECTIVE_EXPOSURE_SOURCES,'direction_evaluated':evaluated,'positive_all_source_D_SG_count':pos,'required_positive_all_source_D_SG_count':req,'all_source_D_SG_median':med,'positive_median_required':True,'effect_size_floor':None,'development_grade_positive_structural_composition_effect':qualified,'selection_qualification':False,'V7_authorized':False}

def _source_paths()->tuple[str,...]:
    f='studies/heredity_joint_reproduction_three_arm_structural_composition_v1'; core='studies/heredity_joint_reproduction_descendant_ancestry_fitness_v2'; endpoint='studies/heredity_joint_reproduction_ancestry_endpoint_scope_runner_v3'; cutdir='studies/heredity_joint_reproduction_subjectvm_structural_neutralization_preflight_v1'; v3='studies/heredity_joint_reproduction_descendant_ancestry_fitness_v3_formal'
    return (
      'docs/迭代/v0.502_joint_reproduction_contrast_exposure_estimand_identifiability_source-first审查.md','docs/迭代/v0.503_joint_reproduction_subjectvm_structural_neutralization_cut机械预检.md','docs/迭代/v0.504_joint_reproduction_three_arm_subjectvm_structural_composition_causal_panel预注册.md',
      'studies/heredity_joint_reproduction_contrast_exposure_estimand_review_v1/review.json',f'{cutdir}/report.json',f'{cutdir}/cut.py',f'{cutdir}/test_contract.py',
      f'{v3}/target.json',f'{v3}/contract.py',f'{v3}/run_panel.py',f'{v3}/independent_assessment.py',
      f'{core}/runner_core.py',f'{endpoint}/endpoint_observer.py','studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py',
      f'{f}/README.md',f'{f}/LOCAL_RUN_COMMANDS.md',f'{f}/study.json',f'{f}/fresh_seed_audit.json',f'{f}/contract.py',f'{f}/run_panel.py',f'{f}/independent_assessment.py',f'{f}/test_contract.py',
      'configs/mvp_small.json','src/se/cfg.py','src/se/config_identity.py','src/se/analysis/parity.py','src/se/checkpointing.py','src/se/evolution/lifecycle.py','src/se/evolution/progress.py','src/se/execution.py','src/se/intents.py','src/se/random_api.py','src/se/runtime/checkpointing.py','src/se/runtime/reproduction_transaction.py','src/se/runtime/reproduction_pairing.py','src/se/runtime/birth_runtime.py','src/se/runtime/birth_ancestry.py','src/se/runtime/birth_heredity.py','src/se/runtime/sim.py','src/se/runtime/state.py','src/se/subject_vm/storage.py'
    )

def _load_audit()->dict[str,Any]:
    p=STUDY/'fresh_seed_audit.json'
    if file_sha256(p)!=FRESH_AUDIT_FILE_SHA256: raise ValueError('fresh audit file drift')
    d=json.loads(p.read_text())
    if d.get('status')!='PASS' or d.get('selected_family')!='413xxx' or d.get('candidate_seeds')!=list(SEEDS) or d.get('all_candidate_seeds_unused') is not True or d.get('collisions')!=[]: raise ValueError('fresh audit content drift')
    if d.get('git_independent_selected_family_hits')!=0 or d.get('external_bounded_selected_family_hits')!=0 or d.get('candidate_outcome_data_read_for_selection') is not False or d.get('simulation_runs_during_audit')!=0 or d.get('simulation_step_calls_during_audit')!=0: raise ValueError('freshness zero-outcome contract drift')
    return d

def _verify_parent_contracts()->None:
    vp=PROJECT/'studies/heredity_joint_reproduction_descendant_ancestry_fitness_v3_formal/target.json'; er=PROJECT/'studies/heredity_joint_reproduction_contrast_exposure_estimand_review_v1/review.json'; pr=PROJECT/'studies/heredity_joint_reproduction_subjectvm_structural_neutralization_preflight_v1/report.json'; cp=PROJECT/'studies/heredity_joint_reproduction_subjectvm_structural_neutralization_preflight_v1/cut.py'
    if file_sha256(vp)!=V3_TARGET_FILE_SHA256 or json.loads(vp.read_text()).get('canonical_sha256')!=V3_TARGET_CANONICAL_SHA256: raise ValueError('v3 target drift')
    if file_sha256(er)!=ESTIMAND_REVIEW_FILE_SHA256 or json.loads(er.read_text()).get('review_canonical_sha256')!=ESTIMAND_REVIEW_CANONICAL_SHA256: raise ValueError('estimand review drift')
    if file_sha256(pr)!=STRUCTURAL_CUT_PREFLIGHT_FILE_SHA256 or json.loads(pr.read_text()).get('report_canonical_sha256')!=STRUCTURAL_CUT_PREFLIGHT_CANONICAL_SHA256: raise ValueError('structural cut preflight drift')
    if file_sha256(cp)!=STRUCTURAL_CUT_SOURCE_FILE_SHA256: raise ValueError('structural cut source drift')

def build_target(project:Path=PROJECT)->dict[str,Any]:
    audit=_load_audit(); _verify_parent_contracts()
    if RESULT_ROOT.exists(): raise FileExistsError('formal result root exists before prereg freeze')
    baseline={'config':'configs/mvp_small.json','world_override':{'initial_entities':24,'max_entities':64},'grid':[64,64],'periodic':True,'subject_vm_source':'studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py','thought_event_capacity_per_subject':64,'thought_event_retention_ticks':48,'standing_graph_bootstrap_same_all_arms':True,'environment_or_density_retuning':False}
    common={'runtime_transaction_schema':TRANSACTION_INDEPENDENT_SCHEMA,'exposure_window_steps':EXPOSURE_WINDOW_STEPS,'one_shared_independent_prehistory_per_source':True,'prospective_joint_plan_function':'se.runtime.reproduction_transaction.plan_joint_reproduction_birth_requests','effective_exposure_definition':'first prospective production plan with >=1 accepted two-participant joint event','hidden_body_subjectvm_lineage_fitness_outcome_used_for_exposure_selection':False,'no_exposure_by_fixed_window_all_treatment_deltas':0.0,'replacement_after_no_exposure':False,'adaptive_extension':False,'run_until_k_exposures':False}
    branch={'arms':{'I':TRANSACTION_INDEPENDENT_SCHEMA,'J':TRANSACTION_JOINT_SCHEMA,'J_SH0':TRANSACTION_JOINT_SCHEMA},'same_tick_start_checkpoint':True,'landmark_step_reexecuted_all_arms':True,'post_landmark_followup_steps_excluding_landmark':POST_LANDMARK_FOLLOWUP_STEPS,'J_and_J_SH0_runtime_config_exact':True,'J_SH0_cut_owner':'studies/heredity_joint_reproduction_subjectvm_structural_neutralization_preflight_v1/cut.py::apply_joint_newborn_structural_neutralization','J_SH0_cut_scope':'every committed joint newborn; no singleton','J_SH0_cut_source':'production compatibility carrier pre-birth SubjectVM structural snapshot','J_SH0_cut_timing':'post birth commit and ancestry publication; before newborn next SubjectVM activation','J_SH0_preserves_BODY_parentage_ancestry_transaction':True,'landmark_J_SH0_production_state_exact_to_J_before_cut':True,'worker_count_scientific_identity':False}
    estimands={'endpoint':'final_living_descendant_ancestry_mass_per_landmark_acting_parent','endpoint_time':'landmark plus 1024 additional steps','primary_all_source':{'name':'D_SG','formula':'J - J_SH0','all_predeclared_sources':True,'no_exposure_source_delta':0.0,'meaning':'SubjectVM two-parent structural-composition causal contribution'},'secondary_decomposition':{'D_full':'J - I','D_remaining':'J_SH0 - I','identity':'D_full = D_SG + D_remaining','identity_tolerance':1e-12},'secondary_exposed_conditional_D_SG':True,'pre_treatment_contrast_observer_only':True,'post_branch_contrast_mediator_only':True}
    support={'minimum_effective_joint_exposure_sources':MINIMUM_EFFECTIVE_EXPOSURE_SOURCES,'support_is_pre_treatment_only':True,'cut_byte_effectiveness_is_not_support_gate':True,'direction_values':'all 32 predeclared D_SG values','positive_source_fraction_required':POSITIVE_SOURCE_FRACTION_REQUIRED,'required_positive_all_source_count':REQUIRED_POSITIVE_ALL_SOURCE_COUNT,'positive_median_all_source_D_SG_required':True,'effect_size_floor':None,'positive_status':'DEVELOPMENT_GRADE_POSITIVE_SUBJECTVM_STRUCTURAL_COMPOSITION_DESCENDANT_ANCESTRY_EFFECT','nonpositive_status':'COMMON_EXPOSURE_SUPPORTED_POSITIVE_SUBJECTVM_STRUCTURAL_COMPOSITION_EFFECT_NOT_QUALIFIED','insufficient_status':'INSUFFICIENT_EFFECTIVE_JOINT_EXPOSURE_SUPPORT_NO_STRUCTURAL_EFFECT_SIGN_CLAIM','selection_qualification':False,'V7_authorized':False}
    validity={'no_seed_replacement':True,'no_window_extension':True,'no_run_until_k':True,'no_hidden_contrast_treatment_selection':True,'no_population_movement_mutation_radius_density_cost_capacity_retuning':True,'malformed_identity_or_cut_binding':'FAIL_CLOSED','runtime_exception_or_partial_source':'HALT_PANEL_NO_AUTOMATIC_RERUN','scientific_assessment_independent_raw_only':True}
    execution={'result_root':str(RESULT_ROOT),'result_root_absent_at_freeze':True,'single_use_result_root':True,'source_process_isolation':True,'max_workers_allowed':[0,16],'worker_count_scientific_identity':False,'first_child_failure_terminates_active_children':True,'partial_prefix':'_partial_seed_','final_source_prefix':'seed_','runner_scientific_assessment':False,'independent_raw_only_assessment':True,'assessment_single_use':True,'exposure_window_steps':EXPOSURE_WINDOW_STEPS,'post_landmark_followup_steps_excluding_landmark':POST_LANDMARK_FOLLOWUP_STEPS,'branch_steps_per_exposed_source':3*(1+POST_LANDMARK_FOLLOWUP_STEPS),'maximum_total_world_steps':MAXIMUM_TOTAL_WORLD_STEPS,'automatic_rerun_resume_overwrite_after_failure':False}
    unsigned={'schema':TARGET_SCHEMA,'study_id':STUDY_ID,'evidence_class':'PREREGISTRATION','parent_experiment_id':'PREFLIGHT_JOINT_REPRODUCTION_SUBJECTVM_STRUCTURAL_NEUTRALIZATION_CUT','runtime_version':'0.277.0','historical_v3_contract':{'canonical_sha256':V3_TARGET_CANONICAL_SHA256,'file_sha256':V3_TARGET_FILE_SHA256,'endpoint_horizon_reused_not_retuned':True},'estimand_review':{'canonical_sha256':ESTIMAND_REVIEW_CANONICAL_SHA256,'file_sha256':ESTIMAND_REVIEW_FILE_SHA256},'structural_cut_preflight':{'canonical_sha256':STRUCTURAL_CUT_PREFLIGHT_CANONICAL_SHA256,'file_sha256':STRUCTURAL_CUT_PREFLIGHT_FILE_SHA256,'cut_source_file_sha256':STRUCTURAL_CUT_SOURCE_FILE_SHA256,'mechanical_pass_used_as_effect_evidence':False},'source_panel':{'seeds':list(SEEDS),'source_count':len(SEEDS),'fresh_seed_audit':audit,'outcome_independent':True},'baseline_context':baseline,'common_prehistory_contract':common,'branch_contract':branch,'landmark_parent_cohort_contract':{'members':'all distinct acting parents in every accepted joint event on first effective exposure tick','defined_pre_treatment':True,'do_not_filter_by_hidden_contrast':True,'each_parent_initial_ancestry_credit':1.0,'normalize_by_parent_count':True,'exclude_original_parent_entity_ids_from_final_mass':True},'ancestry_observer_contract':{'materializer':'se.runtime.birth_ancestry materialized event via endpoint observer','legacy_lineage_id_used_for_primary':False,'single_parent_rule':'child_credit = parent_credit','two_parent_rule':'child_credit = 0.5*A + 0.5*B','study_local_credit_map':True},'estimands':estimands,'support_and_direction_contract':support,'validity_and_stop_contract':validity,'execution_contract':execution,'preregistration_execution':{'fresh_simulation_runs':0,'fresh_simulation_step_calls':0,'future_result_root_writes':0,'formal_assessment_performed':False,'shared_runtime_change':False,'fresh_execution_authorized_in_this_unit':False},'claim_boundary':'A future single-use fresh panel may qualify only a development-grade all-source causal contribution of SubjectVM two-parent structural composition to the preserved acting-parent descendant-ancestry endpoint. D_full and D_remaining remain decomposition summaries. Hidden contrast cannot select/censor sources; BODY-specific recombination, generic sexual-reproduction superiority, Selection and V7 are not qualified automatically.','selection_qualification':False,'V7_authorized':False,'source_identity':[{'path':r,'sha256':file_sha256(project/r)} for r in _source_paths()]}
    return {**unsigned,'canonical_sha256':canonical_sha256(unsigned)}

def verify_target(target:Path,project:Path=PROJECT)->dict[str,Any]:
    d=json.loads(target.read_text()); digest=d.get('canonical_sha256'); unsigned={k:v for k,v in d.items() if k!='canonical_sha256'}
    if d.get('schema')!=TARGET_SCHEMA or d.get('study_id')!=STUDY_ID or canonical_sha256(unsigned)!=digest: raise ValueError('target schema/canonical mismatch')
    if d['source_panel']['seeds']!=list(SEEDS) or d['source_panel']['source_count']!=len(SEEDS): raise ValueError('target source panel drift')
    if d['estimands']['primary_all_source']['name']!='D_SG' or d['estimands']['primary_all_source']['all_predeclared_sources'] is not True or d['estimands']['primary_all_source']['no_exposure_source_delta']!=0.0: raise ValueError('primary estimand drift')
    if d['support_and_direction_contract']['required_positive_all_source_count']!=REQUIRED_POSITIVE_ALL_SOURCE_COUNT or d['execution_contract']['maximum_total_world_steps']!=MAXIMUM_TOTAL_WORLD_STEPS: raise ValueError('direction/budget drift')
    if d['execution_contract']['result_root']!=str(RESULT_ROOT) or d['execution_contract']['result_root_absent_at_freeze'] is not True: raise ValueError('result root freeze drift')
    for row in d['source_identity']:
        if file_sha256(project/row['path'])!=row['sha256']: raise ValueError(f"source identity drift: {row['path']}")
    return {'target_sha256':digest,'target_file_sha256':file_sha256(target),'source_count':len(SEEDS),'source_identity_count':len(d['source_identity'])}

def write_target(path:Path)->dict[str,Any]:
    if path.exists(): raise FileExistsError('target already exists; immutable freeze forbids overwrite')
    if RESULT_ROOT.exists(): raise FileExistsError('formal result root exists before target freeze')
    d=build_target(); path.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n'); return verify_target(path)

def main()->None:
    ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest='cmd',required=True); w=sub.add_parser('write-target'); w.add_argument('--target',type=Path,default=STUDY/'target.json'); v=sub.add_parser('verify-target'); v.add_argument('--target',type=Path,default=STUDY/'target.json'); a=ap.parse_args(); print(json.dumps(write_target(a.target) if a.cmd=='write-target' else verify_target(a.target),ensure_ascii=False))
if __name__=='__main__': main()
