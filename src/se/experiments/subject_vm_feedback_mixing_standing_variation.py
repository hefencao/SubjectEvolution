"""Role-free behavior-neutral mixing standing variation for feedback studies.

This study follows the already accepted COMM-C8a -> C8b/C8b2 governance
pattern: when mutation-only emergence from an exactly empty graph does not
provide robust compositional standing variation, a study-only bootstrap may
supply generic structure as long as the bootstrap itself is role-free,
behavior-neutral, independent of world/outcome/lineage performance, and is not
misreported as an evolved result.

The bootstrap expresses all eight existing Subject-VM nodes and eight ordinary
edges as an identity-derived directed cycle.  Every Action output coordinate is
represented exactly once, but all generic and specialized ingress ports,
including feedback, are disabled and all node state/bias is zero.  Therefore the
founder scaffold has exactly zero Action contribution.  FB-I2 mutation remains
the only mechanism that creates Action-family or Objective-Fact-family feedback
paths in the variation arm.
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
    ACTIVATION_PHASE_MASK,
    OP_TANH,
    SUBJECT_VM_ACTIVATION_SCHEMA,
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
from .subject_vm_feedback_relation_reachability import feedback_relation_motifs
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_event_t4_delayed_utility import _prepare_output
from .subject_vm_topology_evolution_sg06a_source_health import (
    SAFE_ENERGY_PER_COST_UNIT,
    _regions,
    _row_fingerprints,
    _structure_arrays,
)

TARGET_SCHEMA = "se-subject-vm-feedback-mixing-standing-variation-target-v1"
STUDY_SCHEMA = "se-subject-vm-feedback-mixing-standing-variation-study-v1"
RECORD_SCHEMA = "se-subject-vm-feedback-mixing-standing-variation-seed-record-v1"
BUNDLE_SCHEMA = "se-subject-vm-feedback-mixing-standing-variation-result-bundle-v1"
BOOTSTRAP_SCHEMA = "role-free-behavior-neutral-eight-node-mixing-cycle-v1"
RELATION_STUDY_SHA = "ba586f082150b805663870ac0c060614c5ca2368443b315f45e304446c8d271f"
SEED_PREFIX = f"{RELATION_STUDY_SHA}|FB-MIXING-BOOTSTRAP|standing-variation|"


def _derived_seeds() -> tuple[int, ...]:
    return tuple(
        int.from_bytes(hashlib.sha256(f"{SEED_PREFIX}{index}".encode("utf-8")).digest()[:4], "big")
        & 0x7FFFFFFF
        for index in range(3)
    )


SEEDS = _derived_seeds()


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = SEEDS
    founders: int = 64
    replacement_generations: int = 3
    feedback_mutation_probability: float = 0.75
    feedback_field_mutation_probability: float = 0.65
    feedback_max_paths: int = 4
    gate_mutation_std: float = 0.25
    gate_min: float = -1.5
    gate_max: float = 1.5
    scaffold_nodes: int = 8
    scaffold_edges: int = 8
    topology_node_cost_units: int = 2
    topology_edge_cost_units: int = 3
    feedback_path_cost_units: int = 2
    energy_per_cost_unit: float = SAFE_ENERGY_PER_COST_UNIT

    def validate(self) -> None:
        if self.seeds != SEEDS:
            raise ValueError("feedback mixing bootstrap frozen seed panel changed")
        if (self.founders, self.replacement_generations) != (64, 3):
            raise ValueError("feedback mixing bootstrap population/replacement contract changed")
        if (self.feedback_mutation_probability, self.feedback_field_mutation_probability) != (0.75, 0.65):
            raise ValueError("feedback mixing bootstrap mutation contract changed")
        if self.feedback_max_paths != 4:
            raise ValueError("feedback mixing bootstrap path bound changed")
        if (self.gate_mutation_std, self.gate_min, self.gate_max) != (0.25, -1.5, 1.5):
            raise ValueError("feedback mixing bootstrap gate contract changed")
        if (self.scaffold_nodes, self.scaffold_edges) != (8, 8):
            raise ValueError("feedback mixing bootstrap geometry changed")
        if (self.topology_node_cost_units, self.topology_edge_cost_units, self.feedback_path_cost_units) != (2, 3, 2):
            raise ValueError("feedback mixing bootstrap cost-unit contract changed")
        if self.energy_per_cost_unit != SAFE_ENERGY_PER_COST_UNIT:
            raise ValueError("feedback mixing bootstrap physical scale changed")


def _subject_vm_config(p: Parameters, *, feedback_mutate: bool) -> SubjectVMConfig:
    field = p.feedback_field_mutation_probability if feedback_mutate else 0.0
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
            mutation_probability=0.0,
            node_expression_probability=0.0,
            node_operator_probability=0.0,
            node_phase_probability=0.0,
            node_input_probability=0.0,
            node_output_probability=0.0,
            edge_expression_probability=0.0,
            edge_routing_probability=0.0,
            edge_parameter_probability=0.0,
            gate_mutation_std=p.gate_mutation_std,
            gate_min=p.gate_min,
            gate_max=p.gate_max,
            bandwidth_mutation_std=0.25,
            bandwidth_min=0.25,
            bandwidth_max=2.0,
            max_activation_phase=3,
            max_expressed_nodes=p.scaffold_nodes,
            max_expressed_edges=p.scaffold_edges,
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
                port_mutation_probability=field,
                gate_mutation_probability=field,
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


def _identity_permutation(*, seed: int, entity_id: int, family: str, width: int = 8) -> tuple[int, ...]:
    scores = []
    for index in range(width):
        digest = hashlib.sha256(f"{BOOTSTRAP_SCHEMA}|{seed}|{entity_id}|{family}|{index}".encode("utf-8")).digest()
        scores.append((digest, index))
    scores.sort(key=lambda item: item[0])
    return tuple(index for _, index in scores)


def prime_role_free_mixing_standing_variation(
    runtime: SubjectVMRuntime, rows: np.ndarray, *, seed: int
) -> dict[str, Any]:
    """Install an identity-derived recurrent mixing core with no ingress.

    Every row has eight identical tanh nodes, one copy of every existing Action
    output coordinate, and an eight-edge directed cycle.  Node/edge ordering is
    derived only from stable entity identity and the registered study seed.  No
    world state, outcome, lineage performance, Action role label, feedback
    coordinate, communication role, or experiment arm enters the bootstrap.
    """
    storage = runtime.storage
    if storage is None:
        raise ValueError("feedback mixing bootstrap requires Subject VM storage")
    rows = np.asarray(rows, dtype=np.int32)
    if storage.node_capacity < 8 or storage.edge_capacity < 8:
        raise ValueError("feedback mixing bootstrap requires 8 node/edge capacity")
    if np.any(storage.owner_entity_id[rows] == 0):
        raise ValueError("feedback mixing bootstrap requires owned rows")

    # Reset all generic/specialized structural paths before installing the
    # registered behavior-neutral core.
    storage.node_expressed[rows] = False
    storage.edge_expressed[rows] = False
    for name in (
        "node_input_port", "node_output_port", "node_trace_port", "node_signal_port",
        "node_target_port", "node_recall_port", "node_feedback_port",
    ):
        getattr(storage, name)[rows] = np.int16(-1)
    for name in (
        "node_input_gate", "node_output_gate", "node_trace_gate", "node_signal_gate",
        "node_target_gate", "node_recall_gate", "node_feedback_gate", "node_bias",
    ):
        getattr(storage, name)[rows] = np.float32(0.0)
    storage.node_state[rows] = np.float32(0.0)
    storage.edge_forward_gate[rows] = np.float32(0.0)
    storage.edge_bandwidth[rows] = np.float32(0.0)
    storage.edge_phase_mask[rows] = np.uint8(0)
    storage.edge_delay[rows] = np.uint16(0)
    storage.edge_source[rows] = np.int32(-1)
    storage.edge_target[rows] = np.int32(-1)

    bootstrap_rows: list[dict[str, Any]] = []
    for row in rows.tolist():
        entity_id = int(storage.owner_entity_id[row])
        cycle = _identity_permutation(seed=seed, entity_id=entity_id, family="cycle")
        outputs = _identity_permutation(seed=seed, entity_id=entity_id, family="outputs")
        for node in range(8):
            storage.node_expressed[row, node] = True
            storage.node_operator_id[row, node] = np.uint16(OP_TANH)
            storage.node_activation_phase[row, node] = np.uint16(0)
        for action, node in enumerate(outputs):
            storage.node_output_port[row, node] = np.int16(action)
            storage.node_output_gate[row, node] = np.float32(1.0)
        for edge, source in enumerate(cycle):
            target = cycle[(edge + 1) % 8]
            storage.edge_expressed[row, edge] = True
            storage.edge_source[row, edge] = np.int32(source)
            storage.edge_target[row, edge] = np.int32(target)
            storage.edge_delay[row, edge] = np.uint16(1)
            storage.edge_forward_gate[row, edge] = np.float32(0.5)
            storage.edge_bandwidth[row, edge] = np.float32(1.0)
            storage.edge_phase_mask[row, edge] = ACTIVATION_PHASE_MASK
        bootstrap_rows.append({
            "entity_id": entity_id,
            "cycle": list(cycle),
            "output_node_order": list(outputs),
        })
    storage.validate_internal()
    return {
        "schema": BOOTSTRAP_SCHEMA,
        "seed": int(seed),
        "founder_count": int(rows.size),
        "expressed_nodes_per_founder": 8,
        "expressed_edges_per_founder": 8,
        "all_action_outputs_once_per_founder": True,
        "founder_feedback_paths_total": int(np.count_nonzero(storage.node_feedback_port[rows] >= 0)),
        "founder_generic_input_paths_total": int(np.count_nonzero(storage.node_input_port[rows] >= 0)),
        "uses_stable_entity_identity": True,
        "uses_world_state": False,
        "uses_outcome": False,
        "uses_lineage_performance": False,
        "uses_feedback_coordinate_role": False,
        "uses_action_semantic_role": False,
        "bootstrap_is_study_only": True,
        "bootstrap_is_evolved_result": False,
        "rows": bootstrap_rows,
    }


def _generic_scaffold_arrays(runtime: SubjectVMRuntime, rows: np.ndarray) -> dict[str, np.ndarray]:
    storage = runtime.storage
    assert storage is not None
    names = (
        "node_expressed", "node_operator_id", "node_activation_phase", "node_input_port",
        "node_input_gate", "node_output_port", "node_output_gate", "node_bias",
        "edge_expressed", "edge_source", "edge_target", "edge_delay", "edge_forward_gate",
        "edge_bandwidth", "edge_phase_mask",
    )
    return {name: getattr(storage, name)[rows].copy() for name in names}


def _bootstrap_by_entity(runtime: SubjectVMRuntime, rows: np.ndarray) -> dict[int, str]:
    arrays = _generic_scaffold_arrays(runtime, rows)
    storage = runtime.storage
    assert storage is not None
    result: dict[int, str] = {}
    for index, row in enumerate(rows.tolist()):
        digest = hashlib.sha256()
        for name in sorted(arrays):
            value = np.ascontiguousarray(arrays[name][index])
            digest.update(name.encode("utf-8")); digest.update(value.tobytes())
        result[int(storage.owner_entity_id[row])] = digest.hexdigest()
    return result


def _effective_config(base: Any, *, seed: int, feedback_mutate: bool, p: Parameters) -> Any:
    return replace(base, run=replace(base.run, seed=int(seed)), subject_vm=_subject_vm_config(p, feedback_mutate=feedback_mutate))


def _seed_arm(base: Any, *, seed: int, arm: str, feedback_mutate: bool, p: Parameters) -> dict[str, Any]:
    cfg = _effective_config(base, seed=seed, feedback_mutate=feedback_mutate, p=p)
    capacity = p.founders * 2
    a = np.arange(p.founders, dtype=np.int32); b = np.arange(p.founders, capacity, dtype=np.int32)
    entity_ids = np.zeros(capacity, dtype=np.uint64); subject_ids = np.zeros(capacity, dtype=np.uint64)
    entity_ids[a] = np.arange(1, p.founders + 1, dtype=np.uint64) + np.uint64(seed * 100000)
    subject_ids[a] = np.arange(1, p.founders + 1, dtype=np.uint64) + np.uint64(seed * 1000000)
    runtime = SubjectVMRuntime.initialize(cfg.subject_vm, entity_capacity=capacity, active_rows=a, entity_ids=entity_ids, subject_ids=subject_ids)
    bootstrap = prime_role_free_mixing_standing_variation(runtime, a, seed=seed)
    scaffold_before = _generic_scaffold_arrays(runtime, a)
    scaffold_by_id = _bootstrap_by_entity(runtime, a)

    # Re-place the same stable identities onto different storage rows.  The
    # bootstrap phenotype is keyed only by stable identity + registered seed,
    # not row number or caller order.
    permutation = np.roll(np.arange(p.founders, dtype=np.int32), 7)
    entity_ids2 = np.zeros(capacity, dtype=np.uint64); subject_ids2 = np.zeros(capacity, dtype=np.uint64)
    entity_ids2[a] = entity_ids[a][permutation]; subject_ids2[a] = subject_ids[a][permutation]
    runtime2 = SubjectVMRuntime.initialize(cfg.subject_vm, entity_capacity=capacity, active_rows=a, entity_ids=entity_ids2, subject_ids=subject_ids2)
    prime_role_free_mixing_standing_variation(runtime2, a, seed=seed)
    bootstrap_permutation_invariant = scaffold_by_id == _bootstrap_by_entity(runtime2, a)

    storage = runtime.storage
    assert storage is not None
    founder_ingress_empty = bool(
        np.all(storage.node_input_port[a] == -1)
        and np.all(storage.node_feedback_port[a] == -1)
        and np.all(storage.node_recall_port[a] == -1)
        and np.all(storage.node_signal_port[a] == -1)
        and np.all(storage.node_target_port[a] == -1)
    )
    founder_outputs_balanced = bool(
        all(sorted(int(v) for v in storage.node_output_port[row].tolist()) == list(range(8)) for row in a.tolist())
    )
    founder_geometry_exact = bool(
        np.all(np.sum(storage.node_expressed[a], axis=1) == p.scaffold_nodes)
        and np.all(np.sum(storage.edge_expressed[a], axis=1) == p.scaffold_edges)
    )

    zero = runtime.activate(rows=a, input_values=np.zeros((p.founders, 16), dtype=np.float32), tick=0, output_width=8)
    founder_zero_output = bool(np.array_equal(zero.action_potentials, np.zeros_like(zero.action_potentials)))
    topo0 = runtime.last_topology_physical_cost_batch; feedback0 = runtime.last_feedback_physical_cost_batch
    assert topo0 is not None and feedback0 is not None
    expected_topology_units = p.scaffold_nodes * p.topology_node_cost_units + p.scaffold_edges * p.topology_edge_cost_units
    founder_topology_cost_exact = bool(np.all(topo0.counted_cost_units == expected_topology_units))
    founder_feedback_cost_zero = bool(np.all(feedback0.counted_cost_units == 0))

    parent_rows, child_rows = a, b
    generation_records: list[dict[str, Any]] = []
    joint_seen = 0
    for generation in range(1, p.replacement_generations + 1):
        entity_ids[child_rows] = np.arange(1, p.founders + 1, dtype=np.uint64) + np.uint64(seed * 100000 + generation * 1000)
        subject_ids[child_rows] = np.arange(1, p.founders + 1, dtype=np.uint64) + np.uint64(seed * 1000000 + generation * 1000)
        runtime.inherit_births(parent_rows, child_rows, entity_ids, subject_ids)
        motifs = feedback_relation_motifs(runtime, child_rows)
        joint_seen += int(motifs["subjects_with_joint_action_fact_readout_ancestry"])
        batch = runtime.activate(rows=child_rows, input_values=np.zeros((p.founders, 16), dtype=np.float32), tick=generation, output_width=8)
        topo = runtime.last_topology_physical_cost_batch; feedback = runtime.last_feedback_physical_cost_batch
        assert topo is not None and feedback is not None
        expected_topo = topo.expressed_node_count.astype(np.int64) * p.topology_node_cost_units + topo.expressed_edge_count.astype(np.int64) * p.topology_edge_cost_units
        expected_feedback = feedback.active_path_count.astype(np.int64) * p.feedback_path_cost_units
        child_scaffold = _generic_scaffold_arrays(runtime, child_rows)
        parent_scaffold = _generic_scaffold_arrays(runtime, parent_rows)
        scaffold_inherited_exact = all(np.array_equal(parent_scaffold[name], child_scaffold[name]) for name in parent_scaffold)
        generation_records.append({
            "generation": generation,
            "motifs": motifs,
            "scaffold_inherited_exact": scaffold_inherited_exact,
            "topology_cost_exact": bool(np.array_equal(topo.counted_cost_units, expected_topo)),
            "feedback_cost_exact": bool(np.array_equal(feedback.counted_cost_units, expected_feedback)),
            "max_abs_action_potential": float(np.max(np.abs(batch.action_potentials))) if batch.action_potentials.size else 0.0,
        })
        runtime.release_deaths(parent_rows, entity_ids, subject_ids)
        entity_ids[parent_rows] = 0; subject_ids[parent_rows] = 0
        parent_rows, child_rows = child_rows, parent_rows

    storage = runtime.storage; assert storage is not None
    final_motifs = feedback_relation_motifs(runtime, parent_rows)
    final_feedback_paths = int(np.count_nonzero(storage.node_expressed[parent_rows] & (storage.node_feedback_port[parent_rows] >= 0)))
    final_action_paths = int(final_motifs["subjects_with_action_feedback_path"])
    final_fact_paths = int(final_motifs["subjects_with_fact_feedback_path"])
    final_joint = int(final_motifs["subjects_with_joint_action_fact_readout_ancestry"])
    specialized_empty = bool(
        np.all(storage.node_recall_port[parent_rows] == -1)
        and np.all(storage.node_signal_port[parent_rows] == -1)
        and np.all(storage.node_target_port[parent_rows] == -1)
    )
    snapshot = runtime.snapshot_state(); clone = runtime.clone(); alive = entity_ids != 0
    restored = SubjectVMRuntime.restore(cfg.subject_vm, entity_capacity=capacity, payload=snapshot, alive=alive, entity_ids=entity_ids, subject_ids=subject_ids)
    final_arrays = _structure_arrays(runtime, parent_rows)
    clone_arrays = _structure_arrays(clone, parent_rows); restored_arrays = _structure_arrays(restored, parent_rows)
    clone_exact = all(np.array_equal(final_arrays[k], clone_arrays[k]) for k in final_arrays)
    checkpoint_exact = all(np.array_equal(final_arrays[k], restored_arrays[k]) for k in final_arrays)
    all_cost_exact = bool(founder_topology_cost_exact and founder_feedback_cost_zero and all(r["topology_cost_exact"] and r["feedback_cost_exact"] for r in generation_records))
    scaffold_exact = bool(all(r["scaffold_inherited_exact"] for r in generation_records))
    if feedback_mutate:
        arm_qualified = bool(final_action_paths > 0 and final_fact_paths > 0 and final_joint > 0 and joint_seen > 0)
    else:
        arm_qualified = bool(final_feedback_paths == 0 and final_joint == 0)
    arm_qualified = bool(
        arm_qualified
        and bootstrap_permutation_invariant
        and founder_ingress_empty
        and founder_outputs_balanced
        and founder_geometry_exact
        and founder_zero_output
        and all_cost_exact
        and scaffold_exact
        and specialized_empty
        and clone_exact
        and checkpoint_exact
    )
    return {
        "arm": arm,
        "config_sha256": config_sha256(cfg),
        "bootstrap": bootstrap,
        "bootstrap_by_entity": scaffold_by_id,
        "bootstrap_permutation_invariant_by_stable_identity": bootstrap_permutation_invariant,
        "founder_all_ingress_empty": founder_ingress_empty,
        "founder_all_action_outputs_once": founder_outputs_balanced,
        "founder_geometry_exact": founder_geometry_exact,
        "founder_zero_action_contribution": founder_zero_output,
        "founder_topology_cost_exact": founder_topology_cost_exact,
        "founder_feedback_cost_zero": founder_feedback_cost_zero,
        "generation_records": generation_records,
        "final_feedback_path_count": final_feedback_paths,
        "final_motifs": final_motifs,
        "joint_motif_exposures_across_generations": joint_seen,
        "generic_scaffold_inherited_exact": scaffold_exact,
        "other_specialized_ingress_remained_empty": specialized_empty,
        "clone_exact": clone_exact,
        "checkpoint_exact": checkpoint_exact,
        "topology_accounting": asdict(runtime.topology_evolution_accounting),
        "feedback_accounting": asdict(runtime.feedback_ingress_accounting),
        "final_structure_sha256": _canonical_sha256({k: v.tolist() for k, v in final_arrays.items()}),
        "arm_qualified": arm_qualified,
    }


def _seed_record(base: Any, *, seed: int, root: Path, p: Parameters) -> dict[str, Any]:
    zero = _seed_arm(base, seed=seed, arm="mixing-bootstrap-zero-feedback-mutation", feedback_mutate=False, p=p)
    variation = _seed_arm(base, seed=seed, arm="mixing-bootstrap-feedback-variation", feedback_mutate=True, p=p)
    repeat = _seed_arm(base, seed=seed, arm="mixing-bootstrap-feedback-repeatability-probe", feedback_mutate=True, p=p)
    repeatability_exact = bool(
        variation["final_structure_sha256"] == repeat["final_structure_sha256"]
        and variation["feedback_accounting"] == repeat["feedback_accounting"]
    )
    record = {
        "schema": RECORD_SCHEMA,
        "project_version": __version__,
        "seed": int(seed),
        "arms": {
            "mixing-bootstrap-zero-feedback-mutation": zero,
            "mixing-bootstrap-feedback-variation": variation,
        },
        "repeatability_exact": repeatability_exact,
        "selection_enabled": False,
        "bootstrap_is_study_only": True,
        "bootstrap_is_evolved_result": False,
        "seed_qualified": bool(zero["arm_qualified"] and variation["arm_qualified"] and repeatability_exact),
    }
    record["record_sha256"] = _canonical_sha256(record)
    _write_json(root / f"seed_{seed}" / "seed_record.json", record)
    return record


def _target_parameters(t: dict[str, Any]) -> Parameters:
    return Parameters(
        seeds=tuple(int(v) for v in t["seeds"]),
        founders=int(t["founders"]),
        replacement_generations=int(t["replacement_generations"]),
        feedback_mutation_probability=float(t["feedback_mutation_probability"]),
        feedback_field_mutation_probability=float(t["feedback_field_mutation_probability"]),
        feedback_max_paths=int(t["feedback_max_paths"]),
        gate_mutation_std=float(t["gate_mutation_std"]),
        gate_min=float(t["gate_min"]),
        gate_max=float(t["gate_max"]),
        scaffold_nodes=int(t["scaffold_nodes"]),
        scaffold_edges=int(t["scaffold_edges"]),
        topology_node_cost_units=int(t["topology_node_cost_units"]),
        topology_edge_cost_units=int(t["topology_edge_cost_units"]),
        feedback_path_cost_units=int(t["feedback_path_cost_units"]),
        energy_per_cost_unit=float(t["energy_per_cost_unit"]),
    )


def verify_target(path: str | Path) -> dict[str, Any]:
    pth = Path(path).resolve(); t = json.loads(pth.read_text(encoding="utf-8"))
    if t.get("schema") != TARGET_SCHEMA or t.get("status") != "PREREGISTERED":
        raise ValueError("feedback mixing bootstrap target schema/status mismatch")
    if t.get("relation_reachability_study_sha256") != RELATION_STUDY_SHA:
        raise ValueError("feedback mixing bootstrap dependency study changed")
    if tuple(int(v) for v in t.get("seeds", ())) != SEEDS or t.get("seed_derivation_index_range") != "0..2":
        raise ValueError("feedback mixing bootstrap seed derivation changed")
    params = _target_parameters(t); params.validate()
    cfg = Path(t["base_config"]); cfg = cfg if cfg.is_absolute() else Path.cwd() / cfg
    if _sha256_file(cfg) != t["base_config_sha256"]:
        raise ValueError("feedback mixing bootstrap base config changed")
    if t.get("selection_enabled") is not False or t.get("bootstrap_schema") != BOOTSTRAP_SCHEMA:
        raise ValueError("feedback mixing bootstrap source contract changed")
    expected = {
        "all_3_seeds_qualified": True,
        "bootstrap_stable_identity_and_row_order_invariant": True,
        "founder_feedback_and_other_ingress_empty": True,
        "founder_zero_action_contribution": True,
        "all_8_action_outputs_represented_once": True,
        "eight_node_eight_edge_mixing_topology_inherited_exact": True,
        "zero_feedback_mutation_control_stays_feedback_empty": True,
        "variation_has_action_and_fact_feedback_paths": True,
        "variation_has_joint_action_fact_readout_ancestry": True,
        "topology_and_feedback_costs_closed_form_exact": True,
        "clone_checkpoint_repeatability_exact": True,
    }
    if t.get("qualification_gate") != expected:
        raise ValueError("feedback mixing bootstrap qualification gate changed")
    return {"verified": True, "target_sha256": _sha256_file(pth), "seeds": list(SEEDS)}


def run_study(target_path: str | Path, *, output_root: str | Path, overwrite: bool = False) -> dict[str, Any]:
    verified = verify_target(target_path); t = json.loads(Path(target_path).read_text(encoding="utf-8")); p = _target_parameters(t)
    root = Path(output_root).resolve(); _prepare_output(root, overwrite=overwrite)
    cfg = Path(t["base_config"]); cfg = cfg if cfg.is_absolute() else Path.cwd() / cfg; base = load_config(cfg)
    records = [_seed_record(base, seed=seed, root=root, p=p) for seed in p.seeds]
    qualified = bool(all(r["seed_qualified"] for r in records))
    report = {
        "schema": STUDY_SCHEMA,
        "project_version": __version__,
        "target_sha256": verified["target_sha256"],
        "parameters": asdict(p),
        "seed_records": records,
        "valid_seed_count": len(records),
        "qualified_seed_count": sum(int(r["seed_qualified"]) for r in records),
        "qualified": qualified,
        "authorization": {
            "role_free_mixing_standing_variation_substrate": qualified,
            "bootstrap_is_evolved_result": False,
            "fitness_selection": False,
            "feedback_learning": False,
            "reinforcement_learning": False,
            "de_novo_topology_origin": False,
        },
        "interpretation_boundary": "Study-only role-free standing variation supplies generic recurrent mixing topology; founder feedback ports are empty and zero-contribution. Qualification does not make the bootstrap an evolved result.",
    }
    report["study_sha256"] = _canonical_sha256(report); _write_json(root / "study_report.json", report)
    return report


def status(target_path: str | Path, output_root: str | Path) -> dict[str, Any]:
    verified = verify_target(target_path); path = Path(output_root) / "study_report.json"; complete = path.exists(); report = json.loads(path.read_text()) if complete else {}
    return {"complete": complete, "qualified": bool(report.get("qualified", False)), "study_sha256": report.get("study_sha256"), "target_sha256": verified["target_sha256"]}


def pack_results(target_path: str | Path, output_root: str | Path, output: str | Path) -> dict[str, Any]:
    state = status(target_path, output_root)
    if not state["complete"]:
        raise ValueError("feedback mixing bootstrap bundle requires complete report")
    root = Path(output_root); target = Path(target_path); report = json.loads((root / "study_report.json").read_text())
    files: dict[str, Path] = {target.name: target, "study_report.json": root / "study_report.json"}
    for seed in SEEDS:
        files[f"seed_{seed}/seed_record.json"] = root / f"seed_{seed}" / "seed_record.json"
    manifest = {"schema": BUNDLE_SCHEMA, "study_sha256": report["study_sha256"], "qualified": report["qualified"], "files": {name: _sha256_file(path) for name, path in files.items()}}
    manifest_path = root / "RESULT_BUNDLE_MANIFEST.json"; _write_json(manifest_path, manifest); files["RESULT_BUNDLE_MANIFEST.json"] = manifest_path
    out = Path(output); out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name, path in files.items(): zf.write(path, arcname=name)
    return {"output": str(out), "qualified": report["qualified"], "study_sha256": report["study_sha256"]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__); sub = parser.add_subparsers(dest="command", required=True)
    q = sub.add_parser("verify-target"); q.add_argument("--target", required=True)
    q = sub.add_parser("run"); q.add_argument("--target", required=True); q.add_argument("--output-root", required=True); q.add_argument("--overwrite", action="store_true")
    q = sub.add_parser("status"); q.add_argument("--target", required=True); q.add_argument("--output-root", required=True)
    q = sub.add_parser("pack-results"); q.add_argument("--target", required=True); q.add_argument("--output-root", required=True); q.add_argument("--output", required=True)
    args = parser.parse_args()
    if args.command == "verify-target": result = verify_target(args.target)
    elif args.command == "run": result = run_study(args.target, output_root=args.output_root, overwrite=args.overwrite)
    elif args.command == "status": result = status(args.target, args.output_root)
    else: result = pack_results(args.target, args.output_root, args.output)
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
