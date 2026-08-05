"""T5 graph-mediated parent-child ThoughtEvent transformation audit.

The experiment keeps the T3 latest-prior selector and T1 arena unchanged.  It
compares the T4 direct residual path with a bounded two-operator graph path:

    parent token coordinate 31 -> tanh recall node -> phase-ordered edge
    -> tanh integrator with the current controlled cue -> child coordinate 31

The graph path is readout-only and cannot affect action potentials.  Controls
separate recalled content, routing, selector/parent identity and counted recall
cost.  This is a fixed-bootstrap mechanism audit, not an evolved cognition or
chain-of-thought claim.
"""
from __future__ import annotations

import argparse
import copy
from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..cfg import load_config
from ..checkpointing import config_sha256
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
    _balanced_cues,
    _cue_for_lag,
    _event_slot,
    _prepare_output,
    _run_config,
    _save_npz,
    _selected_rows,
    _step_with_controlled_cue,
)

THOUGHT_EVENT_T5_STUDY_SCHEMA = "se-subject-vm-thought-event-t5-graph-transformation-study-v1"
THOUGHT_EVENT_T5_RECORD_SCHEMA = "se-subject-vm-thought-event-t5-graph-transformation-seed-record-v1"

_ARM_SPECS: dict[str, tuple[str, str | None]] = {
    "direct-identity-baseline": ("direct", "identity"),
    "graph-no-recall": ("graph", None),
    "graph-identity": ("graph", "identity"),
    "graph-rotate-content-control": ("graph", "rotate-one-coordinate-control"),
    "graph-routing-shuffle-control": ("graph-shuffle", "identity"),
    "graph-zero-content-equal-cost-control": ("graph", "zero-content-control"),
}


@dataclass(frozen=True)
class ThoughtEventT5Parameters:
    seeds: tuple[int, ...]
    source_ticks: int = 2
    audit_ticks: int = 10
    bootstrap_subjects: int = 16
    capacity_per_subject: int = 16
    retention_ticks: int = 8
    max_parent_count: int = 4
    probe_input_port: int = 8
    counter_cue_lag: int = 4
    direct_recall_node: int = 9
    direct_recall_token_port: int = 30
    direct_recall_gate: float = 0.25
    graph_recall_node: int = 8
    graph_recall_token_port: int = 31
    graph_recall_gate: float = 1.0
    graph_integrator_node: int = 10
    graph_edge_index: int = 1
    graph_edge_gate: float = 1.0
    graph_edge_bandwidth: float = 8.0
    graph_output_token_port: int = 31
    backend: str = "auto"

    def validate(self) -> None:
        if len(self.seeds) < 3 or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("T5 requires at least three unique seeds")
        if any(int(seed) < 0 for seed in self.seeds):
            raise ValueError("T5 seeds must be non-negative")
        if self.source_ticks != 2 or self.audit_ticks != 10:
            raise ValueError("T5 source/audit ticks are frozen at 2/10")
        if self.bootstrap_subjects != 16:
            raise ValueError("T5 bootstrap_subjects is frozen at 16")
        if self.capacity_per_subject != 16 or self.retention_ticks != 8:
            raise ValueError("T5 arena capacity/retention are frozen at 16/8")
        if self.max_parent_count != 4:
            raise ValueError("T5 max_parent_count is frozen at 4")
        if self.probe_input_port != 8 or self.counter_cue_lag != 4:
            raise ValueError("T5 controlled probe is frozen at input 8 / counter lag 4")
        if (self.direct_recall_node, self.direct_recall_token_port, float(self.direct_recall_gate)) != (9, 30, 0.25):
            raise ValueError("T5 direct baseline is frozen at node 9 / port 30 / gate 0.25")
        if (self.graph_recall_node, self.graph_recall_token_port, float(self.graph_recall_gate)) != (8, 31, 1.0):
            raise ValueError("T5 graph recall ingress is frozen at node 8 / port 31 / gate 1")
        if (self.graph_integrator_node, self.graph_edge_index, float(self.graph_edge_gate)) != (10, 1, 1.0):
            raise ValueError("T5 graph integrator/edge contract changed")
        if float(self.graph_edge_bandwidth) != 8.0 or self.graph_output_token_port != 31:
            raise ValueError("T5 graph bandwidth/output port contract changed")
        if self.backend not in {"cpu", "auto"}:
            raise ValueError("T5 supports CPU or auto")


def _configure_graph_path(
    simulation: Simulation,
    *,
    topology: str,
    recall_enabled: bool,
    parameters: ThoughtEventT5Parameters,
) -> dict[str, Any]:
    runtime = simulation.subject_vm
    storage = runtime.storage
    if storage is None:
        raise ValueError("T5 requires Subject VM storage")
    if storage.node_capacity < 11 or storage.edge_capacity < 2:
        raise ValueError("T5 graph transformation requires 11 nodes and two edges")
    rows = _selected_rows(
        simulation,
        tuple(int(v) for v in simulation.checkpoint_lineage[-1]["primed_subject_ids"]),
    )

    if topology == "direct":
        return {
            "topology": topology,
            "recall_node": parameters.direct_recall_node,
            "recall_token_port": parameters.direct_recall_token_port,
            "recall_gate": parameters.direct_recall_gate,
            "graph_edge_enabled": False,
            "graph_output_token_port": 30,
        }

    if topology not in {"graph", "graph-shuffle"}:
        raise ValueError("unsupported T5 topology")

    recall_node = parameters.graph_recall_node
    cue_node = 9
    integrator = parameters.graph_integrator_node
    edge = parameters.graph_edge_index

    # Coordinate 31 is owned by the T5 integrator in graph arms.  The legacy
    # bootstrap uses that coordinate on node 1, so remove that readout only for
    # this fixed experiment topology before installing the new path.
    for row in rows.tolist():
        conflicts = np.flatnonzero(storage.node_trace_port[row] == 31)
        storage.node_trace_port[row, conflicts] = np.int16(-1)
        storage.node_trace_gate[row, conflicts] = np.float32(0.0)

    # Node 8 becomes a recall-only nonlinear transform.
    storage.node_expressed[rows, recall_node] = True
    storage.node_operator_id[rows, recall_node] = np.uint16(OP_TANH)
    storage.node_activation_phase[rows, recall_node] = np.uint16(0)
    storage.node_input_port[rows, recall_node] = np.int16(-1)
    storage.node_input_gate[rows, recall_node] = np.float32(0.0)
    storage.node_bias[rows, recall_node] = np.float32(0.0)
    storage.node_output_port[rows, recall_node] = np.int16(-1)
    storage.node_output_gate[rows, recall_node] = np.float32(0.0)
    storage.node_trace_port[rows, recall_node] = np.int16(-1)
    storage.node_trace_gate[rows, recall_node] = np.float32(0.0)
    storage.node_recall_port[rows, recall_node] = np.int16(
        parameters.graph_recall_token_port if recall_enabled else -1
    )
    storage.node_recall_gate[rows, recall_node] = np.float32(
        parameters.graph_recall_gate if recall_enabled else 0.0
    )

    # Node 9 keeps an independent current-cue trace at coordinate 30.  The
    # rotated-content control therefore supplies a one-coordinate-shifted cue,
    # not the coordinate-31 recursive state.
    storage.node_operator_id[rows, cue_node] = np.uint16(OP_TANH)
    storage.node_activation_phase[rows, cue_node] = np.uint16(1)
    storage.node_input_port[rows, cue_node] = np.int16(parameters.probe_input_port)
    storage.node_input_gate[rows, cue_node] = np.float32(1.0)
    storage.node_bias[rows, cue_node] = np.float32(0.0)
    storage.node_output_port[rows, cue_node] = np.int16(-1)
    storage.node_output_gate[rows, cue_node] = np.float32(0.0)
    storage.node_trace_port[rows, cue_node] = np.int16(30)
    storage.node_trace_gate[rows, cue_node] = np.float32(1.0)
    storage.node_recall_port[rows, cue_node] = np.int16(-1)
    storage.node_recall_gate[rows, cue_node] = np.float32(0.0)

    # Node 10 integrates current cue with the graph-routed recall contribution.
    storage.node_expressed[rows, integrator] = True
    storage.node_operator_id[rows, integrator] = np.uint16(OP_TANH)
    storage.node_activation_phase[rows, integrator] = np.uint16(1)
    storage.node_input_port[rows, integrator] = np.int16(parameters.probe_input_port)
    storage.node_input_gate[rows, integrator] = np.float32(1.0)
    storage.node_bias[rows, integrator] = np.float32(0.0)
    storage.node_output_port[rows, integrator] = np.int16(-1)
    storage.node_output_gate[rows, integrator] = np.float32(0.0)
    storage.node_trace_port[rows, integrator] = np.int16(parameters.graph_output_token_port)
    storage.node_trace_gate[rows, integrator] = np.float32(1.0)
    storage.node_recall_port[rows, integrator] = np.int16(-1)
    storage.node_recall_gate[rows, integrator] = np.float32(0.0)

    storage.edge_expressed[rows, edge] = True
    storage.edge_source[rows, edge] = np.int32(recall_node)
    storage.edge_target[rows, edge] = np.int32(
        integrator if topology == "graph" else cue_node
    )
    storage.edge_forward_gate[rows, edge] = np.float32(parameters.graph_edge_gate)
    storage.edge_delay[rows, edge] = np.uint16(0)
    storage.edge_bandwidth[rows, edge] = np.float32(parameters.graph_edge_bandwidth)
    storage.edge_phase_mask[rows, edge] = np.uint8(ACTIVATION_PHASE_MASK)

    storage.validate_internal()
    runtime.validate_owners(
        simulation.entities.alive,
        simulation.entities.entity_id,
        simulation.entities.primary_subject_id,
    )
    record = {
        "schema": "se-subject-vm-thought-event-t5-graph-bootstrap-v1",
        "topology": topology,
        "recall_node": recall_node,
        "recall_operator": "tanh",
        "recall_token_port": parameters.graph_recall_token_port,
        "recall_gate": parameters.graph_recall_gate if recall_enabled else 0.0,
        "edge_index": edge,
        "edge_source": recall_node,
        "edge_target": integrator if topology == "graph" else cue_node,
        "edge_gate": parameters.graph_edge_gate,
        "edge_bandwidth": parameters.graph_edge_bandwidth,
        "integrator_node": integrator,
        "integrator_operator": "tanh",
        "current_input_port": parameters.probe_input_port,
        "output_token_port": parameters.graph_output_token_port,
        "action_output_owned": False,
        "evolved_topology": False,
    }
    record["profile_sha256"] = _canonical_sha256(record)
    simulation.checkpoint_lineage.append(record)
    return record


def _extract_tick(
    simulation: Simulation,
    *,
    event_tick: int,
    audit_start_tick: int,
    subject_ids: tuple[int, ...],
    cue_by_subject: dict[int, float],
    parameters: ThoughtEventT5Parameters,
) -> dict[str, np.ndarray]:
    arena = simulation.subject_vm.thought_event_arena
    trace = simulation.subject_vm.trace_storage
    storage = simulation.subject_vm.storage
    if arena is None or trace is None or storage is None:
        raise ValueError("T5 requires arena, trace and graph storage")
    rows = _selected_rows(simulation, subject_ids)
    mask = arena.event_valid[rows] & (arena.event_tick[rows] == int(event_tick))
    local_rows, slots = np.nonzero(mask)
    if slots.size != len(subject_ids):
        raise ValueError("T5 did not emit one event per selected subject")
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
        raise ValueError("T5 ThoughtEvent/trace identity mismatch")

    count = slots.size
    parent_event_id = np.zeros(count, dtype=np.uint64)
    parent_tick = np.full(count, -1, dtype=np.int64)
    parent_token = np.zeros((count, arena.token_width), dtype=np.float32)
    for index, (row, slot) in enumerate(zip(event_rows.tolist(), slots.tolist(), strict=True)):
        parent_count = int(arena.parent_count[row, slot])
        if parent_count not in {0, 1}:
            raise ValueError("T5 supports one-parent chains only")
        if parent_count == 1:
            parent_id = int(arena.parent_event_id[row, slot, 0])
            pslot = _event_slot(arena, row, parent_id)
            parent_event_id[index] = np.uint64(parent_id)
            parent_tick[index] = arena.event_tick[row, pslot]
            parent_token[index] = arena.token[row, pslot]

    subjects = arena.subject_id[event_rows, slots].astype(np.uint64)
    lag = int(event_tick) - int(audit_start_tick)
    base_cue = np.asarray([cue_by_subject[int(v)] for v in subjects.tolist()], dtype=np.float32)
    current_cue = np.asarray(
        [_cue_for_lag(float(value), lag, parameters.counter_cue_lag) for value in base_cue],
        dtype=np.float32,
    )
    return {
        "event_id": arena.event_id[event_rows, slots].copy(),
        "entity_id": arena.entity_id[event_rows, slots].copy(),
        "subject_id": subjects,
        "tick": np.full(count, int(event_tick), dtype=np.int64),
        "lag": np.full(count, lag, dtype=np.int64),
        "base_cue": base_cue,
        "current_cue": current_cue,
        "token": arena.token[event_rows, slots].copy(),
        "parent_count": arena.parent_count[event_rows, slots].copy(),
        "parent_event_id": parent_event_id,
        "parent_tick": parent_tick,
        "parent_token": parent_token,
        "node8_value": storage.node_state[event_rows, 8, 0].copy(),
        "node9_value": storage.node_state[event_rows, 9, 0].copy(),
        "node10_value": storage.node_state[event_rows, 10, 0].copy(),
        "action_id": trace.action_id[trace_rows, t_slots].copy(),
        "sampled_probability": trace.sampled_probability[trace_rows, t_slots].copy(),
        "action_potentials": trace.action_potentials[trace_rows, t_slots].copy(),
    }


def _run_arm(
    *,
    base_cfg: Any,
    seed: int,
    arm: str,
    topology: str,
    content_mode: str | None,
    root: Path,
    parameters: ThoughtEventT5Parameters,
) -> dict[str, Any]:
    cfg = _run_config(copy.deepcopy(base_cfg), seed=seed, parameters=parameters, content_mode=content_mode)
    arm_root = root / arm / f"seed_{seed}"
    simulation = Simulation(cfg, arm_root / "run", backend=parameters.backend)
    for _ in range(parameters.source_ticks):
        simulation.step()
    arena = simulation.subject_vm.thought_event_arena
    if arena is None or np.any(arena.event_valid):
        raise ValueError("T5 arena must be empty before bootstrap")
    recall_enabled = content_mode is not None
    if topology == "direct":
        lineage = prime_fixed_bootstrap_graph(
            simulation,
            bootstrap_subjects=parameters.bootstrap_subjects,
            target_family="edge_forward_gate",
            edge_carrier_enabled=True,
            readout_input_port=11,
            second_readout_input_port=parameters.probe_input_port,
            recall_ingress_node=parameters.direct_recall_node,
            recall_token_port=parameters.direct_recall_token_port,
            recall_gate=parameters.direct_recall_gate,
        )
    else:
        lineage = prime_fixed_bootstrap_graph(
            simulation,
            bootstrap_subjects=parameters.bootstrap_subjects,
            target_family="edge_forward_gate",
            edge_carrier_enabled=True,
            readout_input_port=11,
            second_readout_input_port=parameters.probe_input_port,
        )
    graph_profile = _configure_graph_path(
        simulation,
        topology=topology,
        recall_enabled=recall_enabled,
        parameters=parameters,
    )
    subject_ids = tuple(int(value) for value in lineage["primed_subject_ids"])
    cue_by_subject = _balanced_cues(subject_ids)
    audit_start_tick = int(simulation.tick)
    records: list[dict[str, np.ndarray]] = []
    lifecycle: list[dict[str, Any]] = []
    for _ in range(parameters.audit_ticks):
        event_tick = int(simulation.tick)
        _step_with_controlled_cue(
            simulation,
            subject_ids=subject_ids,
            cue_by_subject=cue_by_subject,
            audit_start_tick=audit_start_tick,
            parameters=parameters,
        )
        record = _extract_tick(
            simulation,
            event_tick=event_tick,
            audit_start_tick=audit_start_tick,
            subject_ids=subject_ids,
            cue_by_subject=cue_by_subject,
            parameters=parameters,
        )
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
        "schema": THOUGHT_EVENT_T5_RECORD_SCHEMA,
        "project_version": __version__,
        "arm": arm,
        "topology": topology,
        "content_mode": content_mode,
        "seed": int(seed),
        "config_sha256": config_sha256(cfg),
        "bootstrap_subject_ids": list(subject_ids),
        "bootstrap_lineage": lineage,
        "graph_profile": graph_profile,
        "cue_by_subject": {str(k): v for k, v in cue_by_subject.items()},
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
    semantic_fields = (
        "event_id", "entity_id", "subject_id", "tick", "lag", "base_cue",
        "current_cue", "action_id", "sampled_probability", "action_potentials",
    )
    identity: dict[str, dict[str, bool]] = {}
    for arm, value in arrays.items():
        identity[arm] = {
            field: bool(np.array_equal(reference[field], value[field]))
            for field in semantic_fields
        }
        if not all(identity[arm].values()):
            raise ValueError("T5 arm changed event/action/probe semantics")
    zero = arrays["graph-zero-content-equal-cost-control"]
    if not np.array_equal(reference["token"], zero["token"]):
        raise ValueError("T5 zero-content graph control changed token")
    return {
        "seed": int(seed),
        "semantic_identity": identity,
        "zero_content_token_identity": True,
    }


def run_thought_event_t5_study(
    config_path: str | Path,
    *,
    output_dir: str | Path,
    parameters: ThoughtEventT5Parameters,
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
            topology=spec[0],
            content_mode=spec[1],
            root=root,
            parameters=parameters,
        )
        for arm, spec in _ARM_SPECS.items()
        for seed in parameters.seeds
    ]
    report: dict[str, Any] = {
        "schema": THOUGHT_EVENT_T5_STUDY_SCHEMA,
        "project_version": __version__,
        "config": config_source.name,
        "config_file_sha256": _sha256_file(config_source),
        "parameters": asdict(parameters),
        "arms": {
            arm: {
                "topology": topology,
                "content_mode": content_mode,
                "recall_enabled": content_mode is not None,
            }
            for arm, (topology, content_mode) in _ARM_SPECS.items()
        },
        "seed_records": records,
        "cross_arm_identity": [_compare_arms(root, int(seed)) for seed in parameters.seeds],
        "controlled_probe": {
            "input_port": parameters.probe_input_port,
            "pulse_lag": 0,
            "counter_cue_lag": parameters.counter_cue_lag,
            "balanced_bipolar_cue": True,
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
    parser.add_argument("--seeds", default="12801,12802,12803,12804,12805,12806,12807,12808,12809")
    parser.add_argument("--source-ticks", type=int, default=2)
    parser.add_argument("--audit-ticks", type=int, default=10)
    parser.add_argument("--bootstrap-subjects", type=int, default=16)
    parser.add_argument("--backend", choices=("cpu", "auto"), default="auto")
    parser.add_argument("--output", required=True)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    report = run_thought_event_t5_study(
        args.config,
        output_dir=args.output,
        overwrite=args.overwrite,
        parameters=ThoughtEventT5Parameters(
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
