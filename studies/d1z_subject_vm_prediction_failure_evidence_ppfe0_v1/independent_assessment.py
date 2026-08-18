from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import numpy as np

def canon(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()

def assess(r):
 exp=np.asarray(r['expected_event_ids'],np.uint64); ep=np.asarray(r['expected_prediction'],float); er=np.asarray(r['expected_realized'],float); ee=np.asarray(r['expected_error'],float); es=np.asarray(r['expected_success'],bool); ef=np.asarray(r['expected_failure_reason'],np.uint8); a=r['predictor']; b=r['solver']; c=r['evidence_cut']
 def arr(x,k,d=float): return np.asarray(x[k],dtype=d)
 nz=np.count_nonzero(np.abs(ee)>1e-7,axis=0).astype(int).tolist(); hist={str(k):int(np.count_nonzero(ef==k)) for k in range(5)}
 g={'predictor_selects_expected_event':np.array_equal(arr(a,'event_ids',np.uint64),exp),'solver_selects_expected_event':np.array_equal(arr(b,'event_ids',np.uint64),exp),'branch_selection_exact':np.array_equal(arr(a,'event_ids',np.uint64),arr(b,'event_ids',np.uint64)) and np.array_equal(arr(a,'similarities'),arr(b,'similarities')),'branch_evidence_exact':all(np.array_equal(arr(a,k),arr(b,k)) for k in ('prediction_values','realized_values','error_values','failure_reason')),'historical_prediction_exact':np.allclose(arr(a,'prediction_values'),ep,rtol=0,atol=1e-7),'historical_realized_exact':np.allclose(arr(a,'realized_values'),er,rtol=0,atol=1e-7),'historical_error_exact':np.allclose(arr(a,'error_values'),ee,rtol=0,atol=1e-7),'historical_physical_outcome_exact':np.array_equal(arr(a,'success',bool),es) and np.array_equal(arr(a,'failure_reason',np.uint8),ef),'failure_distribution_exact':a['error_nonzero_coordinate_counts']==nz and a['failure_reason_histogram']==hist,'evidence_cut_selection_exact':np.array_equal(arr(c,'event_ids',np.uint64),exp),'evidence_cut_prediction_unavailable':not any(c['available']) and np.allclose(arr(c,'prediction_values'),0) and np.allclose(arr(c,'error_values'),0),'evidence_cut_physical_trace_preserved':np.allclose(arr(c,'realized_values'),er,rtol=0,atol=1e-7) and np.array_equal(arr(c,'failure_reason',np.uint8),ef)}
 return g

def main():
 p=argparse.ArgumentParser(); p.add_argument('--target',type=Path,required=True); p.add_argument('--raw-root',type=Path,required=True); p.add_argument('--output',type=Path,required=True); a=p.parse_args(); target=json.loads(a.target.read_text()); target_sha=target['canonical_sha256']; seeds=target['development_seeds']; results={}; all_ok=True
 for seed in seeds:
  r=json.loads((a.raw_root/f'seed_{seed}.json').read_text()); digest=r.pop('record_sha256'); sha_ok=canon(r)==digest; target_ok=r.get('target_sha256')==target_sha; gates=assess(r); ok=sha_ok and target_ok and all(gates.values()); results[str(seed)]={'supported':bool(ok),'record_sha256_valid':sha_ok,'target_identity_valid':target_ok,'gates':{k:bool(v) for k,v in gates.items()}}; all_ok &= ok
 out={'schema':'se-subject-vm-pred-pfe0-independent-assessment-v1','target_sha256':target_sha,'source_count':len(seeds),'supported_source_count':sum(int(v['supported']) for v in results.values()),'all_gates':bool(all_ok),'results':results}; a.output.parent.mkdir(parents=True,exist_ok=True); a.output.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n'); print(json.dumps(out,ensure_ascii=False))
if __name__=='__main__': main()
