from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def _sha(payload: dict) -> str:
    return hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()


def main() -> None:
    p=argparse.ArgumentParser(); p.add_argument('--target',required=True); p.add_argument('--input-root',required=True); p.add_argument('--output',required=True); a=p.parse_args()
    target=json.loads(Path(a.target).read_text(encoding='utf-8')); raw=Path(a.input_root); par=target['parameters']; tol=float(par['sign_tolerance']); minimum=float(par['minimum_abs_sampled_update']); fact_index=int(target['realized_objective_fact']['fact_index'])
    assessed=[]
    for seed in target['development_seeds']:
        r=json.loads((raw/f'seed_{seed}.json').read_text(encoding='utf-8')); digest=r.pop('record_sha256')
        if _sha(r)!=digest: raise ValueError(f'record SHA mismatch {seed}')
        if r['target_sha256']!=target['canonical_sha256'] or int(r['seed'])!=int(seed): raise ValueError('record identity mismatch')
        arms=r['arms']; action=int(r['sampled_action']); other=1-action
        def delta(name): return [float(x) for x in arms[name]['state_audit']['node_learned_bias_delta']]
        pos=delta('positive-error'); neg=delta('negative-error')
        expected_error={'positive-error':1.0,'negative-error':-1.0,'zero-error':0.0,'error-ingress-cut':1.0,'feedback-port-cut':1.0,'stale-error':1.0}
        def only_error(name):
            vals=[float(x) for x in arms[name]['first_settlement']['error_values']]; return [(i,v) for i,v in enumerate(vals) if abs(v)>tol]
        exact_error=(
            only_error('positive-error')==[(fact_index,1.0)]
            and only_error('negative-error')==[(fact_index,-1.0)]
            and only_error('zero-error')==[]
            and all(abs(float(arms[n]['first_settlement']['error_values'][fact_index])-expected_error[n])<=tol for n in target['arms'])
        )
        null_names=('zero-error','error-ingress-cut','feedback-port-cut','stale-error')
        no_raw_paths=all(int(arms[n]['state_audit']['raw_fact_feedback_path_count'])==0 for n in target['arms'])
        prediction_isolated=all(int(arms[n]['state_audit']['node_output_port'][9])==-1 and float(arms[n]['state_audit']['node_modulation_gate'][9])==0.0 and int(arms[n]['state_audit']['node_feedback_port'][9])==-1 for n in target['arms'])
        nonpolicy_zero=all(all(float(x)==0.0 for x in delta(n)[8:]) and all(float(x)==0.0 for x in arms[n]['state_audit']['edge_learned_forward_gate_delta']) for n in target['arms'])
        selected=(all(int(arms[n]['state_audit']['selected_prediction_error_rows'])==1 for n in ('positive-error','negative-error','zero-error','feedback-port-cut')) and int(arms['error-ingress-cut']['state_audit']['selected_prediction_error_rows'])==0 and int(arms['stale-error']['state_audit']['selected_prediction_error_rows'])==0)
        stale_identity=(int(arms['stale-error']['state_audit']['prediction_error_event_id'])==int(arms['stale-error']['first_settlement']['event_id']) and int(arms['stale-error']['latest_feedback_event_id'])==int(arms['stale-error']['first_settlement']['event_id'])+1)
        gates={
            'positive_direction': pos[action]>=minimum and pos[other]<=-minimum,
            'negative_direction': neg[action]<=-minimum and neg[other]>=minimum,
            'opposite_updates': all(abs(pos[i]+neg[i])<=tol for i in range(8)),
            'null_controls_exact_zero': all(all(float(x)==0.0 for x in delta(n)[:8]) for n in null_names),
            'error_identity_and_selection': bool(exact_error and selected and stale_identity),
            'no_raw_fact_feedback_path': no_raw_paths,
            'prediction_owner_action_isolated': prediction_isolated,
            'nonpolicy_acquired_writes_zero': nonpolicy_zero,
            'decision_action_potentials_identical': all(arms[n]['decision_action_potentials']==arms['positive-error']['decision_action_potentials'] for n in target['arms']),
        }
        assessed.append({'seed':int(seed),'sampled_action':action,'gates':gates,'supported':all(gates.values())})
    report={'schema':'se-subject-vm-pred-error-i0-independent-assessment-v1','target_sha256':target['canonical_sha256'],'record_count':len(assessed),'supported_seeds':sum(x['supported'] for x in assessed),'all_gates':all(x['supported'] for x in assessed),'failed_seeds':[x['seed'] for x in assessed if not x['supported']],'assessed':assessed}; report['assessment_sha256']=_sha(report)
    Path(a.output).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8'); print(json.dumps({'status':'OK','supported_seeds':report['supported_seeds'],'all_gates':report['all_gates'],'assessment_sha256':report['assessment_sha256']}))

if __name__=='__main__': main()
