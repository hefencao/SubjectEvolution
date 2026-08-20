from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import numpy as np

def canon(x):
    return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def assess(record, p):
    gates={}; recodings=record['recodings']
    contexts=('context-a','context-b')
    for recoding in ('benefit-a','benefit-b'):
        intact=recodings[recoding]['intact']; cut=recodings[recoding]['eligibility-cut']; zero=recodings[recoding]['consequence-zero']
        benefit='context-a' if recoding=='benefit-a' else 'context-b'; harm='context-b' if benefit=='context-a' else 'context-a'
        bidx=0 if benefit=='context-a' else 1; hidx=1-bidx
        learned=np.asarray(intact['learned_request_edge_delta'],dtype=float)
        gates[f'{recoding}:benefit_requests']=bool(intact['probes'][benefit]['requested'])
        gates[f'{recoding}:harm_stops']=not bool(intact['probes'][harm]['requested'])
        gates[f'{recoding}:token_margin']=float(intact['probes'][benefit]['request_token']) >= float(p['minimum_benefit_token']) and float(intact['probes'][harm]['request_token']) <= float(p['maximum_harm_token'])
        required_stop=float(p['request_threshold'])-float(p['initial_request_gate'])-float(p['minimum_stop_margin'])
        gates[f'{recoding}:signed_learning']=bool(learned[bidx] >= float(p['minimum_benefit_delta']) and learned[hidx] <= required_stop)
        gates[f'{recoding}:cuts_no_learning']=bool(np.allclose(cut['learned_request_edge_delta'],0,rtol=0,atol=1e-8) and np.allclose(zero['learned_request_edge_delta'],0,rtol=0,atol=1e-8))
        gates[f'{recoding}:cuts_keep_initial_request']=bool(all(cut['probes'][c]['requested'] for c in contexts) and all(zero['probes'][c]['requested'] for c in contexts))
        gates[f'{recoding}:only_request_edges_learn']=bool(np.allclose(np.asarray(intact['all_edge_learned_delta'],dtype=float)[2:],0,rtol=0,atol=1e-8) and np.allclose(intact['all_node_learned_delta'],0,rtol=0,atol=1e-8))
        gates[f'{recoding}:late_behavior_separated']=int(intact['final_window'][benefit]['request_count'])==int(intact['final_window'][benefit]['count']) and int(intact['final_window'][harm]['request_count'])==0
    a=np.asarray(recodings['benefit-a']['intact']['learned_request_edge_delta'],dtype=float); b=np.asarray(recodings['benefit-b']['intact']['learned_request_edge_delta'],dtype=float)
    gates['recoding_reverses_learning']=bool(a[0]>0>a[1] and b[1]>0>b[0])
    return {k:bool(v) for k,v in gates.items()}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--target',required=True); ap.add_argument('--raw-root',required=True); ap.add_argument('--output',required=True); a=ap.parse_args()
    target=json.loads(Path(a.target).read_text(encoding='utf-8')); rows=[]
    for seed in target['development_seeds']:
        path=Path(a.raw_root)/f'seed_{seed}.json'; record=json.loads(path.read_text(encoding='utf-8'))
        digest=record.pop('record_sha256')
        if canon(record)!=digest: raise ValueError(f'record SHA mismatch: {seed}')
        if record['target_sha256']!=target['canonical_sha256']: raise ValueError(f'target mismatch: {seed}')
        gates=assess(record,target['parameters']); rows.append({'seed':int(seed),'gates':gates,'supported':all(gates.values())})
    out={'schema':'se-subject-vm-pred-ls0-independent-assessment-v1','target_sha256':target['canonical_sha256'],'source_count':len(rows),'supported_source_count':sum(r['supported'] for r in rows),'all_gates':all(r['supported'] for r in rows),'sources':rows}
    Path(a.output).parent.mkdir(parents=True,exist_ok=True); Path(a.output).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'all_gates':out['all_gates'],'supported_source_count':out['supported_source_count']},ensure_ascii=False))
if __name__=='__main__': main()
