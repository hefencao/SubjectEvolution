from __future__ import annotations
import argparse,json,statistics,sys
from pathlib import Path
from typing import Any
STUDY=Path(__file__).resolve().parent; sys.path.insert(0,str(STUDY))
from contract import ARTIFACT_MANIFEST_SCHEMA,ASSESSMENT_SCHEMA,MAXIMUM_TOTAL_WORLD_STEPS,RESULT_ROOT,SEEDS,SEED_RESULT_SCHEMA,canonical_sha256,classify_primary_deltas,file_sha256,verify_target

def _load(path:Path,seed:int,target_sha:str)->dict[str,Any]:
    d=json.loads(path.read_text()); digest=d.get('record_sha256'); unsigned={k:v for k,v in d.items() if k!='record_sha256'}
    if d.get('schema')!=SEED_RESULT_SCHEMA or d.get('seed')!=seed or d.get('target_sha256')!=target_sha or canonical_sha256(unsigned)!=digest: raise ValueError(f'seed result identity/checksum mismatch: {path}')
    if d.get('scientific_assessment_performed') is not False or d.get('selection_qualification') is not False or d.get('V7_authorized') is not False: raise ValueError('runner exceeded claim boundary')
    validity=d['validity']
    if validity.get('built_in_resolver_checkpoint_compatible') is not True: raise ValueError('v2 checkpoint-compatible runner validity missing')
    if d['effective_joint_exposure']:
        if d['primary_delta'] is None or d['landmark_acting_parent_count']<2: raise ValueError('exposed seed missing primary/cohort')
        required=('common_source_independent','rolling_tick_start_checkpoint_exact','branch_configs_equal_except_transaction_schema','independent_landmark_replay_exact_to_discarded_scout','joint_landmark_exact_to_prospective_scratch_plan','study_local_materializer_used_both_arms')
        if not all(validity.get(k) is True for k in required): raise ValueError('exposed validity gate failed')
        if validity.get('legacy_lineage_id_used_for_primary') is not False or validity.get('physical_birth_allocation_exact_between_arms_required') is not False: raise ValueError('joint estimand boundary drift')
    else:
        if d['primary_delta'] is not None or d['landmark_acting_parent_count']!=0: raise ValueError('unexposed conditional primary must be absent')
        if any(float(v)!=0. for v in d['secondary_itt_delta'].values()): raise ValueError('unexposed ITT must be structural zero')
    return d

def assess(*,target:Path,result_root:Path)->dict[str,Any]:
    info=verify_target(target)
    if result_root.resolve()!=RESULT_ROOT.resolve(): raise ValueError('assessment requires frozen result root')
    if list(result_root.glob('_partial_seed_*')): raise RuntimeError('partial source exists')
    assessment_path=result_root/'assessment.json'; manifest_path=result_root/'artifact_manifest.json'
    if assessment_path.exists() or manifest_path.exists(): raise FileExistsError('independent assessment is single-use')
    records=[]; artifacts=[]
    for seed in SEEDS:
        path=result_root/f'seed_{seed}'/'seed_result.json'
        if not path.is_file(): raise FileNotFoundError(path)
        record=_load(path,seed,info['target_sha256']); records.append(record); artifacts.append({'seed':seed,'path':str(path.relative_to(result_root)),'sha256':file_sha256(path),'record_sha256':record['record_sha256']})
    execution_path=result_root/'execution.json'
    if not execution_path.is_file(): raise FileNotFoundError(execution_path)
    execution=json.loads(execution_path.read_text())
    if execution.get('target_sha256')!=info['target_sha256'] or execution.get('completed_source_count')!=len(SEEDS) or execution.get('partial_source_count')!=0 or execution.get('scientific_assessment_performed') is not False: raise ValueError('execution manifest mechanical gate failed')
    artifacts.append({'kind':'execution','path':'execution.json','sha256':file_sha256(execution_path)})
    manifest={'schema':ARTIFACT_MANIFEST_SCHEMA,'target_sha256':info['target_sha256'],'source_count':len(records),'artifacts':artifacts}; manifest['manifest_sha256']=canonical_sha256(manifest); manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    exposed=[record for record in records if record['effective_joint_exposure']]; primary=[float(record['primary_delta']) for record in exposed]; direction=classify_primary_deltas(primary); mediation=[float(record['secondary_mediation_delta']) for record in exposed]
    fields=('cumulative_births_per_initial','final_alive','successful_reproduce_participant_count','ordinary_deaths'); itt={field:[float(record['secondary_itt_delta'][field]) for record in records] for field in fields}; world=sum(int(record['world_steps']) for record in records)
    assessment={
      'schema':ASSESSMENT_SCHEMA,'target_sha256':info['target_sha256'],'artifact_manifest_sha256':manifest['manifest_sha256'],'source_count':len(records),'panel_complete':len(records)==len(SEEDS),
      'world_steps_observed':world,'world_step_budget_respected':world<=MAXIMUM_TOTAL_WORLD_STEPS,'effective_exposure_source_count':len(exposed),'effective_exposure_seeds':[record['seed'] for record in exposed],
      'direction_assessment':direction,'primary_delta_values':primary,'secondary_mediation_delta_values':mediation,
      'secondary_all_source_itt':{field:{'mean':float(statistics.mean(values)),'median':float(statistics.median(values)),'qualification_gate':False} for field,values in itt.items()},
      'repair_preflight_effect_inference_used':False,'selection_qualification':False,'V7_authorized':False,
      'claim_boundary':'Assessment can qualify only the preregistered development-grade causal effect of the full joint transaction on acting-parent descendant ancestry. It cannot isolate recombination/capacity/cost/carrier subeffects, use the historical mechanical preflight as outcome evidence, or qualify Selection/V7.',
      'source_summaries':[{'seed':record['seed'],'effective_joint_exposure':record['effective_joint_exposure'],'first_effective_exposure_tick':record['first_effective_exposure_tick'],'landmark_acting_parent_count':record['landmark_acting_parent_count'],'primary_delta':record['primary_delta'],'record_sha256':record['record_sha256']} for record in records],
    }
    assessment['assessment_sha256']=canonical_sha256(assessment); assessment_path.write_text(json.dumps(assessment,ensure_ascii=False,indent=2)+'\n'); return assessment

def main()->None:
    ap=argparse.ArgumentParser(); ap.add_argument('--target',required=True,type=Path); ap.add_argument('--result-root',type=Path,default=RESULT_ROOT); args=ap.parse_args(); result=assess(target=args.target.resolve(),result_root=args.result_root.resolve()); print(json.dumps({'status':result['direction_assessment']['status'],'effective_exposure_source_count':result['effective_exposure_source_count'],'assessment_sha256':result['assessment_sha256'],'selection_qualification':False,'V7_authorized':False}))
if __name__=='__main__': main()
