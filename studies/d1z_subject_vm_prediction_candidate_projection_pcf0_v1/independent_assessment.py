from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def _sha(payload: dict) -> str:
    return hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()


def _relation(context: list[float], action: int) -> float:
    return 0.75*float(context[0])+0.25*float(context[1])+(-0.5 if int(action)==0 else 0.5)


def main() -> None:
    p=argparse.ArgumentParser(); p.add_argument('--target',required=True); p.add_argument('--input-root',required=True); p.add_argument('--output',required=True); a=p.parse_args()
    target=json.loads(Path(a.target).read_text(encoding='utf-8')); raw=Path(a.input_root); par=target['parameters']
    assessed=[]
    for seed in target['development_seeds']:
        r=json.loads((raw/f'seed_{seed}.json').read_text(encoding='utf-8')); digest=r.pop('record_sha256')
        if _sha(r)!=digest: raise ValueError(f'record SHA mismatch {seed}')
        if r['target_sha256']!=target['canonical_sha256'] or int(r['seed'])!=int(seed): raise ValueError('record identity mismatch')
        ctx=r['heldout_context']; expected=[_relation(ctx,0),_relation(ctx,1)]; actual=[float(x) for x in r['probe']['intact_values'][:2]]; perm=[float(x) for x in r['permuted_probe']['intact_values'][:2]]
        weight_expected=(0.75,0.25,-0.5,0.5); weights=[float(x) for x in r['intact_semantic_weights']]
        weight_error=max(abs(weights[i]-weight_expected[i]) for i in range(4)); candidate_errors=[actual[i]-expected[i] for i in range(2)]
        a0=[float(x) for x in r['probe']['a0_only_values']]; a1=[float(x) for x in r['probe']['a1_only_values']]
        p0=[int(x) for x in r['probe']['a0_only_path_count']]; p1=[int(x) for x in r['probe']['a1_only_path_count']]
        gates={
            'trained_weights': weight_error <= float(par['trained_weight_abs_error_max']),
            'heldout_candidate_accuracy': sum(abs(x) for x in candidate_errors)/2 <= float(par['heldout_candidate_mae_max']) and max(abs(x) for x in candidate_errors) <= float(par['heldout_candidate_max_abs_error']),
            'mask_exactness': abs(a0[0]-actual[0]) <= float(par['active_mask_abs_diff_max']) and abs(a1[1]-actual[1]) <= float(par['active_mask_abs_diff_max']) and all(x==0.0 for x in a0[1:]) and a1[0]==0.0 and all(x==0.0 for x in a1[2:]) and p0[0]==1 and p1[1]==1 and sum(p0[1:])==0 and p1[0]==0 and sum(p1[2:])==0,
            'slot_permutation_invariant': max(abs(actual[i]-perm[i]) for i in range(2)) <= float(par['slot_permutation_abs_diff_max']),
            'read_only_snapshot': r['probe']['snapshot_before']==r['probe']['snapshot_after'] and r['permuted_probe']['snapshot_before']==r['permuted_probe']['snapshot_after'],
            'no_new_commitment_or_error': bool(r['probe']['commitment_valid_before']) == bool(r['probe']['commitment_valid_after']) and bool(r['probe']['error_valid_before']) == bool(r['probe']['error_valid_after']) and bool(r['permuted_probe']['commitment_valid_before']) == bool(r['permuted_probe']['commitment_valid_after']) and bool(r['permuted_probe']['error_valid_before']) == bool(r['permuted_probe']['error_valid_after']),
            'action_isolated': all(float(x)==0.0 for x in r['probe']['action_potentials']) and all(float(x)==0.0 for x in r['permuted_probe']['action_potentials']),
            'candidate_disabled_cut': bool(r['candidate_disabled_cut']['raised']) and 'not enabled' in str(r['candidate_disabled_cut']['message']),
            'heldout_zero_direct_samples': int(r['heldout_direct_outcome_samples'])==0,
        }
        assessed.append({'seed':int(seed),'heldout_fold':int(r['heldout_fold']),'gates':gates,'supported':all(gates.values()),'max_weight_error':weight_error,'max_candidate_error':max(abs(x) for x in candidate_errors),'slot_diff':max(abs(actual[i]-perm[i]) for i in range(2))})
    report={'schema':'se-subject-vm-pred-cf0-independent-assessment-v1','target_sha256':target['canonical_sha256'],'record_count':len(assessed),'supported_seeds':sum(x['supported'] for x in assessed),'all_gates':all(x['supported'] for x in assessed),'failed_seeds':[x['seed'] for x in assessed if not x['supported']],'assessed':assessed}; report['assessment_sha256']=_sha(report)
    Path(a.output).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8'); print(json.dumps({'status':'OK','supported_seeds':report['supported_seeds'],'all_gates':report['all_gates'],'assessment_sha256':report['assessment_sha256']}))

if __name__=='__main__': main()
