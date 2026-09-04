from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import statistics
import sys
from pathlib import Path
from typing import Any

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
RECORDER_PATH = PROJECT / "studies/cognition_entity_targeted_movement_target_reference_binding_currentness_diagnostic_v1/recorder.py"
sys.path[:0] = [str(PROJECT / "src"), str(STUDY)]

from contract import (
    ASSESSMENT_SCHEMA, BREADTH_METRICS, BREADTH_RULE, BREADTH_SCOPE, CURRENTNESS_METRICS,
    EXECUTION_SCHEMA, MAX_WORLD_STEPS, RESULT_ROOT, SEEDS, SEED_RESULT_SCHEMA, WORLD_STEPS,
    csha, fsha, verify_target,
)
from pipeline import causal_carrier, load_npz


def _load_recorder_module():
    name = "v0588_assessor_frozen_target_reference_currentness_recorder"
    spec = importlib.util.spec_from_file_location(name, RECORDER_PATH)
    if spec is None or spec.loader is None: raise RuntimeError("cannot load frozen recorder")
    module = importlib.util.module_from_spec(spec); sys.modules[name] = module; spec.loader.exec_module(module); return module
REC = _load_recorder_module()


def _summary(values: list[int]) -> dict[str, float | int]:
    return {"count":len(values),"min":min(values) if values else 0,"median":float(statistics.median(values)) if values else 0.0,"mean":float(statistics.fmean(values)) if values else 0.0,"max":max(values) if values else 0}


def _load_seed(path: Path, seed: int, target_sha: str) -> dict[str, Any]:
    data=json.loads(path.read_text()); record_sha=data.get('record_sha256'); unsigned={k:v for k,v in data.items() if k!='record_sha256'}
    if data.get('schema')!=SEED_RESULT_SCHEMA or data.get('seed')!=seed or data.get('target_sha256')!=target_sha or csha(unsigned)!=record_sha: raise ValueError(f'seed identity/checksum drift {seed}')
    if data.get('world_steps')!=WORLD_STEPS or data.get('fixed_window_complete') is not True or data.get('raw_computed_basis_rank') is not False or data.get('scientific_assessment_performed') is not False: raise ValueError(f'seed execution contract drift {seed}')
    diagnostic=data['diagnostic']; counts=diagnostic['counts']
    if tuple(counts)!=REC.METRICS or any(int(v)!=0 for v in diagnostic['alignment'].values()): raise ValueError(f'seed recorder schema/alignment drift {seed}')
    if diagnostic['movement_calls']!=WORLD_STEPS or data['bearing_cut_audit']['calls']!=WORLD_STEPS: raise ValueError(f'seed call-count drift {seed}')
    if int(counts['movement_requested'])!=int(data['bearing_cut_audit']['requested_rows']) or int(counts['movement_current_observed'])!=int(data['bearing_cut_audit']['current_observed_rows']) or int(counts['movement_valid_target'])!=int(data['bearing_cut_audit']['valid_target_rows']): raise ValueError(f'seed bearing alignment drift {seed}')
    snapshot=path.parent/data['snapshot_file']
    if not snapshot.is_file() or fsha(snapshot)!=data['snapshot_sha256']: raise ValueError(f'seed snapshot identity drift {seed}')
    arrays=load_npz(snapshot.read_bytes())
    if len(arrays['__owner_entity_id'])!=int(data['sampled_endpoint_count']): raise ValueError(f'seed endpoint count drift {seed}')
    return data


def assess(*,target:Path,result_root:Path)->dict[str,Any]:
    if result_root.resolve()!=RESULT_ROOT.resolve(): raise ValueError('assessor requires frozen result root')
    ap=result_root/'assessment.json'
    if ap.exists(): raise FileExistsError('independent assessment is single-use')
    ti=verify_target(target); raw_path=result_root/'raw.json'; raw=json.loads(raw_path.read_text()); raw_can=raw.get('canonical_sha256'); raw_u={k:v for k,v in raw.items() if k!='canonical_sha256'}
    if raw.get('schema')!=EXECUTION_SCHEMA or raw.get('target_sha256')!=ti['target_sha256'] or csha(raw_u)!=raw_can or raw.get('completed_source_count')!=32 or raw.get('partial_source_count')!=0 or raw.get('world_steps_observed')!=MAX_WORLD_STEPS or raw.get('raw_computed_basis_rank') is not False: raise ValueError('raw identity/completeness drift')
    records=[_load_seed(result_root/f'seed_{seed}'/'seed_result.json',seed,ti['target_sha256']) for seed in SEEDS]
    row_totals={m:sum(int(r['diagnostic']['counts'][m]) for r in records) for m in REC.METRICS}
    source_support={m:sum(int(r['diagnostic']['counts'][m])>0 for r in records) for m in REC.METRICS}
    first_hit={}
    for m in REC.METRICS:
        vals=[int(r['diagnostic']['first_hit_tick'][m]) for r in records if r['diagnostic']['first_hit_tick'][m] is not None]; first_hit[m]=_summary(vals)
    move=int(source_support[BREADTH_METRICS['move_social_candidate']]); supply=int(source_support[BREADTH_METRICS['external_reference_supply']]); selection=int(source_support[BREADTH_METRICS['graph_external_selection']]); joint=int(source_support[BREADTH_METRICS['same_record_external_selection_present']])
    if supply>move or selection>move or joint>min(supply,selection): raise ValueError('breadth support nesting drift')
    if supply<selection: breadth='EXTERNAL_REFERENCE_SUPPLY_SUPPORT_BREADTH_SCARCER_THAN_GRAPH_EXTERNAL_SELECTION'
    elif selection<supply: breadth='GRAPH_EXTERNAL_SELECTION_SUPPORT_BREADTH_SCARCER_THAN_EXTERNAL_REFERENCE_SUPPLY'
    else: breadth='EXTERNAL_REFERENCE_SUPPLY_AND_GRAPH_SELECTION_SUPPORT_BREADTH_TIED'
    classification=f'DIAGNOSTIC_COMPLETE_{breadth}'
    ext_hist=[sum(int(r['diagnostic']['external_bound_age_histogram'][i]) for r in records) for i in range(24)]
    req_hist=[sum(int(r['diagnostic']['requested_external_age_histogram'][i]) for r in records) for i in range(24)]
    bearing={k:sum(int(r['bearing_cut_audit'][k]) for r in records) for k in records[0]['bearing_cut_audit']}

    rank_distribution: dict[str,int]={}; source_rank_support=0; endpoint_rank_support=0; endpoint_count=0; max_rank=0; carrier_digest=hashlib.sha256(); per_source=[]
    for record in records:
        snapshot=result_root/f"seed_{record['seed']}"/record['snapshot_file']; arrays=load_npz(snapshot.read_bytes()); ranks=[]
        for index in range(int(record['sampled_endpoint_count'])):
            carrier=np.asarray(causal_carrier(arrays,index),dtype=np.float64); carrier_digest.update(carrier.tobytes()); rank=int(np.linalg.matrix_rank(carrier,tol=1e-10)); ranks.append(rank); rank_distribution[str(rank)]=rank_distribution.get(str(rank),0)+1; max_rank=max(max_rank,rank)
        support=sum(rank>=1 for rank in ranks); endpoint_rank_support+=support; endpoint_count+=len(ranks); source_rank_support+=int(support>0); per_source.append({'seed':record['seed'],'endpoint_count':len(ranks),'rank_support_count':support,'rank_distribution':{str(k):ranks.count(k) for k in sorted(set(ranks))}})

    unsigned={
      'schema':ASSESSMENT_SCHEMA,'target_sha256':ti['target_sha256'],'raw_identity':raw_can,'classification':classification,'breadth_classification':breadth,'breadth_rule':BREADTH_RULE,'breadth_scope':BREADTH_SCOPE,'source_count':32,
      'source_support_counts':source_support,'row_totals':row_totals,'breadth_factor_source_support':{'move_social_candidate':move,'external_reference_supply':supply,'graph_external_selection':selection,'same_record_external_selection_present':joint,'direct_external_bound':int(source_support[BREADTH_METRICS['direct_external_bound']]),'external_bound_all_routes':int(source_support[BREADTH_METRICS['external_bound_all_routes']])},
      'breadth_losses_from_move_social_source_support':{'external_reference_supply_loss':move-supply,'graph_external_selection_loss':move-selection},'joint_alignment_gap_source_count':min(supply,selection)-joint,'first_hit_tick_summaries':first_hit,
      'currentness_source_support':{name:int(source_support[metric]) for name,metric in CURRENTNESS_METRICS.items()},'currentness_row_totals':{name:int(row_totals[metric]) for name,metric in CURRENTNESS_METRICS.items()},'external_bound_age_histogram':ext_hist,'requested_external_age_histogram':req_hist,'bearing_cut_totals':bearing,
      'basis_invariant_sidecar':{'source_support_count':source_rank_support,'source_count':32,'endpoint_support_count':endpoint_rank_support,'endpoint_count':endpoint_count,'rank_distribution':rank_distribution,'max_rank':max_rank,'causal_carrier_shape':[4,192],'carrier_digest':carrier_digest.hexdigest(),'pass_fail_threshold':None,'can_redefine_breadth_classification':False,'sources':per_source},
      'historical422_descriptive_only':True,'movement_effect_or_fitness_primary':False,'contact_effect_requalification':False,'policy_or_parameter_repair_authorized':False,'target_or_mate_selector_authorized':False,'selection_qualification':False,'V7_authorized':False,
    }
    result={**unsigned,'canonical_sha256':csha(unsigned)}; ap.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');return result


def main():
    p=argparse.ArgumentParser();p.add_argument('--target',type=Path,required=True);p.add_argument('--result-root',type=Path,required=True);a=p.parse_args();r=assess(target=a.target.resolve(),result_root=a.result_root.resolve());print(json.dumps({'classification':r['classification'],'canonical_sha256':r['canonical_sha256'],'basis_invariant_source_support':r['basis_invariant_sidecar']['source_support_count']}))
if __name__=='__main__':main()
