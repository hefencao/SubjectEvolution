"""T9 bounded hereditary recall-structure substrate smoke.

The study moves recall port, gate and one outgoing route from experiment-owned
per-tick assignment into inherited Subject VM structural arrays.  Birth
mutation is deterministic from stable identities, bounded, neutralizable and
count-only costed.  This is a mechanism and neutrality smoke only; it does not
claim that selection has discovered a useful memory strategy.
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
    SUBJECT_VM_RECALL_STRUCTURE_EVOLUTION_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_SCHEMA,
    SubjectVMRecallStructureEvolutionConfig,
    SubjectVMRuntime,
    SubjectVMThoughtEventAppendBatch,
    SubjectVMThoughtEventRecallConfig,
    execute_activation,
    validate_subject_vm_config,
)
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_event_t4_delayed_utility import _prepare_output

T9_STUDY_SCHEMA = "se-subject-vm-thought-event-t9-evolvable-recall-structure-study-v1"
T9_RECORD_SCHEMA = "se-subject-vm-thought-event-t9-evolvable-recall-structure-seed-record-v1"


@dataclass(frozen=True)
class ThoughtEventT9Parameters:
    seeds: tuple[int, ...]
    subjects: int = 16
    recall_node: int = 8
    route_edge: int = 1
    base_port: int = 27
    base_gate: float = 0.75
    gate_min: float = -1.5
    gate_max: float = 1.5
    gate_mutation_std: float = 0.35

    def validate(self) -> None:
        if len(self.seeds) < 3 or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("T9 requires at least three unique seeds")
        if self.subjects != 16:
            raise ValueError("T9 subject count is frozen at 16")
        if (self.recall_node, self.route_edge, self.base_port) != (8, 1, 27):
            raise ValueError("T9 structure probe contract changed")
        if float(self.base_gate) != 0.75:
            raise ValueError("T9 base recall gate changed")
        if (float(self.gate_min), float(self.gate_max), float(self.gate_mutation_std)) != (-1.5, 1.5, 0.35):
            raise ValueError("T9 mutation bound contract changed")


def _evolution_config(*, enabled: bool, mutate: bool, p: ThoughtEventT9Parameters) -> SubjectVMRecallStructureEvolutionConfig:
    if not enabled:
        return SubjectVMRecallStructureEvolutionConfig()
    return SubjectVMRecallStructureEvolutionConfig(
        schema=SUBJECT_VM_RECALL_STRUCTURE_EVOLUTION_SCHEMA,
        enabled=True,
        mutation_probability=1.0 if mutate else 0.0,
        port_mutation_probability=1.0 if mutate else 0.0,
        gate_mutation_probability=1.0 if mutate else 0.0,
        routing_mutation_probability=1.0 if mutate else 0.0,
        gate_mutation_std=p.gate_mutation_std,
        gate_min=p.gate_min,
        gate_max=p.gate_max,
        birth_mutation_base_cost_units=3,
        birth_mutation_per_field_cost_units=2,
        maintenance_per_active_path_tick_cost_units=5,
        maintenance_per_routed_edge_tick_cost_units=7,
    )


def _run_config(base: Any, *, seed: int, evolution_enabled: bool, mutate: bool, p: ThoughtEventT9Parameters) -> Any:
    recall = SubjectVMThoughtEventRecallConfig(
        schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_SCHEMA,
        enabled=True,
        content_mode="identity",
        min_age_ticks=1,
        max_ingress_paths=1,
        search_per_slot_cost_units=1,
        read_base_cost_units=1,
        read_per_coordinate_cost_units=1,
        ingress_per_path_cost_units=1,
        structure_evolution=_evolution_config(enabled=evolution_enabled, mutate=mutate, p=p),
    )
    subject_vm = replace(
        base.subject_vm,
        thought_event=replace(base.subject_vm.thought_event, recall=recall),
    )
    validate_subject_vm_config(subject_vm)
    return replace(base, run=replace(base.run, seed=int(seed)), subject_vm=subject_vm)


def _prime_parent_structure(runtime: SubjectVMRuntime, rows: np.ndarray, p: ThoughtEventT9Parameters) -> None:
    storage = runtime.storage
    if storage is None or storage.node_capacity < 14 or storage.edge_capacity < 3:
        raise ValueError("T9 requires at least 14 nodes and three edges")
    for node, phase, operator, trace_port in (
        (p.recall_node, 0, OP_LINEAR, -1),
        (11, 1, OP_TANH, 29),
        (12, 1, OP_TANH, 28),
        (13, 1, OP_TANH, 26),
    ):
        storage.node_expressed[rows, node] = True
        storage.node_operator_id[rows, node] = np.uint16(operator)
        storage.node_activation_phase[rows, node] = np.uint16(phase)
        storage.node_bias[rows, node] = np.float32(0.0)
        storage.node_input_port[rows, node] = np.int16(-1)
        storage.node_input_gate[rows, node] = np.float32(0.0)
        storage.node_output_port[rows, node] = np.int16(-1)
        storage.node_output_gate[rows, node] = np.float32(0.0)
        storage.node_trace_port[rows, node] = np.int16(trace_port)
        storage.node_trace_gate[rows, node] = np.float32(1.0 if trace_port >= 0 else 0.0)
        storage.node_recall_port[rows, node] = np.int16(-1)
        storage.node_recall_gate[rows, node] = np.float32(0.0)
    storage.node_recall_port[rows, p.recall_node] = np.int16(p.base_port)
    storage.node_recall_gate[rows, p.recall_node] = np.float32(p.base_gate)
    storage.edge_expressed[rows, p.route_edge] = True
    storage.edge_source[rows, p.route_edge] = np.int32(p.recall_node)
    storage.edge_target[rows, p.route_edge] = np.int32(11)
    storage.edge_forward_gate[rows, p.route_edge] = np.float32(1.0)
    storage.edge_delay[rows, p.route_edge] = np.uint16(0)
    storage.edge_bandwidth[rows, p.route_edge] = np.float32(8.0)
    storage.edge_phase_mask[rows, p.route_edge] = np.uint8(ACTIVATION_PHASE_MASK)
    storage.validate_internal()


def _structure_arrays(runtime: SubjectVMRuntime, rows: np.ndarray) -> dict[str, np.ndarray]:
    storage = runtime.storage
    assert storage is not None
    return {
        "node_recall_port": storage.node_recall_port[rows].copy(),
        "node_recall_gate": storage.node_recall_gate[rows].copy(),
        "edge_expressed": storage.edge_expressed[rows].copy(),
        "edge_source": storage.edge_source[rows].copy(),
        "edge_target": storage.edge_target[rows].copy(),
        "edge_delay": storage.edge_delay[rows].copy(),
    }


def _structure_sha(arrays: dict[str, np.ndarray]) -> str:
    h = hashlib.sha256()
    for name in sorted(arrays):
        value = np.ascontiguousarray(arrays[name])
        h.update(name.encode("utf-8"))
        h.update(str(value.dtype).encode("ascii"))
        h.update(np.asarray(value.shape, dtype=np.int64).tobytes())
        h.update(value.tobytes())
    return h.hexdigest()


def _expression_probe(runtime: SubjectVMRuntime, rows: np.ndarray, seed: int) -> dict[str, Any]:
    storage = runtime.storage
    assert storage is not None
    width = int(runtime.cfg.trace.token_width)
    token = np.linspace(-0.95, 0.95, width, dtype=np.float32)
    tokens = np.tile(token[None, :], (rows.size, 1))
    ids = np.arange(1, rows.size + 1, dtype=np.uint64) + np.uint64(seed * 1000)
    ticks = np.zeros(rows.size, dtype=np.int64)
    inputs = np.zeros((rows.size, 16), dtype=np.float32)
    identity = execute_activation(
        storage.clone(), rows=rows, input_values=inputs, tick=1, output_width=8,
        recalled_tokens=tokens, recalled_event_ids=ids, recalled_event_ticks=ticks,
        recall_content_mode="identity",
    )
    zero = execute_activation(
        storage.clone(), rows=rows, input_values=inputs, tick=1, output_width=8,
        recalled_tokens=np.zeros_like(tokens), recalled_event_ids=ids, recalled_event_ticks=ticks,
        recall_content_mode="zero-content-control",
    )
    assert identity.thought_tokens is not None and zero.thought_tokens is not None
    delta = identity.thought_tokens.tokens.astype(np.float64) - zero.thought_tokens.tokens.astype(np.float64)
    active = np.flatnonzero(
        np.any(storage.node_expressed[rows] & (storage.node_recall_port[rows] >= 0), axis=1)
    )
    return {
        "active_child_count": int(active.size),
        "expressed_child_count": int(np.count_nonzero(np.max(np.abs(delta), axis=1) > 1e-8)),
        "maximum_token_effect": float(np.max(np.abs(delta))) if delta.size else 0.0,
        "token_effect_sha256": hashlib.sha256(np.ascontiguousarray(delta).tobytes()).hexdigest(),
    }


def _append_parent_events_and_activate(runtime: SubjectVMRuntime, rows: np.ndarray, entity_ids: np.ndarray, subject_ids: np.ndarray, seed: int) -> None:
    arena = runtime.thought_event_arena
    assert arena is not None
    width = int(runtime.cfg.trace.token_width)
    tokens = np.tile(np.linspace(-0.8, 0.8, width, dtype=np.float32)[None, :], (rows.size, 1))
    event_ids = np.arange(1, rows.size + 1, dtype=np.uint64) + np.uint64(seed * 100000)
    arena.append(
        SubjectVMThoughtEventAppendBatch(
            tick=0,
            rows=rows,
            event_ids=event_ids,
            entity_ids=entity_ids[rows],
            subject_ids=subject_ids[rows],
            emitted=np.ones(rows.size, dtype=bool),
            tokens=tokens,
            parent_count=np.zeros(rows.size, dtype=np.uint8),
            parent_event_ids=np.zeros((rows.size, runtime.cfg.thought_event.max_parent_count), dtype=np.uint64),
            parent_weights=np.zeros((rows.size, runtime.cfg.thought_event.max_parent_count), dtype=np.float32),
        ),
        owner_entity_ids=runtime.storage.owner_entity_id,  # type: ignore[union-attr]
        owner_subject_ids=runtime.storage.owner_subject_id,  # type: ignore[union-attr]
        accounting=runtime.thought_event_accounting,
    )
    runtime.activate(rows=rows, input_values=np.zeros((rows.size, 16), dtype=np.float32), tick=1, output_width=8)
    runtime.discard_pending_thought_tokens()


def _seed_record(base: Any, *, seed: int, root: Path, p: ThoughtEventT9Parameters) -> dict[str, Any]:
    records: dict[str, Any] = {}
    for arm, evolution_enabled, mutate in (
        ("disabled-neutral-control", False, False),
        ("enabled-zero-mutation-control", True, False),
        ("bounded-mutation", True, True),
    ):
        cfg = _run_config(base, seed=seed, evolution_enabled=evolution_enabled, mutate=mutate, p=p)
        capacity = p.subjects * 2
        parent_rows = np.arange(p.subjects, dtype=np.int32)
        child_rows = np.arange(p.subjects, capacity, dtype=np.int32)
        entity_ids = np.zeros(capacity, dtype=np.uint64)
        subject_ids = np.zeros(capacity, dtype=np.uint64)
        entity_ids[parent_rows] = np.arange(1, p.subjects + 1, dtype=np.uint64) + np.uint64(seed * 1000)
        subject_ids[parent_rows] = np.arange(1, p.subjects + 1, dtype=np.uint64) + np.uint64(seed * 10000)
        runtime = SubjectVMRuntime.initialize(
            cfg.subject_vm,
            entity_capacity=capacity,
            active_rows=parent_rows,
            entity_ids=entity_ids,
            subject_ids=subject_ids,
        )
        _prime_parent_structure(runtime, parent_rows, p)
        parent_arrays = _structure_arrays(runtime, parent_rows)
        entity_ids[child_rows] = np.arange(1, p.subjects + 1, dtype=np.uint64) + np.uint64(seed * 1000 + 500)
        subject_ids[child_rows] = np.arange(1, p.subjects + 1, dtype=np.uint64) + np.uint64(seed * 10000 + 500)
        runtime.inherit_births(parent_rows, child_rows, entity_ids, subject_ids)
        child_arrays = _structure_arrays(runtime, child_rows)
        expression = _expression_probe(runtime, child_rows, seed)
        _append_parent_events_and_activate(runtime, child_rows, entity_ids, subject_ids, seed)
        snapshot = runtime.snapshot_state()
        assert snapshot is not None
        clone = runtime.clone()
        clone_arrays = _structure_arrays(clone, child_rows)
        alive = np.ones(capacity, dtype=bool)
        restored = SubjectVMRuntime.restore(
            cfg.subject_vm,
            entity_capacity=capacity,
            payload=snapshot,
            alive=alive,
            entity_ids=entity_ids,
            subject_ids=subject_ids,
        )
        restored_arrays = _structure_arrays(restored, child_rows)
        records[arm] = {
            "config_sha256": config_sha256(cfg),
            "parent_structure_sha256": _structure_sha(parent_arrays),
            "child_structure_sha256": _structure_sha(child_arrays),
            "exact_inheritance": all(np.array_equal(parent_arrays[k], child_arrays[k]) for k in parent_arrays),
            "clone_exact": all(np.array_equal(child_arrays[k], clone_arrays[k]) for k in child_arrays),
            "checkpoint_exact": all(np.array_equal(child_arrays[k], restored_arrays[k]) for k in child_arrays),
            "expression": expression,
            "recall_accounting": asdict(runtime.thought_event_recall_accounting),
            "child_ports": runtime.storage.node_recall_port[child_rows, p.recall_node].astype(int).tolist(),  # type: ignore[union-attr]
            "child_gates": runtime.storage.node_recall_gate[child_rows, p.recall_node].astype(float).tolist(),  # type: ignore[union-attr]
            "route_targets": runtime.storage.edge_target[child_rows, p.route_edge].astype(int).tolist(),  # type: ignore[union-attr]
        }

    # Direct invalid-structure neutralization smoke on a clone keeps the valid
    # study arms untouched while exercising the same deterministic repair hook.
    cfg = _run_config(base, seed=seed, evolution_enabled=True, mutate=False, p=p)
    rows = np.arange(2, dtype=np.int32)
    ids = np.asarray([seed * 10 + 1, seed * 10 + 2], dtype=np.uint64)
    sids = np.asarray([seed * 100 + 1, seed * 100 + 2], dtype=np.uint64)
    repair = SubjectVMRuntime.initialize(cfg.subject_vm, entity_capacity=2, active_rows=rows, entity_ids=ids, subject_ids=sids)
    _prime_parent_structure(repair, rows, p)
    st = repair.storage
    assert st is not None
    st.node_recall_port[0, p.recall_node] = np.int16(999)
    st.node_recall_gate[0, p.recall_node] = np.float32(np.nan)
    st.node_recall_port[1, 9] = np.int16(3)
    st.node_recall_gate[1, 9] = np.float32(0.5)
    st.edge_target[0, p.route_edge] = np.int32(999)
    neutralization = st.neutralize_invalid_recall_structure(rows)
    st.validate_internal()

    record: dict[str, Any] = {
        "schema": T9_RECORD_SCHEMA,
        "project_version": __version__,
        "seed": int(seed),
        "arms": records,
        "neutralization": neutralization,
        "global_rng_consumed_by_mutation": False,
        "maximum_simultaneous_recall_paths": 1,
        "multi_head_enabled": False,
        "retention_policy_change": False,
        "language_change": False,
    }
    record["record_sha256"] = _canonical_sha256(record)
    _write_json(root / f"seed_{seed}" / "seed_record.json", record)
    return record


def run_t9_study(config_path: str | Path, *, output_dir: str | Path, parameters: ThoughtEventT9Parameters, overwrite: bool = False) -> dict[str, Any]:
    parameters.validate()
    config_source = Path(config_path).expanduser().resolve()
    root = Path(output_dir).expanduser().resolve()
    _prepare_output(root, overwrite=overwrite)
    base = load_config(config_source)
    records = [_seed_record(base, seed=int(seed), root=root, p=parameters) for seed in parameters.seeds]
    report: dict[str, Any] = {
        "schema": T9_STUDY_SCHEMA,
        "project_version": __version__,
        "config": config_source.name,
        "config_file_sha256": _sha256_file(config_source),
        "parameters": asdict(parameters),
        "seed_records": records,
        "mutation_boundary": {
            "birth_only": True,
            "stable_identity_deterministic": True,
            "simulation_rng_consumed": False,
            "generic_structural_fields": ["node_recall_port", "node_recall_gate", "edge_source", "edge_target", "edge_delay"],
            "fixed_cognitive_role": False,
        },
    }
    report["study_sha256"] = _canonical_sha256(report)
    _write_json(root / "study_report.json", report)
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/mvp_short_subject_vm_thought_event_t9_evolvable_recall_structure.json")
    parser.add_argument("--output", required=True)
    parser.add_argument("--seeds", default="13201,13202,13203,13204,13205,13206,13207,13208,13209")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    seeds = tuple(int(v.strip()) for v in args.seeds.split(",") if v.strip())
    report = run_t9_study(args.config, output_dir=args.output, parameters=ThoughtEventT9Parameters(seeds=seeds), overwrite=args.overwrite)
    print(json.dumps({"study_sha256": report["study_sha256"], "seeds": list(seeds)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
