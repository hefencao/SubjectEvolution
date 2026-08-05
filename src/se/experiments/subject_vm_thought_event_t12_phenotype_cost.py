"""T12 phenotype-sensitive recall-structure cost substrate audit.

The study does not debit energy and does not perform selection. It verifies a
value-free accounting substrate that distinguishes active path count, one-
coordinate ingress, gate magnitude, routed edge gate, bandwidth and cross-
region routing while preserving equal cost for equal-width port identities.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, replace
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..cfg import load_config
from ..checkpointing import config_sha256
from ..subject_vm import (
    ACTIVATION_PHASE_MASK,
    OP_LINEAR,
    OP_TANH,
    SUBJECT_VM_RECALL_STRUCTURE_COST_SCHEMA,
    SUBJECT_VM_RECALL_STRUCTURE_EVOLUTION_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_SCHEMA,
    SubjectVMRecallStructureCostConfig,
    SubjectVMRecallStructureEvolutionConfig,
    SubjectVMRuntime,
    SubjectVMThoughtEventAppendBatch,
    SubjectVMThoughtEventRecallConfig,
    recall_structure_cost_rows,
    validate_subject_vm_config,
)
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_event_t4_delayed_utility import _prepare_output

T12_STUDY_SCHEMA = "se-subject-vm-thought-event-t12-phenotype-cost-study-v1"
T12_RECORD_SCHEMA = "se-subject-vm-thought-event-t12-phenotype-cost-seed-record-v1"


@dataclass(frozen=True)
class ThoughtEventT12Parameters:
    seeds: tuple[int, ...]
    recall_node: int = 8
    route_edge: int = 1
    same_region_target: int = 11
    cross_region_node: int = 1
    token_width: int = 32

    def validate(self) -> None:
        if len(self.seeds) < 3 or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("T12 requires at least three unique seeds")
        if (self.recall_node, self.route_edge, self.same_region_target, self.cross_region_node) != (8, 1, 11, 1):
            raise ValueError("T12 graph contract changed")
        if self.token_width != 32:
            raise ValueError("T12 token width changed")


def _cost_config(enabled: bool) -> SubjectVMRecallStructureCostConfig:
    if not enabled:
        return SubjectVMRecallStructureCostConfig()
    return SubjectVMRecallStructureCostConfig(
        schema=SUBJECT_VM_RECALL_STRUCTURE_COST_SCHEMA,
        enabled=True,
        active_path_base_cost_units=2,
        ingress_coordinate_cost_units=3,
        gate_quantum=0.25,
        gate_quantum_cost_units=1,
        routed_edge_base_cost_units=5,
        edge_gate_quantum=0.5,
        edge_gate_quantum_cost_units=2,
        bandwidth_quantum=1.0,
        bandwidth_quantum_cost_units=1,
        cross_region_edge_cost_units=7,
        neutralized_path_cost_units=11,
        neutralized_edge_cost_units=13,
    )


def _run_config(base: Any, *, seed: int, content_mode: str, phenotype_cost: bool) -> Any:
    evolution = SubjectVMRecallStructureEvolutionConfig(
        schema=SUBJECT_VM_RECALL_STRUCTURE_EVOLUTION_SCHEMA,
        enabled=True,
        mutation_probability=0.0,
        port_mutation_probability=0.0,
        gate_mutation_probability=0.0,
        routing_mutation_probability=0.0,
        gate_mutation_std=0.25,
        gate_min=-2.0,
        gate_max=2.0,
        birth_mutation_base_cost_units=0,
        birth_mutation_per_field_cost_units=0,
        maintenance_per_active_path_tick_cost_units=0,
        maintenance_per_routed_edge_tick_cost_units=0,
        phenotype_cost=_cost_config(phenotype_cost),
    )
    recall = SubjectVMThoughtEventRecallConfig(
        schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_SCHEMA,
        enabled=True,
        content_mode=content_mode,
        min_age_ticks=1,
        max_ingress_paths=1,
        search_per_slot_cost_units=1,
        read_base_cost_units=2,
        read_per_coordinate_cost_units=1,
        ingress_per_path_cost_units=3,
        structure_evolution=evolution,
    )
    subject_vm = replace(base.subject_vm, thought_event=replace(base.subject_vm.thought_event, recall=recall))
    validate_subject_vm_config(subject_vm)
    return replace(base, run=replace(base.run, seed=int(seed)), subject_vm=subject_vm)


def _prime(runtime: SubjectVMRuntime, *, arm: str, p: ThoughtEventT12Parameters) -> dict[str, Any]:
    storage = runtime.storage
    assert storage is not None
    row = 0
    for node, phase, trace_port in (
        (p.recall_node, 0, -1),
        (p.same_region_target, 1, 29),
        (p.cross_region_node, 0, 28),
    ):
        storage.node_expressed[row, node] = True
        storage.node_operator_id[row, node] = np.uint16(OP_LINEAR if node == p.recall_node else OP_TANH)
        storage.node_activation_phase[row, node] = np.uint16(phase)
        storage.node_input_port[row, node] = np.int16(-1)
        storage.node_input_gate[row, node] = np.float32(0.0)
        storage.node_output_port[row, node] = np.int16(-1)
        storage.node_output_gate[row, node] = np.float32(0.0)
        storage.node_trace_port[row, node] = np.int16(trace_port)
        storage.node_trace_gate[row, node] = np.float32(1.0 if trace_port >= 0 else 0.0)
        storage.node_recall_port[row, node] = np.int16(-1)
        storage.node_recall_gate[row, node] = np.float32(0.0)

    specs = {
        "legacy-cost-disabled-control": (27, 0.75, 1.0, 4.0, False, False),
        "disabled-path": (-1, 0.0, 0.0, 0.0, False, False),
        "configured-zero-gate": (27, 0.0, 1.0, 4.0, False, False),
        "low-phenotype": (27, 0.25, 0.5, 1.0, False, False),
        "medium-phenotype": (27, 0.75, 1.0, 4.0, False, False),
        "alternate-port-equal-width-control": (3, 0.75, 1.0, 4.0, False, False),
        "high-cross-region-phenotype": (27, 1.5, 1.5, 8.0, True, False),
        "zero-content-equal-structure-control": (27, 0.75, 1.0, 4.0, False, False),
        "invalid-neutralized": (999, float("nan"), 1.0, 4.0, False, True),
    }
    port, gate, edge_gate, bandwidth, cross_region, invalid = specs[arm]
    host = p.cross_region_node if cross_region else p.recall_node
    storage.node_recall_port[row, host] = np.int16(port)
    storage.node_recall_gate[row, host] = np.float32(gate)
    storage.edge_expressed[row, p.route_edge] = True
    storage.edge_source[row, p.route_edge] = np.int32(host)
    storage.edge_target[row, p.route_edge] = np.int32(999 if invalid else p.same_region_target)
    storage.edge_forward_gate[row, p.route_edge] = np.float32(edge_gate)
    storage.edge_delay[row, p.route_edge] = np.uint16(0)
    storage.edge_bandwidth[row, p.route_edge] = np.float32(bandwidth)
    storage.edge_phase_mask[row, p.route_edge] = np.uint8(ACTIVATION_PHASE_MASK)
    neutralization = {"neutralized_recall_paths": 0, "neutralized_edges": 0, "excess_recall_paths": 0}
    if invalid:
        neutralization = runtime.neutralize_recall_structure(np.asarray([row], dtype=np.int32))
    storage.validate_internal()
    return {
        "port": int(storage.node_recall_port[row, host]),
        "gate": float(storage.node_recall_gate[row, host]),
        "edge_gate": float(storage.edge_forward_gate[row, p.route_edge]),
        "bandwidth": float(storage.edge_bandwidth[row, p.route_edge]),
        "cross_region": bool(cross_region),
        "neutralization": neutralization,
    }


def _append_and_activate(runtime: SubjectVMRuntime, *, seed: int) -> dict[str, Any]:
    storage = runtime.storage
    arena = runtime.thought_event_arena
    assert storage is not None and arena is not None
    row = np.asarray([0], dtype=np.int32)
    token = np.linspace(-0.8, 0.8, runtime.cfg.trace.token_width, dtype=np.float32)[None, :]
    arena.append(
        SubjectVMThoughtEventAppendBatch(
            tick=0,
            rows=row,
            event_ids=np.asarray([seed * 1000 + 1], dtype=np.uint64),
            entity_ids=storage.owner_entity_id[row],
            subject_ids=storage.owner_subject_id[row],
            emitted=np.ones(1, dtype=bool),
            tokens=token,
            parent_count=np.zeros(1, dtype=np.uint8),
            parent_event_ids=np.zeros((1, runtime.cfg.thought_event.max_parent_count), dtype=np.uint64),
            parent_weights=np.zeros((1, runtime.cfg.thought_event.max_parent_count), dtype=np.float32),
        ),
        owner_entity_ids=storage.owner_entity_id,
        owner_subject_ids=storage.owner_subject_id,
        accounting=runtime.thought_event_accounting,
    )
    result = runtime.activate(rows=row, input_values=np.zeros((1, 16), dtype=np.float32), tick=1, output_width=8)
    assert result.thought_tokens is not None
    thought = result.thought_tokens.tokens.copy()
    potentials = result.action_potentials.copy()
    runtime.discard_pending_thought_tokens()
    return {
        "thought_token_sha256": hashlib.sha256(np.ascontiguousarray(thought).tobytes()).hexdigest(),
        "thought_coordinate_29": float(thought[0, 29]),
        "action_potentials": potentials[0].astype(float).tolist(),
    }


def _arm(base: Any, *, seed: int, arm: str, p: ThoughtEventT12Parameters) -> dict[str, Any]:
    phenotype_enabled = arm != "legacy-cost-disabled-control"
    content_mode = "zero-content-control" if arm == "zero-content-equal-structure-control" else "identity"
    cfg = _run_config(base, seed=seed, content_mode=content_mode, phenotype_cost=phenotype_enabled)
    entity_ids = np.asarray([seed * 100 + 1], dtype=np.uint64)
    subject_ids = np.asarray([seed * 1000 + 1], dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(cfg.subject_vm, entity_capacity=1, active_rows=np.asarray([0], dtype=np.int32), entity_ids=entity_ids, subject_ids=subject_ids)
    structure = _prime(runtime, arm=arm, p=p)
    cost_cfg = runtime.cfg.thought_event.recall.structure_evolution.phenotype_cost
    before = recall_structure_cost_rows(runtime.storage, np.asarray([0], dtype=np.int32), cost_cfg).total_cost_units[0] if cost_cfg.enabled else 0
    activation = _append_and_activate(runtime, seed=seed)
    accounting = asdict(runtime.thought_event_recall_accounting)
    snapshot = runtime.snapshot_state()
    assert snapshot is not None
    clone = runtime.clone()
    restored = SubjectVMRuntime.restore(runtime.cfg, entity_capacity=1, payload=snapshot, alive=np.ones(1, dtype=bool), entity_ids=entity_ids, subject_ids=subject_ids)
    arrays = (runtime.storage.node_recall_port.copy(), runtime.storage.node_recall_gate.copy(), runtime.storage.edge_target.copy(), runtime.storage.edge_bandwidth.copy())
    clone_arrays = (clone.storage.node_recall_port.copy(), clone.storage.node_recall_gate.copy(), clone.storage.edge_target.copy(), clone.storage.edge_bandwidth.copy())
    restored_arrays = (restored.storage.node_recall_port.copy(), restored.storage.node_recall_gate.copy(), restored.storage.edge_target.copy(), restored.storage.edge_bandwidth.copy())
    return {
        "arm": arm,
        "config_sha256": config_sha256(cfg),
        "phenotype_cost_enabled": phenotype_enabled,
        "content_mode": content_mode,
        "structure": structure,
        "static_structure_cost_units": int(before),
        "activation": activation,
        "recall_accounting": accounting,
        "clone_exact": all(np.array_equal(a, b) for a, b in zip(arrays, clone_arrays, strict=True)),
        "checkpoint_exact": all(np.array_equal(a, b) for a, b in zip(arrays, restored_arrays, strict=True)),
        "energy_debited": False,
        "objective_fact_or_value_used": False,
    }


def run_t12_study(config_path: str | Path, *, output_dir: str | Path, parameters: ThoughtEventT12Parameters, overwrite: bool = False) -> dict[str, Any]:
    parameters.validate()
    config_source = Path(config_path).expanduser().resolve()
    root = Path(output_dir).expanduser().resolve()
    _prepare_output(root, overwrite=overwrite)
    base = load_config(config_source)
    arms = (
        "legacy-cost-disabled-control", "disabled-path", "configured-zero-gate",
        "low-phenotype", "medium-phenotype", "alternate-port-equal-width-control",
        "high-cross-region-phenotype", "zero-content-equal-structure-control",
        "invalid-neutralized",
    )
    records = []
    for seed in parameters.seeds:
        values = {arm: _arm(base, seed=int(seed), arm=arm, p=parameters) for arm in arms}
        record = {"schema": T12_RECORD_SCHEMA, "project_version": __version__, "seed": int(seed), "arms": values}
        record["record_sha256"] = _canonical_sha256(record)
        _write_json(root / f"seed_{seed}" / "seed_record.json", record)
        records.append(record)
    report = {
        "schema": T12_STUDY_SCHEMA,
        "project_version": __version__,
        "config": config_source.name,
        "config_file_sha256": _sha256_file(config_source),
        "parameters": asdict(parameters),
        "seed_records": records,
        "cost_semantics": {
            "count_only_instrumentation": True,
            "energy_debit": False,
            "objective_fact_value_or_fitness": False,
            "port_identity_priced": False,
            "one_coordinate_per_ingress_path": True,
            "actual_active_path_search_only_when_t12_enabled": True,
        },
    }
    report["study_sha256"] = _canonical_sha256(report)
    _write_json(root / "study_report.json", report)
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/mvp_short_subject_vm_thought_event_t12_phenotype_cost.json")
    parser.add_argument("--output", required=True)
    parser.add_argument("--seeds", default="13501,13502,13503,13504,13505,13506,13507,13508,13509")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    seeds = tuple(int(v) for v in args.seeds.split(",") if v.strip())
    result = run_t12_study(args.config, output_dir=args.output, parameters=ThoughtEventT12Parameters(seeds=seeds), overwrite=args.overwrite)
    print(json.dumps({"study_sha256": result["study_sha256"], "seeds": list(seeds)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
