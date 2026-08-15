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

import argparse
import hashlib
import os
import shutil

from .subject_vm_original_thought_attribution_sg38 import FormalCriteria as SG38FormalCriteria

FORMAL_TARGET_SCHEMA="se-subject-vm-original-attribution-step-normalization-sg41-target-v1"
FORMAL_RECORD_SCHEMA="se-subject-vm-original-attribution-step-normalization-sg41-formal-record-v1"
FORMAL_REPORT_SCHEMA="se-subject-vm-original-attribution-step-normalization-sg41-formal-report-v1"
FORMAL_ASSESSMENT_SCHEMA="se-subject-vm-original-attribution-step-normalization-sg41-formal-assessment-v1"
FORMAL_EXECUTION_SCHEMA="se-subject-vm-original-attribution-step-normalization-sg41-formal-execution-v1"
FORMAL_ARMS=(
    "fixed-step-intact",
    "inverse-sqrt-intact",
    "inverse-sqrt-causal-recall-cut",
    "inverse-sqrt-noncausal-recall-cut",
    "inverse-sqrt-zero-value",
    "inverse-sqrt-write-cut",
)
FORMAL_ARM_MAP={
    "fixed-step-intact":("fixed-step","intact"),
    "inverse-sqrt-intact":("inverse-sqrt-feedback-count","intact"),
    "inverse-sqrt-causal-recall-cut":("inverse-sqrt-feedback-count","causal-recall-cut"),
    "inverse-sqrt-noncausal-recall-cut":("inverse-sqrt-feedback-count","noncausal-recall-cut"),
    "inverse-sqrt-zero-value":("inverse-sqrt-feedback-count","zero-value"),
    "inverse-sqrt-write-cut":("inverse-sqrt-feedback-count","plasticity-write-cut"),
}


def _sha256_file(path:Path)->str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_formal_record(*,seed:int,world:str,recoding:str,formal_arm:str,runtime_dir:Path)->dict[str,Any]:
    if formal_arm not in FORMAL_ARMS: raise ValueError(formal_arm)
    scheme,sg38_arm=FORMAL_ARM_MAP[formal_arm]
    p=_params(seed,TRAINING_EPISODES);trace=[];original=sg38._feedback_step
    try:
        if scheme != "fixed-step": sg38._feedback_step=_feedback_step_factory(scheme=scheme,trace=trace)
        record=sg38._run_record(seed=int(seed),world=world,recoding=recoding,arm=sg38_arm,runtime_dir=runtime_dir,p=p)
    finally:
        sg38._feedback_step=original
    if scheme == "fixed-step":
        base=float(SG30Parameters().plasticity_step_scale)
        trace=[{"feedback_count":float(i),"factor":1.0,"base_step_scale":base,"effective_step_scale":base,"modulation":float(ep["feedback"]["modulation"]),"applied_l1_delta":float(ep["feedback"]["applied_l1_delta"])} for i,ep in enumerate(record["episodes"],1)]
    return {"schema":FORMAL_RECORD_SCHEMA,"seed":int(seed),"world":world,"recoding":recoding,"formal_arm":formal_arm,"scheme":scheme,"sg38_arm":sg38_arm,"training_episodes":TRAINING_EPISODES,"sg38_record":record,"step_trace":trace,"component_boundary":{"only_feedback_count_observed":True,"causal_identity_observed":False,"action_observed":False,"loss_sign_observed":False,"shared_runtime_changed":False}}


def _formal_key(seed:int,world:str,recoding:str,formal_arm:str)->str:
    return f"{seed}__{world}__{recoding}__{formal_arm}"


def _formal_combo(*,seed:int,world:str,recoding:str,records:dict[str,dict[str,Any]],criteria:SG38FormalCriteria)->dict[str,Any]:
    row=lambda arm:records[_formal_key(seed,world,recoding,arm)]["sg38_record"]
    fixed=row("fixed-step-intact");intact=row("inverse-sqrt-intact");causal=row("inverse-sqrt-causal-recall-cut");noncausal=row("inverse-sqrt-noncausal-recall-cut");zero=row("inverse-sqrt-zero-value");write=row("inverse-sqrt-write-cut")
    gates={
      "physical_causal_ground_truth_exact":bool(intact["causal_ground_truth_exact"]),"causal_thought_present":bool(intact["causal_thought_found"]),
      "pre_delayed_value_carrier_isolated":bool(intact["pre_delayed_write_exact"]) and float(intact["max_pre_delayed_write_l1"])==0.0,
      "pair_action_exposure":float(intact["pair_action_fraction"])>=criteria.pair_action_fraction_floor,
      "causal_physical_gain":float(intact["causal_contained_gain"])>=criteria.causal_gain_floor,
      "noncausal_physical_gain_bounded":abs(float(intact["noncausal_contained_gain"]))<=criteria.noncausal_gain_abs_ceiling,
      "attribution_margin":float(intact["attribution_margin"])>=criteria.attribution_margin_floor,
      "causal_edge_alignment":float(intact["causal_edge_alignment"])>=criteria.causal_edge_alignment_floor,
      "causal_recall_cut_gain":abs(float(causal["causal_contained_gain"]))<=criteria.control_gain_abs_ceiling,
      "causal_recall_cut_edge_zero":abs(float(causal["causal_edge_alignment"]))<=1e-12,
      "noncausal_recall_cut_preserves_gain":float(noncausal["causal_contained_gain"])>=criteria.causal_gain_floor,
      "noncausal_recall_cut_preserves_edge":float(noncausal["causal_edge_alignment"])>=criteria.causal_edge_alignment_floor,
      "noncausal_recall_cut_noncausal_zero":abs(float(noncausal["noncausal_contained_gain"]))<=1e-12 and abs(float(noncausal["noncausal_edge_alignment"]))<=1e-12,
      "zero_value_gain":abs(float(zero["causal_contained_gain"]))<=criteria.control_gain_abs_ceiling,
      "zero_value_edge_zero":abs(float(zero["causal_edge_alignment"]))<=1e-12,
      "write_cut_gain_zero":abs(float(write["causal_contained_gain"]))<=1e-12,
      "write_cut_edge_zero":abs(float(write["causal_edge_alignment"]))<=1e-12,
      "no_selector_shortcut":not bool(intact["audit"]["a7_or_selector_enters_subject_update"]),
      "ordinary_physical_manifestation":bool(intact["post"][intact["causal_stage"]]["physical_owner_all"]),
    }
    return {"qualified":all(gates.values()),"gates":gates,
      "normalized":{"causal_gain":float(intact["causal_contained_gain"]),"noncausal_gain":float(intact["noncausal_contained_gain"]),"attribution_margin":float(intact["attribution_margin"]),"causal_edge":float(intact["causal_edge_alignment"]),"noncausal_edge":float(intact["noncausal_edge_alignment"])},
      "fixed_baseline":{"causal_gain":float(fixed["causal_contained_gain"]),"noncausal_gain":float(fixed["noncausal_contained_gain"]),"attribution_margin":float(fixed["attribution_margin"]),"causal_edge":float(fixed["causal_edge_alignment"]),"noncausal_edge":float(fixed["noncausal_edge_alignment"])} }


def verify_formal_target(*,target_path:Path,project_root:Path=Path('.'))->dict[str,Any]:
    target=json.loads(target_path.read_text(encoding='utf-8'))
    if target.get('schema')!=FORMAL_TARGET_SCHEMA:raise ValueError('SG-41 target schema mismatch')
    seeds=tuple(int(x) for x in target['formal_seeds'])
    if len(seeds)!=8 or len(set(seeds))!=8 or set(seeds)&set(DEVELOPMENT_SEEDS):raise ValueError('SG-41 formal seeds invalid')
    if int(target['training_episodes'])!=TRAINING_EPISODES or tuple(target['formal_arms'])!=FORMAL_ARMS:raise ValueError('SG-41 formal contract changed')
    criteria=SG38FormalCriteria(**target['criteria']);criteria.validate()
    expected={
      'sg41_source_sha256':project_root/'src/se/experiments/subject_vm_original_attribution_step_normalization_sg41.py',
      'sg41_development_sha256':project_root/'studies/d1z_subject_vm_original_attribution_step_normalization_sg41_v1/development_report.json',
      'sg38_target_sha256':project_root/'protocols/targets/subject_vm_original_thought_attribution_sg38_v1.json',
      'sg38_formal_report_sha256':project_root/'studies/d1z_subject_vm_original_thought_attribution_sg38_v1/formal/formal_report.json',
      'sg38_formal_assessment_sha256':project_root/'studies/d1z_subject_vm_original_thought_attribution_sg38_v1/formal/formal_assessment.json',
      'sg39_development_sha256':project_root/'studies/d1z_subject_vm_original_attribution_experience_sg39_v1/development/development_report.json',
      'sg40_development_sha256':project_root/'studies/d1z_subject_vm_original_attribution_feedback_centering_sg40_v1/development_report.json',
      'chain_authority_sha256':project_root/'docs/迭代/v0.193_思维链分层归因主实验链路.md',
    }
    for k,p in expected.items():
        if target['bindings'].get(k)!=_sha256_file(p):raise ValueError(f'SG-41 binding mismatch: {k}')
    return {'passed':True,'target_sha256':_sha256_file(target_path),'formal_seed_count':8,'record_count':8*len(sg38.WORLDS)*len(sg38.RECODINGS)*len(FORMAL_ARMS)}


def assemble_formal(*,target_path:Path,output_root:Path,project_root:Path=Path('.'))->tuple[dict[str,Any],dict[str,Any],dict[str,Any]]:
    verification=verify_formal_target(target_path=target_path,project_root=project_root);target=json.loads(target_path.read_text(encoding='utf-8'));criteria=SG38FormalCriteria(**target['criteria']);records={}
    for seed in target['formal_seeds']:
      for world in sg38.WORLDS:
       for rec in sg38.RECODINGS:
        for arm in FORMAL_ARMS:
         key=_formal_key(int(seed),world,rec,arm);d=json.loads((output_root/'records'/f'{key}.json').read_text(encoding='utf-8'))
         if (d.get('schema'),d.get('seed'),d.get('world'),d.get('recoding'),d.get('formal_arm'))!=(FORMAL_RECORD_SCHEMA,int(seed),world,rec,arm):raise ValueError(key)
         records[key]=d
    sources=[]
    for seed in target['formal_seeds']:
        combos={};ok=True
        for world in sg38.WORLDS:
          for rec in sg38.RECODINGS:
            c=_formal_combo(seed=int(seed),world=world,recoding=rec,records=records,criteria=criteria);combos[f'{world}|{rec}']=c;ok &= bool(c['qualified'])
        sources.append({'seed':int(seed),'qualified':bool(ok),'combinations':combos})
    q=sum(s['qualified'] for s in sources);qualified=q>=criteria.required_source_count
    status='QUALIFIED-INVERSE-SQRT-FEEDBACK-COUNT-STEP-NORMALIZATION-COMPONENT' if qualified else 'NOT-QUALIFIED-INVERSE-SQRT-FEEDBACK-COUNT-STEP-NORMALIZATION-COMPONENT'
    report={'schema':FORMAL_REPORT_SCHEMA,'status':'FORMAL-COMPLETE','target_sha256':verification['target_sha256'],'criteria':target['criteria'],'record_count':len(records),'source_count':8,'qualified_source_count':int(q),'sources':sources,'claim_boundary':target['claim_boundary']}
    assessment={'schema':FORMAL_ASSESSMENT_SCHEMA,'status':status,'qualified':bool(qualified),'qualified_source_count':int(q),'required_source_count':criteria.required_source_count,'target_sha256':verification['target_sha256'],'claim_boundary':target['claim_boundary']}
    execution={'schema':FORMAL_EXECUTION_SCHEMA,'status':'COMPLETE','target_sha256':verification['target_sha256'],'expected_records':192,'completed_records':len(records)}
    _write_json(output_root/'formal_report.json',report);_write_json(output_root/'formal_assessment.json',assessment);_write_json(output_root/'execution.json',execution);return report,assessment,execution


def main()->None:
    parser=argparse.ArgumentParser(description='SG-41 feedback-count normalization component formal')
    sub=parser.add_subparsers(dest='cmd',required=True)
    v=sub.add_parser('verify-target');v.add_argument('--target',type=Path,required=True);v.add_argument('--project',type=Path,default=Path('.'))
    r=sub.add_parser('run-formal-record');r.add_argument('--target',type=Path,required=True);r.add_argument('--project',type=Path,default=Path('.'));r.add_argument('--output-root',type=Path,required=True);r.add_argument('--seed',type=int,required=True);r.add_argument('--world',choices=sg38.WORLDS,required=True);r.add_argument('--recoding',choices=sg38.RECODINGS,required=True);r.add_argument('--formal-arm',choices=FORMAL_ARMS,required=True)
    a=sub.add_parser('assemble-formal');a.add_argument('--target',type=Path,required=True);a.add_argument('--project',type=Path,default=Path('.'));a.add_argument('--output-root',type=Path,required=True)
    args=parser.parse_args()
    if args.cmd=='verify-target':print(json.dumps(verify_formal_target(target_path=args.target,project_root=args.project),indent=2));return
    if args.cmd=='run-formal-record':
        target=json.loads(args.target.read_text(encoding='utf-8'));verify_formal_target(target_path=args.target,project_root=args.project)
        if args.seed not in target['formal_seeds']:raise ValueError('seed outside target')
        key=_formal_key(args.seed,args.world,args.recoding,args.formal_arm);out=args.output_root/'records'/f'{key}.json';rt=args.output_root/'runtime'/key
        if rt.exists():shutil.rmtree(rt)
        d=run_formal_record(seed=args.seed,world=args.world,recoding=args.recoding,formal_arm=args.formal_arm,runtime_dir=rt);_write_json(out,d);print(key);return
    report,assessment,execution=assemble_formal(target_path=args.target,output_root=args.output_root,project_root=args.project);print(json.dumps({'status':assessment['status'],'qualified_sources':assessment['qualified_source_count'],'records':execution['completed_records']},indent=2))


if __name__=='__main__':main()
