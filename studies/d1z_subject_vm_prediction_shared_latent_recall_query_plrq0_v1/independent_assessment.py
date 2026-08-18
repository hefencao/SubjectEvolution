from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import numpy as np

def _canonical(payload):
    return hashlib.sha256(json.dumps(payload,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def assess(record):
    expected=np.asarray(record['expected_event_ids'],dtype=np.uint64)
    matching=np.asarray(record['matching_tokens'],dtype=np.float64)
    recall=np.asarray(record['parameters']['recall_coordinates'],dtype=np.int64)
    expected_read=matching[:,recall]; weights=np.asarray([1.,2.,4.,8.])
    p,s,g,c=record['predictor'],record['solver'],record['masked_garbage_control'],record['request_cut']
    active=(p,s,g)
    ids=[np.asarray(a['event_ids'],dtype=np.uint64) for a in active]
    ticks=[np.asarray(a['event_ticks'],dtype=np.int64) for a in active]
    sims=[np.asarray(a['similarities'],dtype=np.float64) for a in active]
    states=[np.asarray(a['recall_node_state'],dtype=np.float64) for a in active]
    integrators=[np.asarray(a['integrator_state'],dtype=np.float64) for a in active]
    cut_state=np.asarray(c['recall_node_state'],dtype=np.float64)
    return {
      'all_active_select_expected_older_match': all(np.array_equal(v,expected) for v in ids),
      'all_active_strict_prior': all(np.all(v<int(record['activation_tick'])) for v in ticks),
      'branch_source_selection_exact': bool(np.array_equal(ids[0],ids[1]) and np.array_equal(ticks[0],ticks[1]) and np.array_equal(sims[0],sims[1])),
      'masked_garbage_selection_exact': bool(np.array_equal(ids[0],ids[2]) and np.array_equal(ticks[0],ticks[2]) and np.array_equal(sims[0],sims[2])),
      'active_similarity_exact_one': all(np.allclose(v,1.,rtol=0,atol=1e-7) for v in sims),
      'active_recall_read_exact': all(np.allclose(v,expected_read,rtol=0,atol=1e-7) for v in states),
      'active_downstream_integrator_exact': all(np.allclose(v,expected_read@weights,rtol=0,atol=1e-6) for v in integrators),
      'request_cut_zero_selection': bool(np.all(np.asarray(c['event_ids'],dtype=np.uint64)==0) and not any(c['selected'])),
      'request_cut_zero_ingress_and_state': int(c['active_ingress_paths'])==0 and bool(np.allclose(cut_state,0.,rtol=0,atol=1e-7)),
      'active_ingress_exact': all(int(a['active_ingress_paths'])==64 for a in active),
      'single_live_activation_every_arm': all(int(a['activation_calls'])==1 for a in (p,s,g,c)),
      'request_source_is_provenance_only': p['selection_request_source']=='neutral-predictor' and s['selection_request_source']=='general-solver' and p['selection_query_schema']==s['selection_query_schema'],
      'request_cut_structure_preserved': int(c['configured_recall_node_executions'])==64,
    }

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--target',required=True); ap.add_argument('--raw-root',required=True); ap.add_argument('--output',required=True); args=ap.parse_args()
    target=json.loads(Path(args.target).read_text()); target_sha=target['canonical_sha256']; seeds=target['development_seeds']; rows=[]
    for seed in seeds:
        r=json.loads((Path(args.raw_root)/f'seed_{seed}.json').read_text()); digest=r.pop('record_sha256')
        if _canonical(r)!=digest: raise ValueError(f'record sha mismatch {seed}')
        if r['target_sha256']!=target_sha: raise ValueError('target mismatch')
        gates=assess(r); rows.append({'seed':seed,'gates':gates,'supported':all(gates.values())})
    out={'schema':'se-subject-vm-pred-lrq0-independent-assessment-v1','target_sha256':target_sha,'source_count':len(rows),'supported_source_count':sum(x['supported'] for x in rows),'all_gates':all(x['supported'] for x in rows),'sources':rows}
    Path(args.output).parent.mkdir(parents=True,exist_ok=True); Path(args.output).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'all_gates':out['all_gates'],'supported_source_count':out['supported_source_count']},ensure_ascii=False))
if __name__=='__main__': main()
