from __future__ import annotations
import argparse,json,statistics
from pathlib import Path
from typing import Any
from contract import (ALL_STAGE_ORDER,ARTIFACT_MANIFEST_SCHEMA,ASSESSMENT_SCHEMA,EXECUTION_SCHEMA,RESULT_ROOT,SEEDS,SEED_RESULT_SCHEMA,STAGE_ORDER,canonical_sha256,file_sha256,verify_target)

def load_seed(path:Path,seed:int,target_sha:str)->dict[str,Any]:
    d=json.loads(path.read_text()); rec=d.get('record_sha256'); unsigned={k:v for k,v in d.items() if k!='record_sha256'}
    if d.get('schema')!=SEED_RESULT_SCHEMA or d.get('seed')!=seed or d.get('target_sha256')!=target_sha: raise ValueError(f'seed identity drift {seed}')
    if canonical_sha256(unsigned)!=rec: raise ValueError(f'seed checksum drift {seed}')
    if d.get('world_steps')!=1024 or d.get('fixed_window_complete') is not True or d.get('scientific_assessment_performed') is not False: raise ValueError(f'seed contract drift {seed}')
    return d

def summary(values:list[int])->dict[str,float|int]:
    return {'count':len(values),'min':min(values) if values else 0,'median':float(statistics.median(values)) if values else 0.0,'mean':float(statistics.fmean(values)) if values else 0.0,'max':max(values) if values else 0}

def assess(*,target:Path,result_root:Path)->dict[str,Any]:
    if result_root.resolve()!=RESULT_ROOT.resolve(): raise ValueError('assessor requires frozen result root')
    assessment_path=result_root/'assessment.json'; manifest_path=result_root/'artifact_manifest.json'
    if assessment_path.exists() or manifest_path.exists(): raise FileExistsError('independent assessment is single-use')
    info=verify_target(target); records=[]; artifacts=[]
    for seed in SEEDS:
        path=result_root/f'seed_{seed}'/'seed_result.json'
        if not path.is_file(): raise FileNotFoundError(path)
        d=load_seed(path,seed,info['target_sha256']); records.append(d); artifacts.append({'seed':seed,'path':str(path.relative_to(result_root)),'sha256':file_sha256(path),'record_sha256':d['record_sha256']})
    ep=result_root/'execution.json'; e=json.loads(ep.read_text())
    if e.get('schema')!=EXECUTION_SCHEMA or e.get('target_sha256')!=info['target_sha256'] or e.get('completed_source_count')!=32 or e.get('partial_source_count')!=0 or e.get('world_steps_observed')!=32768 or e.get('scientific_assessment_performed') is not False: raise ValueError('execution identity/completeness drift')
    artifacts.append({'path':'execution.json','sha256':file_sha256(ep)})
    source_support={'all_sources':len(records)}
    row_totals={}; first_hit={}; unique_pair_counts={}; structural={}
    for stage in STAGE_ORDER:
        counts=[int(r['funnel']['stage_counts'][stage]) for r in records]; source_support[stage]=sum(v>0 for v in counts); row_totals[stage]=sum(counts); unique_pair_counts[stage]=sum(int(r['funnel']['unique_pair_count'][stage]) for r in records)
        ticks=[int(r['funnel']['first_hit_tick'][stage]) for r in records if r['funnel']['first_hit_tick'][stage] is not None]; first_hit[stage]=summary(ticks)
        structural[stage]={k:sum(int(r['funnel']['structural_observations'][stage][k]) for r in records) for k in ('same','different','unknown')}
    transitions=[]
    for a,b in zip(ALL_STAGE_ORDER,ALL_STAGE_ORDER[1:]):
        loss=int(source_support[a]-source_support[b]); transitions.append({'from':a,'to':b,'source_count_before':source_support[a],'source_count_after':source_support[b],'source_loss':loss})
    max_loss=max(x['source_loss'] for x in transitions); dominant=next(x for x in transitions if x['source_loss']==max_loss)
    unsigned_manifest={'schema':ARTIFACT_MANIFEST_SCHEMA,'target_sha256':info['target_sha256'],'source_count':len(records),'artifacts':artifacts}; manifest={**unsigned_manifest,'canonical_sha256':canonical_sha256(unsigned_manifest)}; manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    status=f"DIAGNOSTIC_COMPLETE_DOMINANT_SOURCE_SUPPORT_LOSS_{dominant['from'].upper()}_TO_{dominant['to'].upper()}"
    unsigned={'schema':ASSESSMENT_SCHEMA,'target_sha256':info['target_sha256'],'classification':status,'source_support_counts':source_support,'source_support_transitions':transitions,'dominant_source_support_loss_transition':dominant,'row_totals':row_totals,'first_hit_tick_summaries':first_hit,'unique_pair_count_sums':unique_pair_counts,'structural_observation_totals':structural,'historical_419_steering_source_count_descriptive_only':8,'contact_effect_requalification':False,'structural_strata_can_select_target':False,'selection_qualification':False,'V7_authorized':False,'artifact_manifest_canonical_sha256':manifest['canonical_sha256']}
    out={**unsigned,'canonical_sha256':canonical_sha256(unsigned)}; assessment_path.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n'); return out

def main()->None:
    ap=argparse.ArgumentParser(); ap.add_argument('--target',type=Path,required=True); ap.add_argument('--result-root',type=Path,required=True); a=ap.parse_args(); r=assess(target=a.target.resolve(),result_root=a.result_root.resolve()); print(json.dumps({'classification':r['classification'],'canonical_sha256':r['canonical_sha256']}))
if __name__=='__main__': main()
