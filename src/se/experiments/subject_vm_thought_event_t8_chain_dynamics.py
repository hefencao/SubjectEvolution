"""T8 bounded repeated ThoughtEvent chain-dynamics audit.

A fixed graph repeatedly recalls the latest prior ThoughtEvent coordinate 27 and
combines it with a controlled current observation.  Four generations receive
fresh alternating observations, followed by four hidden-input generations.
Contractive, unit and amplifying history gates expose decay, bounded recurrence
and non-zero attractor behaviour under the same single-parent selector.

This is a fixed-bootstrap representation-dynamics audit.  It does not claim an
open-ended chain of thought, multi-parent reasoning, long-term retention,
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

THOUGHT_EVENT_T8_STUDY_SCHEMA = "se-subject-vm-thought-event-t8-chain-dynamics-study-v1"
THOUGHT_EVENT_T8_RECORD_SCHEMA = "se-subject-vm-thought-event-t8-chain-dynamics-seed-record-v1"

# content mode, history gate, parent port, history route, current mode
_ARM_SPECS: dict[str, tuple[str | None, float, int, str, str]] = {
    "graph-current-only-no-recall": (None, 1.0, 27, "integrator", "full"),
    "graph-contractive-identity": ("identity", 0.5, 27, "integrator", "full"),
    "graph-unit-identity": ("identity", 1.0, 27, "integrator", "full"),
    "graph-amplifying-identity": ("identity", 1.5, 27, "integrator", "full"),
    "graph-unit-history-only": ("identity", 1.0, 27, "integrator", "root-only"),
    "graph-unit-parent-content-control": ("identity", 1.0, 28, "integrator", "full"),
    "graph-unit-routing-shuffle-control": ("identity", 1.0, 27, "sink", "full"),
    "graph-zero-content-equal-cost-control": ("zero-content-control", 1.0, 27, "integrator", "full"),
}


@dataclass(frozen=True)
class ThoughtEventT8Parameters:
    seeds: tuple[int, ...]
    source_ticks: int = 2
    audit_ticks: int = 9
    bootstrap_subjects: int = 16
    capacity_per_subject: int = 16
    retention_ticks: int = 8
    max_parent_count: int = 4
    current_input_port: int = 8
    distractor_input_port: int = 9
    fresh_input_generations: int = 4
    recall_node: int = 8
    current_node: int = 9
    distractor_node: int = 10
    integrator_node: int = 11
    sink_node: int = 12
    history_edge: int = 1
    current_edge: int = 2
    chain_port: int = 27
    distractor_port: int = 28
    sink_port: int = 26
    recall_gate: float = 1.0
    edge_bandwidth: float = 8.0
    backend: str = "auto"

    def validate(self) -> None:
        if len(self.seeds) < 3 or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("T8 requires at least three unique seeds")
        if any(int(seed) < 0 for seed in self.seeds):
            raise ValueError("T8 seeds must be non-negative")
        if (self.source_ticks, self.audit_ticks, self.bootstrap_subjects) != (2, 9, 16):
            raise ValueError("T8 source/audit/bootstrap contract changed")
        if (self.capacity_per_subject, self.retention_ticks, self.max_parent_count) != (16, 8, 4):
            raise ValueError("T8 arena contract changed")
        if (self.current_input_port, self.distractor_input_port) != (8, 9):
            raise ValueError("T8 input-port contract changed")
        if self.fresh_input_generations != 4:
            raise ValueError("T8 fresh-input generation contract changed")
        if (self.recall_node, self.current_node, self.distractor_node, self.integrator_node, self.sink_node) != tuple(range(8, 13)):
            raise ValueError("T8 node contract changed")
        if (self.history_edge, self.current_edge) != (1, 2):
            raise ValueError("T8 edge contract changed")
        if (self.chain_port, self.distractor_port, self.sink_port) != (27, 28, 26):
            raise ValueError("T8 token-coordinate contract changed")
        if float(self.recall_gate) != 1.0 or float(self.edge_bandwidth) != 8.0:
            raise ValueError("T8 recall/bandwidth contract changed")
        if self.backend not in {"cpu", "auto"}:
            raise ValueError("T8 supports CPU or auto")


def _probe_assignments(subject_ids: tuple[int, ...]) -> dict[int, tuple[float, float, float, float]]:
    ordered = sorted(int(value) for value in subject_ids)
    if len(ordered) != 16:
        raise ValueError("T8 probe requires exactly 16 subjects")
    combos = [
        (a, b, phase, distractor)
        for a in (-1.0, 1.0)
        for b in (-1.0, 1.0)
        for phase in (-1.0, 1.0)
        for distractor in (-1.0, 1.0)
    ]
    return {subject: combos[index] for index, subject in enumerate(ordered)}


def _current_for_lag(assignment: tuple[float, float, float, float], lag: int, *, mode: str, fresh_generations: int) -> float:
    a, b, phase, _ = assignment
    if lag == 0:
        return float(a)
    if mode == "root-only":
        return 0.0
    if mode == "none":
        return 0.0
    if 1 <= lag <= fresh_generations:
        return float(b * phase * (-1.0 if lag % 2 == 0 else 1.0))
    return 0.0


def _set_recall_path(simulation: Simulation, *, subject_ids: tuple[int, ...], lag: int, parent_port: int, recall_enabled: bool, parameters: ThoughtEventT8Parameters) -> None:
    storage = simulation.subject_vm.storage
    if storage is None:
        raise ValueError("T8 requires graph storage")
    rows = _selected_rows(simulation, subject_ids)
    storage.node_recall_port[rows, parameters.recall_node] = np.int16(-1)
    storage.node_recall_gate[rows, parameters.recall_node] = np.float32(0.0)
    if recall_enabled and lag >= 1:
        storage.node_recall_port[rows, parameters.recall_node] = np.int16(parent_port)
        storage.node_recall_gate[rows, parameters.recall_node] = np.float32(parameters.recall_gate)


def _step_with_probe(simulation: Simulation, *, subject_ids: tuple[int, ...], assignments: dict[int, tuple[float, float, float, float]], audit_start_tick: int, parent_port: int, recall_enabled: bool, current_mode: str, parameters: ThoughtEventT8Parameters) -> None:
    lag = int(simulation.tick) - int(audit_start_tick)
    _set_recall_path(simulation, subject_ids=subject_ids, lag=lag, parent_port=parent_port, recall_enabled=recall_enabled, parameters=parameters)
    original_adapter = activation_adapter.subject_vm_action_potentials
    original_builder = activation_adapter.build_objective_input_ports

    def adapter(sim: Simulation, active: np.ndarray, energy: np.ndarray, local_resources: np.ndarray, information: Any) -> np.ndarray | None:
        active_subjects = sim.entities.primary_subject_id[np.asarray(active, dtype=np.int32)]

        def build(**kwargs: Any) -> np.ndarray:
            values = original_builder(**kwargs)
            for index, subject in enumerate(active_subjects.tolist()):
                assignment = assignments.get(int(subject))
                if assignment is None:
                    continue
                values[index, parameters.current_input_port] = np.float32(
                    _current_for_lag(assignment, lag, mode=current_mode, fresh_generations=parameters.fresh_input_generations)
                )
                values[index, parameters.distractor_input_port] = np.float32(assignment[3])
            return values

        with patch.object(activation_adapter, "build_objective_input_ports", build):
            return original_adapter(sim, active, energy, local_resources, information)

    with patch.object(sim_module, "subject_vm_action_potentials", adapter):
        simulation.step()


def _configure_graph(simulation: Simulation, *, history_gate: float, history_route: str, parameters: ThoughtEventT8Parameters) -> dict[str, Any]:
    runtime = simulation.subject_vm
    storage = runtime.storage
    if storage is None:
        raise ValueError("T8 requires Subject VM storage")
    if storage.node_capacity < 13 or storage.edge_capacity < 3:
        raise ValueError("T8 requires at least 13 nodes and three edges")
    rows = _selected_rows(simulation, tuple(int(v) for v in simulation.checkpoint_lineage[-1]["primed_subject_ids"]))
    if history_route not in {"integrator", "sink"}:
        raise ValueError("unsupported T8 history route")

    conflicts = np.asarray([26, 27, 28], dtype=np.int16)
    for row in rows.tolist():
        nodes = np.flatnonzero(np.isin(storage.node_trace_port[row], conflicts))
        storage.node_trace_port[row, nodes] = np.int16(-1)
        storage.node_trace_gate[row, nodes] = np.float32(0.0)

    def node(index: int, *, phase: int, operator: int, input_port: int = -1, trace_port: int = -1) -> None:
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

    node(parameters.recall_node, phase=0, operator=OP_TANH)
    node(parameters.current_node, phase=0, operator=OP_TANH, input_port=parameters.current_input_port)
    node(parameters.distractor_node, phase=0, operator=OP_TANH, input_port=parameters.distractor_input_port, trace_port=parameters.distractor_port)
    node(parameters.integrator_node, phase=1, operator=OP_TANH, trace_port=parameters.chain_port)
    node(parameters.sink_node, phase=1, operator=OP_LINEAR, trace_port=parameters.sink_port)

    def edge(index: int, source: int, target: int, gate: float) -> None:
        storage.edge_expressed[rows, index] = True
        storage.edge_source[rows, index] = np.int32(source)
        storage.edge_target[rows, index] = np.int32(target)
        storage.edge_forward_gate[rows, index] = np.float32(gate)
        storage.edge_delay[rows, index] = np.uint16(0)
        storage.edge_bandwidth[rows, index] = np.float32(parameters.edge_bandwidth)
        storage.edge_phase_mask[rows, index] = np.uint8(ACTIVATION_PHASE_MASK)

    target = parameters.integrator_node if history_route == "integrator" else parameters.sink_node
    edge(parameters.history_edge, parameters.recall_node, target, history_gate)
    edge(parameters.current_edge, parameters.current_node, parameters.integrator_node, 1.0)
    storage.validate_internal()
    runtime.validate_owners(simulation.entities.alive, simulation.entities.entity_id, simulation.entities.primary_subject_id)
    profile: dict[str, Any] = {
        "schema": "se-subject-vm-thought-event-t8-graph-bootstrap-v1",
        "nodes": list(range(8, 13)),
        "edges": [1, 2],
        "history_gate": float(history_gate),
        "history_route": history_route,
        "chain_coordinate": parameters.chain_port,
        "distractor_coordinate": parameters.distractor_port,
        "action_output_owned": False,
        "evolved_topology": False,
        "maximum_simultaneous_recall_paths": 1,
    }
    profile["profile_sha256"] = _canonical_sha256(profile)
    simulation.checkpoint_lineage.append(profile)
    return profile


def _extract_tick(simulation: Simulation, *, event_tick: int, audit_start_tick: int, subject_ids: tuple[int, ...], assignments: dict[int, tuple[float, float, float, float]], current_mode: str, parameters: ThoughtEventT8Parameters) -> dict[str, np.ndarray]:
    arena = simulation.subject_vm.thought_event_arena
    trace = simulation.subject_vm.trace_storage
    storage = simulation.subject_vm.storage
    if arena is None or trace is None or storage is None:
        raise ValueError("T8 requires arena, trace and graph storage")
    rows = _selected_rows(simulation, subject_ids)
    mask = arena.event_valid[rows] & (arena.event_tick[rows] == int(event_tick))
    local_rows, slots = np.nonzero(mask)
    if slots.size != len(subject_ids):
        raise ValueError("T8 did not emit one event per selected subject")
    event_rows = rows[local_rows]
    order = np.argsort(arena.subject_id[event_rows, slots], kind="stable")
    event_rows, slots = event_rows[order], slots[order]

    trace_mask = trace.event_valid[rows] & (trace.event_tick[rows] == int(event_tick))
    t_local, t_slots = np.nonzero(trace_mask)
    trace_rows = rows[t_local]
    t_order = np.argsort(trace.subject_id[trace_rows, t_slots], kind="stable")
    trace_rows, t_slots = trace_rows[t_order], t_slots[t_order]
    if slots.size != t_slots.size or not np.array_equal(arena.event_id[event_rows, slots], trace.event_id[trace_rows, t_slots]):
        raise ValueError("T8 ThoughtEvent/trace identity mismatch")

    count = slots.size
    parent_event_id = np.zeros(count, dtype=np.uint64)
    parent_tick = np.full(count, -1, dtype=np.int64)
    parent_token = np.zeros((count, arena.token_width), dtype=np.float32)
    for index, (row, slot) in enumerate(zip(event_rows.tolist(), slots.tolist(), strict=True)):
        parent_count = int(arena.parent_count[row, slot])
        if parent_count not in {0, 1}:
            raise ValueError("T8 supports one-parent generations only")
        if parent_count == 1:
            parent_id = int(arena.parent_event_id[row, slot, 0])
            pslot = _event_slot(arena, row, parent_id)
            parent_event_id[index] = np.uint64(parent_id)
            parent_tick[index] = arena.event_tick[row, pslot]
            parent_token[index] = arena.token[row, pslot]

    subjects = arena.subject_id[event_rows, slots].astype(np.uint64)
    lag = int(event_tick) - int(audit_start_tick)
    base = np.asarray([assignments[int(subject)] for subject in subjects.tolist()], dtype=np.float32)
    current = np.asarray([
        _current_for_lag(assignments[int(subject)], lag, mode=current_mode, fresh_generations=parameters.fresh_input_generations)
        for subject in subjects.tolist()
    ], dtype=np.float32)
    return {
        "event_id": arena.event_id[event_rows, slots].copy(),
        "entity_id": arena.entity_id[event_rows, slots].copy(),
        "subject_id": subjects,
        "tick": np.full(count, int(event_tick), dtype=np.int64),
        "lag": np.full(count, lag, dtype=np.int64),
        "base_a": base[:, 0],
        "base_b": base[:, 1],
        "base_phase": base[:, 2],
        "base_distractor": base[:, 3],
        "current_input": current,
        "fresh_input_event": np.full(count, 1 <= lag <= parameters.fresh_input_generations, dtype=bool),
        "hidden_tail_event": np.full(count, lag > parameters.fresh_input_generations, dtype=bool),
        "token": arena.token[event_rows, slots].copy(),
        "parent_count": arena.parent_count[event_rows, slots].copy(),
        "parent_event_id": parent_event_id,
        "parent_tick": parent_tick,
        "parent_token": parent_token,
        "action_id": trace.action_id[trace_rows, t_slots].copy(),
        "sampled_probability": trace.sampled_probability[trace_rows, t_slots].copy(),
        "action_potentials": trace.action_potentials[trace_rows, t_slots].copy(),
        "recall_node_value": storage.node_state[event_rows, parameters.recall_node, 0].copy(),
        "current_node_value": storage.node_state[event_rows, parameters.current_node, 0].copy(),
        "integrator_value": storage.node_state[event_rows, parameters.integrator_node, 0].copy(),
        "sink_value": storage.node_state[event_rows, parameters.sink_node, 0].copy(),
    }


def _run_arm(*, base_cfg: Any, seed: int, arm: str, spec: tuple[str | None, float, int, str, str], root: Path, parameters: ThoughtEventT8Parameters) -> dict[str, Any]:
    content_mode, history_gate, parent_port, history_route, current_mode = spec
    cfg = _run_config(copy.deepcopy(base_cfg), seed=seed, parameters=parameters, content_mode=content_mode)
    arm_root = root / arm / f"seed_{seed}"
    simulation = Simulation(cfg, arm_root / "run", backend=parameters.backend)
    for _ in range(parameters.source_ticks):
        simulation.step()
    arena = simulation.subject_vm.thought_event_arena
    if arena is None or np.any(arena.event_valid):
        raise ValueError("T8 arena must be empty before bootstrap")
    lineage = prime_fixed_bootstrap_graph(
        simulation,
        bootstrap_subjects=parameters.bootstrap_subjects,
        target_family="edge_forward_gate",
        edge_carrier_enabled=True,
        readout_input_port=11,
        second_readout_input_port=parameters.current_input_port,
    )
    profile = _configure_graph(simulation, history_gate=history_gate, history_route=history_route, parameters=parameters)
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
            parent_port=parent_port,
            recall_enabled=content_mode is not None,
            current_mode=current_mode,
            parameters=parameters,
        )
        record = _extract_tick(
            simulation,
            event_tick=event_tick,
            audit_start_tick=audit_start_tick,
            subject_ids=subject_ids,
            assignments=assignments,
            current_mode=current_mode,
            parameters=parameters,
        )
        if content_mode is None or not records:
            record["root_event_id"] = record["event_id"].copy()
            record["lineage_depth"] = np.zeros(record["event_id"].size, dtype=np.int64)
        else:
            previous = records[-1]
            if not np.array_equal(record["parent_event_id"], previous["event_id"]):
                raise ValueError("T8 latest-parent lineage is not a one-tick chain")
            record["root_event_id"] = previous["root_event_id"].copy()
            record["lineage_depth"] = previous["lineage_depth"] + 1
        records.append(record)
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
        "schema": THOUGHT_EVENT_T8_RECORD_SCHEMA,
        "project_version": __version__,
        "arm": arm,
        "content_mode": content_mode,
        "seed": int(seed),
        "config_sha256": config_sha256(cfg),
        "bootstrap_subject_ids": list(subject_ids),
        "bootstrap_lineage": lineage,
        "graph_profile": profile,
        "parent_port": parent_port,
        "current_mode": current_mode,
        "assignment_by_subject": {
            str(k): {"a": v[0], "b": v[1], "phase": v[2], "distractor": v[3]}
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
    reference = arrays["graph-current-only-no-recall"]
    fields = (
        "event_id", "entity_id", "subject_id", "tick", "lag", "base_a", "base_b",
        "base_phase", "base_distractor", "fresh_input_event", "hidden_tail_event",
        "action_id", "sampled_probability", "action_potentials",
    )
    identity = {
        arm: {field: bool(np.array_equal(reference[field], value[field])) for field in fields}
        for arm, value in arrays.items()
    }
    if not all(all(values.values()) for values in identity.values()):
        raise ValueError("T8 arm changed event/action/probe semantics")
    return {"seed": int(seed), "semantic_identity": identity}


def run_thought_event_t8_study(config_path: str | Path, *, output_dir: str | Path, parameters: ThoughtEventT8Parameters, overwrite: bool = False) -> dict[str, Any]:
    parameters.validate()
    config_source = Path(config_path).expanduser().resolve()
    if not config_source.is_file():
        raise FileNotFoundError(config_source)
    root = Path(output_dir).expanduser().resolve()
    _prepare_output(root, overwrite=overwrite)
    base_cfg = load_config(config_source)
    records = [
        _run_arm(base_cfg=base_cfg, seed=int(seed), arm=arm, spec=spec, root=root, parameters=parameters)
        for arm, spec in _ARM_SPECS.items()
        for seed in parameters.seeds
    ]
    report: dict[str, Any] = {
        "schema": THOUGHT_EVENT_T8_STUDY_SCHEMA,
        "project_version": __version__,
        "config": config_source.name,
        "config_file_sha256": _sha256_file(config_source),
        "parameters": asdict(parameters),
        "arms": {
            arm: {
                "content_mode": spec[0],
                "history_gate": spec[1],
                "parent_port": spec[2],
                "history_route": spec[3],
                "current_mode": spec[4],
            }
            for arm, spec in _ARM_SPECS.items()
        },
        "seed_records": records,
        "cross_arm_identity": [_compare_arms(root, int(seed)) for seed in parameters.seeds],
        "controlled_probe": {
            "root_generation": "lag 0 writes A to ThoughtEvent coordinate 27",
            "fresh_generations": "lags 1-4 combine latest parent with alternating current observations",
            "hidden_tail_generations": "lags 5-8 continue recall with current input zero",
            "balanced_a_b_phase_distractor_combinations": True,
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
    parser.add_argument("--seeds", default="13101,13102,13103,13104,13105,13106,13107,13108,13109")
    parser.add_argument("--source-ticks", type=int, default=2)
    parser.add_argument("--audit-ticks", type=int, default=9)
    parser.add_argument("--bootstrap-subjects", type=int, default=16)
    parser.add_argument("--backend", choices=("cpu", "auto"), default="auto")
    parser.add_argument("--output", required=True)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    report = run_thought_event_t8_study(
        args.config,
        output_dir=args.output,
        overwrite=args.overwrite,
        parameters=ThoughtEventT8Parameters(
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
