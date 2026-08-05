"""T6 cross-coordinate historical/current ThoughtEvent composition audit.

The experiment keeps the T3 latest-prior selector and T1 arena unchanged.  A
balanced controlled probe writes one historical cue into parent coordinate 31
and an independent distractor into parent coordinate 30.  On the following
probe tick, a current observation enters a separate graph node.  The fixed
readout-only graph combines:

    parent coordinate 31 -> tanh recall node --\
                                                  tanh integrator -> child coordinate 29
    current signal-1 -> tanh observation node --/

Controls remove either source, rotate the recalled content, or reroute the
history edge while preserving parent identity and counted recall cost.  This
is a fixed-bootstrap representation audit, not a cognition, language, value or
chain-of-thought claim.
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

THOUGHT_EVENT_T6_STUDY_SCHEMA = "se-subject-vm-thought-event-t6-cross-coordinate-composition-study-v1"
THOUGHT_EVENT_T6_RECORD_SCHEMA = "se-subject-vm-thought-event-t6-cross-coordinate-composition-seed-record-v1"

_ARM_SPECS: dict[str, tuple[str | None, str, float]] = {
    # content mode, history route, current edge gate
    "graph-no-composition": (None, "integrator", 0.0),
    "graph-history-only": ("identity", "integrator", 0.0),
    "graph-current-only-zero-history-equal-cost-control": (
        "zero-content-control", "integrator", 1.0
    ),
    "graph-joint-identity": ("identity", "integrator", 1.0),
    "graph-joint-rotate-history-control": (
        "rotate-one-coordinate-control", "integrator", 1.0
    ),
    "graph-history-routing-shuffle-control": ("identity", "sink", 1.0),
}


@dataclass(frozen=True)
class ThoughtEventT6Parameters:
    seeds: tuple[int, ...]
    source_ticks: int = 2
    audit_ticks: int = 10
    bootstrap_subjects: int = 16
    capacity_per_subject: int = 16
    retention_ticks: int = 8
    max_parent_count: int = 4
    history_input_port: int = 8
    current_input_port: int = 9
    first_history_lag: int = 0
    first_current_lag: int = 1
    second_history_lag: int = 4
    second_current_lag: int = 5
    recall_node: int = 8
    history_node: int = 9
    current_node: int = 10
    integrator_node: int = 11
    sink_node: int = 12
    history_edge_index: int = 1
    current_edge_index: int = 2
    history_token_port: int = 31
    distractor_current_token_port: int = 30
    child_token_port: int = 29
    routing_sink_token_port: int = 28
    recall_gate: float = 1.0
    edge_gate: float = 1.0
    edge_bandwidth: float = 8.0
    backend: str = "auto"

    def validate(self) -> None:
        if len(self.seeds) < 3 or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("T6 requires at least three unique seeds")
        if any(int(seed) < 0 for seed in self.seeds):
            raise ValueError("T6 seeds must be non-negative")
        if self.source_ticks != 2 or self.audit_ticks != 10:
            raise ValueError("T6 source/audit ticks are frozen at 2/10")
        if self.bootstrap_subjects != 16:
            raise ValueError("T6 bootstrap_subjects is frozen at 16")
        if self.capacity_per_subject != 16 or self.retention_ticks != 8:
            raise ValueError("T6 arena capacity/retention are frozen at 16/8")
        if self.max_parent_count != 4:
            raise ValueError("T6 max_parent_count is frozen at 4")
        if (self.history_input_port, self.current_input_port) != (8, 9):
            raise ValueError("T6 probe inputs are frozen at signal-0/signal-1")
        if (
            self.first_history_lag,
            self.first_current_lag,
            self.second_history_lag,
            self.second_current_lag,
        ) != (0, 1, 4, 5):
            raise ValueError("T6 probe lag contract changed")
        if (
            self.recall_node,
            self.history_node,
            self.current_node,
            self.integrator_node,
            self.sink_node,
        ) != (8, 9, 10, 11, 12):
            raise ValueError("T6 node contract changed")
        if (self.history_edge_index, self.current_edge_index) != (1, 2):
            raise ValueError("T6 edge contract changed")
        if (
            self.history_token_port,
            self.distractor_current_token_port,
            self.child_token_port,
            self.routing_sink_token_port,
        ) != (31, 30, 29, 28):
            raise ValueError("T6 token-coordinate contract changed")
        if float(self.recall_gate) != 1.0 or float(self.edge_gate) != 1.0:
            raise ValueError("T6 recall/edge gates are frozen at one")
        if float(self.edge_bandwidth) != 8.0:
            raise ValueError("T6 edge bandwidth is frozen at eight")
        if self.backend not in {"cpu", "auto"}:
            raise ValueError("T6 supports CPU or auto")


def _probe_assignments(subject_ids: tuple[int, ...]) -> dict[int, tuple[float, float, float]]:
    ordered = sorted(int(value) for value in subject_ids)
    if len(ordered) != 16:
        raise ValueError("T6 probe requires exactly 16 subjects")
    combinations = [
        (history, current, distractor)
        for history in (-1.0, 1.0)
        for current in (-1.0, 1.0)
        for distractor in (-1.0, 1.0)
    ]
    repeated = combinations * 2
    return {subject: repeated[index] for index, subject in enumerate(ordered)}


def _probe_for_lag(
    assignment: tuple[float, float, float],
    lag: int,
    parameters: ThoughtEventT6Parameters,
) -> tuple[float, float, float, bool]:
    history, current, distractor = assignment
    if lag == parameters.first_history_lag:
        return history, distractor, distractor, False
    if lag == parameters.first_current_lag:
        return 0.0, current, 0.0, True
    if lag == parameters.second_history_lag:
        return -history, -distractor, -distractor, False
    if lag == parameters.second_current_lag:
        return 0.0, -current, 0.0, True
    return 0.0, 0.0, 0.0, False


def _step_with_composition_probe(
    simulation: Simulation,
    *,
    subject_ids: tuple[int, ...],
    assignment_by_subject: dict[int, tuple[float, float, float]],
    audit_start_tick: int,
    parameters: ThoughtEventT6Parameters,
) -> None:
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
        lag = int(sim.tick) - int(audit_start_tick)

        def build(**kwargs: Any) -> np.ndarray:
            values = original_builder(**kwargs)
            for index, subject in enumerate(active_subjects.tolist()):
                assignment = assignment_by_subject.get(int(subject))
                if assignment is None:
                    continue
                history_value, current_value, _, _ = _probe_for_lag(
                    assignment, lag, parameters
                )
                values[index, parameters.history_input_port] = np.float32(history_value)
                values[index, parameters.current_input_port] = np.float32(current_value)
            return values

        with patch.object(activation_adapter, "build_objective_input_ports", build):
            return original_adapter(sim, active, energy, local_resources, information)

    with patch.object(sim_module, "subject_vm_action_potentials", adapter):
        simulation.step()


def _configure_graph(
    simulation: Simulation,
    *,
    recall_enabled: bool,
    history_route: str,
    current_edge_gate: float,
    parameters: ThoughtEventT6Parameters,
) -> dict[str, Any]:
    runtime = simulation.subject_vm
    storage = runtime.storage
    if storage is None:
        raise ValueError("T6 requires Subject VM storage")
    if storage.node_capacity < 13 or storage.edge_capacity < 3:
        raise ValueError("T6 requires at least 13 nodes and three edges")
    rows = _selected_rows(
        simulation,
        tuple(int(v) for v in simulation.checkpoint_lineage[-1]["primed_subject_ids"]),
    )
    if history_route not in {"integrator", "sink"}:
        raise ValueError("unsupported T6 history route")

    for row in rows.tolist():
        conflicts = np.flatnonzero(
            np.isin(storage.node_trace_port[row], np.asarray([28, 29, 30, 31], dtype=np.int16))
        )
        storage.node_trace_port[row, conflicts] = np.int16(-1)
        storage.node_trace_gate[row, conflicts] = np.float32(0.0)

    def configure_node(
        node: int,
        *,
        phase: int,
        operator: int,
        input_port: int = -1,
        input_gate: float = 0.0,
        recall_port: int = -1,
        recall_gate: float = 0.0,
        trace_port: int = -1,
    ) -> None:
        storage.node_expressed[rows, node] = True
        storage.node_operator_id[rows, node] = np.uint16(operator)
        storage.node_activation_phase[rows, node] = np.uint16(phase)
        storage.node_input_port[rows, node] = np.int16(input_port)
        storage.node_input_gate[rows, node] = np.float32(input_gate)
        storage.node_bias[rows, node] = np.float32(0.0)
        storage.node_output_port[rows, node] = np.int16(-1)
        storage.node_output_gate[rows, node] = np.float32(0.0)
        storage.node_trace_port[rows, node] = np.int16(trace_port)
        storage.node_trace_gate[rows, node] = np.float32(1.0 if trace_port >= 0 else 0.0)
        storage.node_recall_port[rows, node] = np.int16(recall_port)
        storage.node_recall_gate[rows, node] = np.float32(recall_gate)

    configure_node(
        parameters.recall_node,
        phase=0,
        operator=OP_TANH,
        recall_port=(parameters.history_token_port if recall_enabled else -1),
        recall_gate=(parameters.recall_gate if recall_enabled else 0.0),
    )
    configure_node(
        parameters.history_node,
        phase=0,
        operator=OP_TANH,
        input_port=parameters.history_input_port,
        input_gate=1.0,
        trace_port=parameters.history_token_port,
    )
    configure_node(
        parameters.current_node,
        phase=0,
        operator=OP_TANH,
        input_port=parameters.current_input_port,
        input_gate=1.0,
        trace_port=parameters.distractor_current_token_port,
    )
    configure_node(
        parameters.integrator_node,
        phase=1,
        operator=OP_TANH,
        trace_port=parameters.child_token_port,
    )
    configure_node(
        parameters.sink_node,
        phase=1,
        operator=OP_LINEAR,
        trace_port=parameters.routing_sink_token_port,
    )

    history_target = (
        parameters.integrator_node if history_route == "integrator" else parameters.sink_node
    )
    storage.edge_expressed[rows, parameters.history_edge_index] = True
    storage.edge_source[rows, parameters.history_edge_index] = np.int32(parameters.recall_node)
    storage.edge_target[rows, parameters.history_edge_index] = np.int32(history_target)
    storage.edge_forward_gate[rows, parameters.history_edge_index] = np.float32(parameters.edge_gate)
    storage.edge_delay[rows, parameters.history_edge_index] = np.uint16(0)
    storage.edge_bandwidth[rows, parameters.history_edge_index] = np.float32(parameters.edge_bandwidth)
    storage.edge_phase_mask[rows, parameters.history_edge_index] = np.uint8(ACTIVATION_PHASE_MASK)

    storage.edge_expressed[rows, parameters.current_edge_index] = True
    storage.edge_source[rows, parameters.current_edge_index] = np.int32(parameters.current_node)
    storage.edge_target[rows, parameters.current_edge_index] = np.int32(parameters.integrator_node)
    storage.edge_forward_gate[rows, parameters.current_edge_index] = np.float32(current_edge_gate)
    storage.edge_delay[rows, parameters.current_edge_index] = np.uint16(0)
    storage.edge_bandwidth[rows, parameters.current_edge_index] = np.float32(parameters.edge_bandwidth)
    storage.edge_phase_mask[rows, parameters.current_edge_index] = np.uint8(ACTIVATION_PHASE_MASK)

    storage.validate_internal()
    runtime.validate_owners(
        simulation.entities.alive,
        simulation.entities.entity_id,
        simulation.entities.primary_subject_id,
    )
    profile: dict[str, Any] = {
        "schema": "se-subject-vm-thought-event-t6-graph-bootstrap-v1",
        "recall_enabled": recall_enabled,
        "history_route": history_route,
        "current_edge_gate": float(current_edge_gate),
        "nodes": {
            "recall": parameters.recall_node,
            "history": parameters.history_node,
            "current": parameters.current_node,
            "integrator": parameters.integrator_node,
            "routing_sink": parameters.sink_node,
        },
        "edges": {
            "history": parameters.history_edge_index,
            "current": parameters.current_edge_index,
        },
        "coordinates": {
            "history_parent": parameters.history_token_port,
            "distractor_or_current": parameters.distractor_current_token_port,
            "child": parameters.child_token_port,
            "routing_sink": parameters.routing_sink_token_port,
        },
        "action_output_owned": False,
        "evolved_topology": False,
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
    assignment_by_subject: dict[int, tuple[float, float, float]],
    parameters: ThoughtEventT6Parameters,
) -> dict[str, np.ndarray]:
    arena = simulation.subject_vm.thought_event_arena
    trace = simulation.subject_vm.trace_storage
    storage = simulation.subject_vm.storage
    if arena is None or trace is None or storage is None:
        raise ValueError("T6 requires arena, trace and graph storage")
    rows = _selected_rows(simulation, subject_ids)
    mask = arena.event_valid[rows] & (arena.event_tick[rows] == int(event_tick))
    local_rows, slots = np.nonzero(mask)
    if slots.size != len(subject_ids):
        raise ValueError("T6 did not emit one event per selected subject")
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
        raise ValueError("T6 ThoughtEvent/trace identity mismatch")

    count = slots.size
    parent_event_id = np.zeros(count, dtype=np.uint64)
    parent_tick = np.full(count, -1, dtype=np.int64)
    parent_token = np.zeros((count, arena.token_width), dtype=np.float32)
    for index, (row, slot) in enumerate(zip(event_rows.tolist(), slots.tolist(), strict=True)):
        parent_count = int(arena.parent_count[row, slot])
        if parent_count not in {0, 1}:
            raise ValueError("T6 supports one-parent chains only")
        if parent_count == 1:
            parent_id = int(arena.parent_event_id[row, slot, 0])
            pslot = _event_slot(arena, row, parent_id)
            parent_event_id[index] = np.uint64(parent_id)
            parent_tick[index] = arena.event_tick[row, pslot]
            parent_token[index] = arena.token[row, pslot]

    subjects = arena.subject_id[event_rows, slots].astype(np.uint64)
    lag = int(event_tick) - int(audit_start_tick)
    base_history = np.empty(count, dtype=np.float32)
    base_current = np.empty(count, dtype=np.float32)
    base_distractor = np.empty(count, dtype=np.float32)
    history_cue = np.empty(count, dtype=np.float32)
    current_cue = np.empty(count, dtype=np.float32)
    expected_parent_distractor = np.empty(count, dtype=np.float32)
    composition_event = np.empty(count, dtype=bool)
    for index, subject in enumerate(subjects.tolist()):
        assignment = assignment_by_subject[int(subject)]
        base_history[index], base_current[index], base_distractor[index] = assignment
        h, c, d, composition = _probe_for_lag(assignment, lag, parameters)
        history_cue[index] = h
        current_cue[index] = c
        expected_parent_distractor[index] = d
        composition_event[index] = composition

    return {
        "event_id": arena.event_id[event_rows, slots].copy(),
        "entity_id": arena.entity_id[event_rows, slots].copy(),
        "subject_id": subjects,
        "tick": np.full(count, int(event_tick), dtype=np.int64),
        "lag": np.full(count, lag, dtype=np.int64),
        "base_history": base_history,
        "base_current": base_current,
        "base_distractor": base_distractor,
        "history_cue": history_cue,
        "current_cue": current_cue,
        "expected_parent_distractor": expected_parent_distractor,
        "composition_event": composition_event,
        "token": arena.token[event_rows, slots].copy(),
        "parent_count": arena.parent_count[event_rows, slots].copy(),
        "parent_event_id": parent_event_id,
        "parent_tick": parent_tick,
        "parent_token": parent_token,
        "node8_value": storage.node_state[event_rows, parameters.recall_node, 0].copy(),
        "node9_value": storage.node_state[event_rows, parameters.history_node, 0].copy(),
        "node10_value": storage.node_state[event_rows, parameters.current_node, 0].copy(),
        "node11_value": storage.node_state[event_rows, parameters.integrator_node, 0].copy(),
        "node12_value": storage.node_state[event_rows, parameters.sink_node, 0].copy(),
        "action_id": trace.action_id[trace_rows, t_slots].copy(),
        "sampled_probability": trace.sampled_probability[trace_rows, t_slots].copy(),
        "action_potentials": trace.action_potentials[trace_rows, t_slots].copy(),
    }


def _run_arm(
    *,
    base_cfg: Any,
    seed: int,
    arm: str,
    content_mode: str | None,
    history_route: str,
    current_edge_gate: float,
    root: Path,
    parameters: ThoughtEventT6Parameters,
) -> dict[str, Any]:
    cfg = _run_config(
        copy.deepcopy(base_cfg),
        seed=seed,
        parameters=parameters,
        content_mode=content_mode,
    )
    arm_root = root / arm / f"seed_{seed}"
    simulation = Simulation(cfg, arm_root / "run", backend=parameters.backend)
    for _ in range(parameters.source_ticks):
        simulation.step()
    arena = simulation.subject_vm.thought_event_arena
    if arena is None or np.any(arena.event_valid):
        raise ValueError("T6 arena must be empty before bootstrap")
    lineage = prime_fixed_bootstrap_graph(
        simulation,
        bootstrap_subjects=parameters.bootstrap_subjects,
        target_family="edge_forward_gate",
        edge_carrier_enabled=True,
        readout_input_port=11,
        second_readout_input_port=parameters.history_input_port,
    )
    graph_profile = _configure_graph(
        simulation,
        recall_enabled=content_mode is not None,
        history_route=history_route,
        current_edge_gate=current_edge_gate,
        parameters=parameters,
    )
    subject_ids = tuple(int(value) for value in lineage["primed_subject_ids"])
    assignments = _probe_assignments(subject_ids)
    audit_start_tick = int(simulation.tick)
    records: list[dict[str, np.ndarray]] = []
    lifecycle: list[dict[str, Any]] = []
    for _ in range(parameters.audit_ticks):
        event_tick = int(simulation.tick)
        _step_with_composition_probe(
            simulation,
            subject_ids=subject_ids,
            assignment_by_subject=assignments,
            audit_start_tick=audit_start_tick,
            parameters=parameters,
        )
        records.append(
            _extract_tick(
                simulation,
                event_tick=event_tick,
                audit_start_tick=audit_start_tick,
                subject_ids=subject_ids,
                assignment_by_subject=assignments,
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
        "schema": THOUGHT_EVENT_T6_RECORD_SCHEMA,
        "project_version": __version__,
        "arm": arm,
        "content_mode": content_mode,
        "history_route": history_route,
        "current_edge_gate": float(current_edge_gate),
        "seed": int(seed),
        "config_sha256": config_sha256(cfg),
        "bootstrap_subject_ids": list(subject_ids),
        "bootstrap_lineage": lineage,
        "graph_profile": graph_profile,
        "assignment_by_subject": {
            str(k): {"history": v[0], "current": v[1], "distractor": v[2]}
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
    reference = arrays["graph-no-composition"]
    semantic_fields = (
        "event_id", "entity_id", "subject_id", "tick", "lag",
        "base_history", "base_current", "base_distractor", "history_cue",
        "current_cue", "expected_parent_distractor", "composition_event",
        "action_id", "sampled_probability", "action_potentials",
    )
    identity: dict[str, dict[str, bool]] = {}
    for arm, value in arrays.items():
        identity[arm] = {
            field: bool(np.array_equal(reference[field], value[field]))
            for field in semantic_fields
        }
        if not all(identity[arm].values()):
            raise ValueError("T6 arm changed event/action/probe semantics")
    return {"seed": int(seed), "semantic_identity": identity}


def run_thought_event_t6_study(
    config_path: str | Path,
    *,
    output_dir: str | Path,
    parameters: ThoughtEventT6Parameters,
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
            content_mode=spec[0],
            history_route=spec[1],
            current_edge_gate=spec[2],
            root=root,
            parameters=parameters,
        )
        for arm, spec in _ARM_SPECS.items()
        for seed in parameters.seeds
    ]
    report: dict[str, Any] = {
        "schema": THOUGHT_EVENT_T6_STUDY_SCHEMA,
        "project_version": __version__,
        "config": config_source.name,
        "config_file_sha256": _sha256_file(config_source),
        "parameters": asdict(parameters),
        "arms": {
            arm: {
                "content_mode": spec[0],
                "history_route": spec[1],
                "current_edge_gate": spec[2],
                "recall_enabled": spec[0] is not None,
            }
            for arm, spec in _ARM_SPECS.items()
        },
        "seed_records": records,
        "cross_arm_identity": [_compare_arms(root, int(seed)) for seed in parameters.seeds],
        "controlled_probe": {
            "history_input_port": parameters.history_input_port,
            "current_input_port": parameters.current_input_port,
            "history_lags": [parameters.first_history_lag, parameters.second_history_lag],
            "composition_lags": [parameters.first_current_lag, parameters.second_current_lag],
            "balanced_history_current_distractor_combinations": True,
            "environment_or_reward_change": False,
        },
        "single_latest_prior_selector_unchanged": True,
        "real_parent_dag": True,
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
        default="12901,12902,12903,12904,12905,12906,12907,12908,12909",
    )
    parser.add_argument("--source-ticks", type=int, default=2)
    parser.add_argument("--audit-ticks", type=int, default=10)
    parser.add_argument("--bootstrap-subjects", type=int, default=16)
    parser.add_argument("--backend", choices=("cpu", "auto"), default="auto")
    parser.add_argument("--output", required=True)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    report = run_thought_event_t6_study(
        args.config,
        output_dir=args.output,
        overwrite=args.overwrite,
        parameters=ThoughtEventT6Parameters(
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
