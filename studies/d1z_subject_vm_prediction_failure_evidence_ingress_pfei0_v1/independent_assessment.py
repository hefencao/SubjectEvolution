from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import numpy as np

def canon(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()

def assess(r):
    exp=np.asarray(r['expected_event_ids'],np.uint64); err=np.asarray(r['expected_primary_error'],float); gate=float(r['parameters']['historical_error_gate']); ticks=np.full(exp.size,int(r['parameters']['matching_event_tick']),np.int64)
    a=r['intact']; b=r['solver']; q=r['request_cut']; e=r['evidence_cut']
    def arr(x,k,d=float): return np.asarray(x[k],dtype=d)
    g={
      'intact_selects_expected_event':np.array_equal(arr(a,'event_ids',np.uint64),exp),
      'solver_selects_expected_event':np.array_equal(arr(b,'event_ids',np.uint64),exp),
      'branch_selection_exact':np.array_equal(arr(a,'event_ids',np.uint64),arr(b,'event_ids',np.uint64)) and np.array_equal(arr(a,'similarities'),arr(b,'similarities')),
      'historical_event_identity_exact':np.array_equal(arr(a,'historical_error_event_ids',np.uint64),exp) and np.array_equal(arr(a,'historical_error_event_ticks',np.int64),ticks),
      'historical_feedback_exact':np.allclose(arr(a,'historical_feedback_values'),err,rtol=0,atol=1e-7),
      'same_activation_output_exact':np.allclose(arr(a,'selected_outputs'),err*gate,rtol=0,atol=1e-7),
      'branch_graph_effect_exact':np.allclose(arr(a,'selected_outputs'),arr(b,'selected_outputs'),rtol=0,atol=1e-7) and np.array_equal(arr(a,'historical_error_event_ids',np.uint64),arr(b,'historical_error_event_ids',np.uint64)),
      'all_intact_rows_ingress':int(a['selected_historical_error_rows'])==exp.size,
      'request_cut_zero_selection':np.all(arr(q,'event_ids',np.uint64)==0),
      'request_cut_zero_historical_ingress':int(q['selected_historical_error_rows'])==0 and np.allclose(arr(q,'selected_outputs'),0),
      'evidence_cut_selection_preserved':np.array_equal(arr(e,'event_ids',np.uint64),exp),
      'evidence_cut_zero_historical_ingress':int(e['selected_historical_error_rows'])==0 and np.allclose(arr(e,'selected_outputs'),0) and np.all(arr(e,'historical_error_event_ids',np.uint64)==0),
      'latest_historical_segments_disjoint':bool(r['segment_contract']['address_disjoint']) and int(r['segment_contract']['historical_start_with_latest'])==int(r['segment_contract']['latest_start'])+21,
    }
    return g

def main():
    p=argparse.ArgumentParser(); p.add_argument('--target',type=Path,required=True); p.add_argument('--raw-root',type=Path,required=True); p.add_argument('--output',type=Path,required=True); a=p.parse_args(); target=json.loads(a.target.read_text()); target_sha=target['canonical_sha256']; seeds=target['development_seeds']; results={}; all_ok=True
    for seed in seeds:
        r=json.loads((a.raw_root/f'seed_{seed}.json').read_text()); digest=r.pop('record_sha256'); sha_ok=canon(r)==digest; target_ok=r.get('target_sha256')==target_sha; gates=assess(r); ok=sha_ok and target_ok and all(gates.values()); results[str(seed)]={'supported':bool(ok),'record_sha256_valid':sha_ok,'target_identity_valid':target_ok,'gates':{k:bool(v) for k,v in gates.items()}}; all_ok &= ok
    out={'schema':'se-subject-vm-pred-fei0-independent-assessment-v1','target_sha256':target_sha,'source_count':len(seeds),'supported_source_count':sum(int(v['supported']) for v in results.values()),'all_gates':bool(all_ok),'results':results}; a.output.parent.mkdir(parents=True,exist_ok=True); a.output.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n'); print(json.dumps(out,ensure_ascii=False))
if __name__=='__main__': main()
