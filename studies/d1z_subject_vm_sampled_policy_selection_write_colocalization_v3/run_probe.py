"""Run one frozen sampled-policy primary+write-opportunity arm; raw only."""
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

STUDY=Path(__file__).resolve().parent
PROJECT=STUDY.parents[1]
sys.path.insert(0,str(PROJECT/'src'))
sys.path.insert(0,str(STUDY))

from se.runtime.sim import Simulation
from se.subject_vm import (
    SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_POLICY_DECISION_SCHEMA,
    SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA,
)
from se.subject_vm import runtime as subject_vm_runtime_module
from contract import (
    ARM_SCHEMA, ASSIGNMENTS, CELLS, INITIAL_ENTITIES, MAX_ENTITIES, PANEL_TICKS,
    FEEDBACK_PLASTICITY_ELIGIBILITY_SOURCE_SCHEMA, POLICY_DECISION_ELIGIBILITY_SCHEMA,
    RESULT_SUBDIR, STATIC, THOUGHT_EVENT_CAPACITY, THOUGHT_EVENT_RETENTION_TICKS,
    assignment_indices, block_by_id, heredity_on, materialize_panel_arrays,
    panel_descriptor_sha, reciprocal_ok, replacement_index, selected_panel_descriptors,
    verify_target,
)

BASE_PATH=PROJECT/'studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py'
SPEC=importlib.util.spec_from_file_location('capability_qualified_selection_natural_base',BASE_PATH)
if SPEC is None or SPEC.loader is None: raise RuntimeError('could not load natural trajectory observer')
BASE=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(BASE)

EPS = 1e-12
CAPTURE_L1_RTOL = 1e-5
CAPTURE_L1_ATOL = 1e-7


def _close_sim(sim:Any|None)->None:
    if sim is None:return
    for owner in (getattr(sim,'knowledge',None),getattr(sim,'evolution_progress',None),getattr(sim,'metrics',None)):
        close=getattr(owner,'close',None)
        if callable(close): close()

def finalize_arm_directory(*,partial:Path,final:Path,simulation:Any|None)->None:
    if not partial.is_dir(): raise FileNotFoundError(partial)
    if final.exists(): raise FileExistsError(final)
    _close_sim(simulation)
    partial.rename(final)

def _subject_config()->Any:
    cfg=BASE.subject_vm_config()
    cfg=replace(
        cfg,
        inherit_structure_on_birth=True,
        thought_event=replace(cfg.thought_event,capacity_per_subject=THOUGHT_EVENT_CAPACITY,retention_ticks=THOUGHT_EVENT_RETENTION_TICKS),
        eligibility=replace(
            cfg.eligibility,
            policy_decision_schema=SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA,
        ),
        feedback_plasticity=replace(
            cfg.feedback_plasticity,
            eligibility_source_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_POLICY_DECISION_SCHEMA,
        ),
    )
    if not cfg.feedback_plasticity.enabled: raise RuntimeError('ordinary feedback plasticity must remain enabled')
    if cfg.eligibility.policy_decision_schema != POLICY_DECISION_ELIGIBILITY_SCHEMA: raise RuntimeError('sampled-policy decision eligibility schema drift')
    if cfg.feedback_plasticity.eligibility_source_schema != FEEDBACK_PLASTICITY_ELIGIBILITY_SOURCE_SCHEMA: raise RuntimeError('sampled-policy feedback-plasticity source drift')
    if cfg.feedback_plasticity.emission_credit_binding_enabled or cfg.feedback_plasticity.emission_carrier_consumption_enabled: raise RuntimeError('sampled-policy diagnostic requires E6 binding/consumption disabled')
    if cfg.feedback_plasticity.physical_cost.enabled: raise RuntimeError('sampled-policy diagnostic keeps feedback-plasticity physical-cost boundary')
    if cfg.topology_evolution.enabled or cfg.feedback_ingress.evolution.enabled or cfg.feedback_plasticity.evolution.enabled: raise RuntimeError('mutation evolution must remain disabled')
    return cfg
def _sha(chunks:list[bytes])->str:return hashlib.sha256(b''.join(chunks)).hexdigest()
def _world_identity(sim:Simulation)->str:
    e=sim.entities
    return _sha([np.asarray(getattr(e,n)).tobytes() for n in ('entity_id','lineage_id','alive','x','y','energy','integrity','fertility','generation','genotype')])
def _hash_row(storage:Any,row:int)->str:return _sha([np.asarray(getattr(storage,n)[row]).tobytes() for n in storage.structural_array_names()])
def _learned_zero(storage:Any,row:int)->bool:
    return bool(np.count_nonzero(np.asarray(storage.node_learned_bias_delta[int(row)]))==0 and np.count_nonzero(np.asarray(storage.edge_learned_forward_gate_delta[int(row)]))==0)
def _row_nonstructural_hash(storage:Any,row:int)->str:
    structural=set(storage.structural_array_names()); chunks=[]
    for name,value in sorted(vars(storage).items()):
        if name in structural or not isinstance(value,np.ndarray) or value.ndim<1 or int(value.shape[0])!=int(storage.entity_capacity): continue
        chunks.extend((name.encode(),np.asarray(value[row]).tobytes()))
    return _sha(chunks)
def _entity_row_hash(entities:Any,row:int)->str:
    chunks=[]; capacity=int(entities.alive.size)
    for name,value in sorted(vars(entities).items()):
        if not isinstance(value,np.ndarray) or value.ndim<1 or int(value.shape[0])!=capacity: continue
        chunks.extend((name.encode(),np.asarray(value[row]).tobytes()))
    return _sha(chunks)
def _apply_structure(storage:Any,row:int,panel:dict[str,np.ndarray],index:int)->None:
    for name,values in panel.items(): getattr(storage,name)[int(row)]=values[int(index)]
def _inc(values:dict[str,int],key:int,value:int=1)->None: values[str(int(key))]=values.get(str(int(key)),0)+int(value)

def _owner_key(entity_id: int, subject_id: int) -> str:
    return f"{int(entity_id)}:{int(subject_id)}"

def _feedback_plasticity_accounting_snapshot(sim: Any) -> dict[str, Any]:
    acc = sim.subject_vm.feedback_plasticity_accounting
    return {"updated_nodes": int(acc.updated_nodes), "updated_edges": int(acc.updated_edges), "total_applied_l1_delta": float(acc.total_applied_l1_delta)}

def _feedback_plasticity_accounting_delta(before: dict[str, Any], after: dict[str, Any]) -> dict[str, Any]:
    nodes = int(after["updated_nodes"]) - int(before["updated_nodes"])
    edges = int(after["updated_edges"]) - int(before["updated_edges"])
    l1 = float(after["total_applied_l1_delta"]) - float(before["total_applied_l1_delta"])
    if nodes < 0 or edges < 0 or l1 < -EPS:
        raise RuntimeError("cumulative feedback-plasticity accounting regressed")
    l1 = max(0.0, l1)
    return {"updated_nodes": nodes, "updated_edges": edges, "applied_l1_delta": l1, "write_occurred": bool(nodes > 0 or edges > 0 or l1 > EPS)}

def _capture_activation_prestate(
    sim: Any,
    storage: Any,
    rows: np.ndarray,
    *,
    current_index_by_entity: dict[int, int],
    treatment_by_lineage: dict[str, int],
    panel_hashes: list[str],
) -> dict[int, dict[str, Any]]:
    result: dict[int, dict[str, Any]] = {}
    entities = sim.entities
    for row in np.asarray(rows, dtype=np.int32).tolist():
        if not bool(storage.occupied[row]):
            raise RuntimeError("ordinary feedback-plasticity activation row is not occupied")
        eid = int(storage.owner_entity_id[row]); sid = int(storage.owner_subject_id[row])
        if not bool(entities.alive[row]) or int(entities.entity_id[row]) != eid or int(entities.primary_subject_id[row]) != sid:
            raise RuntimeError("ordinary feedback-plasticity activation owner/world identity mismatch")
        lineage = int(entities.lineage_id[row]); current = current_index_by_entity.get(eid); treatment = treatment_by_lineage.get(str(lineage))
        if current is None or treatment is None:
            raise RuntimeError("ordinary feedback-plasticity activation owner missing structure identity")
        if not 0 <= int(current) < len(panel_hashes):
            raise RuntimeError("ordinary feedback-plasticity activation structure index out of range")
        structure_hash = _hash_row(storage, row)
        result[int(row)] = {
            "entity_id": eid,
            "subject_id": sid,
            "owner_key": _owner_key(eid, sid),
            "generation": int(entities.generation[row]),
            "lineage_id": lineage,
            "treatment_structure_index": int(treatment),
            "current_structure_index": int(current),
            "current_structure_hash": structure_hash,
            "structure_identity_exact_at_write": bool(int(current) == int(treatment) and structure_hash == str(panel_hashes[int(current)])),
            "node": np.asarray(storage.node_learned_bias_delta[row]).copy(),
            "edge": np.asarray(storage.edge_learned_forward_gate_delta[row]).copy(),
        }
    return result

def _capture_persistent_writers_from_returned_batch(storage: Any, pre: dict[int, dict[str, Any]], batch: Any) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    """Separate runtime mathematical updates from actual float32 persistent mutations."""
    rows = np.asarray(batch.rows, dtype=np.int32)
    expected_rows = np.asarray(list(pre), dtype=np.int32)
    if not np.array_equal(rows, expected_rows):
        raise RuntimeError("ordinary feedback-plasticity batch rows drifted from activation rows")
    nodes = np.asarray(batch.updated_nodes, dtype=np.int64)
    edges = np.asarray(batch.updated_edges, dtype=np.int64)
    l1 = np.asarray(batch.applied_l1_delta, dtype=np.float64)
    if nodes.shape != rows.shape or edges.shape != rows.shape or l1.shape != rows.shape:
        raise RuntimeError("ordinary feedback-plasticity batch shape mismatch")
    writers: list[dict[str, Any]] = []
    quantized_nonpersistent: list[dict[str, Any]] = []
    for i, row in enumerate(rows.tolist()):
        before = pre[int(row)]
        if not bool(storage.occupied[row]) or int(storage.owner_entity_id[row]) != int(before["entity_id"]) or int(storage.owner_subject_id[row]) != int(before["subject_id"]):
            raise RuntimeError("ordinary feedback-plasticity owner row changed inside execute_activation")
        nb = np.asarray(before["node"]); eb = np.asarray(before["edge"])
        na = np.asarray(storage.node_learned_bias_delta[row]); ea = np.asarray(storage.edge_learned_forward_gate_delta[row])
        nc = na != nb; ec = ea != eb
        persistent_nodes = int(np.count_nonzero(nc)); persistent_edges = int(np.count_nonzero(ec))
        persistent_l1 = float(
            np.sum(np.abs(na.astype(np.float64) - nb.astype(np.float64)), dtype=np.float64)
            + np.sum(np.abs(ea.astype(np.float64) - eb.astype(np.float64)), dtype=np.float64)
        )
        batch_positive = bool(int(nodes[i]) > 0 or int(edges[i]) > 0 or float(l1[i]) > EPS)
        persistent = bool(persistent_nodes > 0 or persistent_edges > 0 or persistent_l1 > 0.0)
        if persistent_nodes > int(nodes[i]) or persistent_edges > int(edges[i]):
            raise RuntimeError("persistent learned-array changes exceed feedback-plasticity batch update counts")
        if persistent and not batch_positive:
            raise RuntimeError("persistent learned-array mutation lacks same-row feedback-plasticity batch support")
        common = {
            "owner_key": before["owner_key"], "entity_id": int(before["entity_id"]), "subject_id": int(before["subject_id"]),
            "batch_updated_nodes": int(nodes[i]), "batch_updated_edges": int(edges[i]), "batch_applied_l1_delta": float(l1[i]),
        }
        if not persistent:
            if batch_positive:
                quantized_nonpersistent.append({**common, "status": "QUANTIZED_NONPERSISTENT_UPDATE"})
            continue
        writers.append({
            **before,
            "updated_nodes": persistent_nodes,
            "updated_edges": persistent_edges,
            "applied_l1_delta": persistent_l1,
            "batch_updated_nodes": int(nodes[i]),
            "batch_updated_edges": int(edges[i]),
            "batch_applied_l1_delta": float(l1[i]),
            "post_node_sha256": hashlib.sha256(na.tobytes(order="C")).hexdigest(),
            "post_edge_sha256": hashlib.sha256(ea.tobytes(order="C")).hexdigest(),
        })
    writers.sort(key=lambda x: (x["entity_id"], x["subject_id"]))
    quantized_nonpersistent.sort(key=lambda x: (x["entity_id"], x["subject_id"]))
    summary = {
        "updated_nodes": int(np.sum(nodes, dtype=np.int64)),
        "updated_edges": int(np.sum(edges, dtype=np.int64)),
        "applied_l1_delta": float(np.sum(l1, dtype=np.float64)),
        "write_occurred": bool(np.any(nodes > 0) or np.any(edges > 0) or np.any(l1 > EPS)),
    }
    return writers, quantized_nonpersistent, summary

def batch_accounting_coverage_exact(delta: dict[str, Any], batch_summary: dict[str, Any]) -> bool:
    return bool(
        int(batch_summary["updated_nodes"]) == int(delta["updated_nodes"])
        and int(batch_summary["updated_edges"]) == int(delta["updated_edges"])
        and np.isclose(
            float(batch_summary["applied_l1_delta"]),
            float(delta["applied_l1_delta"]),
            rtol=CAPTURE_L1_RTOL,
            atol=CAPTURE_L1_ATOL,
        )
        and bool(batch_summary["write_occurred"]) == bool(delta["write_occurred"])
    )

def step_with_predeath_write_capture(
    sim: Any,
    *,
    current_index_by_entity: dict[int, int],
    treatment_by_lineage: dict[str, int],
    panel_hashes: list[str],
) -> tuple[list[dict[str, Any]], dict[str, Any], dict[str, Any]]:
    """Run one source world tick and capture actual persistent writers before death release."""
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("SubjectVM storage required")
    original = subject_vm_runtime_module.execute_activation
    accounting_before = _feedback_plasticity_accounting_snapshot(sim)
    writers: list[dict[str, Any]] = []
    quantized_nonpersistent: list[dict[str, Any]] = []
    batch_summary: dict[str, Any] | None = None
    ordinary_calls = 0
    internal_calls = 0

    def wrapped(exec_storage: Any, *args: Any, **kwargs: Any) -> Any:
        nonlocal ordinary_calls, internal_calls, batch_summary
        if exec_storage is not storage:
            return original(exec_storage, *args, **kwargs)
        if "enable_feedback_plasticity_writes" not in kwargs:
            raise RuntimeError("target execute_activation call omitted explicit feedback-plasticity write mode")
        writes_enabled = bool(kwargs["enable_feedback_plasticity_writes"])
        rows = np.asarray(kwargs.get("rows"), dtype=np.int32)
        pre = None
        if writes_enabled:
            ordinary_calls += 1
            if ordinary_calls > 1:
                raise RuntimeError("multiple ordinary feedback-plasticity activations occurred within one world tick")
            pre = _capture_activation_prestate(
                sim, exec_storage, rows,
                current_index_by_entity=current_index_by_entity,
                treatment_by_lineage=treatment_by_lineage,
                panel_hashes=panel_hashes,
            )
        else:
            internal_calls += 1
        result = original(exec_storage, *args, **kwargs)
        batch = result.feedback_plasticity
        if not writes_enabled:
            if batch is not None:
                raise RuntimeError("internal microstep unexpectedly produced feedback-plasticity batch")
            return result
        if batch is None or pre is None:
            raise RuntimeError("ordinary feedback-plasticity activation did not return a batch")
        current_writers, current_quantized, current_summary = _capture_persistent_writers_from_returned_batch(exec_storage, pre, batch)
        writers.extend(current_writers)
        quantized_nonpersistent.extend(current_quantized)
        batch_summary = current_summary
        return result

    subject_vm_runtime_module.execute_activation = wrapped
    try:
        sim.step()
    finally:
        subject_vm_runtime_module.execute_activation = original
    if ordinary_calls != 1 or batch_summary is None:
        raise RuntimeError("world tick did not expose exactly one ordinary feedback-plasticity activation batch")
    delta = _feedback_plasticity_accounting_delta(accounting_before, _feedback_plasticity_accounting_snapshot(sim))
    if not batch_accounting_coverage_exact(delta, batch_summary):
        raise RuntimeError("whole-tick cumulative feedback-plasticity accounting does not match returned ordinary batch aggregate")
    return writers, delta, {
        "ordinary_activation_calls": int(ordinary_calls),
        "internal_microstep_calls": int(internal_calls),
        "captured_persistent_writer_count": len(writers),
        "quantized_nonpersistent_update_count": len(quantized_nonpersistent),
        "quantized_nonpersistent_updates": quantized_nonpersistent,
        "ordinary_batch_aggregate": batch_summary,
        "capture_surface": "layered study-local execute_activation: returned batch/accounting provenance + pre/post float32 persistent learned-state mutation",
    }

def run_arm(*,target:Path,result_root:Path,block_id:str,assignment:str,cell:str)->dict[str,Any]:
    info=verify_target(project=PROJECT,target=target); block=block_by_id(block_id)
    if assignment not in ASSIGNMENTS or cell not in CELLS: raise ValueError('outside frozen arm')
    if result_root.name!=RESULT_SUBDIR: raise ValueError('wrong result root')
    name=f"{block_id}__{assignment}__{cell}"; final=result_root/name; partial=result_root/f"_partial_{name}"
    if final.exists() or partial.exists(): raise FileExistsError('arm exists; no rerun')
    result_root.mkdir(parents=True,exist_ok=True); partial.mkdir()
    sim:Simulation|None=None; finalized=False
    try:
        base=BASE.load_config('configs/mvp_small.json'); subject=_subject_config()
        cfg=replace(base,world=replace(base.world,initial_entities=INITIAL_ENTITIES,max_entities=MAX_ENTITIES),run=replace(base.run,seed=int(block['world_seed']),ticks=PANEL_TICKS,metrics_period=PANEL_TICKS+1,checkpoint_period=PANEL_TICKS+1),subject_vm=subject)
        BASE.validate_config(cfg); sim=Simulation(cfg,partial/'run',backend='cpu')
        initial=np.flatnonzero(sim.entities.alive).astype(np.int32); world_sha=_world_identity(sim); storage=sim.subject_vm.storage
        if storage is None or int(initial.size)!=INITIAL_ENTITIES: raise RuntimeError('initial SubjectVM storage/entity count mismatch')
        descriptors,_,_=selected_panel_descriptors(block['panel']); panel_arrays,panel_hashes=materialize_panel_arrays(block['panel'],descriptors)
        descriptor_sha=panel_descriptor_sha(block['panel']); panel_sha=hashlib.sha256(json.dumps(panel_hashes,separators=(',',':')).encode()).hexdigest()
        lineages=[int(x) for x in sim.entities.lineage_id[initial].tolist()]; ordered=sorted(lineages); rows_by_lineage={int(sim.entities.lineage_id[r]):int(r) for r in initial.tolist()}; canonical_rows=np.asarray([rows_by_lineage[x] for x in ordered],dtype=np.int32)
        perm=assignment_indices(int(block['assignment_seed']),assignment); perm_arr=np.asarray(perm,dtype=np.int32)
        for field,values in panel_arrays.items(): getattr(storage,field)[canonical_rows]=values[perm_arr]
        storage.validate_internal()
        initial_static=[]
        for row in canonical_rows.tolist(): initial_static.append(STATIC.static_affordance_v2_record(storage,int(row))['static_sampled_policy_causal_learning_affordance'] is True)
        if not all(initial_static): raise RuntimeError('installed founder panel is not uniformly static-positive')
        treatment_by_lineage={str(lin):int(perm[i]) for i,lin in enumerate(ordered)}
        current_index_by_entity={int(sim.entities.entity_id[rows_by_lineage[lin]]):int(treatment_by_lineage[str(lin)]) for lin in ordered}
        aperm=assignment_indices(int(block['assignment_seed']),'A'); bperm=assignment_indices(int(block['assignment_seed']),'B')
        accepted={}; desc={}; first_desc={}; parent_checks=[]; reset_checks=[]; copy_checks=[]
        replacement_diff=[]; replacement_panel=[]; replacement_static=[]; replacement_nonstruct=[]; replacement_timing=[]; replacement_count=0; deaths=0
        owner_ever_persistently_written:set[str]=set()
        first_generation1_writer_records:list[dict[str,Any]]=[]
        first_write_by_treatment:dict[str,int]={}
        first_write_by_current:dict[str,int]={}
        first_write_tick_by_treatment:dict[str,int]={}
        capture_tick_count=0; persistent_writer_count=0; quantized_nonpersistent_update_count=0
        h1_generation1_structure_identity_checks:list[bool]=[]
        for _ in range(PANEL_TICKS):
            e=sim.entities; pre_parent={}
            for row in np.flatnonzero(e.alive).tolist():
                eid=int(e.entity_id[row]); idx=current_index_by_entity.get(eid)
                if idx is None: raise RuntimeError('alive entity missing current structure index')
                pre_parent[eid]={'lineage':int(e.lineage_id[row]),'generation':int(e.generation[row]),'structure_index':int(idx),'structure_hash':_hash_row(storage,int(row))}
            written, accounting_delta, write_capture = step_with_predeath_write_capture(
                sim,
                current_index_by_entity=current_index_by_entity,
                treatment_by_lineage=treatment_by_lineage,
                panel_hashes=panel_hashes,
            )
            tick=int(sim.tick); e=sim.entities; alloc=sim.last_birth_allocation
            capture_tick_count += 1
            persistent_writer_count += len(written)
            quantized_nonpersistent_update_count += int(write_capture["quantized_nonpersistent_update_count"])
            prior_written=set(owner_ever_persistently_written)
            for item in written:
                key=str(item["owner_key"])
                if key in prior_written:
                    continue
                if int(item["generation"]) >= 1:
                    treatment=int(item["treatment_structure_index"]); current=int(item["current_structure_index"])
                    _inc(first_write_by_treatment,treatment)
                    _inc(first_write_by_current,current)
                    first_write_tick_by_treatment.setdefault(str(treatment),tick)
                    if cell == "H1":
                        h1_generation1_structure_identity_checks.append(bool(item["structure_identity_exact_at_write"]))
                    first_generation1_writer_records.append({
                        "tick":tick,
                        "owner_key":key,
                        "entity_id":int(item["entity_id"]),
                        "subject_id":int(item["subject_id"]),
                        "generation":int(item["generation"]),
                        "lineage_id":int(item["lineage_id"]),
                        "treatment_structure_index":treatment,
                        "current_structure_index":current,
                        "current_structure_hash":str(item["current_structure_hash"]),
                        "structure_identity_exact_at_write":bool(item["structure_identity_exact_at_write"]),
                        "updated_nodes":int(item["updated_nodes"]),
                        "updated_edges":int(item["updated_edges"]),
                        "applied_l1_delta":float(item["applied_l1_delta"]),
                    })
            owner_ever_persistently_written.update(str(item["owner_key"]) for item in written)
            if alloc is not None and alloc.size:
                req=alloc.requests
                for i,child0 in enumerate(np.asarray(alloc.slots,dtype=np.int32).tolist()):
                    child=int(child0); parent_id=int(req.parent_entity_ids[i]); parent=pre_parent.get(parent_id)
                    if parent is None: parent_checks.append(False); continue
                    child_id=int(e.entity_id[child]); lineage=int(e.lineage_id[child]); treatment=treatment_by_lineage.get(str(lineage))
                    if treatment is None: raise RuntimeError('newborn lineage missing frozen founder treatment')
                    _inc(accepted,treatment)
                    if int(parent['generation'])>=1: _inc(desc,treatment); first_desc.setdefault(str(treatment),tick)
                    before_hash=_hash_row(storage,child); copy_checks.append(before_hash==str(parent['structure_hash']))
                    parent_checks.append(lineage==int(parent['lineage']) and int(e.generation[child])==int(parent['generation'])+1 and child_id==int(alloc.offspring_entity_ids[i]))
                    reset_checks.append(_learned_zero(storage,child))
                    if heredity_on(cell): current_index_by_entity[child_id]=int(parent['structure_index'])
                    else:
                        entity_before=_entity_row_hash(e,child); nonstruct_before=_row_nonstructural_hash(storage,child)
                        ri=replacement_index(child_entity_id=child_id,replacement_seed=int(block['replacement_seed']),parent_structure_index=int(parent['structure_index']))
                        _apply_structure(storage,child,panel_arrays,ri); storage.validate_internal(); replacement_count+=1
                        after_hash=_hash_row(storage,child)
                        replacement_diff.append(ri!=int(parent['structure_index']) and after_hash!=str(parent['structure_hash']))
                        replacement_panel.append(after_hash==panel_hashes[ri])
                        replacement_static.append(STATIC.static_affordance_v2_record(storage,child)['static_sampled_policy_causal_learning_affordance'] is True)
                        replacement_nonstruct.append(entity_before==_entity_row_hash(e,child) and nonstruct_before==_row_nonstructural_hash(storage,child))
                        replacement_timing.append(True); current_index_by_entity[child_id]=ri
            dp=sim.last_death_events; deaths+=0 if dp is None else int(dp.entity_indices.size)
        acc=sim.subject_vm.feedback_plasticity_accounting; h0=not heredity_on(cell); birth_count=sum(accepted.values())
        report={
            'schema':ARM_SCHEMA,'study_id':info.get('study_id',None) or 'SUBJECT-NN-V2-CAPABILITY-QUALIFIED-SAMPLED-POLICY-B0-COLOCALIZATION-DIAGNOSTIC-V3','block_id':block_id,'panel':block['panel'],'cohort':block['cohort'],
            'world_seed':int(block['world_seed']),'assignment_seed':int(block['assignment_seed']),'replacement_seed':int(block['replacement_seed']),'assignment':assignment,'cell':cell,
            'learning_writes_enabled':True,'parent_structure_identity_heredity_enabled':heredity_on(cell),'ticks_recorded':PANEL_TICKS,'world_identity_sha256':world_sha,
            'structure_panel_sha256':panel_sha,'structure_panel_descriptor_sha256':descriptor_sha,'structure_hash_by_index':{str(i):h for i,h in enumerate(panel_hashes)},
            'initial_static_policy_learning_affordance_all':all(initial_static),'treatment_structure_index_by_lineage':treatment_by_lineage,'assignment_indices':perm,'reciprocal_assignment_integrity':reciprocal_ok(aperm,bperm),
            'descendant_parent_births_by_treatment_structure_index':dict(sorted(desc.items(),key=lambda x:int(x[0]))),'accepted_births_by_treatment_structure_index':dict(sorted(accepted.items(),key=lambda x:int(x[0]))),'first_descendant_parent_birth_tick_by_treatment_structure_index':dict(sorted(first_desc.items(),key=lambda x:int(x[0]))),
            'birth_count':birth_count,'death_count':deaths,'parent_child_identity_all':all(parent_checks),'parent_child_identity_checks':len(parent_checks),'newborn_acquired_delta_zero_all':all(reset_checks),'newborn_acquired_delta_checks':len(reset_checks),'parent_copy_pre_replacement_all':all(copy_checks),'parent_copy_pre_replacement_checks':len(copy_checks),
            'inherit_structure_on_birth':True,'neutral_replacement_enabled':h0,'neutral_replacement_count':replacement_count,'neutral_replacement_parent_identity_different_all':all(replacement_diff) if h0 else True,'neutral_replacement_source_panel_all':all(replacement_panel) if h0 else True,'neutral_replacement_static_positive_all':all(replacement_static) if h0 else True,'neutral_replacement_nonstructural_unchanged_all':all(replacement_nonstruct) if h0 else True,'neutral_replacement_before_next_activation_all':all(replacement_timing) if h0 else True,
            'policy_decision_eligibility_schema':subject.eligibility.policy_decision_schema,'feedback_plasticity_eligibility_source_schema':subject.feedback_plasticity.eligibility_source_schema,'E6_binding_or_consumption_enabled':bool(subject.feedback_plasticity.emission_credit_binding_enabled or subject.feedback_plasticity.emission_carrier_consumption_enabled),
            'persistent_write_capture_integrity_all':capture_tick_count==PANEL_TICKS,'persistent_write_capture_ticks':capture_tick_count,'captured_persistent_writer_count':persistent_writer_count,'quantized_nonpersistent_update_count':quantized_nonpersistent_update_count,
            'owner_lifetime_first_persistent_write_count':len(owner_ever_persistently_written),'generation1_first_persistent_write_owner_count':len(first_generation1_writer_records),'generation1_first_persistent_write_owner_count_by_treatment_structure_index':dict(sorted(first_write_by_treatment.items(),key=lambda x:int(x[0]))),'generation1_first_persistent_write_owner_count_by_current_structure_index':dict(sorted(first_write_by_current.items(),key=lambda x:int(x[0]))),'first_generation1_persistent_write_tick_by_treatment_structure_index':dict(sorted(first_write_tick_by_treatment.items(),key=lambda x:int(x[0]))),'generation1_first_persistent_write_records':first_generation1_writer_records,'generation1_H1_first_write_structure_identity_exact_all':all(h1_generation1_structure_identity_checks) if cell=='H1' else True,'generation1_H1_first_write_structure_identity_checks':len(h1_generation1_structure_identity_checks),
            'cumulative_updated_targets':int(acc.updated_nodes+acc.updated_edges),'cumulative_applied_l1_delta':float(acc.total_applied_l1_delta),'mutation_evolution_enabled':False,'observer_lineage_or_structure_feedback':False,'designer_fitness_or_reward':False,'selection_qualification_performed':False,'exact_B0_B4_branch_performed':False,'sampled_policy_credit_superiority_claimed':False,'correlated_mutation_mechanism_used':False,'latent_ownership_mechanism_used':False,'de_novo_enrichment_performed':False,
        }
        (partial/'observation_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        manifest={'schema':'se-subject-vm-sampled-policy-selection-write-colocalization-arm-manifest-v2','block_id':block_id,'assignment':assignment,'cell':cell,'target_sha256':info['target_sha256'],'raw_report':'observation_report.json','raw_report_sha256':hashlib.sha256((partial/'observation_report.json').read_bytes()).hexdigest(),'scientific_assessment_performed':False}
        (partial/'arm_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        result={'block_id':block_id,'assignment':assignment,'cell':cell,'status':'raw_arm_complete_assessment_not_run'}
        finalize_arm_directory(partial=partial,final=final,simulation=sim); finalized=True; sim=None
        return result
    finally:
        if sim is not None: _close_sim(sim)
        if finalized and partial.exists(): raise RuntimeError('finalized arm retained partial directory')

def main()->None:
    p=argparse.ArgumentParser(); p.add_argument('--target',required=True,type=Path); p.add_argument('--output-root',required=True,type=Path); p.add_argument('--block',required=True); p.add_argument('--assignment',required=True,choices=ASSIGNMENTS); p.add_argument('--cell',required=True,choices=CELLS)
    a=p.parse_args(); print(json.dumps(run_arm(target=a.target.resolve(),result_root=a.output_root.resolve(),block_id=a.block,assignment=a.assignment,cell=a.cell),ensure_ascii=False))
if __name__=='__main__': main()
