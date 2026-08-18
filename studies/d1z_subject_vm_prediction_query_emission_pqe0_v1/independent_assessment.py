from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import numpy as np

def canon(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def assess(r):
    p=r['parameters']; n=int(p['subjects']); match=np.asarray(r['expected_matching_event_ids'],np.uint64); target=np.asarray(r['expected_target_event_ids'],np.uint64); expected=np.asarray(r['expected_graph_token'],float); a=r['intact']; s=r['solver']; e=r['evidence_cut']; c=r['emission_cut']; q=r['request_cut']
    def arr(x,k,d=float): return np.asarray(x[k],dtype=d)
    return {
      'intact_initial_selects_matching':np.array_equal(arr(a,'initial_event_ids',np.uint64),match),
      'solver_initial_selects_matching':np.array_equal(arr(s,'initial_event_ids',np.uint64),match),
      'branch_initial_selection_exact':np.array_equal(arr(a,'initial_event_ids',np.uint64),arr(s,'initial_event_ids',np.uint64)) and np.array_equal(arr(a,'initial_similarities'),arr(s,'initial_similarities')),
      'one_activation_graph_token_exact':np.allclose(arr(a,'graph_tokens'),expected,rtol=0,atol=1e-7),
      'emitted_request_present_all_rows':bool(a['emitted_present']) and all(a['emitted_requested']),
      'emitted_query_exact':np.allclose(arr(a,'emitted_query_tokens'),expected,rtol=0,atol=1e-7),
      'branch_emitted_request_exact':a['emitted_requested']==s['emitted_requested'] and a['emitted_query_mask']==s['emitted_query_mask'] and np.allclose(arr(a,'emitted_query_tokens'),arr(s,'emitted_query_tokens'),rtol=0,atol=0),
      'emission_does_not_consume_request':int(a['runtime_selected_events'])==n,
      'observer_next_request_selects_target':np.array_equal(arr(a,'observer_next_event_ids',np.uint64),target),
      'evidence_cut_preserves_initial_selection':np.array_equal(arr(e,'initial_event_ids',np.uint64),match),
      'evidence_cut_suppresses_request':bool(e['emitted_present']) and not any(e['emitted_requested']) and np.allclose(arr(e,'graph_tokens'),0),
      'emission_cut_preserves_graph_but_no_request':np.allclose(arr(c,'graph_tokens'),expected,rtol=0,atol=1e-7) and not bool(c['emitted_present']),
      'request_cut_zero_initial_and_emission':np.all(arr(q,'initial_event_ids',np.uint64)==0) and (not any(q['emitted_requested']) if q['emitted_present'] else True),
      'control_query_coordinates_disjoint':int(p['request_control_coordinate']) not in set(p['emitted_query_coordinates']),
    }
def main():
    p=argparse.ArgumentParser(); p.add_argument('--target',type=Path,required=True); p.add_argument('--raw-root',type=Path,required=True); p.add_argument('--output',type=Path,required=True); a=p.parse_args(); target=json.loads(a.target.read_text()); target_sha=target['canonical_sha256']; results={}; all_ok=True
    for seed in target['development_seeds']:
        r=json.loads((a.raw_root/f'seed_{seed}.json').read_text()); digest=r.pop('record_sha256'); sha_ok=canon(r)==digest; target_ok=r.get('target_sha256')==target_sha; gates=assess(r); ok=sha_ok and target_ok and all(gates.values()); results[str(seed)]={'supported':bool(ok),'record_sha256_valid':sha_ok,'target_identity_valid':target_ok,'gates':{k:bool(v) for k,v in gates.items()}}; all_ok &= ok
    out={'schema':'se-subject-vm-pred-qe0-independent-assessment-v1','target_sha256':target_sha,'source_count':len(results),'supported_source_count':sum(int(v['supported']) for v in results.values()),'all_gates':bool(all_ok),'results':results}; a.output.parent.mkdir(parents=True,exist_ok=True); a.output.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n'); print(json.dumps(out,ensure_ascii=False))
if __name__=='__main__': main()
