"""SG-42 stochastic-approximation exponent component for ATTR-01.

SG-41 formal showed that alpha_n ~ n^-1/2 materially suppresses noncausal
random-walk credit but is not cross-source sufficient, while the n^-1 endpoint
was too weak at the frozen 192-episode development horizon. SG-42 tests one
mathematically predeclared interior Robbins-Monro exponent, p=3/4, without
changing the original physical robbery benchmark, ThoughtEvent routing,
eligibility, raw material-loss feedback, Action recoding, or causal identity.
"""
from __future__ import annotations
from dataclasses import replace
import argparse, json
from pathlib import Path
from typing import Any, Callable
import numpy as np
from . import subject_vm_original_thought_attribution_sg38 as sg38
from .subject_vm_original_attribution_experience_sg39 import ExperienceParameters
from .subject_vm_controlled_value_temporal_attribution_sg30 import Parameters as SG30Parameters
from .subject_vm_short_paired_study import _write_json

RECORD_SCHEMA="se-subject-vm-original-attribution-stochastic-exponent-sg42-record-v1"
DEVELOPMENT_SCHEMA="se-subject-vm-original-attribution-stochastic-exponent-sg42-development-v1"
DEVELOPMENT_SEEDS=(42001,42002)
TRAINING_EPISODES=192
SCHEMES=("fixed-step","inverse-sqrt-feedback-count","inverse-three-quarter-feedback-count","inverse-feedback-count")


def _factor(scheme:str,count:int)->float:
    if count <= 0: raise ValueError("feedback count must be positive")
    if scheme == "fixed-step": return 1.0
    if scheme == "inverse-sqrt-feedback-count": return float(count ** -0.5)
    if scheme == "inverse-three-quarter-feedback-count": return float(count ** -0.75)
    if scheme == "inverse-feedback-count": return float(count ** -1.0)
    raise ValueError(f"unknown SG-42 scheme {scheme!r}")


def _params(seed:int)->ExperienceParameters:
    p=ExperienceParameters(seeds=(int(seed),),training_episodes=TRAINING_EPISODES);p.validate();return p


def _feedback_step_factory(*,scheme:str,trace:list[dict[str,float]])->Callable[...,dict[str,Any]]:
    counter=0; original=sg38._feedback_step
    def _step(sim,*,responder:int,arm:str,p):
        nonlocal counter
        counter += 1
        factor=_factor(scheme,counter)
        storage=sim.subject_vm.storage; assert storage is not None
        original_cfg=storage.cfg; base=float(original_cfg.feedback_plasticity.step_scale)
        storage.cfg=replace(original_cfg,feedback_plasticity=replace(original_cfg.feedback_plasticity,step_scale=base*factor))
        try: result=original(sim,responder=responder,arm=arm,p=p)
        finally: storage.cfg=original_cfg
        trace.append({"feedback_count":float(counter),"factor":float(factor),"base_step_scale":base,"effective_step_scale":float(base*factor),"modulation":float(result["modulation"]),"applied_l1_delta":float(result["applied_l1_delta"])})
        return result
    return _step


def run_record(*,seed:int,world:str,recoding:str,scheme:str,runtime_dir:Path)->dict[str,Any]:
    if scheme not in SCHEMES: raise ValueError(scheme)
    p=_params(seed);trace=[];original=sg38._feedback_step
    try:
        if scheme != "fixed-step": sg38._feedback_step=_feedback_step_factory(scheme=scheme,trace=trace)
        record=sg38._run_record(seed=int(seed),world=world,recoding=recoding,arm="intact",runtime_dir=runtime_dir,p=p)
    finally: sg38._feedback_step=original
    if scheme == "fixed-step":
        trace=[{"feedback_count":float(i),"factor":1.0,"base_step_scale":float(SG30Parameters().plasticity_step_scale),"effective_step_scale":float(SG30Parameters().plasticity_step_scale),"modulation":float(ep["feedback"]["modulation"]),"applied_l1_delta":float(ep["feedback"]["applied_l1_delta"])} for i,ep in enumerate(record["episodes"],1)]
    return {"schema":RECORD_SCHEMA,"seed":int(seed),"world":world,"recoding":recoding,"scheme":scheme,"training_episodes":TRAINING_EPISODES,
      "sg38_record":record,"step_trace":trace,
      "metrics":{"causal_physical_gain":float(record["causal_contained_gain"]),"noncausal_physical_gain":float(record["noncausal_contained_gain"]),"attribution_margin":float(record["attribution_margin"]),"causal_edge_alignment":float(record["causal_edge_alignment"]),"noncausal_edge_alignment":float(record["noncausal_edge_alignment"]),"pre_delayed_write_exact":bool(record["pre_delayed_write_exact"])},
      "component_boundary":{"physical_world_changed":False,"feedback_value_changed":False,"eligibility_changed":False,"causal_identity_observed":False,"action_observed":False,"loss_sign_observed":False,"only_feedback_count_observed":True,"production_capability_qualified":False}}


def _key(seed:int,world:str,recoding:str,scheme:str)->str:return f"{seed}__{world}__{recoding}__{scheme}"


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
          "causal_gain_floor_pass_count":sum(m["causal_physical_gain"]>=.20 for m in ms),
          "causal_edge_floor_pass_count":sum(m["causal_edge_alignment"]>=.25 for m in ms),
          "noncausal_gain_bound_pass_count":sum(abs(m["noncausal_physical_gain"])<=.20 for m in ms),
          "attribution_margin_pass_count":sum(m["attribution_margin"]>=.15 for m in ms),
          "all_four_core_pass_count":sum(m["causal_physical_gain"]>=.20 and m["causal_edge_alignment"]>=.25 and abs(m["noncausal_physical_gain"])<=.20 and m["attribution_margin"]>=.15 for m in ms),
          "pre_delayed_write_exact_count":sum(m["pre_delayed_write_exact"] for m in ms),
          "final_step_factor":float(rows[0]["step_trace"][-1]["factor"]),
          "sum_step_factors":float(sum(x["factor"] for x in rows[0]["step_trace"])),
          "sum_squared_step_factors":float(sum(x["factor"]**2 for x in rows[0]["step_trace"])),
        })
    report={"schema":DEVELOPMENT_SCHEMA,"status":"DEVELOPMENT-COMPLETE-NO-FORMAL-CLAIM","seeds":list(DEVELOPMENT_SEEDS),"training_episodes":TRAINING_EPISODES,"worlds":list(sg38.WORLDS),"recodings":list(sg38.RECODINGS),"schemes":list(SCHEMES),"record_count":len(records),"summaries":summaries,
      "claim_boundary":{"new_hypothesis":"alpha_n proportional to n^-3/4, an interior exponent with divergent sum(alpha_n) and convergent sum(alpha_n^2)","threshold_tuned_from_sg41_formal":False,"physical_world_changed":False,"feedback_value_changed":False,"eligibility_changed":False,"causal_identity_observed":False,"production_step_schedule_qualified":False}}
    _write_json(output,report);return report


def main()->None:
    p=argparse.ArgumentParser(description="SG-42 stochastic exponent development")
    sub=p.add_subparsers(dest="cmd",required=True)
    r=sub.add_parser("run-record");r.add_argument("--seed",type=int,choices=DEVELOPMENT_SEEDS,required=True);r.add_argument("--world",choices=sg38.WORLDS,required=True);r.add_argument("--recoding",choices=sg38.RECODINGS,required=True);r.add_argument("--scheme",choices=SCHEMES,required=True);r.add_argument("--output-root",type=Path,required=True)
    a=sub.add_parser("assemble-development");a.add_argument("--record-dir",type=Path,required=True);a.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    if args.cmd=="run-record":
        key=_key(args.seed,args.world,args.recoding,args.scheme);out=args.output_root/"records"/f"{key}.json";rt=args.output_root/"runtime"/key
        import shutil
        if rt.exists():shutil.rmtree(rt)
        _write_json(out,run_record(seed=args.seed,world=args.world,recoding=args.recoding,scheme=args.scheme,runtime_dir=rt));print(key);return
    print(json.dumps(assemble_development(record_dir=args.record_dir,output=args.output),indent=2))
if __name__=="__main__":main()
