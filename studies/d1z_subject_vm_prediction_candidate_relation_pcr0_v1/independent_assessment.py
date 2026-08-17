"""Independent raw-only PRED-CR0 assessor; imports no experiment implementation."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path

def _sha(payload: dict) -> str:
    return hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def _graph_sign(seed:int)->float: return 1.0 if int(seed)%2 else -1.0

def main()->None:
    p=argparse.ArgumentParser(); p.add_argument('--target',required=True); p.add_argument('--input-root',required=True); p.add_argument('--output',required=True); a=p.parse_args()
    target=json.loads(Path(a.target).read_text(encoding='utf-8')); canonical=str(target.get('canonical_sha256','')); body={k:v for k,v in target.items() if k!='canonical_sha256'}
    if _sha(body)!=canonical: raise ValueError('PRED-CR0 independent target SHA mismatch')
    prm=target['parameters']; assessed=[]; raw=Path(a.input_root)
    for seed in target['development_seeds']:
        r=json.loads((raw/f'seed_{seed}.json').read_text(encoding='utf-8')); digest=r.pop('record_sha256')
        if _sha(r)!=digest: raise ValueError(f'PRED-CR0 record SHA mismatch {seed}')
        r['record_sha256']=digest
        if r['target_sha256']!=canonical or int(r['seed'])!=int(seed): raise ValueError('PRED-CR0 record identity mismatch')
        up=r['upstream']; left,right=[float(x) for x in up['interpretation'][:2]]; rel=r['relation']; sign=_graph_sign(int(seed)); intact=float(rel['intact']['relation'])
        context=[float(x) for x in r['heldout_context']]; fact_index=int(target['upstream_target_fact_index'])
        # Upstream controlled interpretation is sign_ci0*(0.5*x2+candidate_resource0).
        sign_ci0=_graph_sign(int(seed)); expected_up=[sign_ci0*(0.5*context[1]+float(up['candidate_values'][i][fact_index])) for i in (0,1)]
        perm=[float(x) for x in up['permuted_interpretation'][:2]]
        snapshots=all(item['live_before']==item['live_after'] for item in rel.values())
        action_zero=all(all(float(x)==0.0 for x in item['action_potentials']) for item in rel.values()) and all(float(x)==0.0 for x in up['action_potentials']+up['permuted_action_potentials'])
        gates={
          'upstream_interpretation_supported':max(abs(left-expected_up[0]),abs(right-expected_up[1]))<=float(prm['upstream_interpretation_abs_error_max']),
          'relation_matches_graph':abs(intact-sign*(left-right))<=float(prm['relation_abs_error_max']),
          'pair_order_antisymmetry':abs(float(rel['pair_swapped']['relation'])+intact)<=float(prm['antisymmetry_abs_error_max']),
          'graph_sign_intervention':abs(float(rel['graph_sign_flipped']['relation'])+intact)<=float(prm['antisymmetry_abs_error_max']),
          'fact_swap_antisymmetry':abs(float(rel['fact_swapped']['relation'])+intact)<=float(prm['antisymmetry_abs_error_max']),
          'common_mode_invariance':abs(float(rel['common_shift']['relation'])-intact)<=float(prm['common_mode_abs_diff_max']),
          'left_edge_cut':abs(float(rel['left_cut']['relation'])-sign*(0.0-right))<=float(prm['cut_abs_error_max']),
          'right_edge_cut':abs(float(rel['right_cut']['relation'])-sign*left)<=float(prm['cut_abs_error_max']),
          'relation_readout_cut':abs(float(rel['readout_cut']['relation']))<=float(prm['cut_abs_error_max']),
          'carrier_node_slot_invariance':abs(float(rel['carrier_slot_permuted']['relation'])-intact)<=float(prm['relation_abs_error_max']),
          'physical_action_slot_invariance':max(abs(perm[i]-[left,right][i]) for i in (0,1))<=1e-6 and abs(float(rel['physical_action_slot_permuted']['relation'])-intact)<=float(prm['relation_abs_error_max']),
          'live_state_exact':snapshots,
          'action_isolated':action_zero,
          'heldout_zero_direct_samples':int(r['heldout_direct_outcome_samples'])==0,
        }
        gates={k:bool(v) for k,v in gates.items()}; assessed.append({'seed':int(seed),'gates':gates,'supported':all(gates.values()),'relation':intact,'expected_relation':sign*(left-right)})
    report={'schema':'se-subject-vm-pred-cr0-independent-assessment-v1','target_sha256':canonical,'record_count':len(assessed),'supported_seeds':sum(x['supported'] for x in assessed),'all_gates':all(x['supported'] for x in assessed),'failed_seeds':[x['seed'] for x in assessed if not x['supported']],'assessed':assessed}
    report['assessment_sha256']=_sha(report); Path(a.output).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':'OK','supported_seeds':report['supported_seeds'],'all_gates':report['all_gates'],'assessment_sha256':report['assessment_sha256']},ensure_ascii=False))
if __name__=='__main__': main()
