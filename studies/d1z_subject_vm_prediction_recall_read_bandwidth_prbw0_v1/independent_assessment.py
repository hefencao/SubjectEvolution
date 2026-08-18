from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import numpy as np

def _canonical(payload):
    return hashlib.sha256(json.dumps(payload,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def assess(record):
    expected=np.asarray(record['expected_event_ids'],dtype=np.uint64); token=np.asarray(record['matching_token_coordinates'],dtype=np.float64); weights=np.asarray([1.,2.,4.,8.])
    m,s,c=record['multi'],record['single'],record['cut']
    ms=np.asarray(m['recall_node_state'],dtype=np.float64); ss=np.asarray(s['recall_node_state'],dtype=np.float64); cs=np.asarray(c['recall_node_state'],dtype=np.float64)
    gates={
      'same_selected_event_all_arms': all(np.array_equal(np.asarray(a['event_ids'],dtype=np.uint64),expected) for a in (m,s,c)),
      'strict_prior_all_arms': all(np.all(np.asarray(a['event_ticks'],dtype=np.int64)<int(record['activation_tick'])) for a in (m,s,c)),
      'multi_four_coordinate_exact': bool(np.allclose(ms,token,rtol=0,atol=1e-7)),
      'single_only_first_coordinate': bool(np.allclose(ss[:,0],token[:,0],rtol=0,atol=1e-7) and np.allclose(ss[:,1:],0,rtol=0,atol=1e-7)),
      'cut_zero_recall_state': bool(np.allclose(cs,0,rtol=0,atol=1e-7)),
      'multi_downstream_integrator_exact': bool(np.allclose(np.asarray(m['integrator_state']),token@weights,rtol=0,atol=1e-6)),
      'single_downstream_integrator_exact': bool(np.allclose(np.asarray(s['integrator_state']),token[:,0],rtol=0,atol=1e-6)),
      'cut_downstream_integrator_zero': bool(np.allclose(np.asarray(c['integrator_state']),0,rtol=0,atol=1e-7)),
      'active_ingress_counts': int(m['active_ingress_paths'])==64 and int(s['active_ingress_paths'])==16 and int(c['active_ingress_paths'])==0,
      'single_live_activation_each': all(int(a['activation_calls'])==1 for a in (m,s,c)),
      'cut_structure_still_executes': int(c['configured_recall_node_executions'])==64,
    }
    return gates

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--target',required=True); ap.add_argument('--raw-root',required=True); ap.add_argument('--output',required=True); args=ap.parse_args()
    target=json.loads(Path(args.target).read_text()); target_sha=target['canonical_sha256']; seeds=target['development_seeds']; rows=[]
    for seed in seeds:
        r=json.loads((Path(args.raw_root)/f'seed_{seed}.json').read_text()); digest=r.pop('record_sha256')
        if _canonical(r)!=digest: raise ValueError(f'record sha mismatch {seed}')
        if r['target_sha256']!=target_sha: raise ValueError('target mismatch')
        gates=assess(r); rows.append({'seed':seed,'gates':gates,'supported':all(gates.values())})
    out={'schema':'se-subject-vm-pred-rbw0-independent-assessment-v1','target_sha256':target_sha,'source_count':len(rows),'supported_source_count':sum(x['supported'] for x in rows),'all_gates':all(x['supported'] for x in rows),'sources':rows}
    Path(args.output).parent.mkdir(parents=True,exist_ok=True); Path(args.output).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'all_gates':out['all_gates'],'supported_source_count':out['supported_source_count']},ensure_ascii=False))
if __name__=='__main__': main()
