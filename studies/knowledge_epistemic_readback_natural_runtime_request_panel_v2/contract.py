from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
PROJECT=Path(__file__).resolve().parents[2]; STUDY=Path(__file__).resolve().parent
TARGET_PATH=STUDY/'target.json'
RESULT_ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_epistemic_readback_natural_runtime_request_panel_v2')
PANEL_SEEDS={'P1':tuple(range(652101,652133)),'P2':tuple(range(652133,652165))}
MAX_WORKERS=16; TARGET_SCHEMA='se-natural-epistemic-readback-runtime-request-panel-target-v2'; RAW_SOURCE_SCHEMA='se-natural-epistemic-readback-runtime-request-raw-source-v2'; RAW_EXECUTION_SCHEMA='se-natural-epistemic-readback-runtime-request-raw-execution-v2'
REVIEW=PROJECT/'studies/knowledge_epistemic_readback_runtime_request_replacement_fresh_review_v1/review.json'
REVIEW_SHA='5eb4c9f264cf93dfa581f4b74324c35f7944cdfc329f799ece80fc9bcf7e6b87'
BASELINE_REF='7471d54f7292'
def canonical_sha256(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def file_sha256(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def source_paths()->tuple[str,...]:return(
'docs/迭代/v0.660_post_repair_natural_epistemic_readback_runtime_request_replacement_fresh_source-first审查.md',
'studies/knowledge_epistemic_readback_runtime_request_replacement_fresh_review_v1/review.json','studies/knowledge_epistemic_readback_runtime_request_replacement_fresh_review_v1/fresh_identity_audit.json',
'docs/迭代/v0.659_post_repair_natural_epistemic_readback_runtime_request_runner_apparatus机械预检.md','studies/knowledge_epistemic_readback_runtime_request_runner_apparatus_v2/core.py','studies/knowledge_epistemic_readback_runtime_request_runner_apparatus_v2/preflight.json',
'studies/knowledge_epistemic_readback_natural_runtime_request_panel_v2/contract.py','studies/knowledge_epistemic_readback_natural_runtime_request_panel_v2/run_panel.py','studies/knowledge_epistemic_readback_natural_runtime_request_panel_v2/development_runner_preflight.py','studies/knowledge_epistemic_readback_natural_runtime_request_panel_v2/development_runner_preflight.json','studies/knowledge_epistemic_readback_natural_runtime_request_panel_v2/README.md',
'src/se/experiments/catalytic_feedback_network_incubation_f1.py','src/se/runtime/subject_vm_activation.py','src/se/runtime/subject_vm_epistemic_readback.py','src/se/subject_vm/epistemic_readback.py','src/se/subject_vm/runtime.py','src/se/knowledge/epistemic_readback.py','src/se/knowledge/diagnostics.py','pyproject.toml')
def build_target()->dict[str,Any]:
 review=json.loads(REVIEW.read_text()); assert review['canonical_sha256']==REVIEW_SHA
 dev=json.loads((STUDY/'development_runner_preflight.json').read_text())
 identity=[{'path':p,'sha256':file_sha256(PROJECT/p)} for p in source_paths()]
 unsigned={'schema':TARGET_SCHEMA,'study_id':'SUBJECT-KNOWLEDGE-NATURAL-EPISTEMIC-READBACK-RUNTIME-REQUEST-PANEL-V2','evidence_class':'PREREGISTRATION','parent_experiment_id':'REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_RUNTIME_REQUEST_REPLACEMENT_FRESH_IDENTITY','runtime_version':'0.290.0','baseline_ref':BASELINE_REF,
 'panels':{k:list(v) for k,v in PANEL_SEEDS.items()},'independent_source_unit':'world_seed','independent_source_count':64,'arm':'intact-lifetime-plasticity',
 'source_contract':{'source_search_phase_steps':191,'followup_phase_steps':1,'total_phase_horizon':192,'candidate':'first_alive_joint_structural_newborn_after_completed_phase_step','joint_structural_definition':'expressed_query_port_and_expressed_nonzero_request_gate','within_tick_tie_break':'lowest_offspring_entity_id','source_selection_uses_future_request':False,'source_selection_uses_future_hit':False,'source_selection_uses_fitness_or_action_success':False,'final_192nd_phase_birth_is_not_source_eligible':True,'focus_observation':'exact_next_f1_phase_activation_only'},
 'primary_estimand':{'event':'projection_paid_and_threshold_requested_and_quantized_query_nonzero','source_availability_floor_per_panel':8,'runtime_request_floor_per_panel':8,'valid_execution_minimum_positive':0,'source_availability_denominator':'all_32_world_seeds','request_support_denominator':'all_32_world_seeds','conditional_request_rate_also_reported':True,'older_content_opportunity_secondary_only':True,'selection_and_exposure_secondary_only':True},
 'frozen_parameters':{'request_threshold':0.5,'similarity_threshold':0.8,'readback_ordinary_ecological_mutation_probability':0.01,'readback_standing_bootstrap_forbidden':True},
 'runner_apparatus':{'shared_core_path':'studies/knowledge_epistemic_readback_runtime_request_runner_apparatus_v2/core.py','actual_runner_development_preflight_canonical_sha256':dev['canonical_sha256'],'actual_runner_development_seeds':dev['development_seeds'],'actual_runner_development_passed':dev['mechanical_contract_passed']==dev['mechanical_contract_total']},
 'execution_contract':{'single_cli_invocation':True,'runner_flag':'--run-panel','max_workers':MAX_WORKERS,'single_use_result_root':str(RESULT_ROOT),'result_root_absent_at_freeze':not RESULT_ROOT.exists(),'partial_to_final_atomic_per_seed':True,'automatic_resume_rerun_overwrite':False,'no_seed_replacement':True,'no_search_horizon_extension':True,'no_followup_extension_after_negative_first_activation':True,'no_threshold_or_mutation_tuning':True,'651xxx_rerun_forbidden':True,'fresh_execution_before_prereg_commit':False},
 'assessment_boundary':{'raw_execution_does_not_interpret_floors':True,'assessment_is_separate_unit':True,'runtime_request_qualification_before_assessment':False,'knowledge_utility_qualification':False,'selection_qualification':False,'V7_authorized':False},
 'source_identity':identity,'source_identity_count':len(identity)}
 return {**unsigned,'canonical_sha256':canonical_sha256(unsigned)}
def verify_target(path:Path=TARGET_PATH,*,require_result_root_absent:bool=True)->dict[str,Any]:
 d=json.loads(path.read_text()); unsigned={k:v for k,v in d.items() if k!='canonical_sha256'}
 if canonical_sha256(unsigned)!=d['canonical_sha256']:raise RuntimeError('target canonical drift')
 if d['panels']!={k:list(v) for k,v in PANEL_SEEDS.items()}:raise RuntimeError('panel drift')
 for item in d['source_identity']:
  p=PROJECT/item['path']
  if not p.is_file() or file_sha256(p)!=item['sha256']:raise RuntimeError(f"source drift: {item['path']}")
 if require_result_root_absent and RESULT_ROOT.exists():raise RuntimeError('single-use replacement result root already exists')
 return {'target_sha256':d['canonical_sha256'],'independent_source_count':64,'source_identity_count':d['source_identity_count'],'result_root_absent':not RESULT_ROOT.exists()}
