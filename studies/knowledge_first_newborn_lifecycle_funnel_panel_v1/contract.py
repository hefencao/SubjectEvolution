from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
PROJECT=Path(__file__).resolve().parents[2]
STUDY=Path(__file__).resolve().parent
TARGET_PATH=STUDY/'target.json'
RESULT_ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_lifecycle_funnel_panel_v1')
PANEL_SEEDS={'P1':tuple(range(655101,655133)),'P2':tuple(range(655133,655165))}
MAX_WORKERS=16
BASELINE_REF='d4d8d2ab2f92'
TARGET_SCHEMA='se-first-newborn-lifecycle-funnel-target-v1'
INFO_REVIEW_SHA='96d153a1b3065c9ab6f879af8ea4b9d3e1690ae8262beefb40b7eb28c8b8d87a'
PIPELINE_PREFLIGHT_SHA='3342d852be962e1d4558b8fffd8b2c1b72c5c647543fd5ba9a8115bca0f27281'
PREREG_REVIEW_SHA='ef1ac8c1fa2091d04a8a8c206df36fe8c43b2ac32dd7fb279294c13167a9bf0e'
def canonical_sha256(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def file_sha256(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def source_paths()->tuple[str,...]:return(
 'docs/迭代/v0.681_post_repair_natural_epistemic_readback_first_newborn_lifecycle_funnel_observer机械预检.md',
 'docs/迭代/v0.682_post_repair_natural_epistemic_readback_first_newborn_lifecycle_funnel_information_value_source-first审查.md',
 'docs/迭代/v0.683_post_repair_natural_epistemic_readback_first_newborn_lifecycle_funnel_panel_pipeline机械预检.md',
 'docs/迭代/v0.684_post_repair_natural_epistemic_readback_first_newborn_lifecycle_funnel_preregistration_source-first审查.md',
 'studies/knowledge_first_newborn_lifecycle_funnel_observer_preflight_v1/preflight.py',
 'studies/knowledge_first_newborn_lifecycle_funnel_observer_preflight_v1/preflight.json',
 'studies/knowledge_first_newborn_lifecycle_funnel_information_value_review_v1/review.json',
 'studies/knowledge_first_newborn_lifecycle_funnel_information_value_review_v1/fresh_identity_audit.json',
 'studies/knowledge_first_newborn_lifecycle_funnel_panel_v1/core.py',
 'studies/knowledge_first_newborn_lifecycle_funnel_panel_v1/run_panel.py',
 'studies/knowledge_first_newborn_lifecycle_funnel_panel_v1/development_runner_preflight.json',
 'studies/knowledge_first_newborn_lifecycle_funnel_preregistration_review_v1/review.json',
 'studies/knowledge_first_newborn_lifecycle_funnel_panel_v1/contract.py',
 'studies/knowledge_first_newborn_lifecycle_funnel_panel_v1/formal_entrypoint.py',
 'studies/knowledge_epistemic_readback_activation_composition_preflight_v1/preflight.py',
 'src/se/experiments/catalytic_feedback_network_incubation_f1.py','src/se/policy.py','src/se/runtime/sim.py','src/se/runtime/reproduction.py','src/se/runtime/state.py','pyproject.toml')
def build_target()->dict[str,Any]:
 identity=[{'path':p,'sha256':file_sha256(PROJECT/p)} for p in source_paths()]
 unsigned={
  'schema':TARGET_SCHEMA,'study_id':'SUBJECT-FIRST-NEWBORN-LIFECYCLE-FUNNEL-PANEL-V1','evidence_class':'PREREGISTRATION','runtime_version':'0.290.0','baseline_ref':BASELINE_REF,
  'panels':{k:list(v) for k,v in PANEL_SEEDS.items()},'independent_source_unit':'world_seed','independent_source_count':64,'arm':'intact-lifetime-plasticity','phase_horizon':192,
  'source_contract':{'source':'first ordinary newborn after completed birth phase','within_phase_tie_break':'lowest stable entity_id','source_selection_uses_future_survival':False,'source_selection_uses_future_reproduction':False,'source_selection_uses_readback':False,'source_selection_uses_fitness':False,'source_absence_separate':True},
  'funnel_contract':{'formal_authority':'nonexclusive source-level stages','stage_fields':['energy_ready_any','fertility_ready_any','eligible_any','energy_and_fertility_each_any_without_overlap','attempt_any','success_any','direct_birth_any'],'support_fields':['source_policy_tick_count','death_phase','death_latency','death_cause','birth_energy','birth_fertility','max_energy_at_policy','max_fertility_at_policy_feature','first_energy_ready_phase','first_fertility_ready_phase','first_eligible_phase','first_attempt_phase','first_success_phase'],'category_secondary_only':True,'reproduce_mask_must_equal_same_tick_energy_and_fertility':True,'no_post_death_negative_imputation':True,'zero_positive_valid':True,'support_floor':None},
  'runner_apparatus':{'actual_runner_core':'studies/knowledge_first_newborn_lifecycle_funnel_panel_v1/run_panel.py:run_sources','formal_entrypoint':'studies/knowledge_first_newborn_lifecycle_funnel_panel_v1/formal_entrypoint.py','development_runner_preflight_sha256':PIPELINE_PREFLIGHT_SHA,'development_seeds':[5204,5205],'information_value_review_sha256':INFO_REVIEW_SHA,'preregistration_review_sha256':PREREG_REVIEW_SHA},
  'execution_contract':{'single_cli_invocation':True,'runner_flag':'--run-panel','max_workers':MAX_WORKERS,'single_use_result_root':str(RESULT_ROOT),'result_root_absent_at_freeze':True,'partial_to_final_atomic_per_seed':True,'automatic_resume_rerun_overwrite':False,'no_seed_replacement':True,'no_horizon_extension':True,'no_rate_or_newborn_energy_tuning':True,'fresh_execution_before_prereg_commit':False},
  'assessment_boundary':{'raw_execution_does_not_interpret_stage_prevalence':True,'assessment_is_separate_unit':True,'wilson95_per_stage':True,'panelwise_and_aggregate':True,'descriptive_stage_does_not_authorize_lifecycle_intervention':True,'readback_utility_qualification':False,'selection_qualification':False,'V7_authorized':False},
  'source_identity':identity,'source_identity_count':len(identity),
 }
 return {**unsigned,'canonical_sha256':canonical_sha256(unsigned)}
def verify_target(path:Path=TARGET_PATH)->dict[str,Any]:
 d=json.loads(path.read_text());unsigned={k:v for k,v in d.items() if k!='canonical_sha256'}
 if canonical_sha256(unsigned)!=d['canonical_sha256']:raise RuntimeError('target canonical drift')
 if d['panels']!={k:list(v) for k,v in PANEL_SEEDS.items()}:raise RuntimeError('panel drift')
 for item in d['source_identity']:
  p=PROJECT/item['path']
  if not p.is_file() or file_sha256(p)!=item['sha256']:raise RuntimeError(f"source drift: {item['path']}")
 return {'target_sha256':d['canonical_sha256'],'independent_source_count':d['independent_source_count'],'source_identity_count':d['source_identity_count']}
def verify_preexec(path:Path=TARGET_PATH)->dict[str,Any]:
 v=verify_target(path)
 if RESULT_ROOT.exists():raise RuntimeError('single-use lifecycle-funnel result root already exists')
 return {**v,'result_root_absent':True}
