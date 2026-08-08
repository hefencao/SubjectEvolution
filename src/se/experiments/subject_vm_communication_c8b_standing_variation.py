"""COMM-C8b: role-free standing-variation substrate for communication studies.

The bootstrap is study-only and applied symmetrically to every founder.  It is
not a sender/receiver assignment and is not an evolved result.  Its sole purpose
is to make the already-existing Subject Graph fields structurally reachable
from the clean empty graph that C8a showed to be closed under current mutation.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import shutil
from typing import Any

import numpy as np

from .. import __version__
from ..cfg import load_config
from ..subject_vm.runtime import SubjectVMRuntime
from .subject_vm_communication_target_c7 import Parameters as C7Parameters, _configured as _configured_c7
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json

TARGET_SCHEMA = "se-subject-vm-communication-c8b-standing-variation-target-v1"
STUDY_SCHEMA = "se-subject-vm-communication-c8b-standing-variation-study-v1"
BOOTSTRAP_SCHEMA = "role-free-standing-variation-one-node-v1"
BOOTSTRAP_SCHEMA_V2 = "role-free-standing-variation-one-node-v2"
SEEDS = (15511, 15512, 15513, 15514, 15515, 15516)
C8B2_SEEDS = (15521, 15522, 15523, 15524, 15525, 15526)
BOOTSTRAP_NODE = 8


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = SEEDS
    founders: int = 64
    bootstrap_node: int = BOOTSTRAP_NODE
    bootstrap_schema: str = BOOTSTRAP_SCHEMA

    def validate(self) -> None:
        if self.seeds not in (SEEDS, C8B2_SEEDS):
            raise ValueError("unsupported C8b seed panel")
        if self.bootstrap_schema not in (BOOTSTRAP_SCHEMA, BOOTSTRAP_SCHEMA_V2):
            raise ValueError("unsupported C8b bootstrap schema")
        if self.founders != 64 or self.bootstrap_node != BOOTSTRAP_NODE:
            raise ValueError("C8b bootstrap geometry changed")


def load_target(path: str | Path) -> dict[str, Any]:
    target_path=Path(path).resolve(); payload=json.loads(target_path.read_text(encoding="utf-8"))
    if payload.get("schema")!=TARGET_SCHEMA: raise ValueError("unsupported C8b target schema")
    unsigned=dict(payload); recorded=str(unsigned.pop("registry_sha256", ""))
    if recorded!=_canonical_sha256(unsigned): raise ValueError("C8b target checksum mismatch")
    root=target_path.parent.parent.parent
    for key,item in payload["dependencies"].items():
        dependency=root/item["path"]
        if _sha256_file(dependency)!=item["file_sha256"]: raise ValueError(f"C8b dependency file changed: {key}")
        content=json.loads(dependency.read_text(encoding="utf-8"))
        if str(content.get(item["identity_key"]))!=str(item["identity"]): raise ValueError(f"C8b dependency identity changed: {key}")
    return payload


def _founder_rank(entity_ids: np.ndarray) -> np.ndarray:
    ids=np.asarray(entity_ids,dtype=np.uint64)
    order=np.argsort(ids,kind="stable")
    rank=np.empty(ids.size,dtype=np.int32); rank[order]=np.arange(ids.size,dtype=np.int32)
    return rank


def prime_role_free_standing_variation(runtime: SubjectVMRuntime, rows: np.ndarray, *, seed: int, schema: str = BOOTSTRAP_SCHEMA) -> dict[str, Any]:
    """Install one generic expressed node per founder using stable-ID rank only.

    No environment state, position, outcome, lineage performance, sender label or
    receiver label is read.  The same node may expose ordinary input/output,
    carrier and target fields; communication-related coordinates are merely part
    of a balanced standing-variation grid.
    """
    storage=runtime.storage
    if storage is None: raise ValueError("C8b requires Subject VM storage")
    rows=np.asarray(rows,dtype=np.int32)
    ids=storage.owner_entity_id[rows]
    if np.any(ids==0): raise ValueError("C8b bootstrap requires owned rows")
    rank=_founder_rank(ids)
    # Seed rotates a deterministic grid without consulting world state.  V1 is
    # retained exactly as failed evidence.  V2 uses coprime cycles so every
    # registered coordinate is represented even in the 64-founder panel.
    phase=int(seed)%720
    k=(rank+phase).astype(np.int64)
    node=BOOTSTRAP_NODE
    if node>=storage.node_capacity: raise ValueError("C8b bootstrap node outside capacity")
    storage.node_expressed[rows,node]=True
    storage.node_operator_id[rows,node]=np.uint16(1)  # bounded tanh, role-neutral
    storage.node_activation_phase[rows,node]=np.uint16(0)
    if schema == BOOTSTRAP_SCHEMA:
        input_choice=k%16; out_choice=(k//32)%9; signal_choice=(k//64)%4; target_choice=(k//128)%5
        input_sign=(k//16)%2; output_sign=(k//288)%2; signal_sign=(k//256)%2; target_sign=(k//640)%2
    elif schema == BOOTSTRAP_SCHEMA_V2:
        input_choice=(5*k+3)%16; out_choice=(7*k+2)%9; signal_choice=(3*k+1)%4; target_choice=(3*k+2)%5
        input_sign=(k//2)%2; output_sign=(k//3)%2; signal_sign=(k//5)%2; target_sign=(k//7)%2
    else:
        raise ValueError("unsupported C8b bootstrap schema")
    storage.node_input_port[rows,node]=input_choice.astype(np.int16)
    storage.node_input_gate[rows,node]=np.where(input_sign==0,1.0,-1.0).astype(np.float32)
    storage.node_output_port[rows,node]=np.where(out_choice==8,-1,out_choice).astype(np.int16)
    storage.node_output_gate[rows,node]=np.where(out_choice==8,0.0,np.where(output_sign==0,0.5,-0.5)).astype(np.float32)
    storage.node_signal_port[rows,node]=np.where(signal_choice==3,-1,signal_choice).astype(np.int16)
    storage.node_signal_gate[rows,node]=np.where(signal_choice==3,0.0,np.where(signal_sign==0,1.0,-1.0)).astype(np.float32)
    storage.node_target_port[rows,node]=np.where(target_choice==4,-1,target_choice).astype(np.int16)
    storage.node_target_gate[rows,node]=np.where(target_choice==4,0.0,np.where(target_sign==0,1.0,-1.0)).astype(np.float32)
    storage.node_state[rows,node,0]=np.float32(0.0)
    storage.validate_internal()
    return {
        "schema":schema,"seed":int(seed),"founder_count":int(rows.size),"node_index":node,
        "uses_entity_stable_id_only_for_deterministic_rank":True,"uses_world_state":False,"uses_location":False,
        "uses_sender_receiver_roles":False,"uses_outcome":False,"uses_lineage_feedback":False,
        "input_ports":storage.node_input_port[rows,node].astype(int).tolist(),
        "output_ports":storage.node_output_port[rows,node].astype(int).tolist(),
        "signal_ports":storage.node_signal_port[rows,node].astype(int).tolist(),
        "target_ports":storage.node_target_port[rows,node].astype(int).tolist(),
    }


def _snapshot_by_id(runtime: SubjectVMRuntime, rows: np.ndarray) -> dict[int, tuple[int,...]]:
    s=runtime.storage; assert s is not None
    result={}
    for row in np.asarray(rows,dtype=np.int32).tolist():
        result[int(s.owner_entity_id[row])]=(
            int(s.node_expressed[row,BOOTSTRAP_NODE]),int(s.node_input_port[row,BOOTSTRAP_NODE]),
            int(s.node_output_port[row,BOOTSTRAP_NODE]),int(s.node_signal_port[row,BOOTSTRAP_NODE]),
            int(s.node_target_port[row,BOOTSTRAP_NODE]),
            int(round(float(s.node_input_gate[row,BOOTSTRAP_NODE])*1000)),
            int(round(float(s.node_output_gate[row,BOOTSTRAP_NODE])*1000)),
            int(round(float(s.node_signal_gate[row,BOOTSTRAP_NODE])*1000)),
            int(round(float(s.node_target_gate[row,BOOTSTRAP_NODE])*1000)),
        )
    return result


def _probe(base: Any, seed: int, p: Parameters) -> dict[str, Any]:
    cfg=_configured_c7(base,seed,C7Parameters(),evolution=True).subject_vm
    capacity=2*p.founders
    parents=np.arange(p.founders,dtype=np.int32); children=np.arange(p.founders,capacity,dtype=np.int32)
    entity_ids=np.uint64(seed)*np.uint64(1_000_000)+np.arange(1,capacity+1,dtype=np.uint64)
    subject_ids=entity_ids+np.uint64(40_000_000)
    runtime=SubjectVMRuntime.initialize(cfg,entity_capacity=capacity,active_rows=parents,entity_ids=entity_ids,subject_ids=subject_ids)
    bootstrap=prime_role_free_standing_variation(runtime,parents,seed=seed,schema=p.bootstrap_schema)
    before=_snapshot_by_id(runtime,parents)
    s=runtime.storage; assert s is not None
    node=p.bootstrap_node
    input_ports=s.node_input_port[parents,node]; output_ports=s.node_output_port[parents,node]
    signal_ports=s.node_signal_port[parents,node]; target_ports=s.node_target_port[parents,node]
    # Permute rows but preserve stable IDs; the same identity must get the same phenotype.
    perm=np.roll(parents,7)
    runtime2=SubjectVMRuntime.initialize(cfg,entity_capacity=capacity,active_rows=perm,entity_ids=entity_ids,subject_ids=subject_ids)
    prime_role_free_standing_variation(runtime2,perm,seed=seed,schema=p.bootstrap_schema)
    permutation_invariant=before==_snapshot_by_id(runtime2,perm)
    # Projection costs are defined even before world activation; set deterministic
    # finite node state to probe only bounded projection accounting.
    s.node_state[parents,node,0]=np.linspace(-2.0,2.0,p.founders,dtype=np.float32)
    carriers=runtime.project_signal_carriers(parents)
    candidates=np.stack([np.roll(children,-slot) for slot in range(int(cfg.signal_target_projection.target_width))],axis=1).astype(np.int32)
    targets=runtime.project_signal_target_slots(parents,candidates)
    runtime.inherit_births(parents,children,entity_ids,subject_ids)
    child_expressed=int(np.count_nonzero(s.node_expressed[children,node]))
    child_signal=s.node_signal_port[children,node]; child_target=s.node_target_port[children,node]
    return {
        "seed":int(seed),"bootstrap":bootstrap,"permutation_invariant_by_stable_id":permutation_invariant,
        "expressed_founders":int(np.count_nonzero(s.node_expressed[parents,node])),
        "signal_active_founders":int(np.count_nonzero(signal_ports>=0)),"signal_disabled_founders":int(np.count_nonzero(signal_ports<0)),
        "target_active_founders":int(np.count_nonzero(target_ports>=0)),"target_disabled_founders":int(np.count_nonzero(target_ports<0)),
        "action_output_active_founders":int(np.count_nonzero(output_ports>=0)),"action_output_disabled_founders":int(np.count_nonzero(output_ports<0)),
        "signal_input_founders":int(np.count_nonzero((input_ports>=8)&(input_ports<=10))),"non_signal_input_founders":int(np.count_nonzero((input_ports<8)|(input_ports>10))),
        "output_ports_present":sorted(set(int(v) for v in output_ports.tolist() if int(v)>=0)),
        "carrier_active_paths":int(carriers.total_active_paths),"carrier_cost_units":int(carriers.total_counted_cost_units),
        "carrier_cost_units_per_path":int(cfg.signal_projection.physical_cost.active_path_cost_units),
        "target_active_paths":int(targets.total_active_paths),"target_cost_units":int(targets.total_counted_cost_units),
        "target_cost_units_per_path":int(cfg.signal_target_projection.physical_cost.active_path_cost_units),
        "child_expressed":child_expressed,
        "child_signal_ports_in_bounds":bool(np.all((child_signal>=-1)&(child_signal<3))),
        "child_target_ports_in_bounds":bool(np.all((child_target>=-1)&(child_target<4))),
        "signal_inherited_births":int(runtime.signal_projection_accounting.inherited_births),
        "target_inherited_births":int(runtime.signal_target_projection_accounting.inherited_births),
        "sender_receiver_roles_assigned":False,"environment_outcome_used":False,
    }


def run(target: str|Path, output: str|Path, *, overwrite: bool=False)->dict[str,Any]:
    target_path=Path(target).resolve(); registered=load_target(target_path); p=Parameters(seeds=tuple(int(v) for v in registered["seed_panel"]), bootstrap_schema=str(registered["bootstrap_contract"]["schema"])); p.validate()
    base_path=target_path.parent.parent.parent/registered["base_config"]
    if _sha256_file(base_path)!=registered["base_config_file_sha256"]: raise ValueError("C8b base config checksum mismatch")
    root=Path(output).resolve()
    if root.exists():
        if not overwrite: raise FileExistsError(root)
        shutil.rmtree(root)
    root.mkdir(parents=True); base=load_config(base_path)
    report={"schema":STUDY_SCHEMA,"project_version":__version__,"target_registry_sha256":registered["registry_sha256"],"parameters":asdict(p),"records":[_probe(base,seed,p) for seed in p.seeds],
            "bootstrap_schema":p.bootstrap_schema,"bootstrap_is_study_only":True,"bootstrap_is_evolved_result":False,"sender_receiver_roles_assigned":False,"communication_reward_or_value_added":False,"resource_or_lineage_feedback_added":False,"ecological_selection_run":False}
    report["study_sha256"]=_canonical_sha256(report); _write_json(root/"study_report.json",report); return report


def main()->None:
    p=argparse.ArgumentParser();p.add_argument("--target",required=True);p.add_argument("--output",required=True);p.add_argument("--overwrite",action="store_true");a=p.parse_args();r=run(a.target,a.output,overwrite=a.overwrite);print(json.dumps({"study_sha256":r["study_sha256"]},ensure_ascii=False))
if __name__=="__main__":main()
