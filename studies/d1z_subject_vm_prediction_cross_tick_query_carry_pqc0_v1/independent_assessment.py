from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import numpy as np


def canonical(payload):
    return hashlib.sha256(json.dumps(payload,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def assess(r):
    p=r['parameters']; n=int(p['subjects']); pred=r['predictor']; sol=r['solver']
    target=np.asarray(r['expected_target_event_ids'],dtype=np.uint64); source=np.asarray(r['source_event_ids'],dtype=np.uint64)
    ids=lambda a: np.asarray(a['selected_event_ids'],dtype=np.uint64)
    gates={
      'initial_qe0_selection_exact': np.array_equal(np.asarray(pred['initial_event_ids'],np.uint64),np.asarray(sol['initial_event_ids'],np.uint64)),
      'branch_emitted_request_exact': pred['emitted_requested']==sol['emitted_requested'] and pred['emitted_query_mask']==sol['emitted_query_mask'] and np.allclose(np.asarray(pred['emitted_query_tokens']),np.asarray(sol['emitted_query_tokens']),rtol=0,atol=0),
      'intact_age_one_selects_target': ids(pred['intact']).shape==(n,) and np.array_equal(ids(pred['intact']),target) and int(pred['intact']['consume_tick'])==13,
      'solver_intact_selects_same_target': np.array_equal(ids(sol['intact']),target),
      'source_exclusion_exact': np.array_equal(np.asarray(pred['intact']['excluded_event_ids'],np.uint64),source),
      'no_exclusion_selects_self_source': np.array_equal(ids(pred['no_exclusion']),source),
      'same_tick_read_preserves_pending': bool(pred['intact']['same_tick_preserved']),
      'successful_carry_is_one_shot': not bool(pred['intact']['carry_pending_after']) and not bool(pred['intact']['second_consume_present']),
      'carry_cut_zero_next_selection': not bool(pred['carry_cut']['request_present']) and np.all(ids(pred['carry_cut'])==0),
      'owner_mismatch_zero_requested_and_selection': bool(pred['owner_mismatch']['request_present']) and not any(pred['owner_mismatch']['requested']) and np.all(ids(pred['owner_mismatch'])==0),
      'expiry_age_two_zero_carry': int(pred['expiry']['consume_tick'])==14 and not bool(pred['expiry']['request_present']) and np.all(ids(pred['expiry'])==0),
      'branch_intact_selection_exact': np.array_equal(ids(pred['intact']),ids(sol['intact'])),
      'world_tick_gap_is_explicit_not_frozen': int(r['source_tick'])==12 and int(r['consume_tick'])==13 and int(r['world_tick_gap'])==1 and r['world_gap_semantics']=='ordinary-world-transition-between-activations',
    }
    return {k:bool(v) for k,v in gates.items()}


def main() -> None:
    ap=argparse.ArgumentParser(); ap.add_argument('--target',required=True); ap.add_argument('--raw-root',required=True); ap.add_argument('--output',required=True); args=ap.parse_args()
    target=json.loads(Path(args.target).read_text()); target_sha=target['canonical_sha256']; rows=[]
    for seed in target['development_seeds']:
        r=json.loads((Path(args.raw_root)/f'seed_{seed}.json').read_text()); digest=r.pop('record_sha256')
        if canonical(r)!=digest: raise ValueError(f'record sha mismatch {seed}')
        if r['target_sha256']!=target_sha: raise ValueError(f'target mismatch {seed}')
        gates=assess(r); rows.append({'seed':seed,'gates':gates,'supported':all(gates.values())})
    out={'schema':'se-subject-vm-pred-qc0-independent-assessment-v1','target_sha256':target_sha,'source_count':len(rows),'supported_source_count':sum(x['supported'] for x in rows),'all_gates':all(x['supported'] for x in rows),'sources':rows}
    Path(args.output).parent.mkdir(parents=True,exist_ok=True); Path(args.output).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'all_gates':out['all_gates'],'supported_source_count':out['supported_source_count']},ensure_ascii=False))

if __name__=='__main__': main()
