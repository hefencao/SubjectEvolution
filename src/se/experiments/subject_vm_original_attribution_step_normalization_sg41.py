"""SG-41 feedback-count stochastic step normalization component.

Directly follows SG-39/40 under ATTR-01.  The physical robbery benchmark,
ThoughtEvent routing, controlled raw material-loss fact, eligibility and
plasticity formula remain unchanged.  Only the global plasticity step scale is
multiplied by a role-neutral function of the number of delayed feedback events
already encountered by this responder.

No stage, Action, loss sign, ThoughtEvent identity or causal truth is consulted.
This is a study-only component, not a production runtime capability.
"""
from __future__ import annotations

from dataclasses import replace
import json
import math
from pathlib import Path
from typing import Any, Callable

import numpy as np

from . import subject_vm_original_thought_attribution_sg38 as sg38
from .subject_vm_original_attribution_experience_sg39 import ExperienceParameters
from .subject_vm_controlled_value_temporal_attribution_sg30 import Parameters as SG30Parameters
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

RECORD_SCHEMA="se-subject-vm-original-attribution-step-normalization-sg41-record-v1"
DEVELOPMENT_SCHEMA="se-subject-vm-original-attribution-step-normalization-sg41-development-v1"
DEVELOPMENT_SEEDS=(41001,41002)
TRAINING_EPISODES=192
SCHEMES=("fixed-step","inverse-sqrt-feedback-count","inverse-feedback-count")


def _factor(scheme:str,count:int)->float:
    if count <= 0: raise ValueError("feedback count must be positive")
    if scheme == "fixed-step": return 1.0
    if scheme == "inverse-sqrt-feedback-count": return float(1.0/math.sqrt(count))
    if scheme == "inverse-feedback-count": return float(1.0/count)
    raise ValueError(f"unknown SG-41 scheme {scheme!r}")


def _params(seed:int,episodes:int=TRAINING_EPISODES)->ExperienceParameters:
    p=ExperienceParameters(seeds=(int(seed),),training_episodes=int(episodes));p.validate();return p


def _feedback_step_factory(*,scheme:str,trace:list[dict[str,float]])->Callable[...,dict[str,Any]]:
    counter=0
    original=sg38._feedback_step
    def _step(sim,*,responder:int,arm:str,p):
        nonlocal counter
        counter += 1
        factor=_factor(scheme,counter)
        storage=sim.subject_vm.storage; assert storage is not None
        original_cfg=storage.cfg
        base=float(original_cfg.feedback_plasticity.step_scale)
        storage.cfg=replace(original_cfg,feedback_plasticity=replace(original_cfg.feedback_plasticity,step_scale=base*factor))
        try:
            result=original(sim,responder=responder,arm=arm,p=p)
        finally:
            storage.cfg=original_cfg
        trace.append({"feedback_count":float(counter),"factor":float(factor),"base_step_scale":base,"effective_step_scale":float(base*factor),"modulation":float(result["modulation"]),"applied_l1_delta":float(result["applied_l1_delta"])})
        return result
    return _step


def run_record(*,seed:int,world:str,recoding:str,scheme:str,runtime_dir:Path,episodes:int=TRAINING_EPISODES)->dict[str,Any]:
    if scheme not in SCHEMES: raise ValueError(scheme)
    p=_params(seed,episodes)
    trace=[]
    original=sg38._feedback_step
    try:
        if scheme != "fixed-step": sg38._feedback_step=_feedback_step_factory(scheme=scheme,trace=trace)
        record=sg38._run_record(seed=int(seed),world=world,recoding=recoding,arm="intact",runtime_dir=runtime_dir,p=p)
    finally:
        sg38._feedback_step=original
    if scheme == "fixed-step":
        trace=[{"feedback_count":float(i),"factor":1.0,"base_step_scale":float(SG30Parameters().plasticity_step_scale),"effective_step_scale":float(SG30Parameters().plasticity_step_scale),"modulation":float(ep["feedback"]["modulation"]),"applied_l1_delta":float(ep["feedback"]["applied_l1_delta"])} for i,ep in enumerate(record["episodes"],1)]
    return {
        "schema":RECORD_SCHEMA,"seed":int(seed),"world":world,"recoding":recoding,"scheme":scheme,"training_episodes":int(episodes),
        "sg38_record":record,"step_trace":trace,
        "metrics":{
            "causal_physical_gain":float(record["causal_contained_gain"]),"noncausal_physical_gain":float(record["noncausal_contained_gain"]),
            "attribution_margin":float(record["attribution_margin"]),"causal_edge_alignment":float(record["causal_edge_alignment"]),"noncausal_edge_alignment":float(record["noncausal_edge_alignment"]),
            "pre_delayed_write_exact":bool(record["pre_delayed_write_exact"]),
        },
        "component_boundary":{"physical_world_changed":False,"feedback_value_changed":False,"eligibility_changed":False,"causal_identity_observed":False,"action_observed":False,"loss_sign_observed":False,"only_feedback_count_observed":True,"production_capability_qualified":False},
    }


def _key(seed:int,world:str,recoding:str,scheme:str)->str:
    return f"{seed}__{world}__{recoding}__{scheme}"


def assemble_development(*,record_dir:Path,output:Path)->dict[str,Any]:
    records={}
    for seed in DEVELOPMENT_SEEDS:
      for world in sg38.WORLDS:
       for rec in sg38.RECODINGS:
        for scheme in SCHEMES:
         key=_key(seed,world,rec,scheme);d=json.loads((record_dir/f"{key}.json").read_text(encoding="utf-8"))
         if (d.get("schema"),d.get("seed"),d.get("world"),d.get("recoding"),d.get("scheme")) != (RECORD_SCHEMA,seed,world,rec,scheme): raise ValueError(key)
         records[key]=d
    summaries=[]
    for scheme in SCHEMES:
        rows=[d for d in records.values() if d["scheme"]==scheme];ms=[d["metrics"] for d in rows]
        summaries.append({"scheme":scheme,"combination_count":len(rows),
          "mean_absolute_noncausal_edge_alignment":float(np.mean([abs(m["noncausal_edge_alignment"]) for m in ms])),
          "mean_absolute_noncausal_physical_gain":float(np.mean([abs(m["noncausal_physical_gain"]) for m in ms])),
          "mean_causal_edge_alignment":float(np.mean([m["causal_edge_alignment"] for m in ms])),
          "mean_causal_physical_gain":float(np.mean([m["causal_physical_gain"] for m in ms])),
          "causal_gain_floor_pass_count":sum(m["causal_physical_gain"]>=.20 for m in ms),"causal_edge_floor_pass_count":sum(m["causal_edge_alignment"]>=.25 for m in ms),
          "noncausal_gain_bound_pass_count":sum(abs(m["noncausal_physical_gain"])<=.20 for m in ms),"attribution_margin_pass_count":sum(m["attribution_margin"]>=.15 for m in ms),"pre_delayed_write_exact_count":sum(m["pre_delayed_write_exact"] for m in ms),
          "final_step_factor":float(rows[0]["step_trace"][-1]["factor"]),"sum_step_factors":float(sum(x["factor"] for x in rows[0]["step_trace"])),"sum_squared_step_factors":float(sum(x["factor"]**2 for x in rows[0]["step_trace"])),
        })
    by={r["scheme"]:r for r in summaries};fixed=by["fixed-step"]
    contrasts={}
    for scheme in SCHEMES[1:]:
        r=by[scheme]; contrasts[scheme]={
          "mean_abs_noncausal_edge_change":r["mean_absolute_noncausal_edge_alignment"]-fixed["mean_absolute_noncausal_edge_alignment"],
          "mean_abs_noncausal_gain_change":r["mean_absolute_noncausal_physical_gain"]-fixed["mean_absolute_noncausal_physical_gain"],
          "mean_causal_edge_change":r["mean_causal_edge_alignment"]-fixed["mean_causal_edge_alignment"],
          "mean_causal_gain_change":r["mean_causal_physical_gain"]-fixed["mean_causal_physical_gain"],
          "noncausal_bound_pass_change":r["noncausal_gain_bound_pass_count"]-fixed["noncausal_gain_bound_pass_count"],
          "margin_pass_change":r["attribution_margin_pass_count"]-fixed["attribution_margin_pass_count"],
        }
    report={"schema":DEVELOPMENT_SCHEMA,"status":"DEVELOPMENT-COMPLETE-NO-FORMAL-CLAIM","seeds":list(DEVELOPMENT_SEEDS),"training_episodes":TRAINING_EPISODES,"worlds":list(sg38.WORLDS),"recodings":list(sg38.RECODINGS),"schemes":list(SCHEMES),"record_count":len(records),"summaries":summaries,"normalized_minus_fixed":contrasts,"claim_boundary":{"formal_qualification":False,"production_step_normalization_qualified":False,"only_scientific_delta":"feedback plasticity step scale multiplied by a function of feedback count only"},"study_sha256":_canonical_sha256({k:records[k] for k in sorted(records)})}
    _write_json(output,report);return report
