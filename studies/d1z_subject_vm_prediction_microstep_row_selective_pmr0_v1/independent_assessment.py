from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import numpy as np

def canon(x): return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def assess(record):
    gates={}; total_requested=0; total_extra=0
    for item in record['densities']:
        req=np.asarray(item['requesting_rows'],np.int32); stop=np.asarray(item['stopped_rows'],np.int32)
        enabled=np.asarray(item['enabled_final_event_ids'],np.uint64); disabled=np.asarray(item['disabled_final_event_ids'],np.uint64)
        match=np.asarray(item['expected_match_ids'],np.uint64); target=np.asarray(item['expected_target_ids'],np.uint64); count=int(item['request_count']); prefix=f'density_{count}'
        gates[f'{prefix}_only_requested_rows_execute']=item['executed_rows_by_step']==[count] and int(item['extra_activation_row_count'])==count
        gates[f'{prefix}_requesting_rows_reach_target']=bool(np.array_equal(enabled[req],target[req]))
        gates[f'{prefix}_stopped_rows_keep_initial_parent']=bool(np.array_equal(enabled[stop],match[stop]))
        gates[f'{prefix}_disabled_all_keep_initial_parent']=bool(np.array_equal(disabled,match))
        gates[f'{prefix}_stopped_rows_byte_exact']=bool(item['stopped_potentials_exact'] and item['stopped_tokens_exact'])
        gates[f'{prefix}_same_tick_no_learning_writes']=bool(item['tick_unchanged'] and item['internal_learning_writes_zero'])
        total_requested+=count; total_extra+=int(item['extra_activation_row_count'])
    gates['extra_activation_rows_scale_exactly_with_requests']=total_extra==total_requested
    return gates

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--target',required=True); ap.add_argument('--raw-root',required=True); ap.add_argument('--output',required=True); a=ap.parse_args()
    target=json.loads(Path(a.target).read_text()); target_sha=target['canonical_sha256']; rows=[]
    for seed in target['development_seeds']:
        p=Path(a.raw_root)/f'seed_{seed}.json'; r=json.loads(p.read_text()); digest=r.pop('record_sha256')
        if canon(r)!=digest: raise ValueError(f'record sha mismatch {seed}')
        if r['target_sha256']!=target_sha: raise ValueError('target mismatch')
        gates=assess(r); rows.append({'seed':seed,'gates':gates,'supported':all(gates.values())})
    out={'schema':'se-subject-vm-pred-mr0-independent-assessment-v1','target_sha256':target_sha,'source_count':len(rows),'supported_source_count':sum(x['supported'] for x in rows),'all_gates':all(x['supported'] for x in rows),'sources':rows}
    Path(a.output).parent.mkdir(parents=True,exist_ok=True); Path(a.output).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'all_gates':out['all_gates'],'supported_source_count':out['supported_source_count']},ensure_ascii=False))
if __name__=='__main__': main()
