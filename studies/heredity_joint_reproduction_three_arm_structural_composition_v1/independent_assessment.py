from __future__ import annotations
import argparse,json,math,statistics,sys
from pathlib import Path
from typing import Any
STUDY=Path(__file__).resolve().parent; sys.path.insert(0,str(STUDY))
from contract import ARTIFACT_MANIFEST_SCHEMA,ASSESSMENT_SCHEMA,MAXIMUM_TOTAL_WORLD_STEPS,RESULT_ROOT,SEEDS,SEED_RESULT_SCHEMA,canonical_sha256,classify_structural_deltas,file_sha256,verify_target

def _load(path:Path,seed:int,target_sha:str)->dict[str,Any]:
    d=json.loads(path.read_text()); digest=d.get('record_sha256'); unsigned={k:v for k,v in d.items() if k!='record_sha256'}
    if d.get('schema')!=SEED_RESULT_SCHEMA or d.get('seed')!=seed or d.get('target_sha256')!=target_sha or canonical_sha256(unsigned)!=digest: raise ValueError(f'seed result identity/checksum mismatch: {path}')
    if d.get('scientific_assessment_performed') is not False or d.get('selection_qualification') is not False or d.get('V7_authorized') is not False: raise ValueError('runner exceeded claim boundary')
    vals=d.get('deltas',{}); required=('D_full','D_SG','D_remaining','identity_residual')
    if any(k not in vals or not math.isfinite(float(vals[k])) for k in required): raise ValueError('source causal delta surface invalid')
    if abs(float(vals['identity_residual']))>1e-12 or abs(float(vals['D_full'])-(float(vals['D_SG'])+float(vals['D_remaining'])))>1e-12: raise ValueError('source causal decomposition identity failed')
    if float(d.get('primary_delta'))!=float(vals['D_SG']): raise ValueError('primary is not D_SG')
    validity=d['validity']
    if validity.get('built_in_resolver_checkpoint_compatible') is not True: raise ValueError('checkpoint-compatible validity missing')
    if d['effective_joint_exposure']:
        if d['landmark_acting_parent_count']<2 or d['secondary_exposed_conditional_delta'] is None: raise ValueError('exposed source missing cohort/conditional delta')
        keys=('common_source_independent','rolling_tick_start_checkpoint_exact','I_vs_J_configs_equal_except_transaction_schema','J_vs_J_SH0_runtime_configs_exact','I_landmark_replay_exact_to_discarded_scout','J_landmark_exact_to_prospective_scratch_plan','J_SH0_production_landmark_exact_to_J_before_cut','J_SH0_cut_post_birth_pre_next_activation')
        if not all(validity.get(k) is True for k in keys): raise ValueError('exposed validity gate failed')
        if validity.get('legacy_lineage_id_used_for_primary') is not False or validity.get('hidden_contrast_used_for_treatment_selection') is not False: raise ValueError('estimand boundary drift')
    else:
        if d['landmark_acting_parent_count']!=0 or d['secondary_exposed_conditional_delta'] is not None: raise ValueError('unexposed conditional state invalid')
        if any(float(vals[k])!=0.0 for k in required): raise ValueError('unexposed source must contribute exact zero deltas')
        if validity.get('all_source_zero_rule_applied') is not True: raise ValueError('unexposed all-source zero rule missing')
    return d

def _summary(values:list[float])->dict[str,float]: return {'mean':float(statistics.mean(values)),'median':float(statistics.median(values))}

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
    if execution.get('target_sha256')!=info['target_sha256'] or execution.get('completed_source_count')!=len(SEEDS) or execution.get('partial_source_count')!=0 or execution.get('scientific_assessment_performed') is not False: raise ValueError('execution manifest gate failed')
    artifacts.append({'kind':'execution','path':'execution.json','sha256':file_sha256(execution_path)})
    manifest={'schema':ARTIFACT_MANIFEST_SCHEMA,'target_sha256':info['target_sha256'],'source_count':len(records),'artifacts':artifacts}; manifest['manifest_sha256']=canonical_sha256(manifest); manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    exposed=[r for r in records if r['effective_joint_exposure']]; all_sg=[float(r['deltas']['D_SG']) for r in records]; all_full=[float(r['deltas']['D_full']) for r in records]; all_remaining=[float(r['deltas']['D_remaining']) for r in records]; exposed_sg=[float(r['deltas']['D_SG']) for r in exposed]
    direction=classify_structural_deltas(all_sg,effective_exposure_source_count=len(exposed)); world=sum(int(r['world_steps']) for r in records)
    assessment={'schema':ASSESSMENT_SCHEMA,'target_sha256':info['target_sha256'],'artifact_manifest_sha256':manifest['manifest_sha256'],'source_count':len(records),'panel_complete':len(records)==len(SEEDS),'world_steps_observed':world,'world_step_budget_respected':world<=MAXIMUM_TOTAL_WORLD_STEPS,'effective_exposure_source_count':len(exposed),'effective_exposure_seeds':[r['seed'] for r in exposed],'primary_all_source_D_SG_values':all_sg,'primary_direction_assessment':direction,'secondary_all_source_D_full':_summary(all_full),'secondary_all_source_D_remaining':_summary(all_remaining),'secondary_exposed_conditional_D_SG':_summary(exposed_sg) if exposed_sg else None,'structural_cut_applied_joint_newborn_count_total':sum(int((r.get('arms') or {}).get('J_SH0',{}).get('subjectvm_structural_cut_applied_joint_newborn_count',0)) for r in records),'post_treatment_cut_effectiveness_used_as_censor_or_gate':False,'hidden_contrast_used_for_source_or_treatment_selection':False,'selection_qualification':False,'V7_authorized':False,'claim_boundary':'Assessment may qualify only the preregistered development-grade all-source causal contribution of SubjectVM two-parent structural composition to the preserved descendant-ancestry endpoint. D_full and D_remaining are decomposition summaries. Structural contrast/cut byte-effectiveness cannot censor sources. No BODY-specific, general sexual-reproduction, Selection or V7 claim follows automatically.','source_summaries':[{'seed':r['seed'],'effective_joint_exposure':r['effective_joint_exposure'],'first_effective_exposure_tick':r['first_effective_exposure_tick'],'D_full':r['deltas']['D_full'],'D_SG':r['deltas']['D_SG'],'D_remaining':r['deltas']['D_remaining'],'record_sha256':r['record_sha256']} for r in records]}
    assessment['assessment_sha256']=canonical_sha256(assessment); assessment_path.write_text(json.dumps(assessment,ensure_ascii=False,indent=2)+'\n'); return assessment

def main()->None:
    ap=argparse.ArgumentParser(); ap.add_argument('--target',required=True,type=Path); ap.add_argument('--result-root',type=Path,default=RESULT_ROOT); a=ap.parse_args(); r=assess(target=a.target.resolve(),result_root=a.result_root.resolve()); print(json.dumps({'status':r['primary_direction_assessment']['status'],'effective_exposure_source_count':r['effective_exposure_source_count'],'assessment_sha256':r['assessment_sha256'],'selection_qualification':False,'V7_authorized':False}))
if __name__=='__main__': main()
