"""SG-43 zero-target local eligibility counterevidence component.

Direct ATTR-01 mechanism component after SG-42 stopped the global step-exponent
route.  The SG-38 robbery world, ThoughtEvent history, graph-owned modulation,
policy eligibility and ordinary physical manifestation remain unchanged.

The new arm changes only what happens at an explicit delayed feedback
opportunity whose graph-owned modulation is exactly zero.  Existing fixed-step
plasticity already treats non-zero modulation normally.  For zero modulation,
an eligible local parameter receives the zero-target residual term of a local
squared-prediction rule::

    w_next = w_prior * (1 - eta * x**2)

where ``x`` is the already-existing sampled-policy eligibility carrier and
``eta`` is the already-frozen feedback-plasticity step scale.  The rule sees no
stage, Action identity, loss field, ThoughtEvent identity or causal truth.  It
is study-local and does not modify shared runtime/storage/checkpoint schemas.
"""
from __future__ import annotations

from dataclasses import asdict
import argparse
import json
from pathlib import Path
from typing import Any, Callable

import numpy as np

from . import subject_vm_original_thought_attribution_sg38 as sg38
from .subject_vm_original_attribution_experience_sg39 import ExperienceParameters
from .subject_vm_original_attribution_step_normalization_sg41 import run_record as run_sg41_record
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

RECORD_SCHEMA="se-subject-vm-original-attribution-zero-target-counterevidence-sg43-record-v1"
DEVELOPMENT_SCHEMA="se-subject-vm-original-attribution-zero-target-counterevidence-sg43-development-v1"
DEVELOPMENT_SEEDS=(43101,43102)
TRAINING_EPISODES=192
SCHEMES=("fixed-step","inverse-sqrt-feedback-count","zero-target-eligibility-counterevidence")


def _params(seed:int)->ExperienceParameters:
    p=ExperienceParameters(seeds=(int(seed),),training_episodes=TRAINING_EPISODES); p.validate(); return p


def _counterevidence_feedback_factory(trace:list[dict[str,Any]])->Callable[...,dict[str,Any]]:
    original=sg38._feedback_step
    def _step(sim,*,responder:int,arm:str,p):
        storage=sim.subject_vm.storage
        if storage is None: raise RuntimeError("SG-43 requires SubjectVM storage")
        if np.any(storage.edge_eligibility_temporal_mix[responder,:4] != 0.0):
            raise AssertionError("SG-43 fixture requires zero temporal-mix on the four attribution edges")
        before=storage.edge_learned_forward_gate_delta[responder,:4].astype(np.float64).copy()
        eta=float(storage.cfg.feedback_plasticity.step_scale)
        result=original(sim,responder=responder,arm=arm,p=p)
        after_original=storage.edge_learned_forward_gate_delta[responder,:4].astype(np.float64).copy()
        eligibility=storage.edge_policy_eligibility_value[responder,:4].astype(np.float64).copy()
        modulation=float(result["modulation"])
        correction=np.zeros(4,dtype=np.float64)
        changed=0; units=0; energy_cost=0.0
        if modulation == 0.0:
            factor=np.clip(1.0-eta*np.square(eligibility),0.0,1.0)
            desired=before*factor
            bound=float(storage.cfg.feedback_plasticity.edge_forward_gate_bound)
            desired=np.clip(desired,-bound,bound)
            correction=desired-after_original
            changed=int(np.count_nonzero(correction != 0.0))
            storage.edge_learned_forward_gate_delta[responder,:4]=desired.astype(np.float32)
            pcfg=storage.cfg.feedback_plasticity.physical_cost
            if changed and pcfg.enabled:
                units=int(pcfg.update_base_cost_units)+changed*int(pcfg.per_updated_target_cost_units)
                energy_cost=float(units)*float(pcfg.energy_per_cost_unit)
                sim.entities.energy[responder]=np.float32(float(sim.entities.energy[responder])-energy_cost)
        else:
            # New component must be bit-identical to the frozen fixed-step update
            # whenever ordinary graph-owned modulation is non-zero.
            if not np.array_equal(
                storage.edge_learned_forward_gate_delta[responder,:4].astype(np.float64),
                after_original,
            ):
                raise AssertionError("SG-43 nonzero-modulation path changed fixed-step learning")
        trace.append({
            "modulation":modulation,
            "eligibility":[float(v) for v in eligibility.tolist()],
            "prior_learned_delta":[float(v) for v in before.tolist()],
            "after_original_fixed_step":[float(v) for v in after_original.tolist()],
            "counterevidence_correction":[float(v) for v in correction.tolist()],
            "counterevidence_updated_edges":int(changed),
            "counterevidence_l1":float(np.sum(np.abs(correction),dtype=np.float64)),
            "counterevidence_cost_units":int(units),
            "counterevidence_energy_cost":float(energy_cost),
        })
        return {**result,
            "counterevidence_updated_edges":int(changed),
            "counterevidence_l1":float(np.sum(np.abs(correction),dtype=np.float64)),
            "counterevidence_energy_cost":float(energy_cost),
        }
    return _step


def run_record(*,seed:int,world:str,recoding:str,scheme:str,runtime_dir:Path)->dict[str,Any]:
    if scheme not in SCHEMES: raise ValueError(scheme)
    if scheme in ("fixed-step","inverse-sqrt-feedback-count"):
        base=run_sg41_record(seed=int(seed),world=world,recoding=recoding,scheme=scheme,runtime_dir=runtime_dir,episodes=TRAINING_EPISODES)
        record=base["sg38_record"]
        trace=[]
        component={"baseline_source":"SG-41 wrapper","counterevidence_enabled":False}
    else:
        p=_params(seed); trace=[]; original=sg38._feedback_step
        try:
            sg38._feedback_step=_counterevidence_feedback_factory(trace)
            record=sg38._run_record(seed=int(seed),world=world,recoding=recoding,arm="intact",runtime_dir=runtime_dir,p=p)
        finally:
            sg38._feedback_step=original
        if len(trace) != TRAINING_EPISODES:
            raise AssertionError("SG-43 counterevidence trace must cover every delayed feedback opportunity")
        component={
            "counterevidence_enabled":True,
            "zero_modulation_feedback_count":sum(float(row["modulation"])==0.0 for row in trace),
            "nonzero_modulation_feedback_count":sum(float(row["modulation"])!=0.0 for row in trace),
            "counterevidence_update_event_count":sum(int(row["counterevidence_updated_edges"])>0 for row in trace),
            "counterevidence_updated_edge_total":sum(int(row["counterevidence_updated_edges"]) for row in trace),
            "counterevidence_l1_total":float(sum(float(row["counterevidence_l1"]) for row in trace)),
            "counterevidence_energy_cost_total":float(sum(float(row["counterevidence_energy_cost"]) for row in trace)),
        }
    return {
        "schema":RECORD_SCHEMA,"seed":int(seed),"world":world,"recoding":recoding,"scheme":scheme,
        "training_episodes":TRAINING_EPISODES,"sg38_record":record,"counterevidence_trace":trace,"component":component,
        "metrics":{
            "causal_physical_gain":float(record["causal_contained_gain"]),
            "noncausal_physical_gain":float(record["noncausal_contained_gain"]),
            "attribution_margin":float(record["attribution_margin"]),
            "causal_edge_alignment":float(record["causal_edge_alignment"]),
            "noncausal_edge_alignment":float(record["noncausal_edge_alignment"]),
            "pre_delayed_write_exact":bool(record["pre_delayed_write_exact"]),
        },
        "component_boundary":{
            "physical_world_changed":False,"feedback_value_changed":False,"eligibility_generation_changed":False,
            "nonzero_modulation_fixed_step_changed":False,"causal_identity_observed":False,"stage_observed":False,
            "action_identity_observed":False,"loss_field_observed":False,"thought_event_identity_observed":False,
            "zero_modulation_observed":True,"local_policy_eligibility_observed":True,"local_learned_delta_observed":True,
            "shared_runtime_changed":False,"production_capability_qualified":False,
        },
    }


def _key(seed:int,world:str,recoding:str,scheme:str)->str:
    return f"{seed}__{world}__{recoding}__{scheme}"


def assemble_development(*,record_dir:Path,output:Path)->dict[str,Any]:
    records={}
    for seed in DEVELOPMENT_SEEDS:
      for world in sg38.WORLDS:
       for recoding in sg38.RECODINGS:
        for scheme in SCHEMES:
         key=_key(seed,world,recoding,scheme); d=json.loads((record_dir/f"{key}.json").read_text(encoding="utf-8"))
         if (d.get("schema"),d.get("seed"),d.get("world"),d.get("recoding"),d.get("scheme")) != (RECORD_SCHEMA,seed,world,recoding,scheme): raise ValueError(key)
         records[key]=d
    summaries=[]
    for scheme in SCHEMES:
        rows=[d for d in records.values() if d["scheme"]==scheme]; ms=[d["metrics"] for d in rows]
        summaries.append({
            "scheme":scheme,"combination_count":len(rows),
            "mean_absolute_noncausal_edge_alignment":float(np.mean([abs(m["noncausal_edge_alignment"]) for m in ms])),
            "mean_absolute_noncausal_physical_gain":float(np.mean([abs(m["noncausal_physical_gain"]) for m in ms])),
            "mean_causal_edge_alignment":float(np.mean([m["causal_edge_alignment"] for m in ms])),
            "mean_causal_physical_gain":float(np.mean([m["causal_physical_gain"] for m in ms])),
            "causal_gain_floor_pass_count":sum(m["causal_physical_gain"]>=.20 for m in ms),
            "causal_edge_floor_pass_count":sum(m["causal_edge_alignment"]>=.25 for m in ms),
            "noncausal_gain_bound_pass_count":sum(abs(m["noncausal_physical_gain"])<=.20 for m in ms),
            "attribution_margin_pass_count":sum(m["attribution_margin"]>=.15 for m in ms),
            "all_four_core_pass_count":sum(
                m["causal_physical_gain"]>=.20 and m["causal_edge_alignment"]>=.25 and abs(m["noncausal_physical_gain"])<=.20 and m["attribution_margin"]>=.15
                for m in ms),
            "pre_delayed_write_exact_count":sum(m["pre_delayed_write_exact"] for m in ms),
        })
    by={row["scheme"]:row for row in summaries}; new=by["zero-target-eligibility-counterevidence"]; half=by["inverse-sqrt-feedback-count"]
    formal_authorized=bool(
        new["causal_gain_floor_pass_count"]==8 and new["causal_edge_floor_pass_count"]==8
        and new["noncausal_gain_bound_pass_count"]>=7 and new["attribution_margin_pass_count"]>=7
        and new["mean_absolute_noncausal_edge_alignment"] <= half["mean_absolute_noncausal_edge_alignment"]
        and new["mean_absolute_noncausal_physical_gain"] <= half["mean_absolute_noncausal_physical_gain"]
        and new["pre_delayed_write_exact_count"]==8
    )
    report={
        "schema":DEVELOPMENT_SCHEMA,"status":"DEVELOPMENT-COMPLETE-NO-FORMAL-CLAIM","seeds":list(DEVELOPMENT_SEEDS),
        "training_episodes":TRAINING_EPISODES,"worlds":list(sg38.WORLDS),"recodings":list(sg38.RECODINGS),"schemes":list(SCHEMES),
        "record_count":len(records),"summaries":summaries,
        "formal_authorization_preregistered_condition_met":formal_authorized,
        "claim_boundary":{
            "new_hypothesis":"explicit zero-modulation feedback opportunities provide local eligibility-conditioned counterevidence against retained associations",
            "new_tunable_parameter_added":False,"threshold_tuned_from_prior_formal":False,"shared_runtime_changed":False,
            "production_rule_qualified":False,"sg38_verdict_changed":False,
        },
        "study_sha256":_canonical_sha256({k:records[k] for k in sorted(records)}),
    }
    _write_json(output,report); return report


def main()->None:
    sub=argparse.ArgumentParser(description="SG-43 zero-target eligibility counterevidence development").add_subparsers(dest="cmd",required=True)
    r=sub.add_parser("run-record"); r.add_argument("--seed",type=int,choices=DEVELOPMENT_SEEDS,required=True); r.add_argument("--world",choices=sg38.WORLDS,required=True); r.add_argument("--recoding",choices=sg38.RECODINGS,required=True); r.add_argument("--scheme",choices=SCHEMES,required=True); r.add_argument("--output",type=Path,required=True); r.add_argument("--runtime-dir",type=Path,required=True)
    a=sub.add_parser("assemble-development"); a.add_argument("--record-dir",type=Path,required=True); a.add_argument("--output",type=Path,required=True)
    args=argparse.ArgumentParser().parse_args() if False else None

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description="SG-43 zero-target eligibility counterevidence development")
    sub=parser.add_subparsers(dest="cmd",required=True)
    r=sub.add_parser("run-record"); r.add_argument("--seed",type=int,choices=DEVELOPMENT_SEEDS,required=True); r.add_argument("--world",choices=sg38.WORLDS,required=True); r.add_argument("--recoding",choices=sg38.RECODINGS,required=True); r.add_argument("--scheme",choices=SCHEMES,required=True); r.add_argument("--output",type=Path,required=True); r.add_argument("--runtime-dir",type=Path,required=True)
    a=sub.add_parser("assemble-development"); a.add_argument("--record-dir",type=Path,required=True); a.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    if args.cmd=="run-record":
        d=run_record(seed=args.seed,world=args.world,recoding=args.recoding,scheme=args.scheme,runtime_dir=args.runtime_dir); _write_json(args.output,d); print(json.dumps({"seed":args.seed,"world":args.world,"recoding":args.recoding,"scheme":args.scheme},ensure_ascii=False))
    else:
        print(json.dumps(assemble_development(record_dir=args.record_dir,output=args.output),ensure_ascii=False,indent=2))
