"""T7 multi-generation ThoughtEvent recomposition audit.

A controlled fixed graph first composes historical cue A with current cue B into
ThoughtEvent coordinate 29.  On the following tick, that exact composed child is
selected by the unchanged latest-prior selector and combined with a new current
cue D into grandchild coordinate 27.  Controls break either first-generation
source, reroute the second-generation history path, substitute an independent
parent coordinate, or preserve all recall costs while zeroing content.

This is a two-generation fixed-bootstrap representation audit.  It does not
claim a formed chain of thought, multi-head retrieval, long-term retention,
language, value or semantic abstraction.
"""
from __future__ import annotations

import argparse
import copy
from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Any
from unittest.mock import patch

import numpy as np

from .. import __version__
from ..cfg import load_config
from ..checkpointing import config_sha256
from ..runtime import sim as sim_module
from ..runtime import subject_vm_activation as activation_adapter
from ..runtime.sim import Simulation
from ..subject_vm.activation import OP_LINEAR, OP_TANH
from ..subject_vm.storage import ACTIVATION_PHASE_MASK
from .subject_vm_short_paired_study import (
    _canonical_sha256,
    _sha256_file,
    _write_json,
    prime_fixed_bootstrap_graph,
)
from .subject_vm_thought_event_t4_delayed_utility import (
    _event_slot,
    _prepare_output,
    _run_config,
    _save_npz,
    _selected_rows,
)

THOUGHT_EVENT_T7_STUDY_SCHEMA = "se-subject-vm-thought-event-t7-multigeneration-recomposition-study-v1"
THOUGHT_EVENT_T7_RECORD_SCHEMA = "se-subject-vm-thought-event-t7-multigeneration-recomposition-seed-record-v1"

# content mode, first history gate, first current gate, second parent port,
# second history route, second current gate
_ARM_SPECS: dict[str, tuple[str | None, float, float, int, str, float]] = {
    "graph-no-recall": (None, 1.0, 1.0, 29, "integrator", 1.0),
    "graph-second-parent-only": ("identity", 1.0, 1.0, 29, "integrator", 0.0),
    "graph-second-current-only-routing-control": (
        "identity", 1.0, 1.0, 29, "sink", 1.0
    ),
    "graph-multigeneration-identity": (
        "identity", 1.0, 1.0, 29, "integrator", 1.0
    ),
    "graph-second-parent-content-control": (
        "identity", 1.0, 1.0, 28, "integrator", 1.0
    ),
    "graph-first-history-break-control": (
        "identity", 0.0, 1.0, 29, "integrator", 1.0
    ),
    "graph-first-current-break-control": (
        "identity", 1.0, 0.0, 29, "integrator", 1.0
    ),
    "graph-zero-content-equal-cost-control": (
        "zero-content-control", 1.0, 1.0, 29, "integrator", 1.0
    ),
}


@dataclass(frozen=True)
class ThoughtEventT7Parameters:
    seeds: tuple[int, ...]
    source_ticks: int = 2
    audit_ticks: int = 10
    bootstrap_subjects: int = 16
    capacity_per_subject: int = 16
    retention_ticks: int = 8
    max_parent_count: int = 4
    first_history_input_port: int = 8
    first_current_input_port: int = 9
    second_current_input_port: int = 10
    first_history_lags: tuple[int, int] = (0, 4)
    first_composition_lags: tuple[int, int] = (1, 5)
    recomposition_lags: tuple[int, int] = (2, 6)
    first_recall_node: int = 8
    first_history_node: int = 9
    first_current_node: int = 10
    first_integrator_node: int = 11
    distractor_node: int = 12
    second_recall_node: int = 13
    second_current_node: int = 14
    second_integrator_node: int = 15
    second_sink_node: int = 16
    first_history_edge: int = 1
    first_current_edge: int = 2
    second_history_edge: int = 3
    second_current_edge: int = 4
    first_parent_port: int = 31
    first_child_port: int = 29
    second_parent_control_port: int = 28
    grandchild_port: int = 27
    second_sink_port: int = 26
    recall_gate: float = 1.0
    edge_bandwidth: float = 8.0
    backend: str = "auto"

    def validate(self) -> None:
        if len(self.seeds) < 3 or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("T7 requires at least three unique seeds")
        if any(int(seed) < 0 for seed in self.seeds):
            raise ValueError("T7 seeds must be non-negative")
        if (self.source_ticks, self.audit_ticks, self.bootstrap_subjects) != (2, 10, 16):
            raise ValueError("T7 source/audit/bootstrap contract changed")
        if (self.capacity_per_subject, self.retention_ticks, self.max_parent_count) != (16, 8, 4):
            raise ValueError("T7 arena contract changed")
        if (
            self.first_history_input_port,
            self.first_current_input_port,
            self.second_current_input_port,
        ) != (8, 9, 10):
            raise ValueError("T7 input-port contract changed")
        if self.first_history_lags != (0, 4) or self.first_composition_lags != (1, 5) or self.recomposition_lags != (2, 6):
            raise ValueError("T7 lag contract changed")
        if (
            self.first_recall_node,
            self.first_history_node,
            self.first_current_node,
            self.first_integrator_node,
            self.distractor_node,
            self.second_recall_node,
            self.second_current_node,
            self.second_integrator_node,
            self.second_sink_node,
        ) != tuple(range(8, 17)):
            raise ValueError("T7 node contract changed")
        if (
            self.first_history_edge,
            self.first_current_edge,
            self.second_history_edge,
            self.second_current_edge,
        ) != (1, 2, 3, 4):
            raise ValueError("T7 edge contract changed")
        if (
            self.first_parent_port,
            self.first_child_port,
            self.second_parent_control_port,
            self.grandchild_port,
            self.second_sink_port,
        ) != (31, 29, 28, 27, 26):
            raise ValueError("T7 token-coordinate contract changed")
        if float(self.recall_gate) != 1.0 or float(self.edge_bandwidth) != 8.0:
            raise ValueError("T7 recall/bandwidth contract changed")
        if self.backend not in {"cpu", "auto"}:
            raise ValueError("T7 supports CPU or auto")


def _probe_assignments(subject_ids: tuple[int, ...]) -> dict[int, tuple[float, float, float, float]]:
    ordered = sorted(int(value) for value in subject_ids)
    if len(ordered) != 16:
        raise ValueError("T7 probe requires exactly 16 subjects")
    combinations = [
        (a, b, d, r)
        for a in (-1.0, 1.0)
        for b in (-1.0, 1.0)
        for d in (-1.0, 1.0)
        for r in (-1.0, 1.0)
    ]
    return {subject: combinations[index] for index, subject in enumerate(ordered)}


def _probe_for_lag(
    assignment: tuple[float, float, float, float],
    lag: int,
    parameters: ThoughtEventT7Parameters,
) -> tuple[float, float, float, bool, bool]:
    a, b, d, r = assignment
    sign = -1.0 if lag >= 4 else 1.0
    local = lag - 4 if lag >= 4 else lag
    if local == 0:
        return sign * a, 0.0, 0.0, False, False
    if local == 1:
        return sign * r, sign * b, 0.0, True, False
    if local == 2:
        return 0.0, 0.0, sign * d, False, True
    return 0.0, 0.0, 0.0, False, False


def _set_active_recall_path(
    simulation: Simulation,
    *,
    subject_ids: tuple[int, ...],
    lag: int,
    second_parent_port: int,
    recall_enabled: bool,
    parameters: ThoughtEventT7Parameters,
) -> None:
    storage = simulation.subject_vm.storage
    if storage is None:
        raise ValueError("T7 requires graph storage")
    rows = _selected_rows(simulation, subject_ids)
    for node in (parameters.first_recall_node, parameters.second_recall_node):
        storage.node_recall_port[rows, node] = np.int16(-1)
        storage.node_recall_gate[rows, node] = np.float32(0.0)
    if not recall_enabled:
        return
    if lag in parameters.first_composition_lags:
        storage.node_recall_port[rows, parameters.first_recall_node] = np.int16(parameters.first_parent_port)
        storage.node_recall_gate[rows, parameters.first_recall_node] = np.float32(parameters.recall_gate)
    elif lag in parameters.recomposition_lags:
        storage.node_recall_port[rows, parameters.second_recall_node] = np.int16(second_parent_port)
        storage.node_recall_gate[rows, parameters.second_recall_node] = np.float32(parameters.recall_gate)


def _step_with_probe(
    simulation: Simulation,
    *,
    subject_ids: tuple[int, ...],
    assignments: dict[int, tuple[float, float, float, float]],
    audit_start_tick: int,
    second_parent_port: int,
    recall_enabled: bool,
    parameters: ThoughtEventT7Parameters,
) -> None:
    lag = int(simulation.tick) - int(audit_start_tick)
    _set_active_recall_path(
        simulation,
        subject_ids=subject_ids,
        lag=lag,
        second_parent_port=second_parent_port,
        recall_enabled=recall_enabled,
        parameters=parameters,
    )
    original_adapter = activation_adapter.subject_vm_action_potentials
    original_builder = activation_adapter.build_objective_input_ports

    def adapter(
        sim: Simulation,
        active: np.ndarray,
        energy: np.ndarray,
        local_resources: np.ndarray,
        information: Any,
    ) -> np.ndarray | None:
        active_subjects = sim.entities.primary_subject_id[np.asarray(active, dtype=np.int32)]

        def build(**kwargs: Any) -> np.ndarray:
            values = original_builder(**kwargs)
            for index, subject in enumerate(active_subjects.tolist()):
                assignment = assignments.get(int(subject))
                if assignment is None:
                    continue
                first_history, first_current, second_current, _, _ = _probe_for_lag(
                    assignment, lag, parameters
                )
                values[index, parameters.first_history_input_port] = np.float32(first_history)
                values[index, parameters.first_current_input_port] = np.float32(first_current)
                values[index, parameters.second_current_input_port] = np.float32(second_current)
            return values

        with patch.object(activation_adapter, "build_objective_input_ports", build):
            return original_adapter(sim, active, energy, local_resources, information)

    with patch.object(sim_module, "subject_vm_action_potentials", adapter):
        simulation.step()


def _configure_graph(
    simulation: Simulation,
    *,
    first_history_gate: float,
    first_current_gate: float,
    second_history_route: str,
    second_current_gate: float,
    parameters: ThoughtEventT7Parameters,
) -> dict[str, Any]:
    runtime = simulation.subject_vm
    storage = runtime.storage
    if storage is None:
        raise ValueError("T7 requires Subject VM storage")
    if storage.node_capacity < 17 or storage.edge_capacity < 5:
        raise ValueError("T7 requires at least 17 nodes and five edges")
    rows = _selected_rows(
        simulation,
        tuple(int(v) for v in simulation.checkpoint_lineage[-1]["primed_subject_ids"]),
    )
    if second_history_route not in {"integrator", "sink"}:
        raise ValueError("unsupported T7 second history route")

    conflicts = np.asarray([26, 27, 28, 29, 30, 31], dtype=np.int16)
    for row in rows.tolist():
        nodes = np.flatnonzero(np.isin(storage.node_trace_port[row], conflicts))
        storage.node_trace_port[row, nodes] = np.int16(-1)
        storage.node_trace_gate[row, nodes] = np.float32(0.0)

    def node(
        index: int,
        *,
        phase: int,
        operator: int,
        input_port: int = -1,
        trace_port: int = -1,
    ) -> None:
        storage.node_expressed[rows, index] = True
        storage.node_operator_id[rows, index] = np.uint16(operator)
        storage.node_activation_phase[rows, index] = np.uint16(phase)
        storage.node_input_port[rows, index] = np.int16(input_port)
        storage.node_input_gate[rows, index] = np.float32(1.0 if input_port >= 0 else 0.0)
        storage.node_bias[rows, index] = np.float32(0.0)
        storage.node_output_port[rows, index] = np.int16(-1)
        storage.node_output_gate[rows, index] = np.float32(0.0)
        storage.node_trace_port[rows, index] = np.int16(trace_port)
        storage.node_trace_gate[rows, index] = np.float32(1.0 if trace_port >= 0 else 0.0)
        storage.node_recall_port[rows, index] = np.int16(-1)
        storage.node_recall_gate[rows, index] = np.float32(0.0)

    node(parameters.first_recall_node, phase=0, operator=OP_TANH)
    node(parameters.first_history_node, phase=0, operator=OP_TANH,
         input_port=parameters.first_history_input_port, trace_port=parameters.first_parent_port)
    node(parameters.first_current_node, phase=0, operator=OP_TANH,
         input_port=parameters.first_current_input_port)
    node(parameters.first_integrator_node, phase=1, operator=OP_TANH,
         trace_port=parameters.first_child_port)
    node(parameters.distractor_node, phase=0, operator=OP_TANH,
         input_port=parameters.first_history_input_port, trace_port=parameters.second_parent_control_port)
    node(parameters.second_recall_node, phase=0, operator=OP_TANH)
    node(parameters.second_current_node, phase=0, operator=OP_TANH,
         input_port=parameters.second_current_input_port)
    node(parameters.second_integrator_node, phase=1, operator=OP_TANH,
         trace_port=parameters.grandchild_port)
    node(parameters.second_sink_node, phase=1, operator=OP_LINEAR,
         trace_port=parameters.second_sink_port)

    def edge(index: int, source: int, target: int, gate: float) -> None:
        storage.edge_expressed[rows, index] = True
        storage.edge_source[rows, index] = np.int32(source)
        storage.edge_target[rows, index] = np.int32(target)
        storage.edge_forward_gate[rows, index] = np.float32(gate)
        storage.edge_delay[rows, index] = np.uint16(0)
        storage.edge_bandwidth[rows, index] = np.float32(parameters.edge_bandwidth)
        storage.edge_phase_mask[rows, index] = np.uint8(ACTIVATION_PHASE_MASK)

    edge(parameters.first_history_edge, parameters.first_recall_node,
         parameters.first_integrator_node, first_history_gate)
    edge(parameters.first_current_edge, parameters.first_current_node,
         parameters.first_integrator_node, first_current_gate)
    second_target = (
        parameters.second_integrator_node
        if second_history_route == "integrator"
        else parameters.second_sink_node
    )
    edge(parameters.second_history_edge, parameters.second_recall_node,
         second_target, 1.0)
    edge(parameters.second_current_edge, parameters.second_current_node,
         parameters.second_integrator_node, second_current_gate)

    storage.validate_internal()
    runtime.validate_owners(
        simulation.entities.alive,
        simulation.entities.entity_id,
        simulation.entities.primary_subject_id,
    )
    profile: dict[str, Any] = {
        "schema": "se-subject-vm-thought-event-t7-graph-bootstrap-v1",
        "nodes": list(range(8, 17)),
        "edges": list(range(1, 5)),
        "first_history_gate": float(first_history_gate),
        "first_current_gate": float(first_current_gate),
        "second_history_route": second_history_route,
        "second_current_gate": float(second_current_gate),
        "coordinates": {
            "first_parent": parameters.first_parent_port,
            "first_child_second_parent": parameters.first_child_port,
            "second_parent_control": parameters.second_parent_control_port,
            "grandchild": parameters.grandchild_port,
            "second_sink": parameters.second_sink_port,
        },
        "action_output_owned": False,
        "evolved_topology": False,
        "max_simultaneous_recall_paths": 1,
    }
    profile["profile_sha256"] = _canonical_sha256(profile)
    simulation.checkpoint_lineage.append(profile)
    return profile


def _extract_tick(
    simulation: Simulation,
    *,
    event_tick: int,
    audit_start_tick: int,
    subject_ids: tuple[int, ...],
    assignments: dict[int, tuple[float, float, float, float]],
    parameters: ThoughtEventT7Parameters,
) -> dict[str, np.ndarray]:
    arena = simulation.subject_vm.thought_event_arena
    trace = simulation.subject_vm.trace_storage
    storage = simulation.subject_vm.storage
    if arena is None or trace is None or storage is None:
        raise ValueError("T7 requires arena, trace and graph storage")
    rows = _selected_rows(simulation, subject_ids)
    mask = arena.event_valid[rows] & (arena.event_tick[rows] == int(event_tick))
    local_rows, slots = np.nonzero(mask)
    if slots.size != len(subject_ids):
        raise ValueError("T7 did not emit one event per selected subject")
    event_rows = rows[local_rows]
    order = np.argsort(arena.subject_id[event_rows, slots], kind="stable")
    event_rows, slots = event_rows[order], slots[order]

    trace_mask = trace.event_valid[rows] & (trace.event_tick[rows] == int(event_tick))
    t_local, t_slots = np.nonzero(trace_mask)
    trace_rows = rows[t_local]
    t_order = np.argsort(trace.subject_id[trace_rows, t_slots], kind="stable")
    trace_rows, t_slots = trace_rows[t_order], t_slots[t_order]
    if slots.size != t_slots.size or not np.array_equal(
        arena.event_id[event_rows, slots], trace.event_id[trace_rows, t_slots]
    ):
        raise ValueError("T7 ThoughtEvent/trace identity mismatch")

    count = slots.size
    parent_event_id = np.zeros(count, dtype=np.uint64)
    parent_tick = np.full(count, -1, dtype=np.int64)
    parent_token = np.zeros((count, arena.token_width), dtype=np.float32)
    grandparent_event_id = np.zeros(count, dtype=np.uint64)
    grandparent_tick = np.full(count, -1, dtype=np.int64)
    for index, (row, slot) in enumerate(zip(event_rows.tolist(), slots.tolist(), strict=True)):
        parent_count = int(arena.parent_count[row, slot])
        if parent_count not in {0, 1}:
            raise ValueError("T7 supports one-parent generations only")
        if parent_count == 1:
            parent_id = int(arena.parent_event_id[row, slot, 0])
            pslot = _event_slot(arena, row, parent_id)
            parent_event_id[index] = np.uint64(parent_id)
            parent_tick[index] = arena.event_tick[row, pslot]
            parent_token[index] = arena.token[row, pslot]
            if int(arena.parent_count[row, pslot]) == 1:
                grandparent_event_id[index] = arena.parent_event_id[row, pslot, 0]
                gpslot = _event_slot(arena, row, int(grandparent_event_id[index]))
                grandparent_tick[index] = arena.event_tick[row, gpslot]

    subjects = arena.subject_id[event_rows, slots].astype(np.uint64)
    lag = int(event_tick) - int(audit_start_tick)
    base_a = np.empty(count, dtype=np.float32)
    base_b = np.empty(count, dtype=np.float32)
    base_d = np.empty(count, dtype=np.float32)
    base_r = np.empty(count, dtype=np.float32)
    first_history = np.empty(count, dtype=np.float32)
    first_current = np.empty(count, dtype=np.float32)
    second_current = np.empty(count, dtype=np.float32)
    composition_event = np.empty(count, dtype=bool)
    recomposition_event = np.empty(count, dtype=bool)
    for index, subject in enumerate(subjects.tolist()):
        base_a[index], base_b[index], base_d[index], base_r[index] = assignments[int(subject)]
        a, b, d, c_event, r_event = _probe_for_lag(assignments[int(subject)], lag, parameters)
        first_history[index] = a
        first_current[index] = b
        second_current[index] = d
        composition_event[index] = c_event
        recomposition_event[index] = r_event

    result = {
        "event_id": arena.event_id[event_rows, slots].copy(),
        "entity_id": arena.entity_id[event_rows, slots].copy(),
        "subject_id": subjects,
        "tick": np.full(count, int(event_tick), dtype=np.int64),
        "lag": np.full(count, lag, dtype=np.int64),
        "base_a": base_a,
        "base_b": base_b,
        "base_d": base_d,
        "base_r": base_r,
        "first_history": first_history,
        "first_current": first_current,
        "second_current": second_current,
        "composition_event": composition_event,
        "recomposition_event": recomposition_event,
        "token": arena.token[event_rows, slots].copy(),
        "parent_count": arena.parent_count[event_rows, slots].copy(),
        "parent_event_id": parent_event_id,
        "parent_tick": parent_tick,
        "parent_token": parent_token,
        "grandparent_event_id": grandparent_event_id,
        "grandparent_tick": grandparent_tick,
        "action_id": trace.action_id[trace_rows, t_slots].copy(),
        "sampled_probability": trace.sampled_probability[trace_rows, t_slots].copy(),
        "action_potentials": trace.action_potentials[trace_rows, t_slots].copy(),
    }
    for node_index in range(8, 17):
        result[f"node{node_index}_value"] = storage.node_state[event_rows, node_index, 0].copy()
    return result


def _run_arm(
    *,
    base_cfg: Any,
    seed: int,
    arm: str,
    spec: tuple[str | None, float, float, int, str, float],
    root: Path,
    parameters: ThoughtEventT7Parameters,
) -> dict[str, Any]:
    content_mode, first_history_gate, first_current_gate, second_parent_port, second_route, second_current_gate = spec
    cfg = _run_config(
        copy.deepcopy(base_cfg), seed=seed, parameters=parameters, content_mode=content_mode
    )
    arm_root = root / arm / f"seed_{seed}"
    simulation = Simulation(cfg, arm_root / "run", backend=parameters.backend)
    for _ in range(parameters.source_ticks):
        simulation.step()
    arena = simulation.subject_vm.thought_event_arena
    if arena is None or np.any(arena.event_valid):
        raise ValueError("T7 arena must be empty before bootstrap")
    lineage = prime_fixed_bootstrap_graph(
        simulation,
        bootstrap_subjects=parameters.bootstrap_subjects,
        target_family="edge_forward_gate",
        edge_carrier_enabled=True,
        readout_input_port=11,
        second_readout_input_port=parameters.first_history_input_port,
    )
    profile = _configure_graph(
        simulation,
        first_history_gate=first_history_gate,
        first_current_gate=first_current_gate,
        second_history_route=second_route,
        second_current_gate=second_current_gate,
        parameters=parameters,
    )
    subject_ids = tuple(int(value) for value in lineage["primed_subject_ids"])
    assignments = _probe_assignments(subject_ids)
    audit_start_tick = int(simulation.tick)
    records: list[dict[str, np.ndarray]] = []
    lifecycle: list[dict[str, Any]] = []
    for _ in range(parameters.audit_ticks):
        event_tick = int(simulation.tick)
        _step_with_probe(
            simulation,
            subject_ids=subject_ids,
            assignments=assignments,
            audit_start_tick=audit_start_tick,
            second_parent_port=second_parent_port,
            recall_enabled=content_mode is not None,
            parameters=parameters,
        )
        records.append(
            _extract_tick(
                simulation,
                event_tick=event_tick,
                audit_start_tick=audit_start_tick,
                subject_ids=subject_ids,
                assignments=assignments,
                parameters=parameters,
            )
        )
        rows = _selected_rows(simulation, subject_ids)
        lifecycle.append({
            "event_tick": event_tick,
            "stored_events": int(np.count_nonzero(arena.event_valid[rows])),
            "thought_event_accounting": asdict(simulation.subject_vm.thought_event_accounting),
            "recall_accounting": asdict(simulation.subject_vm.thought_event_recall_accounting),
        })
    event_path = arm_root / "thought_events.npz"
    event_path.parent.mkdir(parents=True, exist_ok=True)
    _save_npz(event_path, records)
    result: dict[str, Any] = {
        "schema": THOUGHT_EVENT_T7_RECORD_SCHEMA,
        "project_version": __version__,
        "arm": arm,
        "content_mode": content_mode,
        "seed": int(seed),
        "config_sha256": config_sha256(cfg),
        "bootstrap_subject_ids": list(subject_ids),
        "bootstrap_lineage": lineage,
        "graph_profile": profile,
        "second_parent_port": second_parent_port,
        "assignment_by_subject": {
            str(k): {"a": v[0], "b": v[1], "d": v[2], "distractor": v[3]}
            for k, v in assignments.items()
        },
        "event_file": event_path.relative_to(root).as_posix(),
        "event_file_sha256": _sha256_file(event_path),
        "lifecycle": lifecycle,
        "final_thought_event_accounting": asdict(simulation.subject_vm.thought_event_accounting),
        "final_recall_accounting": asdict(simulation.subject_vm.thought_event_recall_accounting),
        "final_arena": arena.diagnostics(),
    }
    result["record_sha256"] = _canonical_sha256(result)
    _write_json(arm_root / "seed_record.json", result)
    return result


def _load_events(root: Path, arm: str, seed: int) -> dict[str, np.ndarray]:
    return dict(np.load(root / arm / f"seed_{seed}" / "thought_events.npz"))


def _compare_arms(root: Path, seed: int) -> dict[str, Any]:
    arrays = {arm: _load_events(root, arm, seed) for arm in _ARM_SPECS}
    reference = arrays["graph-no-recall"]
    fields = (
        "event_id", "entity_id", "subject_id", "tick", "lag", "base_a", "base_b",
        "base_d", "base_r", "first_history", "first_current", "second_current",
        "composition_event", "recomposition_event", "action_id", "sampled_probability",
        "action_potentials",
    )
    identity = {
        arm: {field: bool(np.array_equal(reference[field], value[field])) for field in fields}
        for arm, value in arrays.items()
    }
    if not all(all(values.values()) for values in identity.values()):
        raise ValueError("T7 arm changed event/action/probe semantics")
    return {"seed": int(seed), "semantic_identity": identity}


def run_thought_event_t7_study(
    config_path: str | Path,
    *,
    output_dir: str | Path,
    parameters: ThoughtEventT7Parameters,
    overwrite: bool = False,
) -> dict[str, Any]:
    parameters.validate()
    config_source = Path(config_path).expanduser().resolve()
    if not config_source.is_file():
        raise FileNotFoundError(config_source)
    root = Path(output_dir).expanduser().resolve()
    _prepare_output(root, overwrite=overwrite)
    base_cfg = load_config(config_source)
    records = [
        _run_arm(
            base_cfg=base_cfg,
            seed=int(seed),
            arm=arm,
            spec=spec,
            root=root,
            parameters=parameters,
        )
        for arm, spec in _ARM_SPECS.items()
        for seed in parameters.seeds
    ]
    report: dict[str, Any] = {
        "schema": THOUGHT_EVENT_T7_STUDY_SCHEMA,
        "project_version": __version__,
        "config": config_source.name,
        "config_file_sha256": _sha256_file(config_source),
        "parameters": asdict(parameters),
        "arms": {
            arm: {
                "content_mode": spec[0],
                "first_history_gate": spec[1],
                "first_current_gate": spec[2],
                "second_parent_port": spec[3],
                "second_history_route": spec[4],
                "second_current_gate": spec[5],
            }
            for arm, spec in _ARM_SPECS.items()
        },
        "seed_records": records,
        "cross_arm_identity": [_compare_arms(root, int(seed)) for seed in parameters.seeds],
        "controlled_probe": {
            "first_generation": "A + B -> C at coordinate 29",
            "second_generation": "real recalled C + D -> E at coordinate 27",
            "balanced_a_b_d_distractor_combinations": True,
            "two_sign-reversed_cycles": True,
            "environment_or_reward_change": False,
        },
        "single_latest_prior_selector_unchanged": True,
        "real_parent_dag": True,
        "maximum_simultaneous_recall_paths": 1,
        "graph_topology_fixed_by_experiment": True,
        "runtime_learning_mechanism_change": False,
        "random_retrieval_enabled": False,
        "query_network_enabled": False,
        "multi_head_enabled": False,
        "retention_policy_change": False,
        "language_or_signal_channel_change": False,
    }
    report["study_sha256"] = _canonical_sha256(report)
    _write_json(root / "study_report.json", report)
    return report


def _parse_seeds(value: str) -> tuple[int, ...]:
    return tuple(int(item.strip()) for item in value.split(",") if item.strip())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument(
        "--seeds",
        default="13001,13002,13003,13004,13005,13006,13007,13008,13009",
    )
    parser.add_argument("--source-ticks", type=int, default=2)
    parser.add_argument("--audit-ticks", type=int, default=10)
    parser.add_argument("--bootstrap-subjects", type=int, default=16)
    parser.add_argument("--backend", choices=("cpu", "auto"), default="auto")
    parser.add_argument("--output", required=True)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    report = run_thought_event_t7_study(
        args.config,
        output_dir=args.output,
        overwrite=args.overwrite,
        parameters=ThoughtEventT7Parameters(
            seeds=_parse_seeds(args.seeds),
            source_ticks=args.source_ticks,
            audit_ticks=args.audit_ticks,
            bootstrap_subjects=args.bootstrap_subjects,
            backend=args.backend,
        ),
    )
    print(json.dumps(report, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
