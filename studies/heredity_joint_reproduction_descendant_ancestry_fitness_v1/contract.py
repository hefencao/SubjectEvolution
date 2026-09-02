from __future__ import annotations
import argparse, hashlib, json, math, statistics
from pathlib import Path
from typing import Any, Iterable

PROJECT=Path(__file__).resolve().parents[2]
STUDY=Path(__file__).resolve().parent
STUDY_ID='JOINT_REPRODUCTION_DESCENDANT_ANCESTRY_FITNESS_V1'
TARGET_SCHEMA='subjectevolution-joint-reproduction-descendant-ancestry-fitness-target-v1'
SEED_RESULT_SCHEMA='subjectevolution-joint-reproduction-descendant-ancestry-fitness-seed-result-v1'
EXECUTION_SCHEMA='subjectevolution-joint-reproduction-descendant-ancestry-fitness-execution-v1'
ASSESSMENT_SCHEMA='subjectevolution-joint-reproduction-descendant-ancestry-fitness-assessment-v1'
ARTIFACT_MANIFEST_SCHEMA='subjectevolution-joint-reproduction-descendant-ancestry-fitness-artifact-manifest-v1'
SEEDS=tuple(range(410101,410133))
EXPOSURE_WINDOW_STEPS=1024
POST_LANDMARK_FOLLOWUP_STEPS=1024
MINIMUM_EFFECTIVE_EXPOSURE_SOURCES=8
POSITIVE_SOURCE_FRACTION_REQUIRED=0.75
MAXIMUM_TOTAL_WORLD_STEPS=98_368
BLUEPRINT_CANONICAL_SHA256='a368b3f8431d9d2b73885bad21150fde09880243d059a6a4ea5df1896d8f8f52'
BLUEPRINT_FILE_SHA256='bdd3e184fd6386acd3f366aa1707ce5995ff2ca1c79b6ed84833dabcf55f995e'
REVIEW_CANONICAL_SHA256='fb6d6977c86439485cac51a7ad77983208c7131f649125dc7c09b78bb49d18a5'
REVIEW_FILE_SHA256='906ef0e2a3a1a9bb41eb1892b62d67ed3d66c783ab636e7d65de7b07265abb3d'
FRESH_AUDIT_FILE_SHA256='8f513bf34ded7624ec29a9bbefb7581faa5d8649742e156704718c3a28e91691'
TRANSACTION_INDEPENDENT_SCHEMA='independent-birth-v1'
TRANSACTION_JOINT_SCHEMA='local-reciprocal-joint-birth-v1'
GENETIC_EXCHANGE_DISABLED_SCHEMA='disabled'
RESULT_ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/heredity_joint_reproduction_descendant_ancestry_fitness_v1')

def canonical_sha256(value:Any)->str:
 return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def file_sha256(path:Path)->str:return hashlib.sha256(path.read_bytes()).hexdigest()
def required_positive_sources(n:int)->int:
 if n<0: raise ValueError('exposure source count must be non-negative')
 return int(math.ceil(POSITIVE_SOURCE_FRACTION_REQUIRED*n))
def classify_primary_deltas(values:Iterable[float])->dict[str,Any]:
 vals=[float(v) for v in values]
 if any(not math.isfinite(v) for v in vals): raise ValueError('primary deltas must be finite')
 n=len(vals); pos=sum(v>0 for v in vals); med=float(statistics.median(vals)) if vals else None; req=required_positive_sources(n)
 if n<MINIMUM_EFFECTIVE_EXPOSURE_SOURCES:
  status='INSUFFICIENT_EFFECTIVE_JOINT_EXPOSURE_SUPPORT_NO_EFFECT_SIGN_CLAIM'; evaluated=False; qualified=False
 else:
  evaluated=True; qualified=pos>=req and med is not None and med>0
  status='DEVELOPMENT_GRADE_POSITIVE_JOINT_PARENT_DESCENDANT_ANCESTRY_EFFECT' if qualified else 'COMMON_EXPOSURE_SUPPORTED_POSITIVE_JOINT_PARENT_DESCENDANT_ANCESTRY_EFFECT_NOT_QUALIFIED'
 return {'status':status,'effective_exposure_source_count':n,'minimum_effective_exposure_sources':MINIMUM_EFFECTIVE_EXPOSURE_SOURCES,'direction_evaluated':evaluated,'positive_primary_delta_source_count':pos,'required_positive_primary_delta_source_count':req,'primary_delta_median':med,'positive_median_required':True,'effect_size_floor':None,'development_grade_positive_effect':qualified,'selection_qualification':False,'V7_authorized':False}

def _source_paths()->tuple[str,...]:
 b='studies/heredity_joint_reproduction_descendant_ancestry_fitness_v1'
 return (
  'docs/迭代/v0.491_local_reciprocal_joint_reproduction_scientific_activation_estimand_source-first审查.md',
  'docs/迭代/v0.492_fresh_local_reciprocal_joint_reproduction_descendant_ancestry_fitness预注册.md',
  'studies/heredity_joint_reproduction_scientific_activation_estimand_review_v1/review.json',
  'studies/heredity_joint_reproduction_scientific_activation_estimand_review_v1/preregistration_blueprint.json',
  'studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py',
  f'{b}/README.md',f'{b}/LOCAL_RUN_COMMANDS.md',f'{b}/study.json',f'{b}/fresh_seed_audit.json',f'{b}/contract.py',f'{b}/run_panel.py',f'{b}/independent_assessment.py',f'{b}/test_contract.py',
  'configs/mvp_small.json','src/se/cfg.py','src/se/config_identity.py','src/se/analysis/parity.py','src/se/checkpointing.py','src/se/evolution/lifecycle.py','src/se/evolution/progress.py','src/se/execution.py','src/se/intents.py','src/se/random_api.py','src/se/runtime/checkpointing.py','src/se/runtime/reproduction_transaction.py','src/se/runtime/reproduction_pairing.py','src/se/runtime/birth_runtime.py','src/se/runtime/birth_ancestry.py','src/se/runtime/sim.py','src/se/runtime/state.py',
 )

def _load_blueprint()->dict[str,Any]:
 p=PROJECT/'studies/heredity_joint_reproduction_scientific_activation_estimand_review_v1/preregistration_blueprint.json'
 if file_sha256(p)!=BLUEPRINT_FILE_SHA256: raise ValueError('v0.491 blueprint file drift')
 d=json.loads(p.read_text()); stored=d.get('canonical_sha256'); unsigned={k:v for k,v in d.items() if k!='canonical_sha256'}
 if stored!=BLUEPRINT_CANONICAL_SHA256 or canonical_sha256(unsigned)!=stored: raise ValueError('v0.491 blueprint canonical drift')
 return d

def _load_fresh_audit()->dict[str,Any]:
 p=STUDY/'fresh_seed_audit.json'
 if file_sha256(p)!=FRESH_AUDIT_FILE_SHA256: raise ValueError('fresh seed audit file drift')
 d=json.loads(p.read_text())
 if d.get('status')!='PASS' or d.get('selected_family')!='410xxx' or d.get('candidate_seeds')!=list(SEEDS): raise ValueError('fresh seed audit content drift')
 if d.get('candidate_outcome_data_read_for_selection') is not False or d.get('simulation_runs_during_audit')!=0: raise ValueError('freshness selection violated zero-outcome contract')
 return d

def build_target(project:Path=PROJECT)->dict[str,Any]:
 blueprint=_load_blueprint(); audit=_load_fresh_audit()
 if blueprint['source_panel']['fresh_source_count']!=len(SEEDS): raise ValueError('blueprint source count drift')
 if blueprint['common_prehistory_contract']['exposure_window_steps']!=EXPOSURE_WINDOW_STEPS: raise ValueError('blueprint exposure window drift')
 if blueprint['branch_contract']['post_landmark_followup_steps_excluding_landmark']!=POST_LANDMARK_FOLLOWUP_STEPS: raise ValueError('blueprint followup drift')
 if blueprint['maximum_execution_budget']['maximum_total_world_steps']!=MAXIMUM_TOTAL_WORLD_STEPS: raise ValueError('blueprint budget drift')
 unsigned={
  'schema':TARGET_SCHEMA,'study_id':STUDY_ID,'evidence_class':'PREREGISTRATION','parent_experiment_id':'PREREGISTER_FRESH_LOCAL_RECIPROCAL_JOINT_REPRODUCTION_DESCENDANT_ANCESTRY_FITNESS_PANEL','runtime_version':'0.277.0',
  'review':{'canonical_sha256':REVIEW_CANONICAL_SHA256,'file_sha256':REVIEW_FILE_SHA256},'blueprint':{'canonical_sha256':BLUEPRINT_CANONICAL_SHA256,'file_sha256':BLUEPRINT_FILE_SHA256},
  'source_panel':{'seeds':list(SEEDS),'source_count':len(SEEDS),'fresh_seed_audit':audit,'outcome_independent':True,'replacement_after_no_exposure':False,'adaptive_extension':False,'run_until_k_exposures':False},
  'baseline_context':blueprint['baseline_context'],'common_prehistory_contract':blueprint['common_prehistory_contract'],'branch_contract':blueprint['branch_contract'],'landmark_parent_cohort_contract':blueprint['landmark_parent_cohort_contract'],'ancestry_observer_contract':blueprint['ancestry_observer_contract'],'estimands':blueprint['estimands'],'support_and_direction_contract':blueprint['support_and_direction_contract'],'validity_and_stop_contract':blueprint['validity_and_stop_contract'],
  'execution_contract':{'result_root':str(RESULT_ROOT),'result_root_absent_at_freeze':not RESULT_ROOT.exists(),'single_use_result_root':True,'source_process_isolation':True,'max_workers_allowed':[0,16],'worker_count_scientific_identity':False,'first_child_failure_terminates_active_children':True,'partial_prefix':'_partial_seed_','final_source_prefix':'seed_','runner_scientific_assessment':False,'independent_raw_only_assessment':True,'assessment_single_use':True,'exposure_window_steps':EXPOSURE_WINDOW_STEPS,'post_landmark_followup_steps_excluding_landmark':POST_LANDMARK_FOLLOWUP_STEPS,'branch_steps_per_exposed_source':2*(1+POST_LANDMARK_FOLLOWUP_STEPS),'maximum_total_world_steps':MAXIMUM_TOTAL_WORLD_STEPS,'automatic_rerun_after_failure':False},
  'mechanical_preflight':{'preregistration_simulation_runs':0,'preregistration_simulation_step_calls':0,'formal_result_root_absent':not RESULT_ROOT.exists(),'shared_runtime_change':False,'replay_identity_comparator_owner':'src/se/analysis/parity.py::_semantic_leaves','replay_identity_exact_path_type_value':True,'fresh_410_panel_unexecuted':True},
  'claim_boundary':blueprint['claim_boundary'],'selection_qualification':False,'V7_authorized':False,
  'source_identity':[{'path':r,'sha256':file_sha256(project/r)} for r in _source_paths()],
 }
 return {**unsigned,'canonical_sha256':canonical_sha256(unsigned)}

def verify_target(target:Path,project:Path=PROJECT)->dict[str,Any]:
 d=json.loads(target.read_text()); digest=d.get('canonical_sha256'); unsigned={k:v for k,v in d.items() if k!='canonical_sha256'}
 if d.get('schema')!=TARGET_SCHEMA or d.get('study_id')!=STUDY_ID or canonical_sha256(unsigned)!=digest: raise ValueError('target schema/canonical mismatch')
 if d['source_panel']['seeds']!=list(SEEDS) or d['source_panel']['source_count']!=len(SEEDS): raise ValueError('target seed panel drift')
 if d['execution_contract']['maximum_total_world_steps']!=MAXIMUM_TOTAL_WORLD_STEPS: raise ValueError('target budget drift')
 if d['execution_contract']['result_root']!=str(RESULT_ROOT) or d['execution_contract']['result_root_absent_at_freeze'] is not True: raise ValueError('target result-root freeze drift')
 for row in d['source_identity']:
  actual=file_sha256(project/row['path'])
  if actual!=row['sha256']: raise ValueError(f"source identity drift: {row['path']}")
 return {'target_sha256':digest,'target_file_sha256':file_sha256(target),'source_count':d['source_panel']['source_count'],'source_identity_count':len(d['source_identity'])}

def write_target(path:Path)->dict[str,Any]:
 if path.exists(): raise FileExistsError('target already exists; immutable freeze forbids overwrite')
 if RESULT_ROOT.exists(): raise FileExistsError('formal result root already exists before target freeze')
 d=build_target(); path.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n'); return verify_target(path)

def main()->None:
 ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest='cmd',required=True)
 w=sub.add_parser('write-target'); w.add_argument('--target',type=Path,default=STUDY/'target.json')
 v=sub.add_parser('verify-target'); v.add_argument('--target',type=Path,default=STUDY/'target.json')
 a=ap.parse_args(); out=write_target(a.target) if a.cmd=='write-target' else verify_target(a.target); print(json.dumps(out,ensure_ascii=False))
if __name__=='__main__': main()
