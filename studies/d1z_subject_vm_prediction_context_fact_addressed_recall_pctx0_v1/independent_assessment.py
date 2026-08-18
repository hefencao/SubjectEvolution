from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import numpy as np

def canon(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--target',required=True); ap.add_argument('--raw-root',required=True); ap.add_argument('--output',required=True); args=ap.parse_args()
    target=json.loads(Path(args.target).read_text()); tsha=target['canonical_sha256']; seeds=target['development_seeds']; results={}; all_ok=True
    for seed in seeds:
        r=json.loads((Path(args.raw_root)/f'seed_{seed}.json').read_text()); digest=r.pop('record_sha256'); integrity=canon(r)==digest and r['target_sha256']==tsha
        expected=np.asarray(r['expected_match_event_ids'],dtype=np.uint64); latest=np.asarray(r['latest_distractor_event_ids'],dtype=np.uint64); intact=r['intact']; selected=np.asarray(intact['event_ids'],dtype=np.uint64); ticks=np.asarray(intact['event_ticks'],dtype=np.int64); trace=np.asarray(intact['trace_event_ids'],dtype=np.uint64)
        gates={
          'raw_integrity':bool(integrity),
          'older_match_beats_newer_distractor':bool(np.array_equal(selected,expected) and np.all(expected!=latest)),
          'strict_prior_only':bool(np.all(ticks<int(r['activation_tick']))),
          'same_live_activation_trace':bool(np.array_equal(trace,expected) and intact['same_tick_input_exact']),
          'recall_ingress_active':int(intact['active_recall_ingress_paths_delta'])>0,
          'single_live_graph_activation':int(intact['activation_call_delta'])==1,
          'address_cut_no_selection':int(r['address_cut']['selected_count'])==0,
          'address_cut_no_ingress':int(r['address_cut']['active_recall_ingress_paths_delta'])==0,
          'address_cut_single_activation':int(r['address_cut']['activation_call_delta'])==1,
          'legacy_latest_observer_is_distractor':np.asarray(r['legacy_latest_observer_event_ids'],dtype=np.uint64).tolist()==latest.tolist(),
        }
        ok=all(gates.values()); all_ok &= ok; results[str(seed)]={'gates':gates,'supported':ok,'record_sha256':digest}
    payload={'schema':'se-subject-vm-pred-ctx0-independent-assessment-v1','target_sha256':tsha,'source_count':len(seeds),'all_gates':bool(all_ok),'sources':results}
    Path(args.output).parent.mkdir(parents=True,exist_ok=True); Path(args.output).write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({'all_gates':all_ok,'source_count':len(seeds)},ensure_ascii=False))
if __name__=='__main__': main()
