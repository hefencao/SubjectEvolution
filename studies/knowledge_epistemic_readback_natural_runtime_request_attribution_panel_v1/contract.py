from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
PROJECT=Path(__file__).resolve().parents[2];STUDY=Path(__file__).resolve().parent
TARGET_PATH=STUDY/'target.json'
RESULT_ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_epistemic_readback_natural_runtime_request_attribution_panel_v1')
PANEL_SEEDS={'P1':tuple(range(653101,653133)),'P2':tuple(range(653133,653165))}
MAX_WORKERS=16
TARGET_SCHEMA='se-natural-epistemic-readback-runtime-request-attribution-panel-target-v1'
RAW_SOURCE_SCHEMA='se-natural-epistemic-readback-runtime-request-attribution-raw-source-v1'
RAW_EXECUTION_SCHEMA='se-natural-epistemic-readback-runtime-request-attribution-raw-execution-v1'
REVIEW=PROJECT/'studies/knowledge_epistemic_readback_runtime_request_attribution_panel_preregistration_review_v1/review.json'
REVIEW_SHA='5bbf2c786cf1c4e7d6fff64cf9923b986e86feec893a421ccf1dcf3684ad3c32'
PIPELINE=PROJECT/'studies/knowledge_epistemic_readback_runtime_request_attribution_panel_pipeline_preflight_v1/preflight.json'
PIPELINE_SHA='5ac30fdde2a55883d606471e4a4b9ceaba21bbc46e44cda0f81e1d2c2d3e586f'
BASELINE_REF='25f737a1af52'
def canonical_sha256(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def file_sha256(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def source_paths()->tuple[str,...]:return(
'docs/迭代/v0.667_post_repair_natural_epistemic_readback_runtime_request_attribution_panel_preregistration_source-first审查.md',
'docs/迭代/v0.668_post_repair_natural_epistemic_readback_runtime_request_attribution_panel_pipeline机械预检.md',
'studies/knowledge_epistemic_readback_runtime_request_attribution_panel_preregistration_review_v1/review.json',
'studies/knowledge_epistemic_readback_runtime_request_attribution_panel_preregistration_review_v1/fresh_identity_audit.json',
'studies/knowledge_epistemic_readback_runtime_request_attribution_panel_pipeline_preflight_v1/preflight.json',
'studies/knowledge_epistemic_readback_natural_runtime_request_attribution_panel_v1/core.py',
'studies/knowledge_epistemic_readback_natural_runtime_request_attribution_panel_v1/contract.py',
'studies/knowledge_epistemic_readback_natural_runtime_request_attribution_panel_v1/run_panel.py',
'studies/knowledge_epistemic_readback_natural_runtime_request_attribution_panel_v1/development_runner_preflight.py',
'studies/knowledge_epistemic_readback_natural_runtime_request_attribution_panel_v1/development_runner_preflight.json',
'studies/knowledge_epistemic_readback_natural_runtime_request_attribution_panel_v1/README.md',
'src/se/experiments/catalytic_feedback_network_incubation_f1.py','src/se/runtime/subject_vm_activation.py','src/se/runtime/subject_vm_epistemic_readback.py',
'src/se/subject_vm/activation.py','src/se/subject_vm/epistemic_readback.py','src/se/subject_vm/lifecycle.py','src/se/subject_vm/runtime.py','src/se/subject_vm/storage.py',
'src/se/knowledge/epistemic_packet.py','src/se/knowledge/epistemic_readback.py','pyproject.toml')
def build_target()->dict[str,Any]:
 review=json.loads(REVIEW.read_text());pipeline=json.loads(PIPELINE.read_text());dev=json.loads((STUDY/'development_runner_preflight.json').read_text())
 assert review['canonical_sha256']==REVIEW_SHA and pipeline['canonical_sha256']==PIPELINE_SHA
 identity=[{'path':p,'sha256':file_sha256(PROJECT/p)} for p in source_paths()]
 unsigned={'schema':TARGET_SCHEMA,'study_id':'SUBJECT-KNOWLEDGE-NATURAL-EPISTEMIC-READBACK-RUNTIME-REQUEST-ATTRIBUTION-PANEL-V1','evidence_class':'PREREGISTRATION','parent_experiment_id':'PREFLIGHT_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_RUNTIME_REQUEST_ATTRIBUTION_PANEL_PIPELINE','runtime_version':'0.290.0','baseline_ref':BASELINE_REF,
 'panels':{k:list(v) for k,v in PANEL_SEEDS.items()},'independent_source_unit':'world_seed','independent_source_count':64,'arm':'intact-lifetime-plasticity',
 'source_contract':{'source_search_phase_steps':191,'total_phase_horizon':192,'candidate':'first_alive_joint_structural_newborn_after_completed_phase_step','joint_structural_definition':'expressed_query_port_and_expressed_nonzero_request_gate','within_tick_tie_break':'lowest_offspring_entity_id','birth_exposure_denominator':'ordinary_births_at_risk_through_first_joint_source_inclusive_or_191_step_source_censor','source_selection_uses_future_request':False,'source_selection_uses_future_hit':False,'source_selection_uses_fitness_or_action_success':False,'final_192nd_phase_birth_is_not_source_eligible':True},
 'functional_attribution_contract':{'followup_world_steps':3,'readback_observations_per_complete_followup':6,'latest_full_followup_source_phase':189,'phase_190_191_source_incidence_retained':True,'phase_190_191_functional_right_censor_reason':'F1_HORIZON','source_lost_during_followup_source_incidence_retained':True,'source_lost_functional_right_censor_reason':'SOURCE_LOST','right_censored_source_not_counted_as_functional_negative':True,'fixed_followup_not_run_until_positive':True,'depth_basis':{'max_expressed_nodes':8,'edge_delay_max':1,'activation_period':1,'max_internal_microsteps':2,'observed_activation_depths':[1,2,4,5,7,8]},'focus_path_trace':'existing_activation_contribution_trace_plus_read_only_structural_path_snapshot'},
 'attribution_estimands':{'qualification_retry':False,'report_source_incidence_per_32_world_seeds':True,'report_birth_exposure_at_risk':True,'report_first_source_events_per_birth_exposure':True,'functional_denominator':'only_sources_with_complete_uncensored_three_step_followup','report_any_projection_paid_threshold_request_and_quantized_query_nonzero_within_complete_window':True,'report_first_nonzero_query_observation':True,'report_first_threshold_request_observation':True,'report_query_request_path_drive_depth_and_activation_contributions':True,'report_older_content_search_selection_exposure_secondary_only':True,'no_8_of_32_qualification_gate_applied':True},
 'frozen_parameters':{'request_threshold':0.5,'similarity_threshold':0.8,'readback_ordinary_ecological_mutation_probability':0.01,'readback_standing_bootstrap_forbidden':True},
 'runner_apparatus':{'shared_core_path':'studies/knowledge_epistemic_readback_natural_runtime_request_attribution_panel_v1/core.py','actual_runner_path':'studies/knowledge_epistemic_readback_natural_runtime_request_attribution_panel_v1/run_panel.py','actual_runner_development_preflight_canonical_sha256':dev['canonical_sha256'],'actual_runner_development_seeds':dev['development_seeds'],'actual_runner_development_passed':dev['mechanical_contract_passed']==dev['mechanical_contract_total'],'development_controlled_fixture_excluded_from_fresh_support':True},
 'execution_contract':{'single_cli_invocation':True,'runner_flag':'--run-panel','max_workers':MAX_WORKERS,'single_use_result_root':str(RESULT_ROOT),'result_root_absent_at_freeze':not RESULT_ROOT.exists(),'partial_to_final_atomic_per_seed':True,'automatic_resume_rerun_overwrite':False,'no_seed_replacement':True,'no_source_search_horizon_extension':True,'no_functional_followup_extension':True,'no_threshold_or_mutation_tuning':True,'651xxx_652xxx_rerun_forbidden':True,'fresh_execution_before_prereg_commit':False},
 'assessment_boundary':{'raw_execution_does_not_interpret_attribution':True,'assessment_is_separate_unit':True,'runtime_request_qualification_remains_false_before_and_after_this_diagnostic':True,'knowledge_utility_qualification':False,'selection_qualification':False,'V7_authorized':False},
 'source_identity':identity,'source_identity_count':len(identity)}
 return {**unsigned,'canonical_sha256':canonical_sha256(unsigned)}
def verify_target(path:Path=TARGET_PATH,*,require_result_root_absent:bool=True)->dict[str,Any]:
 d=json.loads(path.read_text());unsigned={k:v for k,v in d.items() if k!='canonical_sha256'}
 if canonical_sha256(unsigned)!=d['canonical_sha256']:raise RuntimeError('target canonical drift')
 if d['panels']!={k:list(v) for k,v in PANEL_SEEDS.items()}:raise RuntimeError('panel drift')
 for item in d['source_identity']:
  p=PROJECT/item['path']
  if not p.is_file() or file_sha256(p)!=item['sha256']:raise RuntimeError(f"source drift: {item['path']}")
 if require_result_root_absent and RESULT_ROOT.exists():raise RuntimeError('single-use attribution result root already exists')
 return {'target_sha256':d['canonical_sha256'],'independent_source_count':64,'source_identity_count':d['source_identity_count'],'result_root_absent':not RESULT_ROOT.exists()}
