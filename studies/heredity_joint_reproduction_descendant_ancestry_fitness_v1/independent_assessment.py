from __future__ import annotations
import argparse,json,statistics,sys
from pathlib import Path
from typing import Any
STUDY=Path(__file__).resolve().parent; sys.path.insert(0,str(STUDY))
from contract import ARTIFACT_MANIFEST_SCHEMA,ASSESSMENT_SCHEMA,MAXIMUM_TOTAL_WORLD_STEPS,RESULT_ROOT,SEEDS,SEED_RESULT_SCHEMA,canonical_sha256,classify_primary_deltas,file_sha256,verify_target

def _load(path:Path,seed:int,target_sha:str)->dict[str,Any]:
 d=json.loads(path.read_text()); digest=d.get('record_sha256'); unsigned={k:v for k,v in d.items() if k!='record_sha256'}
 if d.get('schema')!=SEED_RESULT_SCHEMA or d.get('seed')!=seed or d.get('target_sha256')!=target_sha or canonical_sha256(unsigned)!=digest:raise ValueError(f'seed result identity/checksum mismatch: {path}')
 if d.get('scientific_assessment_performed') is not False or d.get('selection_qualification') is not False or d.get('V7_authorized') is not False:raise ValueError('runner exceeded claim boundary')
 if d['effective_joint_exposure']:
  if d['primary_delta'] is None or d['landmark_acting_parent_count']<2:raise ValueError('exposed seed missing primary/cohort')
  v=d['validity']; required=('common_source_independent','rolling_tick_start_checkpoint_exact','branch_configs_equal_except_transaction_schema','independent_landmark_replay_exact_to_discarded_scout','joint_landmark_exact_to_prospective_scratch_plan','study_local_materializer_used_both_arms')
  if not all(v.get(k) is True for k in required):raise ValueError('exposed validity gate failed')
  if v.get('legacy_lineage_id_used_for_primary') is not False or v.get('physical_birth_allocation_exact_between_arms_required') is not False:raise ValueError('joint estimand boundary drift')
 else:
  if d['primary_delta'] is not None or d['landmark_acting_parent_count']!=0:raise ValueError('unexposed conditional primary must be absent')
  if any(float(v)!=0. for v in d['secondary_itt_delta'].values()):raise ValueError('unexposed ITT must be structural zero')
 return d

def assess(*,target:Path,result_root:Path)->dict[str,Any]:
 info=verify_target(target)
 if result_root.resolve()!=RESULT_ROOT.resolve():raise ValueError('assessment requires frozen result root')
 if list(result_root.glob('_partial_seed_*')):raise RuntimeError('partial source exists')
 ap=result_root/'assessment.json'; mp=result_root/'artifact_manifest.json'
 if ap.exists() or mp.exists():raise FileExistsError('independent assessment is single-use')
 recs=[]; arts=[]
 for seed in SEEDS:
  p=result_root/f'seed_{seed}'/'seed_result.json'
  if not p.is_file():raise FileNotFoundError(p)
  d=_load(p,seed,info['target_sha256']);recs.append(d);arts.append({'seed':seed,'path':str(p.relative_to(result_root)),'sha256':file_sha256(p),'record_sha256':d['record_sha256']})
 ep=result_root/'execution.json'
 if not ep.is_file():raise FileNotFoundError(ep)
 arts.append({'kind':'execution','path':'execution.json','sha256':file_sha256(ep)})
 manifest={'schema':ARTIFACT_MANIFEST_SCHEMA,'target_sha256':info['target_sha256'],'source_count':len(recs),'artifacts':arts};manifest['manifest_sha256']=canonical_sha256(manifest);mp.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
 exposed=[d for d in recs if d['effective_joint_exposure']]; primary=[float(d['primary_delta']) for d in exposed]; direction=classify_primary_deltas(primary); mediation=[float(d['secondary_mediation_delta']) for d in exposed]; fields=('cumulative_births_per_initial','final_alive','successful_reproduce_participant_count','ordinary_deaths'); itt={f:[float(d['secondary_itt_delta'][f]) for d in recs] for f in fields}; world=sum(int(d['world_steps']) for d in recs)
 assessment={'schema':ASSESSMENT_SCHEMA,'target_sha256':info['target_sha256'],'artifact_manifest_sha256':manifest['manifest_sha256'],'source_count':len(recs),'panel_complete':len(recs)==len(SEEDS),'world_steps_observed':world,'world_step_budget_respected':world<=MAXIMUM_TOTAL_WORLD_STEPS,'effective_exposure_source_count':len(exposed),'effective_exposure_seeds':[d['seed'] for d in exposed],'direction_assessment':direction,'primary_delta_values':primary,'secondary_mediation_delta_values':mediation,'secondary_all_source_itt':{f:{'mean':float(statistics.mean(v)),'median':float(statistics.median(v)),'qualification_gate':False} for f,v in itt.items()},'selection_qualification':False,'V7_authorized':False,'claim_boundary':'Assessment can qualify only the preregistered development-grade causal effect of the full joint transaction on acting-parent descendant ancestry. It cannot isolate a submechanism or qualify Selection/V7.','source_summaries':[{'seed':d['seed'],'effective_joint_exposure':d['effective_joint_exposure'],'first_effective_exposure_tick':d['first_effective_exposure_tick'],'landmark_acting_parent_count':d['landmark_acting_parent_count'],'primary_delta':d['primary_delta'],'record_sha256':d['record_sha256']} for d in recs]};assessment['assessment_sha256']=canonical_sha256(assessment);ap.write_text(json.dumps(assessment,ensure_ascii=False,indent=2)+'\n');return assessment

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--target',required=True,type=Path);ap.add_argument('--result-root',type=Path,default=RESULT_ROOT);a=ap.parse_args();r=assess(target=a.target.resolve(),result_root=a.result_root.resolve());print(json.dumps({'status':r['direction_assessment']['status'],'effective_exposure_source_count':r['effective_exposure_source_count'],'assessment_sha256':r['assessment_sha256'],'selection_qualification':False,'V7_authorized':False}))
if __name__=='__main__':main()
