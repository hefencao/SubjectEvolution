from __future__ import annotations
import argparse, importlib.util, json, sys
from pathlib import Path
import numpy as np
from se.experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json

HERE=Path(__file__).resolve().parent
SPEC=importlib.util.spec_from_file_location('pred_goal_pc1_contract',HERE/'contract.py')
if SPEC is None or SPEC.loader is None: raise RuntimeError('cannot load contract')
contract=importlib.util.module_from_spec(SPEC); sys.modules[SPEC.name]=contract; SPEC.loader.exec_module(contract)


def independent_assess(record: dict) -> dict:
    p=contract.Parameters(); gates={}
    for rec in contract.RECODINGS:
        by=record['recodings'][rec]
        process=by['process-credit']['evaluation']; terminal=by['terminal-only']['evaluation']; shuffled=by['shuffled-process']['evaluation']; cut=by['process-cut']['evaluation']
        gates[f'{rec}|process_deferred_request']=float(process['deferred_request_rate'])==1.0
        gates[f'{rec}|process_reactive_stop']=float(process['reactive_request_rate'])==0.0
        gates[f'{rec}|process_deferred_prediction']=float(process['deferred_mae'])<=p.deferred_mae_ceiling
        gates[f'{rec}|process_reactive_prediction']=float(process['reactive_mae'])<=p.reactive_mae_ceiling
        gates[f'{rec}|goal_memory_necessary']=float(process['deferred_cut_mae'])>=p.deferred_cut_mae_floor
        gates[f'{rec}|goal_reentry_useful']=float(process['deferred_goal_reentry_gain'])>=p.goal_reentry_gain_floor
        gates[f'{rec}|goal_selected_not_distractor']=(float(process['deferred_exact_goal_selection_rate'])==1.0 and float(process['deferred_forced_exact_goal_selection_rate'])==1.0)
        gates[f'{rec}|goal_route_reciprocal']=float(process['goal_route_margin'])>=p.goal_route_margin_floor
        gates[f'{rec}|request_route_learned']=float(process['request_context_learned_delta'])>=p.request_route_delta_floor
        gates[f'{rec}|process_request_credit_advantage']=(float(process['request_context_learned_delta'])-abs(float(terminal['request_context_learned_delta']))>=p.terminal_request_advantage_floor)
        gates[f'{rec}|shuffled_not_equivalent']=(float(shuffled['deferred_mae'])>=p.control_deferred_mae_floor and float(shuffled['reactive_request_rate'])>0.0)
        gates[f'{rec}|cut_not_equivalent']=(float(cut['deferred_mae'])>=p.control_deferred_mae_floor and float(cut['reactive_request_rate'])>0.0)
    a=np.asarray(record['recodings']['basis-a']['process-credit']['evaluation']['learned_edge_delta'],dtype=np.float64)
    b=np.asarray(record['recodings']['basis-b']['process-credit']['evaluation']['learned_edge_delta'],dtype=np.float64)
    gates['reciprocal_goal_route_swaps']=bool(a[0]>a[1] and b[1]>b[0])
    supported=all(gates.values())
    return {'gates':gates,'status':'SUPPORTED' if supported else 'NOT_SUPPORTED'}


def main()->None:
    ap=argparse.ArgumentParser(); ap.add_argument('--project',default='.'); ap.add_argument('--target',required=True); ap.add_argument('--raw-root',required=True); ap.add_argument('--output',required=True); a=ap.parse_args()
    project=Path(a.project).resolve(); target=Path(a.target); target=target if target.is_absolute() else project/target; raw=Path(a.raw_root); out=Path(a.output); verified=contract.verify_target(project=project,target=target)
    statuses={}; digests={}; gates={}
    for seed in contract.DEVELOPMENT_SEEDS:
        record=json.loads((raw/f'seed_{seed}.json').read_text(encoding='utf-8')); digest=record.pop('record_sha256')
        if _canonical_sha256(record)!=digest: raise ValueError(f'raw digest mismatch {seed}')
        if record['target_sha256']!=verified['target_sha256']: raise ValueError(f'target mismatch {seed}')
        result=independent_assess(record); statuses[str(seed)]=result['status']; digests[str(seed)]=digest; gates[str(seed)]=result['gates']
    doc={'schema':'se-subject-vm-pred-goal-pc1-independent-assessment-v1','stage':contract.STAGE,'target_sha256':verified['target_sha256'],'source_count':len(contract.DEVELOPMENT_SEEDS),'supported_source_count':sum(v=='SUPPORTED' for v in statuses.values()),'all_gates':all(v=='SUPPORTED' for v in statuses.values()),'statuses':statuses,'record_sha256':digests,'independent_gates':gates}
    _write_json(out,doc); print(json.dumps(doc,ensure_ascii=False))
if __name__=='__main__': main()
