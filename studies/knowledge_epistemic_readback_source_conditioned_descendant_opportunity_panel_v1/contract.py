from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
PROJECT=Path(__file__).resolve().parents[2];STUDY=Path(__file__).resolve().parent
TARGET_PATH=STUDY/'target.json'
RESULT_ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_epistemic_readback_source_conditioned_descendant_opportunity_panel_v1')
PANEL_SEEDS={'P1':tuple(range(654101,654133)),'P2':tuple(range(654133,654165))}
MAX_WORKERS=16
TARGET_SCHEMA='se-source-conditioned-descendant-opportunity-panel-target-v1'
RAW_SOURCE_SCHEMA='se-source-conditioned-descendant-opportunity-raw-source-v1'
RAW_EXECUTION_SCHEMA='se-source-conditioned-descendant-opportunity-raw-execution-v1'
REVIEW=PROJECT/'studies/knowledge_epistemic_readback_source_conditioned_descendant_opportunity_prereg_review_v1/review.json'
REVIEW_SHA='6057050ced71358e7c846e2b7ad0d780edc44cf0b786148de757973a19c12bb3'
PIPELINE=PROJECT/'studies/knowledge_epistemic_readback_source_conditioned_descendant_opportunity_preflight_v1/preflight.json'
PIPELINE_SHA='5d741dac4f8d76e604f8a0311eb7c486074d8cd9fa103c1ca10b88afbd0ccc7e'
BASELINE_REF='c66efdd66529'
def canonical_sha256(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def file_sha256(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def source_paths()->tuple[str,...]:return(
'docs/迭代/v0.675_post_repair_natural_epistemic_readback_source_conditioned_descendant_opportunity_panel机械预检.md',
'docs/迭代/v0.676_post_repair_natural_epistemic_readback_source_conditioned_descendant_opportunity_preregistration_source-first审查.md',
'studies/knowledge_epistemic_readback_source_conditioned_descendant_opportunity_preflight_v1/core.py',
'studies/knowledge_epistemic_readback_source_conditioned_descendant_opportunity_preflight_v1/preflight.json',
'studies/knowledge_epistemic_readback_source_conditioned_descendant_opportunity_prereg_review_v1/review.json',
'studies/knowledge_epistemic_readback_source_conditioned_descendant_opportunity_panel_v1/contract.py',
'studies/knowledge_epistemic_readback_source_conditioned_descendant_opportunity_panel_v1/run_panel.py',
'studies/knowledge_epistemic_readback_source_conditioned_descendant_opportunity_panel_v1/development_runner_preflight.py',
'studies/knowledge_epistemic_readback_source_conditioned_descendant_opportunity_panel_v1/development_runner_preflight.json',
'studies/knowledge_epistemic_readback_source_conditioned_descendant_opportunity_panel_v1/README.md',
'src/se/experiments/catalytic_feedback_network_incubation_f1.py','src/se/runtime/sim.py','src/se/runtime/state.py','src/se/runtime/birth_runtime.py','src/se/runtime/birth_heredity.py','src/se/subject_vm/runtime.py','src/se/subject_vm/lifecycle.py','pyproject.toml')
def build_target()->dict[str,Any]:
 review=json.loads(REVIEW.read_text());pipeline=json.loads(PIPELINE.read_text());dev=json.loads((STUDY/'development_runner_preflight.json').read_text())
 assert review['canonical_sha256']==REVIEW_SHA and pipeline['canonical_sha256']==PIPELINE_SHA
 identity=[{'path':p,'sha256':file_sha256(PROJECT/p)} for p in source_paths()]
 unsigned={'schema':TARGET_SCHEMA,'study_id':'SUBJECT-KNOWLEDGE-SOURCE-CONDITIONED-DESCENDANT-OPPORTUNITY-PANEL-V1','evidence_class':'PREREGISTRATION','parent_experiment_id':'REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_SOURCE_CONDITIONED_DESCENDANT_OPPORTUNITY_PREREGISTRATION','runtime_version':'0.290.0','baseline_ref':BASELINE_REF,
 'panels':{k:list(v) for k,v in PANEL_SEEDS.items()},'independent_source_unit':'world_seed','independent_source_count':64,'arm':'intact-lifetime-plasticity',
 'source_contract':{'total_phase_horizon':192,'candidate':'first_ordinary_newborn_after_completed_phase_step','within_tick_tie_break':'lowest_newborn_stable_entity_id','source_selection_uses_readback':False,'source_selection_uses_future_survival':False,'source_selection_uses_future_reproduction':False,'source_selection_uses_request':False,'source_selection_uses_hit':False,'source_selection_uses_fitness':False,'source_absence_retained':True,'source_absence_seed_replacement':False,'run_until_descendant':False},
 'estimands':{'source_availability_per_panel':True,'primary_conditional':'among source-available worlds, first ordinary newborn has at least one direct descendant by exact192','primary_denominator':'source_available_worlds_only','source_absent_is_not_descendant_negative':True,'secondary':['direct_descendant_count','descendant_lineage_birth_count','first_descendant_phase_step','source_birth_phase_step','source_endpoint_survival'],'report_panel_and_aggregate_wilson95':True,'zero_positive_execution_valid':True,'descendant_support_floor':None,'fresh653_readback_source_rate_for_planning_only':5/64},
 'frozen_environment':{'phase_horizon':192,'reproduction_schema':'unchanged_f1','reproduction_rate_tuning_forbidden':True,'readback_mutation_tuning_forbidden':True,'topology_mutation_tuning_forbidden':True,'standing_bootstrap_forbidden':True},
 'runner_apparatus':{'shared_core_path':'studies/knowledge_epistemic_readback_source_conditioned_descendant_opportunity_preflight_v1/core.py','actual_runner_path':'studies/knowledge_epistemic_readback_source_conditioned_descendant_opportunity_panel_v1/run_panel.py','actual_runner_development_preflight_canonical_sha256':dev['canonical_sha256'],'actual_runner_development_seeds':dev['development_seeds'],'actual_runner_development_passed':dev['mechanical_contract_passed']==dev['mechanical_contract_total']},
 'execution_contract':{'single_cli_invocation':True,'runner_flag':'--run-panel','max_workers':MAX_WORKERS,'single_use_result_root':str(RESULT_ROOT),'result_root_absent_at_freeze':not RESULT_ROOT.exists(),'partial_to_final_atomic_per_seed':True,'automatic_resume_rerun_overwrite':False,'no_seed_replacement':True,'no_horizon_extension':True,'no_rate_or_standing_tuning':True,'fresh_execution_before_prereg_commit':False},
 'assessment_boundary':{'raw_execution_does_not_interpret_opportunity':True,'assessment_is_separate_unit':True,'development_zero_descendants_not_prevalence':True,'runtime_request_qualification':False,'knowledge_utility_qualification':False,'selection_qualification':False,'V7_authorized':False},
 'source_identity':identity,'source_identity_count':len(identity)}
 return {**unsigned,'canonical_sha256':canonical_sha256(unsigned)}
def verify_target(path:Path=TARGET_PATH,*,require_result_root_absent:bool=True)->dict[str,Any]:
 d=json.loads(path.read_text());unsigned={k:v for k,v in d.items() if k!='canonical_sha256'}
 if canonical_sha256(unsigned)!=d['canonical_sha256']:raise RuntimeError('target canonical drift')
 if d['panels']!={k:list(v) for k,v in PANEL_SEEDS.items()}:raise RuntimeError('panel drift')
 for item in d['source_identity']:
  p=PROJECT/item['path']
  if not p.is_file() or file_sha256(p)!=item['sha256']:raise RuntimeError(f"source drift: {item['path']}")
 if require_result_root_absent and RESULT_ROOT.exists():raise RuntimeError('single-use descendant-opportunity result root already exists')
 return {'target_sha256':d['canonical_sha256'],'independent_source_count':64,'source_identity_count':d['source_identity_count'],'result_root_absent':not RESULT_ROOT.exists()}
