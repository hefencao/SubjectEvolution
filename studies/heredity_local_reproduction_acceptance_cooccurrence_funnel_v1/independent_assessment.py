from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from contract import (
    ASSESSMENT_SCHEMA, EXECUTION_SCHEMA, EXPECTED_BODY_GENOTYPE_WIDTH,
    EXPECTED_SUBJECT_VM_STRUCTURAL_WIDTH, NEXT_REVIEW, RESULT_ROOT, SEEDS,
    SEED_RESULT_SCHEMA, TICKS, canonical_sha256, classify_cross_lineage_funnel,
    verify_target,
)

STAGES=(
    'LOCAL_CONTACT','BOTH_REPRODUCTION_ELIGIBLE','BOTH_FINAL_REPRODUCE_INTENT',
    'BOTH_VALID_CAPACITY_CANDIDATE','BOTH_ACCEPTED_AFTER_CAPACITY','CANONICAL_RECIPROCAL_PAIR',
)


def _dist(values:list[int])->dict[str,Any]|None:
    if not values: return None
    a=np.asarray(values,dtype=np.int64)
    return {'count':int(a.size),'min':int(a.min()),'q25':float(np.quantile(a,0.25)),'median':float(np.median(a)),'q75':float(np.quantile(a,0.75)),'max':int(a.max())}


def _load_record(path:Path, *, target_sha:str, seed:int)->dict[str,Any]:
    d=json.loads(path.read_text()); sha=d.pop('record_sha256',None)
    if canonical_sha256(d)!=sha: raise ValueError(f'seed checksum mismatch: {seed}')
    d['record_sha256']=sha
    if d.get('schema')!=SEED_RESULT_SCHEMA or int(d.get('seed',-1))!=seed or d.get('target_sha256')!=target_sha or int(d.get('ticks',-1))!=TICKS:
        raise ValueError(f'seed identity/target mismatch: {seed}')
    if d.get('runtime_reproduction_genetic_exchange_schema')!='disabled' or int(d.get('runtime_genetic_parentage_writes',-1))!=0:
        raise ValueError(f'observer-only runtime contract failed: {seed}')
    if d.get('runner_scientific_assessment_performed') is not False or d.get('selection_qualification') is not False or d.get('V7_authorized') is not False:
        raise ValueError(f'runner improperly assessed/qualified science: {seed}')
    ticks=d.get('funnel_tick_rows',[])
    if len(ticks)!=TICKS or [int(r.get('tick',-1)) for r in ticks]!=list(range(TICKS)):
        raise ValueError(f'incomplete tick rows: {seed}')
    for bucket in ('all_local_pair_stage_counts','same_lineage_pair_stage_counts_descriptive','cross_lineage_pair_stage_counts_descriptive'):
        vals=[int(d[bucket][s]) for s in STAGES]
        if any(vals[i+1]>vals[i] for i in range(len(vals)-1)): raise ValueError(f'non-nested aggregate funnel: {seed}/{bucket}')
        for stage in STAGES:
            tick_bucket = {'all_local_pair_stage_counts':'all_local_pair_stage_counts','same_lineage_pair_stage_counts_descriptive':'same_lineage_pair_stage_counts_descriptive','cross_lineage_pair_stage_counts_descriptive':'cross_lineage_pair_stage_counts_descriptive'}[bucket]
            if int(d[bucket][stage]) != sum(int(r[tick_bucket][stage]) for r in ticks):
                raise ValueError(f'aggregate/tick mismatch: {seed}/{bucket}/{stage}')
    for stage in STAGES:
        if int(d['all_local_pair_stage_counts'][stage]) != int(d['same_lineage_pair_stage_counts_descriptive'][stage]) + int(d['cross_lineage_pair_stage_counts_descriptive'][stage]):
            raise ValueError(f'lineage partition mismatch: {seed}/{stage}')
    scalar_sums={
        'final_reproduce_intent_count':'final_reproduce_intent_count',
        'valid_capacity_candidate_count':'valid_capacity_candidate_count',
        'accepted_birth_request_count':'accepted_birth_request_count',
        'capacity_rejected_candidate_count':'capacity_rejected_candidate_count',
    }
    for agg,key in scalar_sums.items():
        if int(d[agg])!=sum(int(r[key]) for r in ticks): raise ValueError(f'scalar aggregate mismatch: {seed}/{agg}')
    if int(d['capacity_binding_tick_count'])!=sum(int(bool(r['capacity_binding'])) for r in ticks): raise ValueError('capacity binding tick aggregate mismatch')
    for r in ticks:
        cand=int(r['valid_capacity_candidate_count']); free=int(r['free_slot_count']); accepted=int(r['accepted_birth_request_count'])
        if bool(r['capacity_binding']) != bool(cand>free): raise ValueError('capacity binding flag mismatch')
        if int(r['capacity_rejected_candidate_count']) != max(cand-free,0): raise ValueError('capacity rejected candidate tick mismatch')
        if accepted != min(cand,free): raise ValueError('accepted count is not production capacity prefix size')
        for bucket in ('all_local_pair_stage_counts','same_lineage_pair_stage_counts_descriptive','cross_lineage_pair_stage_counts_descriptive'):
            vals=[int(r[bucket][s]) for s in STAGES]
            if any(vals[i+1]>vals[i] for i in range(len(vals)-1)): raise ValueError('tick funnel not nested')
    details=d.get('both_final_intent_pair_details',[])
    if len(details)!=int(d['all_local_pair_stage_counts']['BOTH_FINAL_REPRODUCE_INTENT']): raise ValueError('final-intent pair detail count mismatch')
    cross_detail=0
    for x in details:
        if len(x['endpoint_entity_ids'])!=2 or len(x['endpoint_subject_ids'])!=2 or len(x['endpoint_dense_rows'])!=2: raise ValueError('endpoint identity width mismatch')
        if x['endpoint_entity_ids'][0]==x['endpoint_entity_ids'][1]: raise ValueError('duplicate endpoint identity')
        if x['eligibility_flags']!=[True,True]: raise ValueError('both-final-intent detail must preserve eligibility under baseline mask')
        flags=[bool(v) for v in x['candidate_flags']]; accepted=[bool(v) for v in x['accepted_flags']]; ranks=x['production_capacity_ranks_zero_based']
        for i in range(2):
            if flags[i] != (ranks[i] is not None): raise ValueError('candidate flag/rank mismatch')
            if accepted[i] and not flags[i]: raise ValueError('accepted endpoint is not candidate')
            if ranks[i] is not None and int(ranks[i])<0: raise ValueError('negative production capacity rank')
            if accepted[i] != bool(ranks[i] is not None and int(ranks[i]) < int(x['free_slot_count'])): raise ValueError('accepted endpoint/rank prefix mismatch')
        if int(x['body_genotype_width'])!=EXPECTED_BODY_GENOTYPE_WIDTH or int(x['subject_vm_structural_width'])!=EXPECTED_SUBJECT_VM_STRUCTURAL_WIDTH: raise ValueError('direct contrast width drift')
        if int(x['body_differing_locus_count'])<0 or int(x['subject_vm_structural_differing_element_count'])<0: raise ValueError('negative contrast')
        if bool(x['canonical_reciprocal_pair']) and not all(accepted): raise ValueError('canonical pair endpoints were not both accepted')
        cross_detail += int(not bool(x['same_legacy_lineage_descriptive']))
    if cross_detail != int(d['cross_lineage_pair_stage_counts_descriptive']['BOTH_FINAL_REPRODUCE_INTENT']): raise ValueError('cross detail sidecar count mismatch')
    return d


def assess(*, target:Path, result_root:Path)->dict[str,Any]:
    info=verify_target(target)
    ep=result_root/'execution.json'
    if not ep.is_file(): raise FileNotFoundError('execution manifest missing')
    execution=json.loads(ep.read_text())
    if execution.get('schema')!=EXECUTION_SCHEMA or execution.get('target_sha256')!=info['target_sha256']: raise ValueError('execution identity mismatch')
    if int(execution.get('completed_source_count',-1))!=len(SEEDS) or int(execution.get('partial_source_count',-1))!=0: raise ValueError('execution incomplete')
    if execution.get('scientific_assessment_performed') is not False: raise ValueError('runner assessed science')
    if list(result_root.glob('_partial_seed_*')): raise ValueError('partial dirs remain')
    records=[_load_record(result_root/f'seed_{seed}'/'seed_result.json',target_sha=info['target_sha256'],seed=seed) for seed in SEEDS]
    all_tot={s:0 for s in STAGES}; same_tot={s:0 for s in STAGES}; cross_tot={s:0 for s in STAGES}
    final_intents=candidates=accepted=binding_ticks=rejected_candidates=0
    cross_rank_all:list[int]=[]; cross_rank_accepted:list[int]=[]; cross_rank_rejected:list[int]=[]
    cross_accept_patterns={'neither':0,'one':0,'both':0}
    cross_body:list[int]=[]; cross_svm:list[int]=[]
    detail_count=0
    for d in records:
        for s in STAGES:
            all_tot[s]+=int(d['all_local_pair_stage_counts'][s]); same_tot[s]+=int(d['same_lineage_pair_stage_counts_descriptive'][s]); cross_tot[s]+=int(d['cross_lineage_pair_stage_counts_descriptive'][s])
        final_intents+=int(d['final_reproduce_intent_count']); candidates+=int(d['valid_capacity_candidate_count']); accepted+=int(d['accepted_birth_request_count'])
        binding_ticks+=int(d['capacity_binding_tick_count']); rejected_candidates+=int(d['capacity_rejected_candidate_count'])
        for x in d['both_final_intent_pair_details']:
            detail_count+=1
            if bool(x['same_legacy_lineage_descriptive']): continue
            nacc=sum(bool(v) for v in x['accepted_flags']); cross_accept_patterns[{0:'neither',1:'one',2:'both'}[nacc]]+=1
            for rank,acc in zip(x['production_capacity_ranks_zero_based'],x['accepted_flags'],strict=True):
                if rank is None: continue
                cross_rank_all.append(int(rank)); (cross_rank_accepted if bool(acc) else cross_rank_rejected).append(int(rank))
            cross_body.append(int(x['body_differing_locus_count'])); cross_svm.append(int(x['subject_vm_structural_differing_element_count']))
    classification=classify_cross_lineage_funnel(contact=cross_tot['LOCAL_CONTACT'],both_eligible=cross_tot['BOTH_REPRODUCTION_ELIGIBLE'],both_intent=cross_tot['BOTH_FINAL_REPRODUCE_INTENT'],both_candidate=cross_tot['BOTH_VALID_CAPACITY_CANDIDATE'],both_accepted=cross_tot['BOTH_ACCEPTED_AFTER_CAPACITY'],canonical=cross_tot['CANONICAL_RECIPROCAL_PAIR'])
    unsigned={
        'schema':ASSESSMENT_SCHEMA,'target_sha256':info['target_sha256'],'source_count':len(records),'panel_complete':True,'ticks_per_source':TICKS,'maximum_world_steps':len(SEEDS)*TICKS,
        'all_local_pair_stage_counts':all_tot,'same_lineage_pair_stage_counts_descriptive':same_tot,'cross_lineage_pair_stage_counts_descriptive':cross_tot,
        'final_reproduce_intent_count':final_intents,'valid_capacity_candidate_count':candidates,'accepted_birth_request_count':accepted,
        'capacity_binding_tick_count':binding_ticks,'capacity_rejected_candidate_count':rejected_candidates,
        'capacity_acceptance_fraction_descriptive':(accepted/candidates if candidates else None),
        'both_final_intent_pair_detail_count':detail_count,
        'cross_lineage_final_intent_acceptance_pattern_counts_descriptive':cross_accept_patterns,
        'cross_lineage_candidate_capacity_rank_distribution_zero_based':_dist(cross_rank_all),
        'cross_lineage_accepted_endpoint_capacity_rank_distribution_zero_based':_dist(cross_rank_accepted),
        'cross_lineage_rejected_endpoint_capacity_rank_distribution_zero_based':_dist(cross_rank_rejected),
        'cross_lineage_final_intent_body_differing_locus_distribution':_dist(cross_body),
        'cross_lineage_final_intent_subject_vm_structural_differing_element_distribution':_dist(cross_svm),
        'classification':classification,'adequacy_threshold':None,'adequacy_claim':False,'fitness_effect_claim':False,'automatic_mechanism_change':False,'selection_qualification':False,'V7_authorized':False,
        'record_sha256':{str(d['seed']):d['record_sha256'] for d in records},'next_component':NEXT_REVIEW,
    }
    return {**unsigned,'assessment_sha256':canonical_sha256(unsigned)}


def main()->None:
    p=argparse.ArgumentParser(); p.add_argument('--target',type=Path,required=True); p.add_argument('--result-root',type=Path,default=RESULT_ROOT); a=p.parse_args()
    root=a.result_root.resolve(); out=root/'assessment.json'
    if out.exists(): raise FileExistsError('assessment already exists; refuse overwrite')
    d=assess(target=a.target.resolve(),result_root=root); out.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':d['classification']['status'],'cross_stages':d['cross_lineage_pair_stage_counts_descriptive'],'capacity_binding_ticks':d['capacity_binding_tick_count'],'assessment_sha256':d['assessment_sha256']},ensure_ascii=False))

if __name__=='__main__': main()
