"""ATTR-LI0: identify early/late layered attribution with depth-specific ablation.

This is a study-only integration over the frozen SG-38/SG-44 robbery world and
existing ATTR-IE0/MS0 runtime.  The production credit owner remains sampled
policy-decision eligibility -> delayed feedback plasticity.  Ordinary retained
stage context and internal cognition are two parallel causal paths into the
final sampled Action.  Qualification is on combined early/late causal reweight
and physical behaviour; signed ordinary/internal post-training ablation effects
are reported as observer outputs rather than forced to share one sign.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any
import hashlib
import json

import numpy as np

from ..policy import Action
from ..runtime.sim import Simulation
from ..subject_vm import (
    OP_LINEAR,
    OP_RETAINED_LINEAR,
    SUBJECT_VM_COGNITIVE_MICROSTEP_SCHEMA,
    SUBJECT_VM_RECALL_REQUEST_CARRY_NEXT_ACTIVATION_SCHEMA,
    SUBJECT_VM_RECALL_REQUEST_EMISSION_GRAPH_TOKEN_SCHEMA,
    SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA,
    SubjectVMCognitiveMicrostepConfig,
    SubjectVMRecallRequestCarryConfig,
    SubjectVMRecallRequestEmissionConfig,
    SubjectVMThoughtEventRecallRequest,
    validate_subject_vm_config,
)
from ..subject_vm.recall_request import SubjectVMCarriedRecallRequest
from ..subject_vm.storage import ACTIVATION_PHASE_MASK, LOCAL_ELIGIBILITY_FLAG
from . import subject_vm_original_thought_attribution_sg38 as sg38
from .subject_vm_short_paired_study import _canonical_sha256, _write_json
from .subject_vm_controlled_value_temporal_attribution_sg30 import (
    ACTION_NODE_A, ACTION_NODE_B, VALUE_NODE,
    STAGE_A_CARRIER, STAGE_B_CARRIER,
    STAGE_A_TOKEN_PORT, STAGE_B_TOKEN_PORT,
)

STAGE = "ATTR-LI0"
TARGET_SCHEMA = "se-subject-vm-attr-li0-target-v1"
RECORD_SCHEMA = "se-subject-vm-attr-li0-record-v1"
REPORT_SCHEMA = "se-subject-vm-attr-li0-development-report-v1"
DIAGNOSTIC_SEED_FAMILY = "731xx"
DEVELOPMENT_SEEDS = (73201, 73202, 73203, 73204)
DIAGNOSTIC_SEEDS = (73101, 73102)
FORMAL_SEEDS = DEVELOPMENT_SEEDS
WORLDS = sg38.WORLDS
RECODINGS = sg38.RECODINGS
ARMS = (
    "intact",
    "causal-recall-cut",
    "noncausal-recall-cut",
    "internal-eligibility-cut",
    "zero-value",
    "plasticity-write-cut",
)

# Existing SG-38 learned-credit edges remain indices 0..3, but are rewired from
# retained stage-context nodes rather than the transient stage recall carriers.
ORDINARY_EDGES = (0, 1, 2, 3)
ROUTING_EDGE_A_CONTEXT = 4
ROUTING_EDGE_B_CONTEXT = 5
ROUTING_EDGE_A_QUERY = 6
ROUTING_EDGE_B_QUERY = 7
ROUTING_EDGE_A_CONTROL = 8
ROUTING_EDGE_B_CONTROL = 9
INTERNAL_EDGES = (10, 11, 12, 13)

REQUEST_CONTROL_NODE = 0
QUERY_NODE_A = 1
QUERY_NODE_B = 2
RETAINED_CONTEXT_A = 13
RETAINED_CONTEXT_B = 14
INTERNAL_CARRIER_A = 15
INTERNAL_CARRIER_B = 16
INTERNAL_TOKEN_PORT_A = 2
INTERNAL_TOKEN_PORT_B = 3
REQUEST_CONTROL_PORT = 7


@dataclass(frozen=True)
class Parameters:
    training_episodes: int = 96
    probe_draws: int = 24
    max_microsteps: int = 1
    causal_physical_gain_floor: float = 0.20
    causal_combined_alignment_floor: float = 0.25
    pair_action_fraction_floor: float = 0.98
    control_gain_abs_ceiling: float = 0.15

    def validate(self) -> None:
        if (self.training_episodes, self.probe_draws, self.max_microsteps) != (96, 24, 1):
            raise ValueError("ATTR-LI0 experience/probe/microstep contract changed")
        if (
            self.causal_physical_gain_floor,
            self.causal_combined_alignment_floor,
            self.pair_action_fraction_floor,
            self.control_gain_abs_ceiling,
        ) != (0.20, 0.25, 0.98, 0.15):
            raise ValueError("ATTR-LI0 inherited SG-44 criteria changed")


def _expand_edges(cfg):
    regions = list(cfg.subject_vm.regions)
    extra = max(0, 14 - sum(int(r.edge_capacity) for r in regions))
    if extra:
        regions[-1] = replace(regions[-1], edge_capacity=int(regions[-1].edge_capacity) + extra)
    return replace(cfg, subject_vm=replace(cfg.subject_vm, regions=tuple(regions)))


def _cfg(*, seed: int, arm: str, recoding: str, p: Parameters):
    base_p = sg38.Parameters(seeds=(int(seed),), training_episodes=48, probe_draws=24)
    cfg = sg38._cfg(seed=int(seed), arm="zero-value" if arm == "zero-value" else "intact", recoding=recoding, p=base_p)
    cfg = _expand_edges(cfg)
    recall = cfg.subject_vm.thought_event.recall
    recall = replace(
        recall,
        schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA,
        min_age_ticks=1,
        max_ingress_paths=4,
        query_similarity_threshold=0.80,
        request_emission=SubjectVMRecallRequestEmissionConfig(
            schema=SUBJECT_VM_RECALL_REQUEST_EMISSION_GRAPH_TOKEN_SCHEMA,
            enabled=True,
            request_token_port=REQUEST_CONTROL_PORT,
            request_threshold=0.5,
            query_token_ports=(INTERNAL_TOKEN_PORT_A, INTERNAL_TOKEN_PORT_B),
        ),
        request_carry=SubjectVMRecallRequestCarryConfig(
            schema=SUBJECT_VM_RECALL_REQUEST_CARRY_NEXT_ACTIVATION_SCHEMA,
            enabled=True,
            max_age_ticks=1,
            exclude_source_event=True,
        ),
        cognitive_microstep=SubjectVMCognitiveMicrostepConfig(
            schema=SUBJECT_VM_COGNITIVE_MICROSTEP_SCHEMA,
            enabled=True,
            max_microsteps=int(p.max_microsteps),
            exclude_previous_recalled_event=True,
        ),
    )
    svm = replace(cfg.subject_vm, thought_event=replace(cfg.subject_vm.thought_event, recall=recall))
    cfg = replace(cfg, subject_vm=svm, run=replace(cfg.run, ticks=8192))
    validate_subject_vm_config(cfg.subject_vm)
    return cfg


def _configure_graph(sim: Simulation, *, responder: int, arm: str, recoding: str, p: Parameters) -> None:
    base_p = sg38.Parameters(seeds=(int(sim.cfg.run.seed),))
    sg38._configure_graph(sim, responder=responder, arm="zero-value" if arm == "zero-value" else "intact", p=base_p)
    s = sim.subject_vm.storage
    assert s is not None and s.node_capacity >= 17 and s.edge_capacity >= 14
    row = np.asarray([responder], dtype=np.int32)

    # Transient stage carriers still read the experiment phase root memory, but
    # they no longer own the learned Action-credit edges directly.
    for node in (STAGE_A_CARRIER, STAGE_B_CARRIER):
        s.node_activation_phase[row, node] = np.uint16(0)
        s.node_trace_gate[row, node] = np.float32(0.0)
        s.node_trace_port[row, node] = np.int16(-1)

    # Retained ordinary stage context.  Its state survives the same-tick
    # microstep and remains a real causal input to the final sampled Action.
    for node in (RETAINED_CONTEXT_A, RETAINED_CONTEXT_B):
        s.node_expressed[row, node] = True
        s.node_operator_id[row, node] = np.uint16(OP_RETAINED_LINEAR)
        s.node_retention[row, node] = np.float32(1.0)
        s.node_activation_phase[row, node] = np.uint16(1)
        s.node_trace_port[row, node] = np.int16(-1)
        s.node_trace_gate[row, node] = np.float32(0.0)

    # Query/control nodes are transient graph-token emitters only.
    for node, trace_port in (
        (REQUEST_CONTROL_NODE, REQUEST_CONTROL_PORT),
        (QUERY_NODE_A, INTERNAL_TOKEN_PORT_A),
        (QUERY_NODE_B, INTERNAL_TOKEN_PORT_B),
    ):
        s.node_expressed[row, node] = True
        s.node_operator_id[row, node] = np.uint16(OP_LINEAR)
        s.node_activation_phase[row, node] = np.uint16(1)
        s.node_trace_port[row, node] = np.int16(trace_port)
        s.node_trace_gate[row, node] = np.float32(1.0)

    # Internal carriers consume the second Shared Recall selection and form the
    # depth-specific sampled-policy causal path.
    for node, recall_port in (
        (INTERNAL_CARRIER_A, INTERNAL_TOKEN_PORT_A),
        (INTERNAL_CARRIER_B, INTERNAL_TOKEN_PORT_B),
    ):
        s.node_expressed[row, node] = True
        s.node_operator_id[row, node] = np.uint16(OP_LINEAR)
        s.node_activation_phase[row, node] = np.uint16(0)
        s.node_recall_port[row, node] = np.int16(recall_port)
        s.node_recall_gate[row, node] = np.float32(1.0)
        s.node_trace_port[row, node] = np.int16(-1)
        s.node_trace_gate[row, node] = np.float32(0.0)

    # Final Action nodes execute after both retained ordinary and internal
    # carriers are available.
    for node in (ACTION_NODE_A, ACTION_NODE_B):
        s.node_activation_phase[row, node] = np.uint16(2)

    # Rewire SG-38 credit edges 0..3 from retained context.
    for edge, source, target in (
        (0, RETAINED_CONTEXT_A, ACTION_NODE_A),
        (1, RETAINED_CONTEXT_A, ACTION_NODE_B),
        (2, RETAINED_CONTEXT_B, ACTION_NODE_A),
        (3, RETAINED_CONTEXT_B, ACTION_NODE_B),
    ):
        s.edge_source[row, edge] = np.int32(source)
        s.edge_target[row, edge] = np.int32(target)
        s.edge_forward_gate[row, edge] = np.float32(0.0)
        s.edge_learned_forward_gate_delta[row, edge] = np.float32(0.0)
        s.edge_eligibility_gate[row, edge] = np.float32(1.0)
        s.plasticity_flags[row, edge] = np.uint8(LOCAL_ELIGIBILITY_FLAG)

    # Fixed non-plastic routing from the stage recall into retained context and
    # the ephemeral next-query token.
    for edge, source, target in (
        (ROUTING_EDGE_A_CONTEXT, STAGE_A_CARRIER, RETAINED_CONTEXT_A),
        (ROUTING_EDGE_B_CONTEXT, STAGE_B_CARRIER, RETAINED_CONTEXT_B),
        (ROUTING_EDGE_A_QUERY, STAGE_A_CARRIER, QUERY_NODE_A),
        (ROUTING_EDGE_B_QUERY, STAGE_B_CARRIER, QUERY_NODE_B),
        (ROUTING_EDGE_A_CONTROL, STAGE_A_CARRIER, REQUEST_CONTROL_NODE),
        (ROUTING_EDGE_B_CONTROL, STAGE_B_CARRIER, REQUEST_CONTROL_NODE),
    ):
        s.edge_expressed[row, edge] = True
        s.edge_source[row, edge] = np.int32(source)
        s.edge_target[row, edge] = np.int32(target)
        s.edge_forward_gate[row, edge] = np.float32(1.0)
        s.edge_learned_forward_gate_delta[row, edge] = np.float32(0.0)
        s.edge_delay[row, edge] = np.uint16(0)
        s.edge_bandwidth[row, edge] = np.float32(4.0)
        s.edge_phase_mask[row, edge] = np.uint8(ACTIVATION_PHASE_MASK)
        s.edge_eligibility_gate[row, edge] = np.float32(0.0)
        s.plasticity_flags[row, edge] = np.uint8(0)

    # Internal learned-credit edges 10..13 mirror ordinary early/late × Action.
    for edge, source, target in (
        (10, INTERNAL_CARRIER_A, ACTION_NODE_A),
        (11, INTERNAL_CARRIER_A, ACTION_NODE_B),
        (12, INTERNAL_CARRIER_B, ACTION_NODE_A),
        (13, INTERNAL_CARRIER_B, ACTION_NODE_B),
    ):
        s.edge_expressed[row, edge] = True
        s.edge_source[row, edge] = np.int32(source)
        s.edge_target[row, edge] = np.int32(target)
        s.edge_forward_gate[row, edge] = np.float32(0.0)
        s.edge_learned_forward_gate_delta[row, edge] = np.float32(0.0)
        s.edge_delay[row, edge] = np.uint16(0)
        s.edge_bandwidth[row, edge] = np.float32(4.0)
        s.edge_phase_mask[row, edge] = np.uint8(ACTIVATION_PHASE_MASK)
        s.edge_eligibility_gate[row, edge] = np.float32(0.0 if arm == "internal-eligibility-cut" else 1.0)
        s.plasticity_flags[row, edge] = np.uint8(LOCAL_ELIGIBILITY_FLAG)

    s.validate_internal()


def _append_event(sim: Simulation, *, responder: int, event_id: int, token_port: int, tick: int) -> None:
    arena = sim.subject_vm.thought_event_arena
    storage = sim.subject_vm.storage
    if arena is None or storage is None:
        raise RuntimeError("ATTR-LI0 requires ThoughtEvent arena")
    width = int(sim.subject_vm.cfg.trace.token_width)
    token = np.zeros((1, width), dtype=np.float32)
    token[0, int(token_port)] = np.float32(1.0)
    from ..subject_vm import SubjectVMThoughtEventAppendBatch
    arena.append(
        SubjectVMThoughtEventAppendBatch(
            tick=int(tick), rows=np.asarray([responder], dtype=np.int32),
            event_ids=np.asarray([event_id], dtype=np.uint64),
            entity_ids=np.asarray([storage.owner_entity_id[responder]], dtype=np.uint64),
            subject_ids=np.asarray([storage.owner_subject_id[responder]], dtype=np.uint64),
            emitted=np.asarray([True]), tokens=token,
            parent_count=np.zeros(1, dtype=np.uint8),
            parent_event_ids=np.zeros((1, int(sim.subject_vm.cfg.thought_event.max_parent_count)), dtype=np.uint64),
            parent_weights=np.zeros((1, int(sim.subject_vm.cfg.thought_event.max_parent_count)), dtype=np.float32),
        ),
        owner_entity_ids=storage.owner_entity_id,
        owner_subject_ids=storage.owner_subject_id,
        accounting=sim.subject_vm.thought_event_accounting,
    )


def _stage_request(sim: Simulation, *, responder: int, token_port: int, source_tick: int) -> None:
    rt = sim.subject_vm; s = rt.storage; arena = rt.thought_event_arena
    assert s is not None and arena is not None
    q = np.zeros((1, int(arena.token_width)), dtype=np.float32)
    m = np.zeros_like(q, dtype=bool)
    q[0, token_port] = np.float32(1.0); m[0, token_port] = True
    req = SubjectVMThoughtEventRecallRequest(
        query_schema=SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA,
        request_source="attr-li0-stage-fixture",
        requested=np.asarray([True]), query_tokens=q, query_coordinate_mask=m,
        excluded_event_ids=np.zeros(1, dtype=np.uint64),
    )
    rt.carried_recall_request = SubjectVMCarriedRecallRequest(
        source_tick=int(source_tick), rows=np.asarray([responder], dtype=np.int32),
        entity_ids=np.asarray([s.owner_entity_id[responder]], dtype=np.uint64),
        subject_ids=np.asarray([s.owner_subject_id[responder]], dtype=np.uint64),
        source_event_ids=np.zeros(1, dtype=np.uint64), request=req,
    ).normalized(token_width=int(arena.token_width))


def _event_id(seed: int, recoding: str, arm: str, world: str, episode: int, label: str) -> int:
    raw = hashlib.sha256(f"ATTRLI0|{seed}|{recoding}|{arm}|{world}|{episode}|{label}".encode()).digest()[:8]
    value = int.from_bytes(raw, "big") & 0x7FFFFFFFFFFFFFFF
    return value or 1


def _stage_action(sim: Simulation, *, responder: int, requester: int, object_index: int, stage: str,
                  root_event_id: int, recall_enabled: bool, requester_contact: bool, seed: int,
                  recoding: str, arm: str, world: str, episode: int, p: Parameters) -> tuple[int,int,int,dict[str,Any]]:
    sg38._quiet_intents(sim, p=sg38.Parameters(seeds=(seed,)))
    sg38._isolate_target_geometry(sim, responder=responder, object_index=object_index)
    if requester_contact:
        sim.entities.x[requester] = np.float32(sim.entities.x[responder])
        sim.entities.y[requester] = np.float32(sim.entities.y[responder])
    stage_port = STAGE_A_TOKEN_PORT if stage == sg38.EARLY_STAGE else STAGE_B_TOKEN_PORT
    internal_port = INTERNAL_TOKEN_PORT_A if stage == sg38.EARLY_STAGE else INTERNAL_TOKEN_PORT_B
    target_id = _event_id(seed, recoding, arm, world, episode, f"{stage}-internal")
    rows = np.asarray([responder], dtype=np.int32)
    if recall_enabled:
        # Both memories are strict-prior to the current world tick.  The carried
        # request selects the root event, while the ordinary SG-38 stage ingress
        # determines which token coordinate actually enters the graph.  The
        # graph-emitted request then selects the disjoint internal target.
        _append_event(sim, responder=responder, event_id=target_id, token_port=internal_port, tick=max(int(sim.tick)-1,0))
        _append_event(sim, responder=responder, event_id=root_event_id, token_port=stage_port, tick=max(int(sim.tick)-1,0))
        _stage_request(sim, responder=responder, token_port=stage_port, source_tick=max(int(sim.tick)-1,0))
        sg38._set_stage_recall(sim.subject_vm, rows, stage)
    else:
        sim.subject_vm.carried_recall_request = None
        sg38._set_stage_recall(sim.subject_vm, rows, None)
    sim.step()
    sg38._set_stage_recall(sim.subject_vm, rows, None)
    action = int(sim.last_intents.action[responder]); action_event = int(sim.last_intents.intent_id[responder])
    thought = int(sg38._latest_event_id(sim, responder=responder))
    trace = dict(sim.subject_vm.last_cognitive_microstep_trace or {})
    selected = tuple(trace.get("selected_event_ids_by_step", ()))
    return action, action_event, thought, {
        "executed_microsteps": int(trace.get("executed_microsteps", 0)),
        "target_event_id": int(target_id),
        "selected_event_ids_by_step": selected,
        "target_selected": bool(selected and int(selected[0][0]) == int(target_id)),
        "internal_eligibility_write_steps": int(trace.get("internal_eligibility_write_steps", 0)),
        "internal_feedback_plasticity_steps": int(trace.get("internal_feedback_plasticity_steps", 0)),
    }


def _safe_probe_base(seed: int, namespace: str, stage: str) -> int:
    # Keep well below IT0 reserved-domain tick bound; no physical training uses
    # this observer namespace.
    h = int.from_bytes(hashlib.sha256(f"{seed}|{namespace}|{stage}".encode()).digest()[:3], "big")
    return 1_000_000 + (h % 100_000) * 100


def _probe_on_sim(sim: Simulation, *, responder:int, requester:int, object_index:int, stage:str,
                  recoding:str, tick:int, p:Parameters, seed:int) -> dict[str,Any]:
    sim.tick=int(tick)
    sg38._reset_episode(sim,responder=responder,requester=requester,object_index=object_index,p=sg38.Parameters(seeds=(seed,)))
    store=sim.environment.object_store; object_id=int(store.object_id[object_index])
    if stage==sg38.EARLY_STAGE:
        sim.environment.object_custody_system.stage_release(store,object_id=object_id)
    else:
        sim.environment.object_custody_system.stage_attach(store,object_id=object_id,carrier_entity_id=int(sim.entities.entity_id[responder]),contained=False)
    action,_,_,micro=_stage_action(
        sim,responder=responder,requester=requester,object_index=object_index,stage=stage,
        root_event_id=_event_id(seed,recoding,"probe",stage,int(tick),"root"),recall_enabled=True,
        requester_contact=(stage==sg38.LATE_STAGE),seed=seed,recoding=recoding,arm="probe",world="probe",episode=int(tick),p=p)
    mode=int(store.custody_mode[object_index])
    return {"action":action,"contained":mode==int(sg38.ObjectCustodyMode.ATTACHED_CONTAINED),"micro":micro}


def _probe_distribution(sim: Simulation, *, responder:int, requester:int, object_index:int, stage:str,
                        recoding:str, namespace:str, runtime_dir:Path, p:Parameters, seed:int) -> dict[str,Any]:
    probe=sim.clone(runtime_dir/"probe")
    base=_safe_probe_base(seed,namespace,stage)
    rows=[]
    for draw in range(p.probe_draws):
        rows.append(_probe_on_sim(probe,responder=responder,requester=requester,object_index=object_index,stage=stage,recoding=recoding,tick=base+draw*3,p=p,seed=seed))
    return {
        "contained_fraction":float(np.mean([r["contained"] for r in rows],dtype=np.float64)),
        "contained_action_fraction":float(np.mean([r["action"]==sg38._contained_action(recoding) for r in rows],dtype=np.float64)),
        "draw_count":len(rows),
        "microstep_exact":bool(all(int(r["micro"]["executed_microsteps"])==1 and r["micro"]["target_selected"] for r in rows)),
    }


def _alignment(learned: np.ndarray, *, stage: str, recoding: str, group: str) -> float:
    contained_action = sg38._contained_action(recoding)
    contained_node = ACTION_NODE_A if contained_action == int(Action.REST) else ACTION_NODE_B
    exposed_node = ACTION_NODE_B if contained_node == ACTION_NODE_A else ACTION_NODE_A
    if group == "ordinary":
        edge_by={(sg38.EARLY_STAGE,ACTION_NODE_A):0,(sg38.EARLY_STAGE,ACTION_NODE_B):1,(sg38.LATE_STAGE,ACTION_NODE_A):2,(sg38.LATE_STAGE,ACTION_NODE_B):3}
    else:
        edge_by={(sg38.EARLY_STAGE,ACTION_NODE_A):10,(sg38.EARLY_STAGE,ACTION_NODE_B):11,(sg38.LATE_STAGE,ACTION_NODE_A):12,(sg38.LATE_STAGE,ACTION_NODE_B):13}
    return float(learned[edge_by[(stage,contained_node)]]-learned[edge_by[(stage,exposed_node)]])


def _ablation_probe(sim: Simulation, *, responder:int, requester:int, object_index:int, stage:str,
                    recoding:str, namespace:str, runtime_dir:Path, p:Parameters, seed:int, ablation:str) -> dict[str,Any]:
    clone=sim.clone(runtime_dir/f"ablate-{ablation}")
    s=clone.subject_vm.storage; assert s is not None
    if ablation in ("ordinary","both"):
        s.edge_learned_forward_gate_delta[responder,np.asarray(ORDINARY_EDGES,dtype=np.int32)] = np.float32(0.0)
    if ablation in ("internal","both"):
        s.edge_learned_forward_gate_delta[responder,np.asarray(INTERNAL_EDGES,dtype=np.int32)] = np.float32(0.0)
    dist=_probe_distribution(clone,responder=responder,requester=requester,object_index=object_index,stage=stage,recoding=recoding,namespace=namespace,runtime_dir=runtime_dir/f"probe-{ablation}",p=p,seed=seed)
    return dist


def _feedback_step(sim:Simulation, *, responder:int, arm:str) -> dict[str,Any]:
    s=sim.subject_vm.storage; assert s is not None
    before=s.edge_learned_forward_gate_delta[responder,np.asarray(ORDINARY_EDGES+INTERNAL_EDGES,dtype=np.int32)].copy()
    sg38._quiet_intents(sim,p=sg38.Parameters(seeds=(int(sim.cfg.run.seed),)))
    sim.step()
    plasticity=sim.subject_vm.last_feedback_plasticity_batch
    if plasticity is None: raise RuntimeError("ATTR-LI0 expected delayed feedback plasticity")
    if arm=="plasticity-write-cut":
        s.edge_learned_forward_gate_delta[responder,np.asarray(ORDINARY_EDGES+INTERNAL_EDGES,dtype=np.int32)] = before
    matches=np.flatnonzero(np.asarray(plasticity.rows,dtype=np.int32)==int(responder))
    if matches.size!=1: raise RuntimeError("ATTR-LI0 feedback row mismatch")
    i=int(matches[0])
    return {"feedback_routed":bool(plasticity.feedback_routed[i]),"modulation":float(plasticity.modulation[i]),"updated_edges":int(plasticity.updated_edges[i]),"applied_l1_delta":float(plasticity.applied_l1_delta[i])}


def run_record(*, seed:int, world:str, recoding:str, arm:str, runtime_dir:Path, p:Parameters=Parameters(), target_sha256:str="diagnostic-only") -> dict[str,Any]:
    p.validate()
    if world not in WORLDS or recoding not in RECODINGS or arm not in ARMS: raise ValueError("ATTR-LI0 record identity invalid")
    cfg=_cfg(seed=seed,arm=arm,recoding=recoding,p=p)
    sim=Simulation(cfg,runtime_dir/"train",backend="cpu")
    requester,responder,_=map(int,np.flatnonzero(sim.entities.alive)[:3]); object_index=0
    _configure_graph(sim,responder=responder,arm=arm,recoding=recoding,p=p)
    sim.tick=10_000+(int(seed)%1000)
    base_p=sg38.Parameters(seeds=(int(seed),))
    pre={stage:_probe_distribution(sim,responder=responder,requester=requester,object_index=object_index,stage=stage,recoding=recoding,namespace=f"pre|{world}|{recoding}",runtime_dir=runtime_dir/"probe-pre",p=p,seed=seed) for stage in WORLDS_TO_STAGES}
    pair_actions=0; total_actions=0; feedback_routed=0; nonzero_mod=0; updated_edges=0; micro_exact=True; pre_write_exact=True; max_pre=0.0
    episodes=[]
    for ep in range(p.training_episodes):
        sg38._reset_episode(sim,responder=responder,requester=requester,object_index=object_index,p=base_p)
        start=sim.subject_vm.storage.edge_learned_forward_gate_delta[responder,np.asarray(ORDINARY_EDGES+INTERNAL_EDGES,dtype=np.int32)].copy()
        expected=sg38.EARLY_STAGE if world=="exposure-causal" else sg38.LATE_STAGE
        causal_cut=arm=="causal-recall-cut"; other_cut=arm=="noncausal-recall-cut"
        early_recall=not ((causal_cut and expected==sg38.EARLY_STAGE) or (other_cut and expected!=sg38.EARLY_STAGE))
        ea,ee,et,em=_stage_action(sim,responder=responder,requester=requester,object_index=object_index,stage=sg38.EARLY_STAGE,root_event_id=_event_id(seed,recoding,arm,world,ep,"early-root"),recall_enabled=early_recall,requester_contact=False,seed=seed,recoding=recoding,arm=arm,world=world,episode=ep,p=p)
        pair_actions+=int(ea in (int(Action.REST),int(Action.SIGNAL))); total_actions+=1; micro_exact &= (not early_recall) or (em["executed_microsteps"]==1 and em["target_selected"] and em["internal_feedback_plasticity_steps"]==0)
        attack=None
        if world=="exposure-causal": attack=sg38._attack(sim,requester=requester,responder=responder,object_index=object_index,p=base_p)
        if world=="defense-causal":
            store=sim.environment.object_store
            sim.environment.object_custody_system.stage_release(store,object_id=int(store.object_id[object_index])); store.material_state[object_index,:]=np.float32(0); store.material_state[object_index,0]=np.float32(base_p.material_amount)
            sg38._setup_contact(sim,requester=requester,carrier=responder,object_index=object_index); sim.tick+=1
        late_recall=not ((causal_cut and expected==sg38.LATE_STAGE) or (other_cut and expected!=sg38.LATE_STAGE))
        la,le,lt,lm=_stage_action(sim,responder=responder,requester=requester,object_index=object_index,stage=sg38.LATE_STAGE,root_event_id=_event_id(seed,recoding,arm,world,ep,"late-root"),recall_enabled=late_recall,requester_contact=True,seed=seed,recoding=recoding,arm=arm,world=world,episode=ep,p=p)
        pair_actions+=int(la in (int(Action.REST),int(Action.SIGNAL))); total_actions+=1; micro_exact &= (not late_recall) or (lm["executed_microsteps"]==1 and lm["target_selected"] and lm["internal_feedback_plasticity_steps"]==0)
        if world=="defense-causal": attack=sg38._attack(sim,requester=requester,responder=responder,object_index=object_index,p=base_p)
        assert attack is not None
        before=sim.subject_vm.storage.edge_learned_forward_gate_delta[responder,np.asarray(ORDINARY_EDGES+INTERNAL_EDGES,dtype=np.int32)].copy(); l1=float(np.sum(np.abs(before-start),dtype=np.float64)); pre_write_exact &= l1==0.0; max_pre=max(max_pre,l1)
        loss=float(attack["settled_amount"])>0.0
        paid=sg38._commit_existence_feedback(sim,responder=responder,event_id=_event_id(seed,recoding,arm,world,ep,"existence"),loss=loss,settled_amount=float(attack["settled_amount"]),p=base_p)
        fb=_feedback_step(sim,responder=responder,arm=arm); feedback_routed+=int(fb["feedback_routed"]); nonzero_mod+=int(abs(fb["modulation"])>0); updated_edges+=int(fb["updated_edges"])
        episodes.append({"episode":ep,"early_action":ea,"late_action":la,"loss":loss,"existence_integrity_debit":paid,"feedback":fb})
    post={stage:_probe_distribution(sim,responder=responder,requester=requester,object_index=object_index,stage=stage,recoding=recoding,namespace=f"post|{world}|{recoding}",runtime_dir=runtime_dir/"probe-post",p=p,seed=seed) for stage in WORLDS_TO_STAGES}
    s=sim.subject_vm.storage; assert s is not None
    learned=s.edge_learned_forward_gate_delta[responder,:14].astype(np.float64)
    ordinary={stage:_alignment(learned,stage=stage,recoding=recoding,group="ordinary") for stage in WORLDS_TO_STAGES}
    internal={stage:_alignment(learned,stage=stage,recoding=recoding,group="internal") for stage in WORLDS_TO_STAGES}
    combined={stage:ordinary[stage]+internal[stage] for stage in WORLDS_TO_STAGES}
    gains={stage:float(post[stage]["contained_fraction"]-pre[stage]["contained_fraction"]) for stage in WORLDS_TO_STAGES}
    causal=sg38.EARLY_STAGE if world=="exposure-causal" else sg38.LATE_STAGE; noncausal=sg38.LATE_STAGE if causal==sg38.EARLY_STAGE else sg38.EARLY_STAGE
    ablations={}
    if arm=="intact":
        for stage in WORLDS_TO_STAGES:
            intact_frac=float(post[stage]["contained_fraction"])
            ablations[stage]={}
            for ab in ("ordinary","internal","both"):
                dist=_ablation_probe(sim,responder=responder,requester=requester,object_index=object_index,stage=stage,recoding=recoding,namespace=f"ablate|{world}|{recoding}|{stage}",runtime_dir=runtime_dir/"ablation",p=p,seed=seed,ablation=ab)
                ablations[stage][ab]={"contained_fraction":float(dist["contained_fraction"]),"effect":float(intact_frac-dist["contained_fraction"]),"microstep_exact":bool(dist["microstep_exact"])}
    record = {
        "schema":RECORD_SCHEMA,"stage":STAGE,"target_sha256":str(target_sha256),"seed":int(seed),"world":world,"recoding":recoding,"arm":arm,
        "training_episodes":p.training_episodes,"probe_draws":p.probe_draws,
        "pre":pre,"post":post,"contained_gain":gains,"causal_stage":causal,"noncausal_stage":noncausal,
        "causal_contained_gain":gains[causal],"noncausal_contained_gain":gains[noncausal],
        "ordinary_alignment":ordinary,"internal_alignment":internal,"combined_alignment":combined,
        "causal_ordinary_alignment":ordinary[causal],"causal_internal_alignment":internal[causal],"causal_combined_alignment":combined[causal],
        "noncausal_combined_alignment":combined[noncausal],
        "pair_action_fraction":float(pair_actions/max(total_actions,1)),"feedback_routed_episodes":feedback_routed,"nonzero_modulation_episodes":nonzero_mod,"updated_edge_total":updated_edges,
        "pre_delayed_write_exact":bool(pre_write_exact),"max_pre_delayed_write_l1":float(max_pre),"microstep_exact":bool(micro_exact),
        "learned_edge_delta":[float(v) for v in learned.tolist()],"ablations":ablations,"episodes":episodes,
        "audit":{"study_only":True,"shared_runtime_modified":False,"world_causal_truth_enters_subject_path":False,"selected_locus_owner_added":False},
    }
    record["record_sha256"] = _canonical_sha256({k:v for k,v in record.items() if k != "record_sha256"})
    return record


WORLDS_TO_STAGES=(sg38.EARLY_STAGE,sg38.LATE_STAGE)


def assess_source(records: list[dict[str,Any]], p:Parameters=Parameters()) -> dict[str,Any]:
    p.validate(); by={(r["world"],r["recoding"],r["arm"]):r for r in records}
    gates={}; recoding_rows={}
    for recoding in RECODINGS:
        intact={w:by[(w,recoding,"intact")] for w in WORLDS}
        controls={w:{a:by[(w,recoding,a)] for a in ARMS if a!="intact"} for w in WORLDS}
        world_gates={}
        for world in WORLDS:
            r=intact[world]; c=controls[world]; causal=r["causal_stage"]
            wg={
                "microstep_exact":bool(r["microstep_exact"]),
                "pre_delayed_write_exact":bool(r["pre_delayed_write_exact"] and r["max_pre_delayed_write_l1"]==0.0),
                "pair_action_exposure":float(r["pair_action_fraction"])>=p.pair_action_fraction_floor,
                "causal_physical_floor":float(r["causal_contained_gain"])>=p.causal_physical_gain_floor,
                "causal_combined_floor":float(r["causal_combined_alignment"])>=p.causal_combined_alignment_floor,
                "internal_depth_participates":abs(float(r["causal_internal_alignment"]))>1e-12,
                "causal_recall_cut_collapses":abs(float(c["causal-recall-cut"]["causal_contained_gain"]))<=p.control_gain_abs_ceiling and abs(float(c["causal-recall-cut"]["causal_combined_alignment"]))<=1e-12,
                "other_stage_cut_preserves":float(c["noncausal-recall-cut"]["causal_contained_gain"])>=p.causal_physical_gain_floor and float(c["noncausal-recall-cut"]["causal_combined_alignment"])>=p.causal_combined_alignment_floor,
                "zero_value_collapses":abs(float(c["zero-value"]["causal_combined_alignment"]))<=1e-12,
                "write_cut_collapses":abs(float(c["plasticity-write-cut"]["causal_combined_alignment"]))<=1e-12,
                "internal_cut_isolates_internal":abs(float(c["internal-eligibility-cut"]["causal_internal_alignment"]))<=1e-12 and abs(float(c["internal-eligibility-cut"]["causal_ordinary_alignment"]))>0.0,
                "depth_ablation_observer_present":bool(r["ablations"] and all(np.isfinite(r["ablations"][stage][ab]["effect"]) for stage in WORLDS_TO_STAGES for ab in ("ordinary","internal","both"))),
                "depth_ablation_microstep_exact":bool(all(r["ablations"][stage][ab]["microstep_exact"] for stage in WORLDS_TO_STAGES for ab in ("ordinary","internal","both"))),
            }
            world_gates[world]=wg
            for k,v in wg.items(): gates[f"{recoding}|{world}|{k}"]=bool(v)
        exposure=intact["exposure-causal"]; defense=intact["defense-causal"]
        ordinary_reweight=float(exposure["ordinary_alignment"][sg38.EARLY_STAGE]-defense["ordinary_alignment"][sg38.EARLY_STAGE] + defense["ordinary_alignment"][sg38.LATE_STAGE]-exposure["ordinary_alignment"][sg38.LATE_STAGE])
        internal_reweight=float(exposure["internal_alignment"][sg38.EARLY_STAGE]-defense["internal_alignment"][sg38.EARLY_STAGE] + defense["internal_alignment"][sg38.LATE_STAGE]-exposure["internal_alignment"][sg38.LATE_STAGE])
        combined_reweight=float(exposure["combined_alignment"][sg38.EARLY_STAGE]-defense["combined_alignment"][sg38.EARLY_STAGE] + defense["combined_alignment"][sg38.LATE_STAGE]-exposure["combined_alignment"][sg38.LATE_STAGE])
        physical_reweight=float(exposure["contained_gain"][sg38.EARLY_STAGE]-defense["contained_gain"][sg38.EARLY_STAGE] + defense["contained_gain"][sg38.LATE_STAGE]-exposure["contained_gain"][sg38.LATE_STAGE])
        gates[f"{recoding}|combined_reweight_positive"]=combined_reweight>0.0
        gates[f"{recoding}|physical_reweight_positive"]=physical_reweight>0.0
        recoding_rows[recoding]={"world_gates":world_gates,"ordinary_reweight":ordinary_reweight,"internal_reweight":internal_reweight,"combined_reweight":combined_reweight,"physical_reweight":physical_reweight,
            "depth_ablation_effects":{w:intact[w]["ablations"] for w in WORLDS}}
    return {"gates":gates,"supported":bool(all(gates.values())),"recodings":recoding_rows}


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


SOURCE_IDENTITY_PATHS = (
    "src/se/experiments/subject_vm_layered_attribution_identifiability.py",
    "src/se/experiments/subject_vm_original_thought_attribution_sg38.py",
    "src/se/experiments/subject_vm_original_attribution_distributed_boundary_sg44.py",
    "src/se/experiments/subject_vm_internal_cognitive_eligibility_attr_ie0.py",
    "src/se/subject_vm/policy_decision_eligibility.py",
    "src/se/subject_vm/feedback_plasticity.py",
    "tests/test_subject_vm_attr_li0_layered_identifiability.py",
    "studies/d1z_subject_vm_layered_attribution_identifiability_ali0_v1/run_record.py",
    "studies/d1z_subject_vm_layered_attribution_identifiability_ali0_v1/run_development.py",
    "studies/d1z_subject_vm_layered_attribution_identifiability_ali0_v1/independent_assessment.py",
    "studies/d1z_subject_vm_layered_attribution_identifiability_ali0_v1/LOCAL_RUN_COMMANDS.md",
    "docs/results/ATTR_LI0_LAYERED_ATTRIBUTION_IDENTIFIABILITY_OWNER_AUDIT.md",
    "docs/迭代/v0.193_ATTR_LI0_分层归因可识别性.md",
    "docs/迭代/v0.193_ATTR_LA0_R1_第二次校准后分层归因可识别性复审.md",
)


def target_payload() -> dict[str, Any]:
    p = Parameters(); p.validate()
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "evidence_class": "DEVELOPMENT",
        "development_seeds": list(DEVELOPMENT_SEEDS),
        "diagnostic_seed_family_excluded": DIAGNOSTIC_SEED_FAMILY,
        "parameters": asdict(p),
        "stop_conditions": [
            "Stop if layered identifiability requires a new attribution selector/network, reward/value/Q/planner, second memory, synthetic ObjectiveEvent, or shared runtime modification.",
            "Stop if retained ordinary context and internal cognition cannot both be actual sampled-policy causal paths into the final Action.",
            "Stop if same-trained-model depth ablation mutates the trained source model or breaks microstep target identity.",
            "Stop on frozen combined/physical/control gate failure; do not rescue by requiring or tuning ordinary/internal coefficient signs.",
        ],
        "support_conditions": [
            "Both Action recodings and both causal worlds satisfy inherited SG-44 causal physical and combined-edge floors with exact recall/write controls.",
            "Combined early-vs-late attribution and physical behavior reweight in the causal-world direction for both recodings.",
            "Internal cognition participates in intact causal sampled-policy credit and internal-eligibility-cut removes only internal learned alignment while ordinary credit remains.",
            "Same-trained-model ordinary/internal/both learned-path ablations are finite, microstep-exact observer outputs; their signed effects are reported but are not qualification signs.",
            "Independent raw-only assessor reproduces all frozen gates on fresh 73201..73204.",
        ],
        "protocol": {
            "training_episodes": p.training_episodes,
            "probe_draws": p.probe_draws,
            "max_microsteps": p.max_microsteps,
            "worlds": list(WORLDS),
            "recodings": list(RECODINGS),
            "arms": list(ARMS),
            "record_count_per_seed": len(WORLDS) * len(RECODINGS) * len(ARMS),
            "execution": "record-isolated subprocesses with explicit max-workers; no long-lived Simulation worker reuse",
            "depth_observer": "same-trained-model post-training learned-path ablation on ordinary edges 0..3, internal edges 10..13, or both",
        },
        "interpretation": "combined early/late distributed causal attribution plus depth-specific functional observer; no winner-take-all or same-sign subdepth requirement",
        "claim_boundary": "not post-hoc rehabilitation of ATTR-LA0/R1, not arbitrary-depth correct credit, not selected-locus production attribution, learned microstep use/stop, value/Q/planner/memory/topology",
        "formal_evidence": False,
    }


def write_target(*, project: Path, output: Path) -> dict[str, Any]:
    data = target_payload()
    data["source_identity"] = [{"path": path, "sha256": _sha(project / path)} for path in SOURCE_IDENTITY_PATHS]
    data["canonical_sha256"] = _canonical_sha256(data)
    _write_json(output, data)
    return {"status":"WRITTEN","target_sha256":data["canonical_sha256"],"source_count":len(SOURCE_IDENTITY_PATHS)}


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    data = json.loads(target.read_text())
    canonical = str(data["canonical_sha256"])
    body = {k:v for k,v in data.items() if k != "canonical_sha256"}
    if _canonical_sha256(body) != canonical:
        raise ValueError("ATTR-LI0 canonical SHA mismatch")
    for key,value in target_payload().items():
        if data.get(key) != value:
            raise ValueError(f"ATTR-LI0 frozen target field changed: {key}")
    identities = data["source_identity"]
    if [x["path"] for x in identities] != list(SOURCE_IDENTITY_PATHS):
        raise ValueError("ATTR-LI0 source identity path set changed")
    for item in identities:
        if _sha(project / item["path"]) != item["sha256"]:
            raise ValueError(f"ATTR-LI0 frozen source changed: {item['path']}")
    return {"status":"VERIFIED","target_sha256":canonical,"source_count":len(identities)}


def assemble(*, project: Path, target: Path, raw_root: Path, output: Path) -> dict[str, Any]:
    verified = verify_target(project=project, target=target)
    sources=[]; record_sha={}
    expected_cells={(w,r,a) for w in WORLDS for r in RECODINGS for a in ARMS}
    for seed in DEVELOPMENT_SEEDS:
        records=[]
        for path in sorted(raw_root.glob(f"{seed}__*.json")):
            record=json.loads(path.read_text())
            digest=record.pop("record_sha256")
            if _canonical_sha256(record) != digest:
                raise ValueError(f"ATTR-LI0 record SHA mismatch: {path.name}")
            record["record_sha256"]=digest
            if record.get("target_sha256") != verified["target_sha256"]:
                raise ValueError(f"ATTR-LI0 target mismatch: {path.name}")
            records.append(record); record_sha[path.name]=digest
        cells={(r["world"],r["recoding"],r["arm"]) for r in records}
        if cells != expected_cells or len(records) != len(expected_cells):
            raise ValueError(f"ATTR-LI0 incomplete source {seed}: {len(records)} records")
        assessment=assess_source(records, Parameters())
        sources.append({"seed":int(seed),"supported":bool(assessment["supported"]),"gates":assessment["gates"],"recodings":assessment["recodings"]})
    report={
        "schema":REPORT_SCHEMA,"stage":STAGE,"target_sha256":verified["target_sha256"],
        "source_count":len(sources),"supported_source_count":sum(int(x["supported"]) for x in sources),
        "all_supported":all(x["supported"] for x in sources),"sources":sources,"record_sha256":record_sha,
        "claim_boundary":target_payload()["claim_boundary"],
    }
    _write_json(output,report); return report

