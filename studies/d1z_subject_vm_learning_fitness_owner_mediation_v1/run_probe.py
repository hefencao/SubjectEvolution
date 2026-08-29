"""Run one frozen paired seed and emit raw M0-M4 observer records only."""
from __future__ import annotations

import argparse
from dataclasses import replace
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from typing import Any

import numpy as np

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
sys.path.insert(0, str(PROJECT / "src"))
sys.path.insert(0, str(STUDY))

import se.subject_vm.runtime as runtime_module
from se.policy import Action
from se.runtime.reproduction import reproduction_energy_requirement
from contract import (
    ARM_SCHEMA, CONDITIONS, INITIAL_ENTITIES, MAX_ENTITIES, PANEL_SEEDS, PANEL_TICKS,
    RESULT_SUBDIR, THOUGHT_EVENT_CAPACITY, THOUGHT_EVENT_RETENTION_TICKS,
    canonical_sha256, verify_target,
)

BASE_PATH = PROJECT / "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py"
SPEC = importlib.util.spec_from_file_location("learning_fitness_natural_base", BASE_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("could not load natural trajectory observer")
BASE = importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(BASE)


def _lifecycle_safe_subject_vm_config() -> Any:
    cfg = BASE.subject_vm_config()
    cfg = replace(cfg, thought_event=replace(cfg.thought_event, capacity_per_subject=THOUGHT_EVENT_CAPACITY, retention_ticks=THOUGHT_EVENT_RETENTION_TICKS))
    if cfg.feedback_plasticity.emission_credit_binding_enabled or cfg.feedback_plasticity.emission_carrier_consumption_enabled:
        raise RuntimeError("owner mediation qualification requires E6 binding/consumption disabled")
    return cfg


def _sha_arrays(values: list[np.ndarray]) -> str:
    h = hashlib.sha256()
    for value in values: h.update(np.asarray(value).tobytes(order="C"))
    return h.hexdigest()


def _initial_world_hash(sim: Any) -> str:
    e = sim.entities
    return _sha_arrays([np.asarray(getattr(e, n)) for n in ("entity_id","lineage_id","alive","x","y","energy","integrity","fertility","generation","genotype")])


def _learned_state(storage: Any, row: int) -> tuple[str, float]:
    node = np.asarray(storage.node_learned_bias_delta[row], dtype=np.float32)
    edge = np.asarray(storage.edge_learned_forward_gate_delta[row], dtype=np.float32)
    return _sha_arrays([node, edge]), float(np.abs(node).sum(dtype=np.float64) + np.abs(edge).sum(dtype=np.float64))


def _softmax(logits: np.ndarray, mask: np.ndarray, temperature: float) -> np.ndarray:
    raw = np.asarray(logits, dtype=np.float64); valid = np.asarray(mask, dtype=bool)
    scaled = np.where(valid, raw / float(temperature), -np.inf)
    maximum = np.max(scaled, axis=1, keepdims=True)
    exp = np.where(valid, np.exp(scaled - maximum), 0.0)
    den = exp.sum(axis=1, keepdims=True)
    if np.any(den <= 0.0): raise ValueError("policy row without valid action")
    return exp / den


def _pre_snapshot(sim: Any) -> dict[int, dict[str, Any]]:
    e=sim.entities; storage=sim.subject_vm.storage
    if storage is None: raise RuntimeError("SubjectVM storage required")
    result={}
    for row in np.flatnonzero(e.alive).astype(np.int32).tolist():
        eid=int(e.entity_id[row]); sid=int(e.primary_subject_id[row])
        if int(storage.owner_entity_id[row]) != eid or int(storage.owner_subject_id[row]) != sid:
            raise RuntimeError("pre-step SubjectVM owner alignment mismatch")
        learned_sha, learned_l1=_learned_state(storage,row)
        req=float(np.asarray(reproduction_energy_requirement(e.genotype[np.asarray([row],dtype=np.int32)],sim.cfg),dtype=np.float64)[0])
        result[int(row)]={"entity_id":eid,"subject_id":sid,"lineage_id":int(e.lineage_id[row]),"generation":int(e.generation[row]),"pre_learned_state_sha256":learned_sha,"pre_learned_l1":learned_l1,"beginning_energy":float(e.energy[row]),"beginning_fertility":float(e.fertility[row]),"reproduction_requirement":req}
    return result


def _canonical_rows(sim: Any) -> tuple[list[dict[str, Any]], str]:
    intents=sim.last_intents; resolutions=sim.last_resolutions
    if intents is None or resolutions is None: return [], canonical_sha256([])
    n=int(np.asarray(intents.intent_id).size)
    subjects=getattr(intents,"proposer_subject_id",None); kinds=getattr(intents,"controller_kind",None); target_ids=getattr(intents,"target_entity_id",None); args_c=getattr(intents,"argument_coordinates",None); args_v=getattr(intents,"argument_values",None)
    subj=np.zeros(n,dtype=np.uint64) if subjects is None else np.asarray(subjects,dtype=np.uint64)
    kind=np.full(n,-1,dtype=np.int16) if kinds is None else np.asarray(kinds,dtype=np.int16)
    target=np.zeros(n,dtype=np.uint64) if target_ids is None else np.asarray(target_ids,dtype=np.uint64)
    rows=[]
    for i in range(n):
        rows.append({
            "entity_id":int(np.asarray(intents.carrier_id)[i]),"subject_id":int(subj[i]),"intent_id":int(np.asarray(intents.intent_id)[i]),"final_action":int(np.asarray(intents.action)[i]),"controller_kind":int(kind[i]),
            "target_index":int(np.asarray(intents.target_index)[i]),"target_entity_id":int(target[i]),"direction_x":int(np.asarray(intents.direction_x)[i]),"direction_y":int(np.asarray(intents.direction_y)[i]),
            "argument_coordinates":None if args_c is None else np.asarray(args_c)[i].tolist(),"argument_values":None if args_v is None else np.asarray(args_v)[i].tolist(),
            "resolution_success":bool(np.asarray(resolutions.success)[i]),"failure_reason":int(np.asarray(resolutions.failure_reason)[i]),
            "resource_delta":np.asarray(resolutions.resource_delta)[i].tolist(),"internal_resource_delta":np.asarray(resolutions.internal_resource_delta)[i].tolist(),"energy_cost":float(np.asarray(resolutions.energy_cost)[i]),
        })
    rows.sort(key=lambda x:(x["entity_id"],x["subject_id"],x["intent_id"]))
    return rows, canonical_sha256(rows)


def _accepted_parent_keys(sim: Any) -> set[tuple[int,int]]:
    plan=sim.last_birth_allocation
    if plan is None or not plan.size: return set()
    req=plan.requests
    return set(zip(np.asarray(req.parent_entity_ids,dtype=np.uint64).astype(int).tolist(),np.asarray(req.parent_subject_ids,dtype=np.uint64).astype(int).tolist(),strict=True))


def _tick_record(sim: Any, pre: dict[int,dict[str,Any]], record_index:int) -> dict[str,Any]:
    decision=sim.last_policy_decision
    if decision is None or decision.features is None or decision.action_mask is None:
        raise RuntimeError("full CPU policy diagnostics required")
    active=np.asarray(sim.last_active,dtype=np.int32)
    if set(active.tolist()) != set(pre): raise RuntimeError("last_active/pre-step row mismatch")
    logits=np.asarray(decision.logits,dtype=np.float64); mask=np.asarray(decision.action_mask,dtype=bool); probs=_softmax(logits,mask,sim.cfg.policy.temperature)
    features=np.asarray(decision.features,dtype=np.float64); policy_actions=np.asarray(decision.action,dtype=np.int16)
    canonical, world_sha=_canonical_rows(sim); can_by={(r['entity_id'],r['subject_id']):r for r in canonical}
    accepted=_accepted_parent_keys(sim); e=sim.entities; storage=sim.subject_vm.storage
    if storage is None: raise RuntimeError("storage required")
    owners=[]
    for i,row in enumerate(active.tolist()):
        base=dict(pre[int(row)]); key=(base['entity_id'],base['subject_id']); can=can_by.get(key)
        if can is None: raise RuntimeError("final canonical intent missing for active owner")
        post_sha=post_l1=None; post_energy=post_fertility=None
        if bool(storage.occupied[row]) and int(storage.owner_entity_id[row])==base['entity_id'] and int(storage.owner_subject_id[row])==base['subject_id']:
            post_sha,post_l1=_learned_state(storage,row)
        if int(e.entity_id[row])==base['entity_id'] and bool(e.alive[row]):
            post_energy=float(e.energy[row]); post_fertility=float(e.fertility[row])
        policy_energy=float(features[i,1])*float(sim.cfg.entities.max_energy); policy_fertility=float(features[i,3])
        item={
            **base,"post_learned_state_sha256":post_sha,"post_learned_l1":post_l1,
            "policy_energy":policy_energy,"policy_fertility":policy_fertility,"reproduction_eligible":bool(mask[i,int(Action.REPRODUCE)]),"reproduction_probability":float(probs[i,int(Action.REPRODUCE)]),"policy_selected_action":int(policy_actions[i]),
            **can,"policy_selected_matches_final_intent":int(policy_actions[i])==int(can['final_action']),
            "post_energy":post_energy,"post_fertility":post_fertility,"accepted_reproduction":key in accepted,
        }
        owners.append(item)
    owners.sort(key=lambda x:(x['entity_id'],x['subject_id']))
    return {"record_index":int(record_index),"tick":int(sim.tick),"ordinary_world_signature_sha256":world_sha,"owners":owners}


def _run_condition(*,seed:int,condition:str,output_dir:Path)->dict[str,Any]:
    if condition not in CONDITIONS: raise ValueError(condition)
    base=BASE.load_config("configs/mvp_small.json"); subject=_lifecycle_safe_subject_vm_config()
    cfg=replace(base,world=replace(base.world,initial_entities=INITIAL_ENTITIES,max_entities=MAX_ENTITIES),run=replace(base.run,seed=int(seed),ticks=PANEL_TICKS,metrics_period=PANEL_TICKS+1,checkpoint_period=PANEL_TICKS+1),subject_vm=subject)
    BASE.validate_config(cfg); output_dir.mkdir(parents=True,exist_ok=False)
    sim=BASE.Simulation(cfg,output_dir/"run",backend="cpu"); initial=np.flatnonzero(sim.entities.alive).astype(np.int32); world_sha=_initial_world_hash(sim); graph_sha=BASE.randomize_graph_structure(sim.subject_vm,initial,seed=int(seed))
    original=runtime_module.execute_activation
    if condition=="feedback_plasticity_write_cut":
        def cut_execute(*args:Any,**kwargs:Any)->Any: kwargs['enable_feedback_plasticity_writes']=False; return original(*args,**kwargs)
        runtime_module.execute_activation=cut_execute
    records=[]
    try:
        for idx in range(PANEL_TICKS):
            pre=_pre_snapshot(sim); sim.step(); records.append(_tick_record(sim,pre,idx))
    finally:
        runtime_module.execute_activation=original
    acc=sim.subject_vm.feedback_plasticity_accounting
    report={"schema":ARM_SCHEMA,"seed":int(seed),"condition":condition,"ticks_recorded":PANEL_TICKS,"initial_world_sha256":world_sha,"initial_graph_sha256":graph_sha,"feedback_plasticity_write_cut":condition=="feedback_plasticity_write_cut","cumulative_updated_targets":int(acc.updated_nodes+acc.updated_edges),"cumulative_applied_l1_delta":float(acc.total_applied_l1_delta),"observer_feedback_to_subject":False,"designer_fitness_or_reward":False,"tick_records":records}
    (output_dir/"observation_report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    return report


def run_seed_pair(*,target:Path,output_root:Path,seed:int)->dict[str,Any]:
    verify_target(project=PROJECT,target=target)
    if seed not in PANEL_SEEDS: raise ValueError("seed outside frozen panel")
    if output_root.name != RESULT_SUBDIR: raise ValueError("wrong result root")
    output_root.mkdir(parents=True,exist_ok=True); final=output_root/f"seed_{seed}"; partial=output_root/f"_partial_seed_{seed}"
    if final.exists() or partial.exists(): raise FileExistsError("pair exists; no resume/rerun")
    partial.mkdir()
    for condition in CONDITIONS: _run_condition(seed=seed,condition=condition,output_dir=partial/condition)
    manifest={"seed":seed,"conditions":list(CONDITIONS),"arm_reports":[f"{c}/observation_report.json" for c in CONDITIONS],"scientific_assessment_performed":False}
    (partial/"pair_manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n"); partial.rename(final)
    return {"seed":seed,"status":"raw_pair_complete_assessment_not_run"}


def main()->None:
    p=argparse.ArgumentParser(); p.add_argument('--target',required=True,type=Path); p.add_argument('--output-root',required=True,type=Path); p.add_argument('--seed',required=True,type=int); a=p.parse_args()
    print(json.dumps(run_seed_pair(target=a.target.resolve(),output_root=a.output_root.resolve(),seed=int(a.seed)),ensure_ascii=False))
if __name__=='__main__': main()
