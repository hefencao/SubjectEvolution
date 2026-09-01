"""Execute the frozen static-preconditioned natural mediation panel without assessment."""
from __future__ import annotations

import argparse
import base64
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys
from typing import Any

import numpy as np

STUDY=Path(__file__).resolve().parent
PROJECT=STUDY.parents[1]
sys.path.insert(0,str(PROJECT/"src"))
sys.path.insert(0,str(STUDY))

import se.subject_vm.runtime as runtime_module
from se.subject_vm import (
    SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_SOURCE_RECALL_MATCH_INPUT_PORT_SCHEMA,
    subject_vm_input_port_names,
    subject_vm_input_port_width,
)
from natural_contract import (
    ARM_SCHEMA, CONDITIONS, INITIAL_ENTITIES, MAX_ENTITIES, PAIR_SPECS, PANEL_TICKS, PROJECT,
    RESULT_ROOT, STUDY_ID, load_selected_bundle, selected_structure_map, verify_target,
)


def _load(name: str, relative: str) -> Any:
    path=PROJECT/relative
    spec=importlib.util.spec_from_file_location(name,path)
    if spec is None or spec.loader is None: raise RuntimeError(f"could not load {relative}")
    module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module); return module

NAT=_load("preconditioned_mediation_natural_owner","studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py")
OBJ=_load("preconditioned_mediation_objective_owner","studies/d1z_subject_vm_objective_item_trajectory_panel_v1/run_observation.py")


def subject_vm_config() -> Any:
    base=OBJ.subject_vm_config()
    activation=replace(
        base.activation,
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_SOURCE_RECALL_MATCH_INPUT_PORT_SCHEMA,
        objective_item_capacity=4,
        objective_item_reference_token_ports=(6,7,19,21),
    )
    cfg=replace(base,activation=activation)
    if int(cfg.thought_event.recall.multi_evidence_max_results)!=2: raise RuntimeError("natural mediation requires K=2")
    if cfg.topology_evolution.enabled or cfg.feedback_ingress.evolution.enabled or cfg.feedback_plasticity.evolution.enabled:
        raise RuntimeError("natural mediation keeps relevant birth mutation disabled")
    return cfg


def _sha_parts(*parts: Any) -> str:
    h=hashlib.sha256()
    for part in parts:
        if part is None:
            h.update(b"<none>"); continue
        if isinstance(part,(str,int,float,bool)):
            h.update(repr(part).encode()); continue
        arr=np.ascontiguousarray(np.asarray(part))
        h.update(str(arr.dtype).encode()); h.update(str(arr.shape).encode()); h.update(arr.tobytes())
    return h.hexdigest()


def _row_hashes(storage: Any,row: int) -> tuple[str,str,str]:
    structural=[np.asarray(getattr(storage,name)[row]) for name in storage.structural_array_names()]
    base=structural+[np.asarray(storage.node_state[row])]
    learned=[np.asarray(storage.node_learned_bias_delta[row]),np.asarray(storage.edge_learned_forward_gate_delta[row])]
    eligibility=[
        np.asarray(storage.node_eligibility_value[row]),np.asarray(storage.node_eligibility_fast_value[row]),np.asarray(storage.node_eligibility_age[row]),
        np.asarray(storage.eligibility_value[row]),np.asarray(storage.eligibility_fast_value[row]),np.asarray(storage.eligibility_age[row]),
    ]
    return _sha_parts(*base),_sha_parts(*learned),_sha_parts(*eligibility)


def _structural_hash(storage: Any,row: int) -> str:
    h=hashlib.sha256()
    for name in storage.structural_array_names():
        arr=np.ascontiguousarray(getattr(storage,name)[int(row)])
        h.update(name.encode()); h.update(str(arr.dtype).encode()); h.update(str(arr.shape).encode()); h.update(arr.tobytes())
    return h.hexdigest()


def _all_initial_graph_hash(storage: Any,rows: np.ndarray) -> str:
    h=hashlib.sha256()
    for name in storage.structural_array_names():
        arr=np.ascontiguousarray(getattr(storage,name)[np.asarray(rows,dtype=np.int32)])
        h.update(name.encode()); h.update(str(arr.dtype).encode()); h.update(str(arr.shape).encode()); h.update(arr.tobytes())
    return h.hexdigest()


def _decode_array(spec: dict[str,Any]) -> np.ndarray:
    raw=base64.b64decode(str(spec["data_b64"]).encode("ascii"))
    arr=np.frombuffer(raw,dtype=np.dtype(str(spec["dtype"]))).copy()
    return arr.reshape(tuple(int(x) for x in spec["shape"]))


def inject_selected_structure(storage: Any,row: int,item: dict[str,Any]) -> None:
    arrays=item["arrays"]
    names=list(storage.structural_array_names())
    if sorted(arrays)!=sorted(names): raise ValueError("selected structure array-name set drifted")
    for name in names:
        value=_decode_array(arrays[name])
        target=np.asarray(getattr(storage,name)[int(row)])
        if value.dtype!=target.dtype or value.shape!=target.shape:
            raise ValueError(f"selected structure array shape/dtype mismatch: {name}")
        getattr(storage,name)[int(row)]=value
    if _structural_hash(storage,int(row))!=str(item["structural_sha256"]):
        raise ValueError("selected structure materialization hash mismatch")


def _match_indices(activation: Any) -> tuple[list[int],list[int]]:
    names=subject_vm_input_port_names(activation)
    all_indices=[i for i,name in enumerate(names) if "-source-recall-position-" in name]
    effective=[i for i,name in enumerate(names) if "-source-recall-position-" in name and ("position-0-" in name or "position-1-" in name)]
    if len(all_indices)!=16 or len(effective)!=8: raise RuntimeError("source-recall match ABI drifted")
    return all_indices,effective


def _locus_snapshots(storage: Any,row: int,item: dict[str,Any]) -> list[dict[str,Any]]:
    r=int(row); result=[]
    for node in item["designated_node_loci"]:
        n=int(node)
        result.append({
            "kind":"node","index":n,
            "eligibility_value":float(storage.node_eligibility_value[r,n]),
            "eligibility_fast_value":float(storage.node_eligibility_fast_value[r,n]),
            "eligibility_age":int(storage.node_eligibility_age[r,n]),
            "learned_delta":float(storage.node_learned_bias_delta[r,n]),
        })
    for edge in item["designated_edge_loci"]:
        e=int(edge)
        result.append({
            "kind":"edge","index":e,
            "eligibility_value":float(storage.eligibility_value[r,e]),
            "eligibility_fast_value":float(storage.eligibility_fast_value[r,e]),
            "eligibility_age":int(storage.eligibility_age[r,e]),
            "learned_delta":float(storage.edge_learned_forward_gate_delta[r,e]),
        })
    return result


def _snapshot_hash(items: list[dict[str,Any]],field: str) -> str:
    payload=[]
    for x in items:
        if field=="eligibility": payload.append((x["kind"],x["index"],x["eligibility_value"],x["eligibility_fast_value"],x["eligibility_age"]))
        elif field=="learned": payload.append((x["kind"],x["index"],x["learned_delta"]))
        else: raise KeyError(field)
    return hashlib.sha256(json.dumps(payload,separators=(",",":"),sort_keys=False).encode()).hexdigest()


def _learned_excluding_designated_hash(storage: Any,row: int,item: dict[str,Any]) -> str:
    nodes=np.asarray(storage.node_learned_bias_delta[int(row)]).copy()
    edges=np.asarray(storage.edge_learned_forward_gate_delta[int(row)]).copy()
    for node in item["designated_node_loci"]: nodes[int(node)]=0
    for edge in item["designated_edge_loci"]: edges[int(edge)]=0
    return _sha_parts(nodes,edges)


def _find_owner_row(storage: Any,entity_id: int,subject_id: int) -> int | None:
    mask=(np.asarray(storage.owner_entity_id)==np.uint64(entity_id)) & (np.asarray(storage.owner_subject_id)==np.uint64(subject_id))
    rows=np.flatnonzero(mask)
    if rows.size==0: return None
    if rows.size!=1: raise RuntimeError("treated stable owner identity is not unique")
    return int(rows[0])


class TreatedActivationCollector:
    def __init__(self,condition: str,treated_entity_id: int,treated_subject_id: int,structure: dict[str,Any]):
        self.condition=condition; self.treated_entity_id=int(treated_entity_id); self.treated_subject_id=int(treated_subject_id); self.structure=structure
        self.call_serial=0; self.records: list[dict[str,Any]]=[]

    def wrapper(self,original: Any):
        def execute(storage: Any,*args: Any,**kwargs: Any) -> Any:
            rows=np.asarray(kwargs["rows"],dtype=np.int32)
            raw_inputs=np.asarray(kwargs["input_values"],dtype=np.float32)
            all_indices,_effective=_match_indices(storage.cfg.activation)
            nonmatch_indices=np.asarray([i for i in range(raw_inputs.shape[1]) if i not in set(all_indices)],dtype=np.int64)
            executed=raw_inputs.copy()
            treated_positions=[]
            for pos,row in enumerate(rows.tolist()):
                if int(storage.owner_entity_id[row])==self.treated_entity_id and int(storage.owner_subject_id[row])==self.treated_subject_id:
                    treated_positions.append((pos,row))
            if len(treated_positions)>1: raise RuntimeError("treated owner appears multiple times in activation batch")
            if self.condition=="source_recall_match_neural_cut" and treated_positions:
                executed[treated_positions[0][0],all_indices]=0.0
            call_kwargs=dict(kwargs); call_kwargs["input_values"]=executed
            pre=None
            if treated_positions:
                pos,row=treated_positions[0]
                base_sha,learned_sha,eligibility_sha=_row_hashes(storage,row)
                loci=_locus_snapshots(storage,row,self.structure)
                tick=int(kwargs["tick"]); ordinal=int(kwargs.get("cognition_ordinal",1))
                recalled=kwargs.get("recalled_tokens"); feedback=kwargs.get("feedback_values")
                rec_row=None if recalled is None else np.asarray(recalled)[pos]
                fb_row=None if feedback is None else np.asarray(feedback)[pos]
                due=[]
                for binding in self.structure["reader_bindings"]:
                    node=int(binding["node"]); port=int(binding["input_port"]); period=int(storage.node_activation_period[row,node])
                    value=float(raw_inputs[pos,port]); is_due=period>0 and tick%period==0
                    due.append({"node":node,"input_port":port,"value":value,"due":bool(is_due),"nonzero_and_due":bool(value!=0.0 and is_due)})
                pre={
                    "activation_call_serial":self.call_serial,"tick":tick,"cognition_ordinal":ordinal,"row_at_activation":int(row),
                    "owner_entity_id":self.treated_entity_id,"owner_subject_id":self.treated_subject_id,
                    "raw_match_values":raw_inputs[pos,all_indices].astype(np.float32).tolist(),
                    "designated_reader_records":due,"designated_reader_due_match_count":sum(int(x["nonzero_and_due"]) for x in due),
                    "raw_input_sha256":_sha_parts(raw_inputs[pos]),"nonmatch_input_sha256":_sha_parts(raw_inputs[pos,nonmatch_indices]),
                    "executed_input_sha256":_sha_parts(executed[pos]),"raw_context_sha256":_sha_parts(rec_row,fb_row,tick,ordinal),
                    "pre_base_state_sha256":base_sha,"pre_learned_state_sha256":learned_sha,"pre_eligibility_state_sha256":eligibility_sha,
                    "pre_designated_loci":loci,"pre_designated_eligibility_sha256":_snapshot_hash(loci,"eligibility"),"pre_designated_learned_sha256":_snapshot_hash(loci,"learned"),
                    "pre_learned_excluding_designated_sha256":_learned_excluding_designated_hash(storage,row,self.structure),
                }
            result=original(storage,*args,**call_kwargs)
            if pre is not None:
                row=_find_owner_row(storage,self.treated_entity_id,self.treated_subject_id)
                if row is not None:
                    post_base,post_learned,post_eligibility=_row_hashes(storage,row); post_loci=_locus_snapshots(storage,row,self.structure)
                    plasticity=result.feedback_plasticity; pos=treated_positions[0][0]
                    feedback_updated=0; feedback_l1=0.0
                    if plasticity is not None:
                        feedback_updated=int(plasticity.updated_nodes[pos])+int(plasticity.updated_edges[pos]); feedback_l1=float(plasticity.applied_l1_delta[pos])
                    item={**pre,
                        "action_potentials":np.asarray(result.action_potentials[pos],dtype=np.float32).tolist(),"action_potential_sha256":_sha_parts(np.asarray(result.action_potentials[pos],dtype=np.float32)),
                        "post_base_state_sha256":post_base,"post_learned_state_sha256":post_learned,"post_eligibility_state_sha256":post_eligibility,
                        "post_designated_loci":post_loci,"post_designated_eligibility_sha256":_snapshot_hash(post_loci,"eligibility"),"post_designated_learned_sha256":_snapshot_hash(post_loci,"learned"),
                        "post_learned_excluding_designated_sha256":_learned_excluding_designated_hash(storage,row,self.structure),
                        "designated_locus_learned_changed":_snapshot_hash(pre["pre_designated_loci"],"learned")!=_snapshot_hash(post_loci,"learned"),
                        "feedback_updated_targets":feedback_updated,"feedback_applied_l1_delta":feedback_l1,
                        "neural_cut_on_treated_owner_only":self.condition=="source_recall_match_neural_cut",
                    }
                    item["record_serial"]=len(self.records); self.records.append(item)
            self.call_serial+=1
            return result
        return execute


def _pair_spec(pair_id: str) -> dict[str,Any]:
    for x in PAIR_SPECS:
        if str(x["pair_id"])==str(pair_id): return dict(x)
    raise KeyError(pair_id)


def _run_condition(*,target: Path,pair_id: str,condition: str,output_root: Path) -> dict[str,Any]:
    verify_target(project=PROJECT,target=target)
    if condition not in CONDITIONS: raise ValueError(condition)
    spec=_pair_spec(pair_id); structure=selected_structure_map()[str(spec["structure_id"])]; world_seed=int(spec["world_seed"])
    base=NAT.load_config("configs/mvp_small.json"); subject=subject_vm_config()
    cfg=replace(base,world=replace(base.world,initial_entities=INITIAL_ENTITIES,max_entities=MAX_ENTITIES),run=replace(base.run,seed=world_seed,ticks=PANEL_TICKS,metrics_period=PANEL_TICKS+1,checkpoint_period=PANEL_TICKS+1),subject_vm=subject)
    NAT.validate_config(cfg)
    output_root.mkdir(parents=True,exist_ok=False)
    simulation=NAT.Simulation(cfg,output_root/"run",backend="cpu")
    initial=np.flatnonzero(simulation.entities.alive).astype(np.int32)
    if initial.size!=INITIAL_ENTITIES: raise RuntimeError("ordinary world initial entity count drifted")
    NAT.randomize_graph_structure(simulation.subject_vm,initial,seed=world_seed)
    storage=simulation.subject_vm.storage
    if storage is None: raise RuntimeError("natural mediation requires SubjectVM storage")
    treated_row=int(initial[0]); treated_entity=int(storage.owner_entity_id[treated_row]); treated_subject=int(storage.owner_subject_id[treated_row])
    inject_selected_structure(storage,treated_row,structure)
    final_graph_hash=_all_initial_graph_hash(storage,initial)
    collector=TreatedActivationCollector(condition,treated_entity,treated_subject,structure)
    original_execute=runtime_module.execute_activation; runtime_module.execute_activation=collector.wrapper(original_execute)
    tick_records=[]; treated_last_alive_tick=0
    try:
        for _ in range(PANEL_TICKS):
            simulation.step()
            tick=int(simulation.tick)
            if _find_owner_row(storage,treated_entity,treated_subject) is not None: treated_last_alive_tick=tick
            tick_records.append(NAT.record_tick(simulation))
    finally:
        runtime_module.execute_activation=original_execute
    base_report=NAT.summarize_records(tick_records,seed=world_seed,graph_hash=final_graph_hash)
    report={
        "schema":ARM_SCHEMA,"study_id":STUDY_ID,"pair_id":pair_id,"structure_id":spec["structure_id"],"world_seed":world_seed,"condition":condition,"ticks":PANEL_TICKS,
        "final_initial_graph_sha256":final_graph_hash,"selected_structure_sha256":structure["structural_sha256"],
        "treated_initial_row":treated_row,"treated_owner_entity_id":treated_entity,"treated_owner_subject_id":treated_subject,"treated_owner_last_alive_tick":treated_last_alive_tick,
        "reader_bindings":structure["reader_bindings"],"designated_node_loci":structure["designated_node_loci"],"designated_edge_loci":structure["designated_edge_loci"],
        "input_port_schema":str(subject.activation.input_port_schema),"input_port_width":int(subject_vm_input_port_width(subject.activation)),
        "treated_activation_records":collector.records,
        "base_observer_summary":{k:v for k,v in base_report.items() if k!="tick_records"},
        "intervention_scope":"treated stable owner source-recall match neural coordinates only" if condition!="intact" else "none",
        "other_owner_match_inputs_directly_cut":False,"observer_feedback_to_subject_or_world":False,"goal_or_value_inference_performed":False,"selection_qualification":False,"V7_authorized":False,
    }
    (output_root/"arm_report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return report


def run_pair(*,target: Path,output_root: Path,pair_id: str) -> dict[str,Any]:
    verify_target(project=PROJECT,target=target); _pair_spec(pair_id)
    final_dir=output_root/f"pair_{pair_id}"; partial_dir=output_root/f"_partial_pair_{pair_id}"
    if final_dir.exists() or partial_dir.exists(): raise FileExistsError(f"single-use pair output exists: {pair_id}")
    partial_dir.mkdir(parents=True)
    try:
        for condition in CONDITIONS: _run_condition(target=target,pair_id=pair_id,condition=condition,output_root=partial_dir/condition)
        (partial_dir/"pair_manifest.json").write_text(json.dumps({"pair_id":pair_id,"conditions":list(CONDITIONS),"scientific_assessment_performed":False},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        os.replace(partial_dir,final_dir)
    except Exception:
        raise
    return {"pair_id":pair_id,"status":"raw_pair_complete_assessment_not_run","final_dir":str(final_dir)}


def _worker(args: tuple[str,str,str]) -> dict[str,Any]:
    target,root,pair_id=args
    return run_pair(target=Path(target),output_root=Path(root),pair_id=pair_id)


def run_panel(*,target: Path,output_root: Path,max_workers: int) -> list[dict[str,Any]]:
    verify_target(project=PROJECT,target=target)
    if output_root.exists(): raise FileExistsError("formal result root must be absent before single-use execution")
    output_root.mkdir(parents=True)
    workers=len(PAIR_SPECS) if int(max_workers)==0 else int(max_workers)
    if workers not in (12,16): raise ValueError("max-workers must resolve to 12 or 16 for this frozen panel")
    args=[(str(target),str(output_root),str(x["pair_id"])) for x in PAIR_SPECS]; results=[]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures={pool.submit(_worker,x):x[2] for x in args}
        try:
            for future in as_completed(futures): results.append(future.result())
        except Exception:
            for future in futures: future.cancel()
            raise
    return sorted(results,key=lambda x:x["pair_id"])


def main() -> int:
    parser=argparse.ArgumentParser(); parser.add_argument("--target",type=Path,required=True); parser.add_argument("--output-root",type=Path,default=RESULT_ROOT); parser.add_argument("--pair-id"); parser.add_argument("--max-workers",type=int,default=12); args=parser.parse_args()
    if args.pair_id: result=run_pair(target=args.target.resolve(),output_root=args.output_root.resolve(),pair_id=args.pair_id)
    else: result=run_panel(target=args.target.resolve(),output_root=args.output_root.resolve(),max_workers=args.max_workers)
    print(json.dumps(result,ensure_ascii=False)); return 0

if __name__=="__main__": raise SystemExit(main())
