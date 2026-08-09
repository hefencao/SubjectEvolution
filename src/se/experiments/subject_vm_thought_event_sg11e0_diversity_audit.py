"""SG-11E0 multi-distractor ThoughtEvent/action diversity audit smoke."""
from __future__ import annotations

import argparse
from dataclasses import replace
import json
from pathlib import Path
from typing import Any
import numpy as np

from ..cfg import load_config
from ..policy import Action
from ..subject_vm.attribution_diversity import SubjectVMMultiLocusEpisodeRecord, audit_payload as diversity_audit_payload, select_multilocus_historical_credit
from ..subject_vm.thought_event import SubjectVMThoughtEventAccounting, SubjectVMThoughtEventArena
from .subject_vm_thought_event_sg11b_historical_credit import _append_event, _physical_episode_specs

SG11E0_SMOKE_SCHEMA="se-subject-vm-thought-event-sg11e0-diversity-audit-smoke-v1"
CANDIDATE_NAMES=("pre-context-distractor","exposure-state","transition-distractor","defense-state","post-context-distractor")
DISTRACTOR_PATTERNS=(
    (1.,1.,-1.,-1.,1.,1.,-1.,-1.),
    (1.,1.,1.,1.,-1.,-1.,-1.,-1.),
    (1.,-1.,-1.,1.,-1.,1.,1.,-1.),
)

def _build_panel(*, root:Path, world:str, output:Path):
    cfg=load_config(root/"configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json")
    te=replace(cfg.subject_vm.thought_event,capacity_per_subject=64,retention_ticks=64)
    arena=SubjectVMThoughtEventArena(replace(cfg.subject_vm,thought_event=te),entity_capacity=1)
    accounting=SubjectVMThoughtEventAccounting()
    specs=_physical_episode_specs(root=root,world=world,output=output/f"physical-{world}")
    if len(specs)!=8: raise RuntimeError("SG-11E0 expects eight frozen matched episodes")
    token_lookup={}; records=[]
    for i,spec in enumerate(specs):
        ids=tuple(2001+i*5+j for j in range(5))
        signals=(DISTRACTOR_PATTERNS[0][i],float(spec["exposure_signal"]),DISTRACTOR_PATTERNS[1][i],float(spec["defense_signal"]),DISTRACTOR_PATTERNS[2][i])
        parent=0
        for j,(eid,signal) in enumerate(zip(ids,signals)):
            token=np.zeros(arena.token_width,dtype=np.float32); token[j]=np.float32(signal); token[8]=np.float32(1.0)
            _append_event(arena,accounting=accounting,event_id=eid,tick=1+i*5+j,token=token,parent_event_id=parent)
            token_lookup[eid]=token.copy(); parent=eid
        allowed=bool(spec["allowed"])
        records.append(SubjectVMMultiLocusEpisodeRecord(i+1,100+i,ids,(True,)*5,np.asarray([float(allowed),float(not allowed)],dtype=np.float32)))
    return tuple(records),token_lookup,specs,arena

def _select(records,lookup,names=CANDIDATE_NAMES):
    r=select_multilocus_historical_credit(records,candidate_names=names,token_lookup=lookup.__getitem__,min_score=.50,min_margin=.20,min_samples=4)
    return {"selected":r.selected,"selected_candidate":r.selected_candidate,"candidate_scores":dict(r.candidate_scores),"candidate_sample_counts":dict(r.candidate_sample_counts),"selected_event_count":len(r.selected_event_ids),"reason":r.reason}

def _cut(records,index:int):
    out=[]
    for r in records:
        eligible=list(r.candidate_eligible); eligible[index]=False
        out.append(SubjectVMMultiLocusEpisodeRecord(r.episode_id,r.consequence_tick,r.candidate_event_ids,tuple(eligible),r.objective_consequence.copy()))
    return tuple(out)

def _permute(records,order):
    out=[]
    for r in records:
        out.append(SubjectVMMultiLocusEpisodeRecord(r.episode_id,r.consequence_tick,tuple(r.candidate_event_ids[i] for i in order),tuple(r.candidate_eligible[i] for i in order),r.objective_consequence.copy()))
    return tuple(out)

def run_smoke(*,output:Path)->dict[str,Any]:
    root=Path(__file__).resolve().parents[3]; output.mkdir(parents=True,exist_ok=True)
    thought_cfg=load_config(root/"configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json")
    worlds={}; permutation=(4,2,0,3,1); perm_names=tuple(CANDIDATE_NAMES[i] for i in permutation)
    for world,causal in (("exposure-causal","exposure-state"),("defense-causal","defense-state")):
        records,lookup,specs,arena=_build_panel(root=root,world=world,output=output)
        cidx=CANDIDATE_NAMES.index(causal)
        worlds[world]={
            "episode_count":len(specs),"candidate_count":5,"distractor_count":3,"causal_candidate":causal,
            "intact":_select(records,lookup),
            "candidate_order_permuted":_select(_permute(records,permutation),lookup,perm_names),
            "causal_candidate_cut":_select(_cut(records,cidx),lookup),
            "thought_event_parent_links":int(np.sum(arena.parent_count,dtype=np.uint64)),
        }
    action_names=[a.name for a in Action]
    report={
        "schema":SG11E0_SMOKE_SCHEMA,"stage":"SG-11E0","formal_evidence":False,
        "underlying_substrate_audit":{
            "thought_event_token_width":int(thought_cfg.subject_vm.trace.token_width),
            "thought_event_max_parent_count":int(thought_cfg.subject_vm.thought_event.max_parent_count),
            "thought_event_capacity_per_subject":int(thought_cfg.subject_vm.thought_event.capacity_per_subject),
            "global_action_count":len(action_names),"global_action_names":action_names,
            "sg11a_to_d_historical_candidate_count":2,"sg11d_experiment_actuator_count":2,
        },
        "multilocus_selector":diversity_audit_payload(),"multilocus_candidate_names":list(CANDIDATE_NAMES),"worlds":worlds,
        "behavior_diversity_gate":{
            "ordinary_runtime_owner_built":False,
            "minimum_competing_behavior_candidates_for_next_qualification":5,
            "global_action_enum_expansion_required":False,
            "reason":"the project already exposes eight policy actions; SG-11 evidence was narrow because only two experiment actuators were exercised",
        },
        "authorization":{"five_candidate_interface_exercised":True,"permutation_and_cut_mechanics_exercised":True,"realistic_multi_distractor_attribution":False,"general_attribution":False,"multi_action_behavioral_rewrite":False,"ordinary_runtime_behavior_owner":False,"persistent_learning":False},
        "claim_boundary":"exercises a five-candidate interface plus permutation/cut mechanics; causal=1 and distractors=0 are too easy to qualify realistic attribution; behavior breadth remains unqualified",
    }
    (output/"sg11e0_diversity_audit_report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    return report

def main():
    p=argparse.ArgumentParser(); s=p.add_subparsers(dest="cmd",required=True); sm=s.add_parser("smoke"); sm.add_argument("--output",required=True); a=p.parse_args()
    if a.cmd=="smoke": print(json.dumps(run_smoke(output=Path(a.output)),ensure_ascii=False,indent=2))
if __name__=="__main__": main()
