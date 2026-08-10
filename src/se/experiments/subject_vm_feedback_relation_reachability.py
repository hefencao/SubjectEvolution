"""Controlled clean-graph reachability of multi-source feedback relation motifs.

This prerequisite combines the already-qualified SG-06A generic topology birth
mutation with FB-I2 feedback-port birth mutation under fixed-population full
replacement and no fitness selection.  It asks only whether an exactly empty
founder graph can reach a hereditary structural motif in which at least one
Action-coordinate feedback node and one Objective-Fact-coordinate feedback
node both lie in the ancestry of an Action readout.  It does not test whether
that motif is useful, selected, or reinforcement learning.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, replace
import hashlib
import json
from pathlib import Path
import zipfile
from typing import Any

import numpy as np

from .. import __version__
from ..cfg import load_config
from ..checkpointing import config_sha256
from ..subject_vm import (
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
    SUBJECT_VM_FEEDBACK_INGRESS_EVOLUTION_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_PHYSICAL_COST_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_STAGE2_SCHEMA,
    SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
    SUBJECT_VM_TOPOLOGY_PHYSICAL_COST_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMFeedbackIngressConfig,
    SubjectVMFeedbackIngressEvolutionConfig,
    SubjectVMFeedbackIngressPhysicalCostConfig,
    SubjectVMRuntime,
    SubjectVMTopologyEvolutionConfig,
    SubjectVMTopologyPhysicalCostConfig,
    validate_subject_vm_config,
)
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_event_t4_delayed_utility import _prepare_output
from .subject_vm_topology_evolution_sg06a_source_health import (
    SAFE_ENERGY_PER_COST_UNIT,
    _regions,
    _row_fingerprints,
    _rows_equal,
    _structure_arrays,
)

TARGET_SCHEMA = "se-subject-vm-feedback-relation-reachability-target-v1"
STUDY_SCHEMA = "se-subject-vm-feedback-relation-reachability-study-v1"
RECORD_SCHEMA = "se-subject-vm-feedback-relation-reachability-seed-record-v1"
BUNDLE_SCHEMA = "se-subject-vm-feedback-relation-reachability-result-bundle-v1"
SG06A_STUDY_SHA = "b8dafc6b2f455eee7f1d50c0b3733e2ba3563671a8a48926f856e56b19577e4c"
SEED_PREFIX = f"{SG06A_STUDY_SHA}|FB-RELATION|clean-graph-reachability|"


def _derived_seeds() -> tuple[int, ...]:
    result: list[int] = []
    for index in range(3):
        digest = hashlib.sha256(f"{SEED_PREFIX}{index}".encode("utf-8")).digest()
        result.append(int.from_bytes(digest[:4], "big") & 0x7FFFFFFF)
    return tuple(result)


SEEDS = _derived_seeds()


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = SEEDS
    lineages: int = 16
    replacement_generations: int = 6
    topology_mutation_probability: float = 0.75
    field_mutation_probability: float = 0.65
    feedback_mutation_probability: float = 0.75
    feedback_max_paths: int = 4
    gate_mutation_std: float = 0.25
    gate_min: float = -1.5
    gate_max: float = 1.5
    max_expressed_nodes: int = 6
    max_expressed_edges: int = 6
    topology_node_cost_units: int = 2
    topology_edge_cost_units: int = 3
    feedback_path_cost_units: int = 2
    energy_per_cost_unit: float = SAFE_ENERGY_PER_COST_UNIT

    def validate(self) -> None:
        if self.seeds != SEEDS:
            raise ValueError("feedback-relation frozen seed panel changed")
        if (self.lineages, self.replacement_generations) != (16, 6):
            raise ValueError("feedback-relation replacement contract changed")
        if (self.topology_mutation_probability, self.field_mutation_probability, self.feedback_mutation_probability) != (0.75, 0.65, 0.75):
            raise ValueError("feedback-relation mutation contract changed")
        if self.feedback_max_paths != 4:
            raise ValueError("feedback-relation path bound changed")
        if (self.gate_mutation_std, self.gate_min, self.gate_max) != (0.25, -1.5, 1.5):
            raise ValueError("feedback-relation gate contract changed")
        if (self.max_expressed_nodes, self.max_expressed_edges) != (6, 6):
            raise ValueError("feedback-relation topology bounds changed")
        if (self.topology_node_cost_units, self.topology_edge_cost_units, self.feedback_path_cost_units) != (2, 3, 2):
            raise ValueError("feedback-relation cost-unit contract changed")
        if self.energy_per_cost_unit != SAFE_ENERGY_PER_COST_UNIT:
            raise ValueError("feedback-relation physical energy scale changed")


def _subject_vm_config(p: Parameters, *, topology_mutate: bool, feedback_mutate: bool) -> SubjectVMConfig:
    topo_field = p.field_mutation_probability if topology_mutate else 0.0
    feedback_field = p.field_mutation_probability if feedback_mutate else 0.0
    cfg = SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE2_SCHEMA,
        node_state_width=3,
        regions=_regions(),
        activation=SubjectVMActivationConfig(
            schema=SUBJECT_VM_ACTIVATION_SCHEMA,
            input_port_schema=SUBJECT_VM_INPUT_PORT_SCHEMA,
            output_port_schema=SUBJECT_VM_OUTPUT_PORT_SCHEMA,
            activation_clip=8.0,
            output_clip=8.0,
        ),
        topology_evolution=SubjectVMTopologyEvolutionConfig(
            schema=SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
            enabled=True,
            mutation_probability=p.topology_mutation_probability if topology_mutate else 0.0,
            node_expression_probability=topo_field,
            node_operator_probability=topo_field,
            node_phase_probability=topo_field,
            node_input_probability=topo_field,
            node_output_probability=topo_field,
            edge_expression_probability=topo_field,
            edge_routing_probability=topo_field,
            edge_parameter_probability=topo_field,
            gate_mutation_std=p.gate_mutation_std,
            gate_min=p.gate_min,
            gate_max=p.gate_max,
            bandwidth_mutation_std=0.25,
            bandwidth_min=0.25,
            bandwidth_max=2.0,
            max_activation_phase=3,
            max_expressed_nodes=p.max_expressed_nodes,
            max_expressed_edges=p.max_expressed_edges,
            birth_mutation_base_cost_units=2,
            birth_mutation_per_field_cost_units=1,
            physical_cost=SubjectVMTopologyPhysicalCostConfig(
                schema=SUBJECT_VM_TOPOLOGY_PHYSICAL_COST_SCHEMA,
                enabled=True,
                active_node_cost_units=p.topology_node_cost_units,
                active_edge_cost_units=p.topology_edge_cost_units,
                energy_per_cost_unit=p.energy_per_cost_unit,
            ),
        ),
        feedback_ingress=SubjectVMFeedbackIngressConfig(
            schema=SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
            enabled=True,
            fact_clip=4.0,
            max_ingress_paths=p.feedback_max_paths,
            evolution=SubjectVMFeedbackIngressEvolutionConfig(
                schema=SUBJECT_VM_FEEDBACK_INGRESS_EVOLUTION_SCHEMA,
                enabled=True,
                mutation_probability=p.feedback_mutation_probability if feedback_mutate else 0.0,
                port_mutation_probability=feedback_field,
                gate_mutation_probability=feedback_field,
                gate_mutation_std=p.gate_mutation_std,
                gate_min=p.gate_min,
                gate_max=p.gate_max,
            ),
            physical_cost=SubjectVMFeedbackIngressPhysicalCostConfig(
                schema=SUBJECT_VM_FEEDBACK_INGRESS_PHYSICAL_COST_SCHEMA,
                enabled=True,
                active_path_cost_units=p.feedback_path_cost_units,
                energy_per_cost_unit=p.energy_per_cost_unit,
            ),
        ),
    )
    validate_subject_vm_config(cfg)
    return cfg


def feedback_relation_motifs(runtime: SubjectVMRuntime, rows: np.ndarray) -> dict[str, Any]:
    """Read-only role-family motif audit; no coordinate or Action semantics."""
    storage = runtime.storage
    assert storage is not None
    joint_rows = 0
    action_path_rows = 0
    fact_path_rows = 0
    output_rows = 0
    per_row_joint_outputs: list[int] = []
    for row in rows.tolist():
        expressed = set(int(v) for v in np.flatnonzero(storage.node_expressed[row]).tolist())
        action_nodes = {node for node in expressed if 0 <= int(storage.node_feedback_port[row, node]) < SUBJECT_VM_FEEDBACK_ACTION_WIDTH}
        fact_nodes = {node for node in expressed if int(storage.node_feedback_port[row, node]) >= SUBJECT_VM_FEEDBACK_ACTION_WIDTH}
        outputs = {node for node in expressed if int(storage.node_output_port[row, node]) >= 0}
        action_path_rows += int(bool(action_nodes))
        fact_path_rows += int(bool(fact_nodes))
        output_rows += int(bool(outputs))
        reverse: dict[int, set[int]] = {node: set() for node in expressed}
        for edge in np.flatnonzero(storage.edge_expressed[row]).tolist():
            source = int(storage.edge_source[row, edge]); target = int(storage.edge_target[row, edge])
            if source in expressed and target in expressed:
                reverse.setdefault(target, set()).add(source)
        joint_outputs = 0
        for output in outputs:
            ancestry = {output}
            stack = [output]
            while stack:
                current = stack.pop()
                for parent in reverse.get(current, ()):
                    if parent not in ancestry:
                        ancestry.add(parent); stack.append(parent)
            if ancestry & action_nodes and ancestry & fact_nodes:
                joint_outputs += 1
        joint_rows += int(joint_outputs > 0)
        per_row_joint_outputs.append(joint_outputs)
    return {
        "subjects_with_action_feedback_path": action_path_rows,
        "subjects_with_fact_feedback_path": fact_path_rows,
        "subjects_with_action_output": output_rows,
        "subjects_with_joint_action_fact_readout_ancestry": joint_rows,
        "joint_action_fact_output_count": int(sum(per_row_joint_outputs)),
        "max_joint_outputs_per_subject": int(max(per_row_joint_outputs, default=0)),
    }


def _effective_config(base: Any, *, seed: int, topology_mutate: bool, feedback_mutate: bool, p: Parameters) -> Any:
    return replace(base, run=replace(base.run, seed=int(seed)), subject_vm=_subject_vm_config(p, topology_mutate=topology_mutate, feedback_mutate=feedback_mutate))


def _seed_arm(base: Any, *, seed: int, arm: str, topology_mutate: bool, feedback_mutate: bool, p: Parameters) -> dict[str, Any]:
    cfg = _effective_config(base, seed=seed, topology_mutate=topology_mutate, feedback_mutate=feedback_mutate, p=p)
    capacity = p.lineages * 2
    block_a = np.arange(p.lineages, dtype=np.int32); block_b = np.arange(p.lineages, capacity, dtype=np.int32)
    entity_ids = np.zeros(capacity, dtype=np.uint64); subject_ids = np.zeros(capacity, dtype=np.uint64)
    entity_ids[block_a] = np.arange(1, p.lineages + 1, dtype=np.uint64) + np.uint64(seed * 100000)
    subject_ids[block_a] = np.arange(1, p.lineages + 1, dtype=np.uint64) + np.uint64(seed * 1000000)
    runtime = SubjectVMRuntime.initialize(cfg.subject_vm, entity_capacity=capacity, active_rows=block_a, entity_ids=entity_ids, subject_ids=subject_ids)
    founder = _structure_arrays(runtime, block_a); founder_fps = _row_fingerprints(founder)
    parent_rows, child_rows = block_a, block_b
    parent_arrays = founder; parent_fps = founder_fps
    generation_records: list[dict[str, Any]] = []
    joint_seen = 0
    for generation in range(1, p.replacement_generations + 1):
        entity_ids[child_rows] = np.arange(1, p.lineages + 1, dtype=np.uint64) + np.uint64(seed * 100000 + generation * 1000)
        subject_ids[child_rows] = np.arange(1, p.lineages + 1, dtype=np.uint64) + np.uint64(seed * 1000000 + generation * 1000)
        runtime.inherit_births(parent_rows, child_rows, entity_ids, subject_ids)
        child_arrays = _structure_arrays(runtime, child_rows); child_fps = _row_fingerprints(child_arrays)
        motifs = feedback_relation_motifs(runtime, child_rows)
        joint_seen += int(motifs["subjects_with_joint_action_fact_readout_ancestry"])
        runtime.activate(rows=child_rows, input_values=np.zeros((p.lineages,16), dtype=np.float32), tick=generation, output_width=8)
        topo = runtime.last_topology_physical_cost_batch; feedback = runtime.last_feedback_physical_cost_batch
        assert topo is not None and feedback is not None
        expected_topo = topo.expressed_node_count.astype(np.int64)*p.topology_node_cost_units + topo.expressed_edge_count.astype(np.int64)*p.topology_edge_cost_units
        expected_feedback = feedback.active_path_count.astype(np.int64)*p.feedback_path_cost_units
        generation_records.append({
            "generation":generation,
            "changed_from_parent_count":int(np.count_nonzero(~_rows_equal(parent_arrays, child_arrays))),
            "unique_structure_count":len(set(child_fps)),
            "motifs":motifs,
            "topology_cost_exact":bool(np.array_equal(topo.counted_cost_units, expected_topo)),
            "feedback_cost_exact":bool(np.array_equal(feedback.counted_cost_units, expected_feedback)),
        })
        runtime.release_deaths(parent_rows, entity_ids, subject_ids); entity_ids[parent_rows]=0; subject_ids[parent_rows]=0
        parent_rows, child_rows = child_rows, parent_rows; parent_arrays=child_arrays; parent_fps=child_fps
    final_arrays=_structure_arrays(runtime,parent_rows); final_fps=_row_fingerprints(final_arrays); final_motifs=feedback_relation_motifs(runtime,parent_rows)
    storage=runtime.storage; assert storage is not None
    feedback_paths=int(np.count_nonzero(storage.node_expressed[parent_rows] & (storage.node_feedback_port[parent_rows]>=0)))
    other_specialized_empty=bool(np.all(storage.node_recall_port[parent_rows]==-1) and np.all(storage.node_signal_port[parent_rows]==-1) and np.all(storage.node_target_port[parent_rows]==-1))
    snapshot=runtime.snapshot_state(); clone=runtime.clone(); alive=entity_ids!=0
    restored=SubjectVMRuntime.restore(cfg.subject_vm,entity_capacity=capacity,payload=snapshot,alive=alive,entity_ids=entity_ids,subject_ids=subject_ids)
    clone_arrays=_structure_arrays(clone,parent_rows); restored_arrays=_structure_arrays(restored,parent_rows)
    clone_exact=all(np.array_equal(final_arrays[k],clone_arrays[k]) for k in final_arrays)
    checkpoint_exact=all(np.array_equal(final_arrays[k],restored_arrays[k]) for k in final_arrays)
    final_empty=bool(not np.any(storage.node_expressed[parent_rows]) and not np.any(storage.edge_expressed[parent_rows]) and feedback_paths==0)
    if not topology_mutate and not feedback_mutate:
        arm_qualified=final_empty
    elif topology_mutate and not feedback_mutate:
        arm_qualified=bool(np.any(storage.node_expressed[parent_rows]) and feedback_paths==0 and final_motifs["subjects_with_joint_action_fact_readout_ancestry"]==0)
    else:
        arm_qualified=bool(final_motifs["subjects_with_joint_action_fact_readout_ancestry"]>0 and final_motifs["subjects_with_action_feedback_path"]>0 and final_motifs["subjects_with_fact_feedback_path"]>0 and joint_seen>0)
    arm_qualified=bool(arm_qualified and other_specialized_empty and clone_exact and checkpoint_exact and all(r["topology_cost_exact"] and r["feedback_cost_exact"] for r in generation_records))
    return {
        "arm":arm,"config_sha256":config_sha256(cfg),"generation_records":generation_records,
        "final_unique_structure_count":len(set(final_fps)),"final_founder_exact_fraction":float(np.mean(np.asarray(final_fps)==np.asarray(founder_fps))),
        "final_feedback_path_count":feedback_paths,"final_motifs":final_motifs,"joint_motif_exposures_across_generations":joint_seen,
        "other_specialized_ingress_remained_empty":other_specialized_empty,"clone_exact":clone_exact,"checkpoint_exact":checkpoint_exact,
        "topology_accounting":asdict(runtime.topology_evolution_accounting),"feedback_accounting":asdict(runtime.feedback_ingress_accounting),
        "final_structure_sha256":_canonical_sha256({k:v.tolist() for k,v in final_arrays.items()}),"arm_qualified":arm_qualified,
    }


def _seed_record(base: Any, *, seed: int, root: Path, p: Parameters) -> dict[str, Any]:
    arms={
        "enabled-zero-mutation-control":_seed_arm(base,seed=seed,arm="enabled-zero-mutation-control",topology_mutate=False,feedback_mutate=False,p=p),
        "topology-only-variation":_seed_arm(base,seed=seed,arm="topology-only-variation",topology_mutate=True,feedback_mutate=False,p=p),
        "joint-topology-feedback-variation":_seed_arm(base,seed=seed,arm="joint-topology-feedback-variation",topology_mutate=True,feedback_mutate=True,p=p),
    }
    repeat=_seed_arm(base,seed=seed,arm="joint-repeatability-probe",topology_mutate=True,feedback_mutate=True,p=p)
    joint=arms["joint-topology-feedback-variation"]
    repeatability_exact=bool(joint["final_structure_sha256"]==repeat["final_structure_sha256"] and joint["topology_accounting"]==repeat["topology_accounting"] and joint["feedback_accounting"]==repeat["feedback_accounting"])
    record={"schema":RECORD_SCHEMA,"project_version":__version__,"seed":seed,"arms":arms,"repeatability_exact":repeatability_exact,"selection_enabled":False,
            "coordinate_semantics_used_for_selection":False,"seed_qualified":bool(all(a["arm_qualified"] for a in arms.values()) and repeatability_exact)}
    record["record_sha256"]=_canonical_sha256(record); _write_json(root/f"seed_{seed}"/"seed_record.json",record); return record


def _target_parameters(t: dict[str,Any]) -> Parameters:
    return Parameters(seeds=tuple(t["seeds"]),lineages=t["lineages"],replacement_generations=t["replacement_generations"],topology_mutation_probability=t["topology_mutation_probability"],field_mutation_probability=t["field_mutation_probability"],feedback_mutation_probability=t["feedback_mutation_probability"],feedback_max_paths=t["feedback_max_paths"],gate_mutation_std=t["gate_mutation_std"],gate_min=t["gate_min"],gate_max=t["gate_max"],max_expressed_nodes=t["max_expressed_nodes"],max_expressed_edges=t["max_expressed_edges"],topology_node_cost_units=t["topology_node_cost_units"],topology_edge_cost_units=t["topology_edge_cost_units"],feedback_path_cost_units=t["feedback_path_cost_units"],energy_per_cost_unit=t["energy_per_cost_unit"])


def verify_target(path: str|Path) -> dict[str,Any]:
    pth=Path(path).resolve(); t=json.loads(pth.read_text())
    if t.get("schema")!=TARGET_SCHEMA or t.get("status")!="PREREGISTERED": raise ValueError("feedback-relation target schema/status mismatch")
    if t.get("sg06a_study_sha256")!=SG06A_STUDY_SHA: raise ValueError("SG-06A study identity changed")
    if tuple(t.get("seeds",[]))!=SEEDS or t.get("seed_derivation_index_range")!="0..2": raise ValueError("feedback-relation seed derivation changed")
    params=_target_parameters(t); params.validate()
    cfg=Path(t["base_config"]); cfg=cfg if cfg.is_absolute() else Path.cwd()/cfg
    if _sha256_file(cfg)!=t["base_config_sha256"]: raise ValueError("feedback-relation base config changed")
    if t.get("selection_enabled") is not False or t.get("founder_graph")!="exactly-empty": raise ValueError("feedback-relation controlled source contract changed")
    expected={"all_3_seeds_qualified":True,"zero_mutation_control_remains_empty":True,"topology_only_control_has_no_feedback_paths":True,"joint_arm_has_final_action_and_fact_feedback_paths":True,"joint_arm_has_final_shared_readout_ancestry_motif":True,"other_specialized_ingress_remains_empty":True,"topology_and_feedback_costs_closed_form_exact":True,"clone_checkpoint_repeatability_exact":True}
    if t.get("qualification_gate")!=expected: raise ValueError("feedback-relation qualification gate changed")
    return {"verified":True,"target_sha256":_sha256_file(pth),"seeds":list(SEEDS)}


def run_study(target_path: str|Path, *, output_root: str|Path, overwrite: bool=False) -> dict[str,Any]:
    v=verify_target(target_path); t=json.loads(Path(target_path).read_text()); params=_target_parameters(t)
    root=Path(output_root).resolve(); _prepare_output(root,overwrite=overwrite)
    cfg=Path(t["base_config"]); cfg=cfg if cfg.is_absolute() else Path.cwd()/cfg; base=load_config(cfg)
    records=[_seed_record(base,seed=s,root=root,p=params) for s in params.seeds]
    qualified=bool(all(r["seed_qualified"] for r in records))
    report={"schema":STUDY_SCHEMA,"project_version":__version__,"target_sha256":v["target_sha256"],"parameters":asdict(params),"seed_records":records,"valid_seed_count":len(records),"qualified_seed_count":sum(r["seed_qualified"] for r in records),"qualified":qualified,
            "authorization":{"feedback_relation_search_space_reachable":qualified,"fitness_selection":False,"feedback_learning":False,"reinforcement_learning":False,"coordinate_semantics":False},
            "interpretation_boundary":"No fitness selection; only clean-graph structural reachability of Action-family + Fact-family feedback ancestry to Action readout is tested."}
    report["study_sha256"]=_canonical_sha256(report); _write_json(root/"study_report.json",report); return report


def status(target_path: str|Path, output_root: str|Path) -> dict[str,Any]:
    v=verify_target(target_path); p=Path(output_root)/"study_report.json"; complete=p.exists(); report=json.loads(p.read_text()) if complete else {}
    return {"complete":complete,"qualified":bool(report.get("qualified",False)),"study_sha256":report.get("study_sha256"),"target_sha256":v["target_sha256"]}


def pack_results(target_path: str|Path, output_root: str|Path, output: str|Path) -> dict[str,Any]:
    st=status(target_path,output_root)
    if not st["complete"]: raise ValueError("feedback-relation bundle requires complete report")
    root=Path(output_root); target=Path(target_path); report=json.loads((root/"study_report.json").read_text())
    files={target.name:target,"study_report.json":root/"study_report.json"}
    for seed in SEEDS: files[f"seed_{seed}/seed_record.json"]=root/f"seed_{seed}"/"seed_record.json"
    manifest={"schema":BUNDLE_SCHEMA,"study_sha256":report["study_sha256"],"qualified":report["qualified"],"files":{n:_sha256_file(p) for n,p in files.items()}}
    mp=root/"RESULT_BUNDLE_MANIFEST.json"; _write_json(mp,manifest); files["RESULT_BUNDLE_MANIFEST.json"]=mp
    out=Path(output); out.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(out,"w",compression=zipfile.ZIP_DEFLATED) as z:
        for n,p in files.items(): z.write(p,arcname=n)
    return {"output":str(out),"qualified":report["qualified"],"study_sha256":report["study_sha256"]}


def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__); sub=parser.add_subparsers(dest="command",required=True)
    q=sub.add_parser("verify-target"); q.add_argument("--target",required=True)
    q=sub.add_parser("run"); q.add_argument("--target",required=True); q.add_argument("--output-root",required=True); q.add_argument("--overwrite",action="store_true")
    q=sub.add_parser("status"); q.add_argument("--target",required=True); q.add_argument("--output-root",required=True)
    q=sub.add_parser("pack-results"); q.add_argument("--target",required=True); q.add_argument("--output-root",required=True); q.add_argument("--output",required=True)
    a=parser.parse_args()
    if a.command=="verify-target": result=verify_target(a.target)
    elif a.command=="run": result=run_study(a.target,output_root=a.output_root,overwrite=a.overwrite)
    elif a.command=="status": result=status(a.target,a.output_root)
    else: result=pack_results(a.target,a.output_root,a.output)
    print(json.dumps(result,ensure_ascii=False,sort_keys=True))
if __name__=="__main__": main()
