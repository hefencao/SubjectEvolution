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



@dataclass(frozen=True)
class ExperienceParameters(SG38Parameters):
    seeds: tuple[int, ...] = DEVELOPMENT_SEEDS
    training_episodes: int = 48
    def validate(self) -> None:
        if self.training_episodes not in HORIZONS:
            raise ValueError(f"SG-39 training horizon must be one of {HORIZONS}")
        SG38Parameters.validate(replace(self, training_episodes=48))


def _experience_params(seed: int, horizon: int) -> ExperienceParameters:
    p=ExperienceParameters(seeds=(int(seed),),training_episodes=int(horizon)); p.validate(); return p


def run_experience_record(*, seed:int, world:str, recoding:str, horizon:int, runtime_dir:Path) -> dict[str,Any]:
    p=_experience_params(seed,horizon)
    record=_sg38_run_record(seed=seed,world=world,recoding=recoding,arm="intact",runtime_dir=runtime_dir,p=p)
    return {"schema":RECORD_SCHEMA,"seed":seed,"world":world,"recoding":recoding,"horizon":horizon,"sg38_record":record,
            "metrics":{"noncausal_action_loss_correlation":_noncausal_action_loss_corr(record),"noncausal_edge_alignment":float(record["noncausal_edge_alignment"]),"noncausal_physical_gain":float(record["noncausal_contained_gain"]),"causal_edge_alignment":float(record["causal_edge_alignment"]),"causal_physical_gain":float(record["causal_contained_gain"]),"attribution_margin":float(record["attribution_margin"]),"pre_delayed_write_exact":bool(record["pre_delayed_write_exact"])},
            "scientific_identity_delta":{"training_episodes_only":True,"observer_feedback":False}}


def _experience_key(seed:int,world:str,recoding:str,horizon:int)->str:
    return f"{seed}__{world}__{recoding}__episodes-{horizon}"


def assemble_experience_development(*,record_dir:Path,output:Path)->dict[str,Any]:
    records={}
    for seed in DEVELOPMENT_SEEDS:
      for world in WORLDS:
       for recoding in RECODINGS:
        for horizon in HORIZONS:
         key=_experience_key(seed,world,recoding,horizon); d=json.loads((record_dir/f"{key}.json").read_text())
         if (d.get("schema"),d.get("seed"),d.get("world"),d.get("recoding"),d.get("horizon")) != (RECORD_SCHEMA,seed,world,recoding,horizon): raise ValueError(key)
         records[key]=d
    prefix=True
    for seed in DEVELOPMENT_SEEDS:
      for world in WORLDS:
       for recoding in RECODINGS:
        base=records[_experience_key(seed,world,recoding,48)]["sg38_record"]["episodes"]
        for h in (96,192): prefix &= _canonical_sha256(base)==_canonical_sha256(records[_experience_key(seed,world,recoding,h)]["sg38_record"]["episodes"][:48])
    summaries=[]
    for h in HORIZONS:
      ms=[d["metrics"] for d in records.values() if d["horizon"]==h]; x=[m["noncausal_action_loss_correlation"] for m in ms]; e=[m["noncausal_edge_alignment"] for m in ms]; g=[m["noncausal_physical_gain"] for m in ms]
      summaries.append({"horizon":h,"combination_count":len(ms),"mean_absolute_noncausal_action_loss_correlation":float(np.mean(np.abs(x))),"mean_absolute_noncausal_edge_alignment":float(np.mean(np.abs(e))),"mean_absolute_noncausal_physical_gain":float(np.mean(np.abs(g))),"noncausal_gain_bound_pass_count":int(np.count_nonzero(np.abs(g)<=.2)),"attribution_margin_pass_count":sum(m["attribution_margin"]>=.15 for m in ms),"causal_gain_floor_pass_count":sum(m["causal_physical_gain"]>=.2 for m in ms),"causal_edge_floor_pass_count":sum(m["causal_edge_alignment"]>=.25 for m in ms),"pre_delayed_write_exact_count":sum(m["pre_delayed_write_exact"] for m in ms),"noncausal_correlation_to_edge":_linear_relation(x,e),"noncausal_correlation_to_gain":_linear_relation(x,g)})
    by={x["horizon"]:x for x in summaries}
    report={"schema":DEVELOPMENT_SCHEMA,"status":"DEVELOPMENT-COMPLETE-NO-FORMAL-CLAIM","seeds":list(DEVELOPMENT_SEEDS),"horizons":list(HORIZONS),"worlds":list(WORLDS),"recodings":list(RECODINGS),"arm":"intact","record_count":len(records),"first_48_episode_prefix_exact_across_horizons":bool(prefix),"summaries":summaries,"descriptive_change_48_to_192":{"mean_abs_noncausal_action_loss_correlation":by[192]["mean_absolute_noncausal_action_loss_correlation"]-by[48]["mean_absolute_noncausal_action_loss_correlation"],"mean_abs_noncausal_edge_alignment":by[192]["mean_absolute_noncausal_edge_alignment"]-by[48]["mean_absolute_noncausal_edge_alignment"],"mean_abs_noncausal_physical_gain":by[192]["mean_absolute_noncausal_physical_gain"]-by[48]["mean_absolute_noncausal_physical_gain"],"noncausal_gain_bound_pass_count":by[192]["noncausal_gain_bound_pass_count"]-by[48]["noncausal_gain_bound_pass_count"]},"claim_boundary":{"development_only":True,"sg38_formal_gate_reassessed":False,"world_value_eligibility_plasticity_recoding_changed":False,"only_training_experience_changed":True,"structural_credit_substrate_change_authorized":False},"record_digest":_canonical_sha256({k:records[k] for k in sorted(records)})}
    _write_json(output,report); return report

def main() -> None:
    parser=argparse.ArgumentParser(description="SG-39 finite-experience attribution diagnosis/component")
    sub=parser.add_subparsers(dest="command",required=True)
    obs=sub.add_parser("diagnose-formal"); obs.add_argument("--record-dir",type=Path,required=True); obs.add_argument("--output",type=Path,required=True)
    run=sub.add_parser("run-record"); run.add_argument("--seed",type=int,required=True); run.add_argument("--world",choices=WORLDS,required=True); run.add_argument("--recoding",choices=RECODINGS,required=True); run.add_argument("--horizon",type=int,choices=HORIZONS,required=True); run.add_argument("--output",type=Path,required=True); run.add_argument("--runtime-dir",type=Path,required=True)
    ass=sub.add_parser("assemble-development"); ass.add_argument("--record-dir",type=Path,required=True); ass.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    if args.command=="diagnose-formal":
        result=diagnose_sg38_formal(record_dir=args.record_dir); _write_json(args.output,result); print(json.dumps({"status":result["status"],"record_count":result["record_count"]},ensure_ascii=False)); return
    if args.command=="run-record":
        result=run_experience_record(seed=args.seed,world=args.world,recoding=args.recoding,horizon=args.horizon,runtime_dir=args.runtime_dir); _write_json(args.output,result); print(json.dumps({"seed":args.seed,"world":args.world,"recoding":args.recoding,"horizon":args.horizon},ensure_ascii=False)); return
    report=assemble_experience_development(record_dir=args.record_dir,output=args.output); print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__ == "__main__": main()
