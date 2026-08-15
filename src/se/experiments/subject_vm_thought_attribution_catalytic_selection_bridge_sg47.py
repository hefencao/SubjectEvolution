"""SG-47: integrate qualified ThoughtEvent attribution into the existing F1 ecology.

F1 already owns heritable learning structure, lifetime feedback plasticity,
ordinary contested-custody physics, births/deaths and ecological mutation, but
its frozen architecture explicitly stopped before ThoughtEvent attribution.
SG-44 later qualified bounded distributed ThoughtEvent attribution.  SG-47
therefore adds only that already-existing recall/trace substrate to F1's eight
node recurrent scaffold; it does not add nodes, a prediction layer, a new
fitness score or a causal selector.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..cfg import validate_config
from ..subject_vm import (
    SUBJECT_VM_THOUGHT_EVENT_RECALL_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
    SubjectVMThoughtEventConfig,
    SubjectVMThoughtEventRecallConfig,
)
from . import catalytic_feedback_network_incubation_f1 as f1
from . import catalytic_feedback_network_incubation_f1_within_world_selection as f1_shared

STAGE="SG-47"
SCHEMA="se-subject-vm-thought-attribution-catalytic-selection-bridge-sg47-v1"
DEVELOPMENT_SEEDS=(47001,47002)
THOUGHT_MODES=("identity","zero-content-control")
PLASTICITY_ARMS=f1.ARMS

@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int,...]=DEVELOPMENT_SEEDS
    founders:int=64
    max_entities:int=192
    cycles:int=64
    thought_capacity:int=16
    thought_retention_ticks:int=8
    token_port:int=0

    def validate(self)->None:
        if self.seeds!=DEVELOPMENT_SEEDS: raise ValueError("SG-47 seeds changed")
        if (self.founders,self.max_entities,self.cycles)!=(64,192,64): raise ValueError("SG-47 scale changed")
        if (self.thought_capacity,self.thought_retention_ticks,self.token_port)!=(16,8,0): raise ValueError("SG-47 thought contract changed")

    def f1(self):
        return replace(f1.Parameters(), founders=self.founders,max_entities=self.max_entities,cycles=self.cycles,objects_per_cycle=self.founders//4)


def _thought_cfg(mode:str,p:Parameters)->SubjectVMThoughtEventConfig:
    if mode not in THOUGHT_MODES: raise ValueError(mode)
    return SubjectVMThoughtEventConfig(
        schema=SUBJECT_VM_THOUGHT_EVENT_SCHEMA,enabled=True,
        capacity_per_subject=p.thought_capacity,max_parent_count=4,retention_ticks=p.thought_retention_ticks,
        emission_base_cost_units=1,emission_per_coordinate_cost_units=1,parent_link_cost_units=1,retention_per_event_tick_cost_units=1,
        recall=SubjectVMThoughtEventRecallConfig(
            schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_SCHEMA,enabled=True,content_mode=mode,min_age_ticks=1,max_ingress_paths=1,
            search_per_slot_cost_units=1,read_base_cost_units=1,read_per_coordinate_cost_units=1,ingress_per_path_cost_units=1,
        ),
    )


def _cfg_from_base(original_cfg, *, seed:int, f1_p, sg47_p:Parameters, mode:str):
    """Add only the already-existing ThoughtEvent substrate to frozen F1.

    ``original_cfg`` is captured before the study-local monkey patch.  Passing
    it explicitly is important: calling ``f1._formal_cfg`` from inside the
    wrapper would recurse after ``run_arm`` installs the wrapper.
    """
    base=original_cfg(seed=seed,p=f1_p)
    svm=replace(base.subject_vm,thought_event=_thought_cfg(mode,sg47_p))
    cfg=replace(base,subject_vm=svm)
    validate_config(cfg);return cfg


def _install_role_free_thought_path(sim,rows:np.ndarray,*,seed:int,p:Parameters)->dict[str,Any]:
    st=sim.subject_vm.storage; assert st is not None
    rows=np.asarray(rows,dtype=np.int32)
    # exactly one recall path per subject; node identity depends only on stable
    # entity identity and study seed, never Action role/world/outcome/fitness.
    st.node_recall_port[rows]=np.int16(-1);st.node_recall_gate[rows]=np.float32(0.0)
    st.node_trace_port[rows]=np.int16(-1);st.node_trace_gate[rows]=np.float32(0.0)
    carriers=[]
    for row in rows.tolist():
        eid=int(st.owner_entity_id[row])
        node=int(f1._h64(STAGE,"thought-carrier",seed,eid)%8)
        if not bool(st.node_expressed[row,node]): raise RuntimeError("SG-47 chosen thought carrier is not expressed")
        st.node_recall_port[row,node]=np.int16(p.token_port);st.node_recall_gate[row,node]=np.float32(1.0)
        st.node_trace_port[row,node]=np.int16(p.token_port);st.node_trace_gate[row,node]=np.float32(1.0)
        carriers.append(node)
    st.validate_internal()
    return {"carrier_histogram":[int(np.count_nonzero(np.asarray(carriers)==n)) for n in range(8)],"uses_world_or_outcome":False,"uses_action_role":False,"one_path_per_subject":True}


def run_arm(*,seed:int,thought_mode:str,plasticity_arm:str,output_root:Path,p:Parameters=Parameters())->dict[str,Any]:
    p.validate(); fp=p.f1();fp.validate()
    original_cfg=f1._formal_cfg; original_prime=f1._prime_learning_standing_variation; original_snapshot=f1._trajectory_snapshot
    install_audit:dict[str,Any]={}
    outer=p
    def cfg_wrapper(*,seed:int,p):
        sg47_p=replace(outer,founders=p.founders,max_entities=p.max_entities,cycles=p.cycles)
        return _cfg_from_base(original_cfg,seed=seed,f1_p=p,sg47_p=sg47_p,mode=thought_mode)
    def prime_wrapper(sim,rows,*,seed:int,p):
        result=original_prime(sim,rows,seed=seed,p=p)
        install_audit.update(_install_role_free_thought_path(sim,rows,seed=seed,p=outer))
        return result
    def snapshot_wrapper(sim,*,cycle:int):
        out=original_snapshot(sim,cycle=cycle)
        out["sg47_thought_event_accounting"]=asdict(sim.subject_vm.thought_event_accounting)
        out["sg47_thought_recall_accounting"]=asdict(sim.subject_vm.thought_event_recall_accounting)
        arena=sim.subject_vm.thought_event_arena
        out["sg47_living_thought_events"]=0 if arena is None else int(np.sum(arena.event_count[np.flatnonzero(sim.entities.alive)]))
        return out
    f1._formal_cfg=cfg_wrapper;f1._prime_learning_standing_variation=prime_wrapper;f1._trajectory_snapshot=snapshot_wrapper
    try:
        result=f1._run_arm(seed=seed,arm=plasticity_arm,output_root=output_root,p=fp)
    finally:
        f1._formal_cfg=original_cfg;f1._prime_learning_standing_variation=original_prime;f1._trajectory_snapshot=original_snapshot
    result.pop("_response_action_words",None)
    final_traj=result["trajectory"][-1]
    result["sg47"]={
        "thought_mode":thought_mode,"plasticity_arm":plasticity_arm,"thought_path_installation":install_audit,
        "final_thought_event_accounting":final_traj["sg47_thought_event_accounting"],
        "final_thought_recall_accounting":final_traj["sg47_thought_recall_accounting"],
        "final_living_thought_events":final_traj["sg47_living_thought_events"],
        "adds_network_nodes_or_layers":False,"uses_probe_fitness":False,"uses_causal_selector":False,
    }
    return result



def run_shared_world(*,seed:int,thought_mode:str,output_root:Path,p:Parameters=Parameters())->dict[str,Any]:
    """Run the F1-v16 matched-lineage owner with one global Thought content mode.

    Intact and write-cut lineages share one ordinary ecology.  The Thought path
    is installed on each donor after outcome-free standing variation and is
    then copied by the frozen F1-v16 structural pairing owner to its matched
    mate before treatment assignment.  Thus cohort identity cannot select a
    different Thought carrier or learning structure.
    """
    p.validate(); fp=p.f1(); fp.validate()
    original_cfg=f1_shared._formal_cfg
    original_prime=f1_shared._prime_learning_standing_variation
    original_snapshot=f1_shared._cohort_snapshot
    install_audit:dict[str,Any]={}
    thought_observer:dict[str,Any]={}
    outer=p

    def cfg_wrapper(*,seed:int,p):
        sg47_p=replace(outer,founders=p.founders,max_entities=p.max_entities,cycles=p.cycles)
        return _cfg_from_base(original_cfg,seed=seed,f1_p=p,sg47_p=sg47_p,mode=thought_mode)

    def prime_wrapper(sim,rows,*,seed:int,p):
        result=original_prime(sim,rows,seed=seed,p=p)
        install_audit.update(_install_role_free_thought_path(sim,rows,seed=seed,p=outer))
        return result

    def snapshot_wrapper(sim,lineage_to_cohort):
        out=original_snapshot(sim,lineage_to_cohort)
        thought_observer['thought_event_accounting']=asdict(sim.subject_vm.thought_event_accounting)
        thought_observer['thought_recall_accounting']=asdict(sim.subject_vm.thought_event_recall_accounting)
        arena=sim.subject_vm.thought_event_arena
        thought_observer['living_thought_events']=0 if arena is None else int(np.sum(arena.event_count[np.flatnonzero(sim.entities.alive)]))
        return out

    f1_shared._formal_cfg=cfg_wrapper
    f1_shared._prime_learning_standing_variation=prime_wrapper
    f1_shared._cohort_snapshot=snapshot_wrapper
    try:
        result=f1_shared._run_world(seed=seed,output_root=output_root,p=fp)
    finally:
        f1_shared._formal_cfg=original_cfg
        f1_shared._prime_learning_standing_variation=original_prime
        f1_shared._cohort_snapshot=original_snapshot

    result['sg47']={
        'thought_mode':thought_mode,
        'thought_path_installation':install_audit,
        'final_thought_event_accounting':thought_observer.get('thought_event_accounting',{}),
        'final_thought_recall_accounting':thought_observer.get('thought_recall_accounting',{}),
        'final_living_thought_events':int(thought_observer.get('living_thought_events',0)),
        'shared_world_matched_lineage_owner':True,
        'adds_network_nodes_or_layers':False,
        'uses_probe_fitness':False,
        'uses_causal_selector':False,
        'changes_f1_seed_density_horizon_or_threshold':False,
    }
    return result


def assemble_shared_world(*,record_dir:Path,output:Path,p:Parameters=Parameters())->dict[str,Any]:
    p.validate(); sources=[]
    for seed in p.seeds:
        records={}
        for mode in THOUGHT_MODES:
            path=record_dir/f'{seed}__{mode}.json'
            d=json.loads(path.read_text(encoding='utf-8'))
            records[mode]=d
        identity=records['identity']; zero=records['zero-content-control']
        def thought_ok(d):
            return (
                int(d['sg47']['final_thought_event_accounting'].get('emitted_events',0))>0
                and int(d['sg47']['final_thought_recall_accounting'].get('selected_events',0))>0
                and bool(d['sg47']['thought_path_installation'].get('one_path_per_subject'))
            )
        mechanism={
            'identity_shared_world_hard_gate':all(bool(v) for v in identity['hard_mechanism_gate'].values()),
            'zero_shared_world_hard_gate':all(bool(v) for v in zero['hard_mechanism_gate'].values()),
            'identity_thought_event_and_recall_active':thought_ok(identity),
            'zero_thought_event_and_recall_active':thought_ok(zero),
            'identity_pairing_exact':bool(identity['hard_mechanism_gate']['pairing_exact']),
            'zero_pairing_exact':bool(zero['hard_mechanism_gate']['pairing_exact']),
            'identity_cut_state_zero':bool(identity['hard_mechanism_gate']['cut_acquired_state_zero_after_clear']),
            'zero_cut_state_zero':bool(zero['hard_mechanism_gate']['cut_acquired_state_zero_after_clear']),
            'all_eight_actions_identity':bool(identity['hard_mechanism_gate']['all_eight_actions_observed']),
            'all_eight_actions_zero':bool(zero['hard_mechanism_gate']['all_eight_actions_observed']),
        }
        ic=identity['selection_contrast']; zc=zero['selection_contrast']
        descriptive={
            'identity':dict(ic),
            'zero_content_control':dict(zc),
            'identity_minus_zero_intact_cut_final_alive_contrast':int(ic['intact_minus_cut_final_alive'])-int(zc['intact_minus_cut_final_alive']),
            'identity_minus_zero_intact_cut_birth_contrast':int(ic['intact_minus_cut_cumulative_births'])-int(zc['intact_minus_cut_cumulative_births']),
            'identity_minus_zero_intact_cut_alive_pair_win_contrast':int(ic['intact_minus_cut_final_alive_pair_wins'])-int(zc['intact_minus_cut_final_alive_pair_wins']),
            'identity_minus_zero_intact_cut_birth_pair_win_contrast':int(ic['intact_minus_cut_birth_pair_wins'])-int(zc['intact_minus_cut_birth_pair_wins']),
        }
        sources.append({'seed':int(seed),'mechanism':mechanism,'mechanism_healthy':all(mechanism.values()),'selection_descriptive_only':descriptive})
    report={
        'schema':'se-subject-vm-thought-attribution-catalytic-selection-bridge-sg47-shared-world-development-v2',
        'status':'DEVELOPMENT-COMPLETE',
        'parameters':asdict(p),
        'source_count':len(sources),
        'mechanism_healthy_sources':sum(int(row['mechanism_healthy']) for row in sources),
        'sources':sources,
        'selection_direction_qualified':False,
        'selection_threshold_preregistered':False,
        'claim_boundary':'shared-world mechanism/selection-bridge development only; selection contrasts are descriptive and cannot be used to retune F1 seed/density/horizon/threshold. No prediction/generalization/topology layer and no probe fitness.',
    }
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return report

def assemble(*,record_dir:Path,output:Path,p:Parameters=Parameters())->dict[str,Any]:
    p.validate();sources=[]
    for seed in p.seeds:
        arms={}
        for mode in THOUGHT_MODES:
            for arm in PLASTICITY_ARMS:
                key=f"{seed}__{mode}__{arm}"; path=record_dir/f"{key}.json"
                d=json.loads(path.read_text(encoding="utf-8"));arms[f"{mode}|{arm}"]=d
        identity=arms[f"identity|{PLASTICITY_ARMS[0]}"]; zero=arms[f"zero-content-control|{PLASTICITY_ARMS[0]}"]
        identity_cut=arms[f"identity|{PLASTICITY_ARMS[1]}"]; zero_cut=arms[f"zero-content-control|{PLASTICITY_ARMS[1]}"]
        mechanism={
            "identity_thought_events_present":int(identity["sg47"]["final_thought_event_accounting"].get("emitted_events",0))>0,
            "identity_recall_reads_present":int(identity["sg47"]["final_thought_recall_accounting"].get("selected_events",0))>0,
            "zero_control_thought_events_present":int(zero["sg47"]["final_thought_event_accounting"].get("emitted_events",0))>0,
            "same_role_schedule_identity_zero":identity["role_schedule_fingerprint"]==zero["role_schedule_fingerprint"],
            "all_eight_actions_identity":identity["actions_observed"]==8,
            "identity_has_lifetime_updates":int(identity["feedback_plasticity_accounting"]["updated_nodes"])+int(identity["feedback_plasticity_accounting"]["updated_edges"])>0,
            "write_cut_reverts_identity":float(identity_cut["final_lifetime_acquired_delta_l1"])==0.0,
            "write_cut_reverts_zero":float(zero_cut["final_lifetime_acquired_delta_l1"])==0.0,
        }
        comparison={
            "identity_minus_zero_final_alive":int(identity["final_alive"])-int(zero["final_alive"]),
            "identity_minus_zero_births":int(identity["births"])-int(zero["births"]),
            "identity_minus_zero_resource_gain":float(identity["original_responder_resource_gain"])-float(zero["original_responder_resource_gain"]),
            "identity_intact_minus_cut_births":int(identity["births"])-int(identity_cut["births"]),
            "zero_intact_minus_cut_births":int(zero["births"])-int(zero_cut["births"]),
        }
        sources.append({"seed":seed,"mechanism":mechanism,"mechanism_healthy":all(mechanism.values()),"comparison":comparison})
    report={"schema":SCHEMA,"status":"DEVELOPMENT-COMPLETE","parameters":asdict(p),"sources":sources,"mechanism_healthy_sources":sum(int(s["mechanism_healthy"]) for s in sources),"claim_boundary":"mechanism/selection-bridge development only; no formal selection qualification, no prediction/generalization/topology layer, no probe fitness"}
    output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");return report


def main()->None:
    import argparse
    ap=argparse.ArgumentParser();sp=ap.add_subparsers(dest="cmd",required=True)
    r=sp.add_parser("run-arm");r.add_argument("--seed",type=int,required=True);r.add_argument("--thought-mode",choices=THOUGHT_MODES,required=True);r.add_argument("--plasticity-arm",choices=PLASTICITY_ARMS,required=True);r.add_argument("--output",type=Path,required=True);r.add_argument("--runtime-root",type=Path,required=True);r.add_argument("--cycles",type=int,default=64)
    a=sp.add_parser("assemble");a.add_argument("--record-dir",type=Path,required=True);a.add_argument("--output",type=Path,required=True)
    sw=sp.add_parser("run-shared-world");sw.add_argument("--seed",type=int,required=True);sw.add_argument("--thought-mode",choices=THOUGHT_MODES,required=True);sw.add_argument("--output",type=Path,required=True);sw.add_argument("--runtime-root",type=Path,required=True);sw.add_argument("--cycles",type=int,default=64)
    swa=sp.add_parser("assemble-shared-world");swa.add_argument("--record-dir",type=Path,required=True);swa.add_argument("--output",type=Path,required=True)
    args=ap.parse_args()
    if args.cmd=="run-arm":
        p=Parameters(cycles=args.cycles)
        d=run_arm(seed=args.seed,thought_mode=args.thought_mode,plasticity_arm=args.plasticity_arm,output_root=args.runtime_root,p=p)
        args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    elif args.cmd=="assemble": assemble(record_dir=args.record_dir,output=args.output)
    elif args.cmd=="run-shared-world":
        p=Parameters(cycles=args.cycles)
        d=run_shared_world(seed=args.seed,thought_mode=args.thought_mode,output_root=args.runtime_root,p=p)
        args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    else: assemble_shared_world(record_dir=args.record_dir,output=args.output)
if __name__=="__main__":main()
