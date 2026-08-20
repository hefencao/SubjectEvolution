from __future__ import annotations
import argparse, json
from pathlib import Path
import numpy as np
from se.experiments.subject_vm_process_credit_pc0 import DEVELOPMENT_SEEDS, Parameters, RECODINGS, verify_target
from se.experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json

ARMS = ("process-credit", "terminal-only", "shuffled-process", "process-cut")


def independent_assess(record: dict, p: Parameters = Parameters()) -> dict:
    p.validate()
    gates: dict[str, bool] = {}
    for recoding in RECODINGS:
        by = record["recodings"][recoding]
        process = np.asarray(by["process-credit"]["learned_edge_delta"], dtype=np.float64)
        terminal = np.asarray(by["terminal-only"]["learned_edge_delta"], dtype=np.float64)
        shuffled = np.asarray(by["shuffled-process"]["learned_edge_delta"], dtype=np.float64)
        cut = np.asarray(by["process-cut"]["learned_edge_delta"], dtype=np.float64)
        expected = np.asarray([1.0, -1.0] if recoding == "request-positive" else [-1.0, 1.0])
        process_margin = float(expected[0] * (process[0] - process[1]))
        shuffled_margin = float(expected[0] * (shuffled[0] - shuffled[1]))
        gates[f"{recoding}|process_direction"] = bool(np.all(expected * process > 0.0))
        gates[f"{recoding}|process_margin"] = process_margin >= p.minimum_process_margin
        gates[f"{recoding}|shuffled_wrong_direction"] = bool(np.all(expected * shuffled < 0.0) and shuffled_margin <= -p.minimum_wrong_margin)
        gates[f"{recoding}|terminal_identity_ambiguous"] = bool(abs(float(terminal[0] - terminal[1])) <= p.equality_tolerance)
        gates[f"{recoding}|process_cut_zero"] = bool(np.all(np.abs(cut) <= p.equality_tolerance))
        gates[f"{recoding}|unrelated_zero"] = bool(all(
            float(by[arm]["unrelated_edge_delta_l1"]) == 0.0 and float(by[arm]["node_learned_delta_l1"]) == 0.0
            for arm in ARMS
        ))
    a = np.asarray(record["recodings"]["request-positive"]["process-credit"]["learned_edge_delta"], dtype=np.float64)
    b = np.asarray(record["recodings"]["prediction-positive"]["process-credit"]["learned_edge_delta"], dtype=np.float64)
    gates["reciprocal_process_direction"] = bool(a[0] > 0 > a[1] and b[1] > 0 > b[0])
    supported = bool(all(gates.values()))
    return {"gates": gates, "supported": supported, "status": "SUPPORTED" if supported else "NOT_SUPPORTED"}


def main() -> None:
    ap=argparse.ArgumentParser(); ap.add_argument('--project',default='.'); ap.add_argument('--target',required=True); ap.add_argument('--raw-root',required=True); ap.add_argument('--output',required=True); a=ap.parse_args()
    project=Path(a.project).resolve(); target=Path(a.target); target=target if target.is_absolute() else project/target; raw=Path(a.raw_root); out=Path(a.output); verified=verify_target(project=project,target=target)
    statuses={}; digests={}; gates={}
    for seed in DEVELOPMENT_SEEDS:
        r=json.loads((raw/f'seed_{seed}.json').read_text()); digest=r.pop('record_sha256')
        if _canonical_sha256(r)!=digest: raise ValueError(f'raw digest mismatch {seed}')
        if r['target_sha256']!=verified['target_sha256']: raise ValueError('target mismatch')
        assessment=independent_assess(r, Parameters())
        statuses[str(seed)]=assessment['status']; digests[str(seed)]=digest; gates[str(seed)]=assessment['gates']
    doc={'schema':'se-subject-vm-pred-pc0-independent-assessment-v1','stage':'PRED-PC0','target_sha256':verified['target_sha256'],'source_count':len(DEVELOPMENT_SEEDS),'supported_source_count':sum(v=='SUPPORTED' for v in statuses.values()),'all_gates':all(v=='SUPPORTED' for v in statuses.values()),'statuses':statuses,'record_sha256':digests,'independent_gates':gates}
    _write_json(out,doc); print(json.dumps(doc,ensure_ascii=False))
if __name__=='__main__': main()
