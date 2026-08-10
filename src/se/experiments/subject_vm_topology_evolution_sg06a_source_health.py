"""SG-06A controlled clean-graph source-health qualification.

The study holds sixteen lineages at constant population size for four complete
replacements and enables no fitness selection.  The zero-mutation arm must
remain an exactly empty Subject Graph.  The variation arm starts from the same
empty graph and may acquire only role-neutral generic node/edge structure via
SG-06A identity-derived birth mutation.  The study qualifies reachability,
heredity, bounded neutralization and content-independent structure cost only;
it does not qualify useful computation, feedback learning, natural selection,
or arbitrary topology complexity.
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
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE2_SCHEMA,
    SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
    SUBJECT_VM_TOPOLOGY_PHYSICAL_COST_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    SubjectVMTopologyEvolutionConfig,
    SubjectVMTopologyPhysicalCostConfig,
    build_topology_physical_cost_batch,
    validate_subject_vm_config,
)
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_event_t4_delayed_utility import _prepare_output

TARGET_SCHEMA = "se-subject-vm-topology-evolution-sg06a-source-health-target-v1"
STUDY_SCHEMA = "se-subject-vm-topology-evolution-sg06a-source-health-study-v1"
RECORD_SCHEMA = "se-subject-vm-topology-evolution-sg06a-source-health-seed-record-v1"
BUNDLE_SCHEMA = "se-subject-vm-topology-evolution-sg06a-source-health-result-bundle-v1"
MECHANISM_COMMIT = "acd303ccd1021ee448e71e503e4d09be60248ccc"
SEED_DERIVATION_PREFIX = f"{MECHANISM_COMMIT}|SG-06A|source-health|"
SAFE_ENERGY_PER_COST_UNIT = 0.0000078125


def _derived_seeds() -> tuple[int, ...]:
    values: list[int] = []
    for index in range(3):
        digest = hashlib.sha256(f"{SEED_DERIVATION_PREFIX}{index}".encode("utf-8")).digest()
        values.append(int.from_bytes(digest[:4], "big") & 0x7FFFFFFF)
    return tuple(values)


SEEDS = _derived_seeds()


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = SEEDS
    lineages: int = 16
    replacement_generations: int = 4
    mutation_probability: float = 0.75
    field_mutation_probability: float = 0.65
    gate_mutation_std: float = 0.25
    gate_min: float = -1.5
    gate_max: float = 1.5
    bandwidth_mutation_std: float = 0.25
    bandwidth_min: float = 0.25
    bandwidth_max: float = 2.0
    max_activation_phase: int = 3
    max_expressed_nodes: int = 6
    max_expressed_edges: int = 6
    active_node_cost_units: int = 2
    active_edge_cost_units: int = 3
    energy_per_cost_unit: float = SAFE_ENERGY_PER_COST_UNIT

    def validate(self) -> None:
        if self.seeds != SEEDS:
            raise ValueError("SG-06A frozen seed panel changed")
        if (self.lineages, self.replacement_generations) != (16, 4):
            raise ValueError("SG-06A controlled replacement contract changed")
        if (self.mutation_probability, self.field_mutation_probability) != (0.75, 0.65):
            raise ValueError("SG-06A mutation probabilities changed")
        if (self.gate_mutation_std, self.gate_min, self.gate_max) != (0.25, -1.5, 1.5):
            raise ValueError("SG-06A gate mutation contract changed")
        if (self.bandwidth_mutation_std, self.bandwidth_min, self.bandwidth_max) != (0.25, 0.25, 2.0):
            raise ValueError("SG-06A bandwidth mutation contract changed")
        if self.max_activation_phase != 3:
            raise ValueError("SG-06A activation-phase bound changed")
        if (self.max_expressed_nodes, self.max_expressed_edges) != (6, 6):
            raise ValueError("SG-06A graph phenotype bounds changed")
        if (self.active_node_cost_units, self.active_edge_cost_units) != (2, 3):
            raise ValueError("SG-06A physical cost-unit contract changed")
        if self.energy_per_cost_unit != SAFE_ENERGY_PER_COST_UNIT:
            raise ValueError("SG-06A physical energy scale changed")


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=2, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _subject_vm_config(p: Parameters, *, mutate: bool) -> SubjectVMConfig:
    field = p.field_mutation_probability if mutate else 0.0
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
            mutation_probability=p.mutation_probability if mutate else 0.0,
            node_expression_probability=field,
            node_operator_probability=field,
            node_phase_probability=field,
            node_input_probability=field,
            node_output_probability=field,
            edge_expression_probability=field,
            edge_routing_probability=field,
            edge_parameter_probability=field,
            gate_mutation_std=p.gate_mutation_std,
            gate_min=p.gate_min,
            gate_max=p.gate_max,
            bandwidth_mutation_std=p.bandwidth_mutation_std,
            bandwidth_min=p.bandwidth_min,
            bandwidth_max=p.bandwidth_max,
            max_activation_phase=p.max_activation_phase,
            max_expressed_nodes=p.max_expressed_nodes,
            max_expressed_edges=p.max_expressed_edges,
            birth_mutation_base_cost_units=2,
            birth_mutation_per_field_cost_units=1,
            physical_cost=SubjectVMTopologyPhysicalCostConfig(
                schema=SUBJECT_VM_TOPOLOGY_PHYSICAL_COST_SCHEMA,
                enabled=True,
                active_node_cost_units=p.active_node_cost_units,
                active_edge_cost_units=p.active_edge_cost_units,
                energy_per_cost_unit=p.energy_per_cost_unit,
            ),
        ),
    )
    validate_subject_vm_config(cfg)
    return cfg


def _effective_config(base: Any, *, seed: int, mutate: bool, p: Parameters) -> Any:
    return replace(base, run=replace(base.run, seed=int(seed)), subject_vm=_subject_vm_config(p, mutate=mutate))


def _structure_arrays(runtime: SubjectVMRuntime, rows: np.ndarray) -> dict[str, np.ndarray]:
    storage = runtime.storage
    assert storage is not None
    return {name: getattr(storage, name)[rows].copy() for name in storage.structural_array_names()}


def _row_fingerprints(arrays: dict[str, np.ndarray]) -> list[str]:
    count = next(iter(arrays.values())).shape[0]
    result: list[str] = []
    for row in range(count):
        digest = hashlib.sha256()
        for name in sorted(arrays):
            value = np.ascontiguousarray(arrays[name][row])
            digest.update(name.encode("utf-8"))
            digest.update(str(value.dtype).encode("ascii"))
            digest.update(np.asarray(value.shape, dtype=np.int64).tobytes())
            digest.update(value.tobytes())
        result.append(digest.hexdigest())
    return result


def _rows_equal(a: dict[str, np.ndarray], b: dict[str, np.ndarray]) -> np.ndarray:
    count = next(iter(a.values())).shape[0]
    result = np.ones(count, dtype=bool)
    for key in a:
        axes = tuple(range(1, a[key].ndim))
        result &= np.all(a[key] == b[key], axis=axes)
    return result


def _structure_metrics(runtime: SubjectVMRuntime, rows: np.ndarray) -> dict[str, Any]:
    storage = runtime.storage
    assert storage is not None
    node_counts = np.count_nonzero(storage.node_expressed[rows], axis=1)
    edge_counts = np.count_nonzero(storage.edge_expressed[rows], axis=1)
    input_counts = np.count_nonzero(
        storage.node_expressed[rows] & (storage.node_input_port[rows] >= 0), axis=1
    )
    output_counts = np.count_nonzero(
        storage.node_expressed[rows] & (storage.node_output_port[rows] >= 0), axis=1
    )
    inter_edge_counts = np.zeros(rows.size, dtype=np.int64)
    relation_capable = np.zeros(rows.size, dtype=bool)
    compositional_target = np.zeros(rows.size, dtype=bool)
    for index, row in enumerate(rows.tolist()):
        edges = np.flatnonzero(storage.edge_expressed[row])
        if edges.size:
            src = storage.edge_source[row, edges]
            dst = storage.edge_target[row, edges]
            inter = src != dst
            inter_edge_counts[index] = int(np.count_nonzero(inter))
            for edge in edges[inter].tolist():
                target = int(storage.edge_target[row, edge])
                if int(storage.node_input_port[row, target]) >= 0:
                    compositional_target[index] = True
                    break
        relation_capable[index] = bool(
            node_counts[index] >= 2
            and inter_edge_counts[index] >= 1
            and input_counts[index] >= 1
            and output_counts[index] >= 1
        )
    specialized_empty = bool(
        np.all(storage.node_feedback_port[rows] == -1)
        and np.all(storage.node_feedback_gate[rows] == 0.0)
        and np.all(storage.node_recall_port[rows] == -1)
        and np.all(storage.node_recall_gate[rows] == 0.0)
        and np.all(storage.node_signal_port[rows] == -1)
        and np.all(storage.node_signal_gate[rows] == 0.0)
        and np.all(storage.node_target_port[rows] == -1)
        and np.all(storage.node_target_gate[rows] == 0.0)
    )
    return {
        "max_expressed_nodes": int(np.max(node_counts, initial=0)),
        "max_expressed_edges": int(np.max(edge_counts, initial=0)),
        "subjects_with_nodes": int(np.count_nonzero(node_counts > 0)),
        "subjects_with_edges": int(np.count_nonzero(edge_counts > 0)),
        "subjects_with_generic_input": int(np.count_nonzero(input_counts > 0)),
        "subjects_with_action_output": int(np.count_nonzero(output_counts > 0)),
        "relation_capable_subjects": int(np.count_nonzero(relation_capable)),
        "compositional_target_subjects": int(np.count_nonzero(compositional_target)),
        "specialized_ingress_remained_empty": specialized_empty,
    }


def _cost_invariance(runtime: SubjectVMRuntime, rows: np.ndarray, *, tick: int) -> dict[str, Any]:
    storage = runtime.storage
    assert storage is not None
    first = build_topology_physical_cost_batch(storage, rows=rows, tick=tick)
    clone = runtime.clone()
    other = clone.storage
    assert other is not None
    for row in rows.tolist():
        for node in np.flatnonzero(other.node_expressed[row]).tolist():
            other.node_operator_id[row, node] = np.uint16((int(other.node_operator_id[row, node]) + 1) % 4)
            if int(other.node_input_port[row, node]) >= 0:
                other.node_input_port[row, node] = np.int16((int(other.node_input_port[row, node]) + 7) % 16)
                other.node_input_gate[row, node] = np.float32(-float(other.node_input_gate[row, node]) or -0.25)
            if int(other.node_output_port[row, node]) >= 0:
                other.node_output_port[row, node] = np.int16((int(other.node_output_port[row, node]) + 3) % 8)
                other.node_output_gate[row, node] = np.float32(-float(other.node_output_gate[row, node]) or 0.25)
        for edge in np.flatnonzero(other.edge_expressed[row]).tolist():
            other.edge_forward_gate[row, edge] = np.float32(-float(other.edge_forward_gate[row, edge]) or -0.25)
            bandwidth = float(other.edge_bandwidth[row, edge])
            other.edge_bandwidth[row, edge] = np.float32(0.5 if bandwidth > 1.0 else 1.5)
    second = build_topology_physical_cost_batch(other, rows=rows, tick=tick + 1)
    expected_units = (
        first.expressed_node_count.astype(np.int64) * 2
        + first.expressed_edge_count.astype(np.int64) * 3
    )
    return {
        "node_count_equal": bool(np.array_equal(first.expressed_node_count, second.expressed_node_count)),
        "edge_count_equal": bool(np.array_equal(first.expressed_edge_count, second.expressed_edge_count)),
        "cost_units_equal": bool(np.array_equal(first.counted_cost_units, second.counted_cost_units)),
        "energy_equal": bool(np.array_equal(first.energy_cost, second.energy_cost)),
        "closed_form_cost_exact": bool(np.array_equal(first.counted_cost_units, expected_units)),
    }


def _seed_arm(base: Any, *, seed: int, arm: str, mutate: bool, p: Parameters) -> dict[str, Any]:
    cfg = _effective_config(base, seed=seed, mutate=mutate, p=p)
    capacity = p.lineages * 2
    block_a = np.arange(p.lineages, dtype=np.int32)
    block_b = np.arange(p.lineages, capacity, dtype=np.int32)
    entity_ids = np.zeros(capacity, dtype=np.uint64)
    subject_ids = np.zeros(capacity, dtype=np.uint64)
    entity_ids[block_a] = np.arange(1, p.lineages + 1, dtype=np.uint64) + np.uint64(seed * 100000)
    subject_ids[block_a] = np.arange(1, p.lineages + 1, dtype=np.uint64) + np.uint64(seed * 1000000)
    runtime = SubjectVMRuntime.initialize(
        cfg.subject_vm,
        entity_capacity=capacity,
        active_rows=block_a,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    founder = _structure_arrays(runtime, block_a)
    founder_fingerprints = _row_fingerprints(founder)
    assert len(set(founder_fingerprints)) == 1
    assert not np.any(runtime.storage.node_expressed[block_a])  # type: ignore[union-attr]
    assert not np.any(runtime.storage.edge_expressed[block_a])  # type: ignore[union-attr]

    parent_rows = block_a
    child_rows = block_b
    parent_arrays = founder
    parent_fingerprints = founder_fingerprints
    retained_variant_eligible = 0
    retained_variant_exact = 0
    generation_records: list[dict[str, Any]] = []
    total_births = 0

    for generation in range(1, p.replacement_generations + 1):
        entity_ids[child_rows] = (
            np.arange(1, p.lineages + 1, dtype=np.uint64)
            + np.uint64(seed * 100000 + generation * 1000)
        )
        subject_ids[child_rows] = (
            np.arange(1, p.lineages + 1, dtype=np.uint64)
            + np.uint64(seed * 1000000 + generation * 1000)
        )
        before = asdict(runtime.topology_evolution_accounting)
        runtime.inherit_births(parent_rows, child_rows, entity_ids, subject_ids)
        child_arrays = _structure_arrays(runtime, child_rows)
        child_fingerprints = _row_fingerprints(child_arrays)
        direct_equal = _rows_equal(parent_arrays, child_arrays)
        parent_variant = np.asarray([
            parent_fingerprints[i] != founder_fingerprints[i] for i in range(p.lineages)
        ], dtype=bool)
        retained_variant_eligible += int(np.count_nonzero(parent_variant))
        retained_variant_exact += int(np.count_nonzero(parent_variant & direct_equal))
        metrics = _structure_metrics(runtime, child_rows)
        runtime.activate(
            rows=child_rows,
            input_values=np.zeros((p.lineages, 16), dtype=np.float32),
            tick=generation,
            output_width=8,
        )
        batch = runtime.last_topology_physical_cost_batch
        assert batch is not None
        expected_units = (
            batch.expressed_node_count.astype(np.int64) * p.active_node_cost_units
            + batch.expressed_edge_count.astype(np.int64) * p.active_edge_cost_units
        )
        after = asdict(runtime.topology_evolution_accounting)
        delta = {
            key: (float(after[key]) - float(before[key]) if isinstance(after[key], float) else int(after[key]) - int(before[key]))
            for key in after
        }
        generation_records.append({
            "generation": generation,
            "births": p.lineages,
            "changed_from_parent_count": int(np.count_nonzero(~direct_equal)),
            "variant_parent_count": int(np.count_nonzero(parent_variant)),
            "retained_variant_exact_count": int(np.count_nonzero(parent_variant & direct_equal)),
            "unique_structure_count": len(set(child_fingerprints)),
            "structure_metrics": metrics,
            "physical_cost_closed_form_exact": bool(np.array_equal(batch.counted_cost_units, expected_units)),
            "accounting_delta": delta,
        })
        total_births += p.lineages
        runtime.release_deaths(parent_rows, entity_ids, subject_ids)
        entity_ids[parent_rows] = 0
        subject_ids[parent_rows] = 0
        parent_rows, child_rows = child_rows, parent_rows
        parent_arrays = child_arrays
        parent_fingerprints = child_fingerprints

    final_arrays = _structure_arrays(runtime, parent_rows)
    final_fingerprints = _row_fingerprints(final_arrays)
    final_metrics = _structure_metrics(runtime, parent_rows)
    cost_invariance = _cost_invariance(runtime, parent_rows, tick=100)
    snapshot = runtime.snapshot_state()
    clone = runtime.clone()
    alive = entity_ids != 0
    restored = SubjectVMRuntime.restore(
        cfg.subject_vm,
        entity_capacity=capacity,
        payload=snapshot,
        alive=alive,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    clone_arrays = _structure_arrays(clone, parent_rows)
    restored_arrays = _structure_arrays(restored, parent_rows)
    structure_exact_clone = all(np.array_equal(final_arrays[key], clone_arrays[key]) for key in final_arrays)
    structure_exact_checkpoint = all(np.array_equal(final_arrays[key], restored_arrays[key]) for key in final_arrays)
    control_empty = bool(
        final_metrics["subjects_with_nodes"] == 0
        and final_metrics["subjects_with_edges"] == 0
    )
    accounting = asdict(runtime.topology_evolution_accounting)
    arm_qualified = bool(
        (control_empty and int(accounting["mutated_births"]) == 0)
        if not mutate
        else (
            int(accounting["mutated_births"]) > 0
            and int(accounting["node_expression_mutations"]) > 0
            and int(accounting["edge_expression_mutations"]) > 0
            and final_metrics["subjects_with_nodes"] > 0
            and final_metrics["subjects_with_edges"] > 0
            and final_metrics["relation_capable_subjects"] > 0
            and retained_variant_exact > 0
            and final_metrics["max_expressed_nodes"] <= p.max_expressed_nodes
            and final_metrics["max_expressed_edges"] <= p.max_expressed_edges
            and final_metrics["specialized_ingress_remained_empty"]
        )
        and all(bool(record["physical_cost_closed_form_exact"]) for record in generation_records)
        and all(bool(value) for value in cost_invariance.values())
        and structure_exact_clone
        and structure_exact_checkpoint
    )
    return {
        "arm": arm,
        "config_sha256": config_sha256(cfg),
        "total_births": total_births,
        "generation_records": generation_records,
        "final_unique_structure_count": len(set(final_fingerprints)),
        "final_metrics": final_metrics,
        "final_founder_exact_fraction": float(np.mean(np.asarray(final_fingerprints) == np.asarray(founder_fingerprints))),
        "retained_variant_eligible": retained_variant_eligible,
        "retained_variant_exact": retained_variant_exact,
        "retained_variant_exact_fraction": float(retained_variant_exact / retained_variant_eligible) if retained_variant_eligible else 1.0,
        "cost_invariance": cost_invariance,
        "clone_exact": structure_exact_clone,
        "checkpoint_exact": structure_exact_checkpoint,
        "topology_accounting": accounting,
        "final_structure_sha256": _canonical_sha256({key: value.tolist() for key, value in final_arrays.items()}),
        "arm_qualified": arm_qualified,
    }


def _seed_record(base: Any, *, seed: int, root: Path, p: Parameters) -> dict[str, Any]:
    zero = _seed_arm(base, seed=seed, arm="enabled-zero-mutation-control", mutate=False, p=p)
    variation = _seed_arm(base, seed=seed, arm="bounded-generic-graph-variation", mutate=True, p=p)
    repeat = _seed_arm(base, seed=seed, arm="bounded-generic-graph-variation-repeatability-probe", mutate=True, p=p)
    repeatability_exact = bool(
        variation["final_structure_sha256"] == repeat["final_structure_sha256"]
        and variation["topology_accounting"] == repeat["topology_accounting"]
    )
    seed_qualified = bool(zero["arm_qualified"] and variation["arm_qualified"] and repeatability_exact)
    record: dict[str, Any] = {
        "schema": RECORD_SCHEMA,
        "project_version": __version__,
        "seed": int(seed),
        "arms": {
            "enabled-zero-mutation-control": zero,
            "bounded-generic-graph-variation": variation,
        },
        "repeatability_exact": repeatability_exact,
        "source_contract": {
            "clean_graph_founder": True,
            "fixed_population_without_fitness_selection": True,
            "full_replacement_each_generation": True,
            "birth_and_death_lifecycle_hooks_used": True,
            "specialized_ingress_mutation_enabled": False,
            "simulation_rng_used_by_topology_mutation": False,
        },
        "seed_qualified": seed_qualified,
    }
    record["record_sha256"] = _canonical_sha256(record)
    _write_json(root / f"seed_{seed}" / "seed_record.json", record)
    return record


def _panel_mutation_coverage(records: list[dict[str, Any]]) -> dict[str, Any]:
    fields = (
        "node_expression_mutations", "node_operator_mutations", "node_phase_mutations",
        "node_input_mutations", "node_output_mutations", "edge_expression_mutations",
        "edge_routing_mutations", "edge_parameter_mutations",
    )
    totals = {field: 0 for field in fields}
    for record in records:
        accounting = record["arms"]["bounded-generic-graph-variation"]["topology_accounting"]
        for field in fields:
            totals[field] += int(accounting[field])
    return {
        "totals": totals,
        "all_registered_mutation_families_exercised": all(value > 0 for value in totals.values()),
    }


def _target_parameters(target: dict[str, Any]) -> Parameters:
    return Parameters(
        seeds=tuple(int(value) for value in target["seeds"]),
        lineages=int(target["lineages"]),
        replacement_generations=int(target["replacement_generations"]),
        mutation_probability=float(target["mutation_probability"]),
        field_mutation_probability=float(target["field_mutation_probability"]),
        gate_mutation_std=float(target["gate_mutation_std"]),
        gate_min=float(target["gate_min"]),
        gate_max=float(target["gate_max"]),
        bandwidth_mutation_std=float(target["bandwidth_mutation_std"]),
        bandwidth_min=float(target["bandwidth_min"]),
        bandwidth_max=float(target["bandwidth_max"]),
        max_activation_phase=int(target["max_activation_phase"]),
        max_expressed_nodes=int(target["max_expressed_nodes"]),
        max_expressed_edges=int(target["max_expressed_edges"]),
        active_node_cost_units=int(target["active_node_cost_units"]),
        active_edge_cost_units=int(target["active_edge_cost_units"]),
        energy_per_cost_unit=float(target["energy_per_cost_unit"]),
    )


def verify_target(path: str | Path) -> dict[str, Any]:
    target_path = Path(path).expanduser().resolve()
    target = json.loads(target_path.read_text())
    if target.get("schema") != TARGET_SCHEMA or target.get("status") != "PREREGISTERED":
        raise ValueError("SG-06A target schema/status mismatch")
    if target.get("mechanism_commit") != MECHANISM_COMMIT:
        raise ValueError("SG-06A mechanism commit changed")
    if tuple(int(value) for value in target.get("seeds", [])) != SEEDS:
        raise ValueError("SG-06A target seeds do not match derivation")
    if target.get("seed_derivation_index_range") != "0..2":
        raise ValueError("SG-06A seed derivation index range changed")
    p = _target_parameters(target)
    p.validate()
    config_path = Path(target["base_config"])
    if not config_path.is_absolute():
        config_path = Path.cwd() / config_path
    if _sha256_file(config_path) != target.get("base_config_sha256"):
        raise ValueError("SG-06A base config identity mismatch")
    if target.get("selection_enabled") is not False:
        raise ValueError("SG-06A source-health must keep selection disabled")
    if target.get("founder_graph") != "exactly-empty":
        raise ValueError("SG-06A founder graph must remain exactly empty")
    gate = target.get("qualification_gate", {})
    expected_gate = {
        "all_3_seeds_qualified": True,
        "zero_mutation_control_remains_exactly_empty": True,
        "variation_exercises_node_and_edge_expression_in_each_seed": True,
        "final_relation_capable_structure_present_in_each_seed": True,
        "retained_variant_exact_count_positive_in_each_seed": True,
        "all_registered_mutation_families_exercised_across_panel": True,
        "node_edge_bounds_never_exceeded": True,
        "specialized_ingress_remains_empty": True,
        "content_independent_cost_invariance": True,
        "clone_and_checkpoint_exact": True,
        "repeatability_exact": True,
    }
    if gate != expected_gate:
        raise ValueError("SG-06A qualification gate changed")
    return {
        "target_sha256": _sha256_file(target_path),
        "seeds": list(SEEDS),
        "base_config_sha256": target["base_config_sha256"],
        "verified": True,
    }


def run_study(target_path: str | Path, *, output_root: str | Path, overwrite: bool = False) -> dict[str, Any]:
    verification = verify_target(target_path)
    target_path = Path(target_path).expanduser().resolve()
    target = json.loads(target_path.read_text())
    p = _target_parameters(target)
    root = Path(output_root).expanduser().resolve()
    _prepare_output(root, overwrite=overwrite)
    config_path = Path(target["base_config"])
    if not config_path.is_absolute():
        config_path = Path.cwd() / config_path
    base = load_config(config_path)
    records = [_seed_record(base, seed=seed, root=root, p=p) for seed in p.seeds]
    coverage = _panel_mutation_coverage(records)
    qualified = bool(
        all(record["seed_qualified"] for record in records)
        and coverage["all_registered_mutation_families_exercised"]
    )
    report: dict[str, Any] = {
        "schema": STUDY_SCHEMA,
        "project_version": __version__,
        "target_sha256": verification["target_sha256"],
        "parameters": asdict(p),
        "seed_records": records,
        "valid_seed_count": len(records),
        "qualified_seed_count": sum(bool(record["seed_qualified"]) for record in records),
        "panel_mutation_coverage": coverage,
        "qualified": qualified,
        "authorization": {
            "generic_graph_reachability_heredity_cost_substrate": qualified,
            "fitness_selection": False,
            "feedback_learning": False,
            "reinforcement_learning": False,
            "arbitrary_topology_complexity": False,
            "sg11_reopening": False,
        },
        "interpretation_boundary": "Controlled fixed-population replacement with selection disabled; only generic graph reachability/heredity/bounds/cost are evaluated.",
    }
    report["study_sha256"] = _canonical_sha256(report)
    _write_json(root / "study_report.json", report)
    return report


def status(target_path: str | Path, output_root: str | Path) -> dict[str, Any]:
    verification = verify_target(target_path)
    root = Path(output_root).expanduser().resolve()
    report_path = root / "study_report.json"
    complete = report_path.exists()
    qualified = False
    study_sha = None
    if complete:
        report = json.loads(report_path.read_text())
        qualified = bool(report.get("qualified", False))
        study_sha = report.get("study_sha256")
    return {
        "complete": complete,
        "qualified": qualified,
        "study_sha256": study_sha,
        "target_sha256": verification["target_sha256"],
    }


def pack_results(target_path: str | Path, output_root: str | Path, output: str | Path) -> dict[str, Any]:
    state = status(target_path, output_root)
    if not state["complete"]:
        raise ValueError("SG-06A result bundle requires complete study_report.json")
    target_path = Path(target_path).expanduser().resolve()
    root = Path(output_root).expanduser().resolve()
    output = Path(output).expanduser().resolve()
    report = json.loads((root / "study_report.json").read_text())
    files: dict[str, Path] = {target_path.name: target_path, "study_report.json": root / "study_report.json"}
    for seed in SEEDS:
        files[f"seed_{seed}/seed_record.json"] = root / f"seed_{seed}" / "seed_record.json"
    manifest = {
        "schema": BUNDLE_SCHEMA,
        "study_sha256": report["study_sha256"],
        "qualified": bool(report["qualified"]),
        "files": {name: _sha256_file(path) for name, path in files.items()},
    }
    manifest_path = root / "RESULT_BUNDLE_MANIFEST.json"
    _write_json(manifest_path, manifest)
    files["RESULT_BUNDLE_MANIFEST.json"] = manifest_path
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, path in files.items():
            archive.write(path, arcname=name)
    return {"output": str(output), "study_sha256": report["study_sha256"], "qualified": bool(report["qualified"])}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    verify = sub.add_parser("verify-target")
    verify.add_argument("--target", required=True)
    run = sub.add_parser("run")
    run.add_argument("--target", required=True)
    run.add_argument("--output-root", required=True)
    run.add_argument("--overwrite", action="store_true")
    stat = sub.add_parser("status")
    stat.add_argument("--target", required=True)
    stat.add_argument("--output-root", required=True)
    pack = sub.add_parser("pack-results")
    pack.add_argument("--target", required=True)
    pack.add_argument("--output-root", required=True)
    pack.add_argument("--output", required=True)
    args = parser.parse_args()
    if args.command == "verify-target":
        result = verify_target(args.target)
    elif args.command == "run":
        result = run_study(args.target, output_root=args.output_root, overwrite=args.overwrite)
    elif args.command == "status":
        result = status(args.target, args.output_root)
    else:
        result = pack_results(args.target, args.output_root, args.output)
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
