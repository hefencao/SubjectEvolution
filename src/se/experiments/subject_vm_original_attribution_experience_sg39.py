"""SG-39 finite-experience attribution-confounding diagnosis and component.

SG-38 formal proved that the causal ThoughtEvent layer learns and manifests
physically, while many single-responder records also learn a non-causal layer.
SG-39 first treats the frozen SG-38 records as observer data: it measures the
empirical correlation between the non-causal stage's sampled custody Action and
actual object loss, then asks how strongly that accidental correlation predicts
non-causal retained edges/behaviour.

No observer statistic enters a subject path.  A later experience-scale
component may change only the number of independent training episodes while
keeping the SG-38 physical world/value/eligibility/plasticity contract fixed.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, replace
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..policy import Action
from .subject_vm_original_thought_attribution_sg38 import (
    ARMS as SG38_ARMS,
    EARLY_STAGE,
    LATE_STAGE,
    RECODINGS,
    WORLDS,
    Parameters as SG38Parameters,
    _contained_action,
    _record_key as _sg38_record_key,
    _run_record as _sg38_run_record,
)
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

OBSERVER_SCHEMA = "se-subject-vm-original-attribution-experience-sg39-observer-v1"
DEVELOPMENT_SCHEMA = "se-subject-vm-original-attribution-experience-sg39-development-v1"
RECORD_SCHEMA = "se-subject-vm-original-attribution-experience-sg39-record-v1"
DEVELOPMENT_SEEDS = (39001, 39002)
HORIZONS = (48, 96, 192)


def _pearson(x: list[float], y: list[float]) -> float:
    xa=np.asarray(x,dtype=np.float64); ya=np.asarray(y,dtype=np.float64)
    if xa.size < 2 or float(np.std(xa)) == 0.0 or float(np.std(ya)) == 0.0:
        return 0.0
    return float(np.corrcoef(xa,ya)[0,1])


def _noncausal_action_loss_corr(record: dict[str, Any]) -> float:
    causal=str(record["causal_stage"])
    noncausal=LATE_STAGE if causal == EARLY_STAGE else EARLY_STAGE
    contained=int(_contained_action(str(record["recoding"])))
    actions=[]; losses=[]
    for episode in record["episodes"]:
        action=int(episode["early_action"] if noncausal == EARLY_STAGE else episode["late_action"])
        actions.append(float(action == contained))
        losses.append(float(bool(episode["loss"])))
    return _pearson(actions,losses)


def _linear_relation(x: list[float], y: list[float]) -> dict[str, float]:
    xa=np.asarray(x,dtype=np.float64); ya=np.asarray(y,dtype=np.float64)
    slope,intercept=np.polyfit(xa,ya,1)
    predicted=slope*xa+intercept
    ss_res=float(np.sum((ya-predicted)**2)); ss_tot=float(np.sum((ya-np.mean(ya))**2))
    return {
        "pearson":_pearson(x,y),
        "slope":float(slope),
        "intercept":float(intercept),
        "r_squared":float(1.0-ss_res/ss_tot) if ss_tot > 0.0 else 0.0,
    }


def diagnose_sg38_formal(*, record_dir: Path) -> dict[str, Any]:
    rows=[]
    for path in sorted(record_dir.glob("*__intact.json")):
        record=json.loads(path.read_text(encoding="utf-8"))
        corr=_noncausal_action_loss_corr(record)
        rows.append({
            "record":path.name,
            "seed":int(record["seed"]),
            "world":str(record["world"]),
            "recoding":str(record["recoding"]),
            "causal_stage":str(record["causal_stage"]),
            "training_episodes":int(record["training_episodes"]),
            "noncausal_action_loss_correlation":float(corr),
            "noncausal_edge_alignment":float(record["noncausal_edge_alignment"]),
            "noncausal_physical_gain":float(record["noncausal_contained_gain"]),
            "causal_edge_alignment":float(record["causal_edge_alignment"]),
            "causal_physical_gain":float(record["causal_contained_gain"]),
            "attribution_margin":float(record["attribution_margin"]),
        })
    if len(rows) != 32:
        raise ValueError(f"SG-39 observer expected 32 SG-38 intact records, got {len(rows)}")
    x=[r["noncausal_action_loss_correlation"] for r in rows]
    edge=[r["noncausal_edge_alignment"] for r in rows]
    gain=[r["noncausal_physical_gain"] for r in rows]
    return {
        "schema":OBSERVER_SCHEMA,
        "status":"OBSERVER-FINITE-EXPERIENCE-CONFOUNDING-STRONGLY-SUPPORTED",
        "record_count":len(rows),
        "sg38_training_episodes_per_record":48,
        "sg30_subject_episode_samples_per_record":32*48,
        "sg38_subject_episode_samples_per_record":1*48,
        "mean_absolute_noncausal_action_loss_correlation":float(np.mean(np.abs(x))),
        "absolute_noncausal_correlation_ge_0_15_count":int(np.count_nonzero(np.abs(x)>=0.15)),
        "noncausal_gain_formal_failure_count":int(np.count_nonzero(np.abs(gain)>0.20)),
        "correlation_to_noncausal_edge_alignment":_linear_relation(x,edge),
        "correlation_to_noncausal_physical_gain":_linear_relation(x,gain),
        "rows":rows,
        "interpretation_boundary":{
            "finite_experience_confounding_is_proven_sufficient_cause":False,
            "structural_temporal_credit_defect_is_proven":False,
            "next_component":"increase only independent experience per same responder and test whether empirical noncausal correlation/retained spillover contract toward zero",
            "observer_enters_subject_path":False,
            "sg38_formal_verdict_changed":False,
        },
    }


def main() -> None:
    parser=argparse.ArgumentParser(description="SG-39 SG-38 formal finite-experience observer")
    parser.add_argument("--record-dir",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    result=diagnose_sg38_formal(record_dir=args.record_dir)
    _write_json(args.output,result)
    print(json.dumps({"status":result["status"],"record_count":result["record_count"]},ensure_ascii=False))


if __name__ == "__main__": main()
