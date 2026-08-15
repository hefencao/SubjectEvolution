"""SG-45B: non-Lamarckian attribution-learning birth inheritance bridge.

Parent learns SG-44's physical robbery attribution in one causal world.  The
ordinary SubjectVM birth owner then copies graph/plasticity structure to a child
while resetting lifetime learned deltas, dynamic eligibility and ThoughtEvent
history.  The child is trained in the *opposite* causal world and must relearn
its own distributed attribution from a clean phenotype state.

No acquired causal content is copied to genotype or child phenotype.  This is a
capability/birth-semantics component, not ecological selection and not a new
prediction/generalization/topology layer.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..policy import Action
from ..runtime.sim import Simulation
from .subject_vm_original_thought_attribution_sg38 import (
    ACTION_NODE_A, ACTION_NODE_B,
    EDGE_A_TO_ACTION_A, EDGE_A_TO_ACTION_B, EDGE_B_TO_ACTION_A, EDGE_B_TO_ACTION_B,
    EARLY_STAGE, LATE_STAGE,
    Parameters as SG38Parameters,
    _attack, _cfg, _commit_existence_feedback, _configure_graph, _contained_action,
    _event_id, _feedback_step, _probe_distribution, _reset_episode, _setup_contact,
    _stage_action,
)

SCHEMA = "se-subject-vm-attribution-learning-inheritance-sg45-record-v1"
DEVELOPMENT_SCHEMA = "se-subject-vm-attribution-learning-inheritance-sg45-development-v1"
DEVELOPMENT_SEEDS = (45001, 45002)
RECODINGS = ("rest-contained", "signal-contained")
CHILD_WORLDS = ("exposure-causal", "defense-causal")
ARMS = ("intact", "child-write-cut")

STRUCTURAL_ARRAYS = (
    "node_expressed", "node_operator_id", "node_activation_phase", "node_input_port",
    "node_input_gate", "node_trace_port", "node_trace_gate", "node_feedback_port",
    "node_feedback_gate", "node_modulation_gate", "node_bias", "node_output_port",
    "node_output_gate", "node_plasticity_flags", "node_eligibility_gate",
    "edge_expressed", "edge_source", "edge_target", "edge_forward_gate", "edge_delay",
    "edge_bandwidth", "edge_phase_mask", "plasticity_flags", "edge_eligibility_gate",
)


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = DEVELOPMENT_SEEDS
    training_episodes: int = 48
    probe_draws: int = 24

    def sg38(self) -> SG38Parameters:
        return SG38Parameters(seeds=self.seeds, training_episodes=self.training_episodes, probe_draws=self.probe_draws)

    def validate(self) -> None:
        if self.seeds != DEVELOPMENT_SEEDS:
            raise ValueError("SG-45 development seeds changed")
        if (self.training_episodes, self.probe_draws) != (48, 24):
            raise ValueError("SG-45 development schedule changed")
        self.sg38().validate()


def _opposite(world: str) -> str:
    if world == "exposure-causal": return "defense-causal"
    if world == "defense-causal": return "exposure-causal"
    raise ValueError(world)


def _structure_sha(storage, row: int) -> str:
    h=hashlib.sha256()
    for name in STRUCTURAL_ARRAYS:
        a=np.ascontiguousarray(np.asarray(getattr(storage,name)[row]))
        h.update(name.encode()); h.update(str(a.dtype).encode()); h.update(str(a.shape).encode()); h.update(a.tobytes())
    return h.hexdigest()


def _set_pair_policy(sim: Simulation, *, responder: int) -> None:
    strategy=sim.entities.genotype[:,sim.policy.STRATEGY_START:sim.policy.STRATEGY_STOP].reshape(
        sim.entities.genotype.shape[0],len(Action),sim.policy.STRATEGY_FEATURES
    )
    active=np.flatnonzero(sim.entities.alive)
    strategy[active,:,:]=np.float32(0.0); strategy[active,:,0]=np.float32(-20.0)
    strategy[active,int(Action.MOVE_SOCIAL),0]=np.float32(0.0)
    strategy[responder,:,0]=np.float32(-20.0)
    strategy[responder,int(Action.REST),0]=np.float32(0.0)
    strategy[responder,int(Action.SIGNAL),0]=np.float32(0.0)


def _train(sim: Simulation, *, responder: int, requester: int, object_index: int, world: str, recoding: str, arm: str, namespace: str, p: SG38Parameters) -> dict[str, Any]:
    pre={stage:_probe_distribution(sim,responder=responder,requester=requester,object_index=object_index,stage=stage,recoding=recoding,namespace=f"{namespace}|pre|{world}|{recoding}",runtime_dir=Path(sim.output_dir)/f"{namespace}_probe_pre",p=p) for stage in (EARLY_STAGE,LATE_STAGE)}
    ground=True; thought=True; prewrite=True
    for episode in range(p.training_episodes):
        _reset_episode(sim,responder=responder,requester=requester,object_index=object_index,p=p)
        start=sim.subject_vm.storage.edge_learned_forward_gate_delta[responder,:4].copy()
        ea,ee,et=_stage_action(sim,responder=responder,requester=requester,object_index=object_index,stage=EARLY_STAGE,root_event_id=_event_id(int(sim.cfg.run.seed),recoding,namespace,world,episode,"early-root"),parent_event_id=0,recall_enabled=True,p=p)
        attack=None
        if world=="exposure-causal":
            attack=_attack(sim,requester=requester,responder=responder,object_index=object_index,p=p)
        else:
            store=sim.environment.object_store
            sim.environment.object_custody_system.stage_release(store,object_id=int(store.object_id[object_index]))
            store.material_state[object_index,:]=np.float32(0.0); store.material_state[object_index,0]=np.float32(p.material_amount)
            _setup_contact(sim,requester=requester,carrier=responder,object_index=object_index); sim.tick+=1
        la,le,lt=_stage_action(sim,responder=responder,requester=requester,object_index=object_index,stage=LATE_STAGE,root_event_id=_event_id(int(sim.cfg.run.seed),recoding,namespace,world,episode,"late-root"),parent_event_id=et,recall_enabled=True,requester_contact=True,p=p)
        if world=="defense-causal": attack=_attack(sim,requester=requester,responder=responder,object_index=object_index,p=p)
        assert attack is not None
        before=sim.subject_vm.storage.edge_learned_forward_gate_delta[responder,:4].copy()
        prewrite &= bool(np.array_equal(before,start))
        expected=ee if world=="exposure-causal" else le
        ground &= int(attack["conditioning_event_id"])==int(expected)
        arena=sim.subject_vm.thought_event_arena
        from ..subject_vm import resolve_causal_action_thought_ancestry
        ancestry=resolve_causal_action_thought_ancestry(arena,subject_id=int(sim.entities.primary_subject_id[responder]),source_action_event_id=int(expected),max_depth=16)
        thought &= bool(ancestry.source_thought_event_found)
        loss=float(attack["settled_amount"])>0.0
        _commit_existence_feedback(sim,responder=responder,event_id=_event_id(int(sim.cfg.run.seed),recoding,namespace,world,episode,"existence"),loss=loss,settled_amount=float(attack["settled_amount"]),p=p)
        _feedback_step(sim,responder=responder,arm=("plasticity-write-cut" if arm=="child-write-cut" else "intact"),p=p)
    post={stage:_probe_distribution(sim,responder=responder,requester=requester,object_index=object_index,stage=stage,recoding=recoding,namespace=f"{namespace}|post|{world}|{recoding}",runtime_dir=Path(sim.output_dir)/f"{namespace}_probe_post",p=p) for stage in (EARLY_STAGE,LATE_STAGE)}
    st=sim.subject_vm.storage; learned=st.edge_learned_forward_gate_delta[responder,:4].astype(np.float64)
    contained_node=ACTION_NODE_A if _contained_action(recoding)==int(Action.REST) else ACTION_NODE_B
    exposed_node=ACTION_NODE_B if contained_node==ACTION_NODE_A else ACTION_NODE_A
    edge_by={(EARLY_STAGE,ACTION_NODE_A):EDGE_A_TO_ACTION_A,(EARLY_STAGE,ACTION_NODE_B):EDGE_A_TO_ACTION_B,(LATE_STAGE,ACTION_NODE_A):EDGE_B_TO_ACTION_A,(LATE_STAGE,ACTION_NODE_B):EDGE_B_TO_ACTION_B}
    align={stage:float(learned[edge_by[(stage,contained_node)]]-learned[edge_by[(stage,exposed_node)]]) for stage in (EARLY_STAGE,LATE_STAGE)}
    gain={stage:float(post[stage]["contained_fraction"]-pre[stage]["contained_fraction"]) for stage in (EARLY_STAGE,LATE_STAGE)}
    causal=EARLY_STAGE if world=="exposure-causal" else LATE_STAGE
    return {"world":world,"arm":arm,"pre":pre,"post":post,"stage_edge_alignment":align,"contained_gain":gain,"causal_edge_alignment":float(align[causal]),"causal_contained_gain":float(gain[causal]),"causal_ground_truth_exact":bool(ground),"causal_thought_found":bool(thought),"pre_delayed_write_exact":bool(prewrite),"learned_edge_delta":[float(x) for x in learned.tolist()]}


def run_record(*, seed:int, child_world:str, recoding:str, arm:str, output_dir:Path, p:Parameters=Parameters()) -> dict[str,Any]:
    p.validate(); sgp=p.sg38(); parent_world=_opposite(child_world)
    cfg=_cfg(seed=seed,arm="intact",recoding=recoding,p=sgp)
    sim=Simulation(cfg,output_dir,backend="cpu")
    requester,parent,child=map(int,np.flatnonzero(sim.entities.alive)[:3]); obj=0
    _configure_graph(sim,responder=parent,arm="intact",p=sgp); _set_pair_policy(sim,responder=parent)
    sim.tick=20_000+(seed%1000)
    parent_result=_train(sim,responder=parent,requester=requester,object_index=obj,world=parent_world,recoding=recoding,arm="intact",namespace="parent",p=sgp)
    st=sim.subject_vm.storage; assert st is not None
    parent_structure=_structure_sha(st,parent)
    parent_learned_l1=float(np.sum(np.abs(st.edge_learned_forward_gate_delta[parent,:4]),dtype=np.float64))
    parent_event_count=int(sim.subject_vm.thought_event_arena.event_count[parent])
    # Matched policy genotype fixture isolates SubjectVM ordinary structure inheritance.
    sim.entities.genotype[child]=sim.entities.genotype[parent]
    sim.subject_vm.inherit_births(np.asarray([parent],dtype=np.int32),np.asarray([child],dtype=np.int32),sim.entities.entity_id,sim.entities.primary_subject_id)
    _set_pair_policy(sim,responder=child)
    child_structure=_structure_sha(st,child)
    birth_audit={
      "structure_exact":child_structure==parent_structure,
      "parent_structure_sha256":parent_structure,"child_structure_sha256":child_structure,
      "parent_learned_l1_before_birth":parent_learned_l1,
      "child_node_learned_zero":bool(np.all(st.node_learned_bias_delta[child]==0.0)),
      "child_edge_learned_zero":bool(np.all(st.edge_learned_forward_gate_delta[child]==0.0)),
      "child_node_dynamic_eligibility_zero":bool(np.all(st.node_eligibility_value[child]==0.0)),
      "child_edge_dynamic_eligibility_zero":bool(np.all(st.eligibility_value[child]==0.0)),
      "parent_thought_event_count_before_birth":parent_event_count,
      "child_thought_event_count_after_birth":int(sim.subject_vm.thought_event_arena.event_count[child]),
    }
    child_result=_train(sim,responder=child,requester=requester,object_index=obj,world=child_world,recoding=recoding,arm=arm,namespace="child",p=sgp)
    return {"schema":SCHEMA,"seed":seed,"parent_world":parent_world,"child_world":child_world,"recoding":recoding,"arm":arm,"birth_audit":birth_audit,"parent":parent_result,"child":child_result,"claim_boundary":"non-Lamarckian SubjectVM inheritance bridge only; no ecological selection, no acquired-content inheritance, no prediction/generalization/topology layer"}


def assemble(*, record_dir:Path, output:Path, p:Parameters=Parameters()) -> dict[str,Any]:
    p.validate(); sources=[]
    for seed in p.seeds:
        combos=[]; source_ok=True
        for child_world in CHILD_WORLDS:
            for rec in RECODINGS:
                rows={}
                for arm in ARMS:
                    path=record_dir/f"{seed}__{child_world}__{rec}__{arm}.json"; d=json.loads(path.read_text(encoding="utf-8")); rows[arm]=d
                intact=rows["intact"]; cut=rows["child-write-cut"]
                b=intact["birth_audit"]; c=intact["child"]
                gates={
                  "parent_learned_before_birth":float(b["parent_learned_l1_before_birth"])>0.0,
                  "structure_exact_inherited":bool(b["structure_exact"]),
                  "learned_content_reset":bool(b["child_node_learned_zero"] and b["child_edge_learned_zero"]),
                  "dynamic_eligibility_reset":bool(b["child_node_dynamic_eligibility_zero"] and b["child_edge_dynamic_eligibility_zero"]),
                  "thought_history_reset":int(b["parent_thought_event_count_before_birth"])>0 and int(b["child_thought_event_count_after_birth"])==0,
                  "child_physical_ground_truth":bool(c["causal_ground_truth_exact"] and c["causal_thought_found"] and c["pre_delayed_write_exact"]),
                  "child_relearns_causal_edge":float(c["causal_edge_alignment"])>=0.25,
                  "child_relearns_causal_behavior":float(c["causal_contained_gain"])>=0.20,
                  "write_cut_retained_edge_zero":abs(float(cut["child"]["causal_edge_alignment"]))<=1e-12,
                  "write_cut_behavior_zero":abs(float(cut["child"]["causal_contained_gain"]))<=1e-12,
                }
                ok=all(gates.values()); source_ok &= ok
                combos.append({"child_world":child_world,"parent_world":_opposite(child_world),"recoding":rec,"qualified_development":ok,"gates":gates,"intact_child":{"causal_edge_alignment":c["causal_edge_alignment"],"causal_contained_gain":c["causal_contained_gain"]}})
        sources.append({"seed":seed,"qualified_development":bool(source_ok),"combinations":combos})
    report={"schema":DEVELOPMENT_SCHEMA,"status":"DEVELOPMENT-COMPLETE","parameters":asdict(p),"source_count":len(sources),"qualified_development_sources":sum(int(s["qualified_development"]) for s in sources),"sources":sources,"claim_boundary":"development only; qualifies at most non-Lamarckian inheritance of attribution-learning capacity, not ecological selection or inherited learned content"}
    output.parent.mkdir(parents=True,exist_ok=True); output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8"); return report


def main()->None:
    import argparse
    ap=argparse.ArgumentParser(); sp=ap.add_subparsers(dest="cmd",required=True)
    r=sp.add_parser("run-record"); r.add_argument("--seed",type=int,required=True); r.add_argument("--child-world",choices=CHILD_WORLDS,required=True); r.add_argument("--recoding",choices=RECODINGS,required=True); r.add_argument("--arm",choices=ARMS,required=True); r.add_argument("--output",type=Path,required=True); r.add_argument("--runtime-dir",type=Path,required=True)
    a=sp.add_parser("assemble"); a.add_argument("--record-dir",type=Path,required=True); a.add_argument("--output",type=Path,required=True)
    args=ap.parse_args()
    if args.cmd=="run-record":
        d=run_record(seed=args.seed,child_world=args.child_world,recoding=args.recoding,arm=args.arm,output_dir=args.runtime_dir); args.output.parent.mkdir(parents=True,exist_ok=True); args.output.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    else: assemble(record_dir=args.record_dir,output=args.output)

if __name__=="__main__": main()
