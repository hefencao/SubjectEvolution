"""P2 multi-step delayed ThoughtEvent-chain to real-policy prerequisite.

This controlled study starts from one balanced cue event, then removes all
current input for 4, 6 or 8 hidden ticks.  Each hidden activation can only
propagate content by recalling the latest prior ThoughtEvent and emitting a new
ThoughtEvent through an ordinary Subject Graph path.  Node state is explicitly
cleared before every activation and ordinary policy memory is always zero.

Five arms are retained from the long-horizon design:

* intact-chain;
* cut-chain (one mid-chain ingress cut);
* shuffled-chain-equal-cost;
* zero-content-equal-cost;
* no-thought-no-cost.

The study has no environment outcome, reward, value or communication claim.
It qualifies only the multi-step action-mediation prerequisite for a later
long-horizon experiment.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, replace
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..cfg import load_config
from ..policy import Action, ParametricPolicy
from ..subject_vm import OP_LINEAR, SubjectVMObjectiveEventBatch, SubjectVMRuntime
from ..subject_vm.storage import ACTIVATION_PHASE_MASK
from ..subject_vm.trace import OBJECTIVE_EVENT_DELTA_NAMES
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_chain_action_prerequisite import (
    ARMS,
    _arm_subject_vm,
    _cue_assignment,
    _empty_information,
)

SCHEMA = "se-subject-vm-thought-chain-delayed-action-prerequisite-study-v1"
RECORD_SCHEMA = "se-subject-vm-thought-chain-delayed-action-prerequisite-record-v1"


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = (14101, 14102, 14103, 14104, 14105, 14106)
    subjects: int = 16
    hidden_ticks: tuple[int, ...] = (4, 6, 8)
    token_width: int = 32
    recall_port: int = 27
    output_gate: float = 8.0
    temperature: float = 0.8

    def validate(self) -> None:
        if self.seeds != (14101, 14102, 14103, 14104, 14105, 14106):
            raise ValueError("P2 requires the frozen six-seed panel")
        if self.subjects != 16 or self.hidden_ticks != (4, 6, 8):
            raise ValueError("P2 subject/delay panel changed")
        if self.token_width != 32 or self.recall_port != 27:
            raise ValueError("P2 token/recall contract changed")
        if self.output_gate != 8.0 or self.temperature != 0.8:
            raise ValueError("P2 policy-output contract changed")


def _configure_graph(runtime: SubjectVMRuntime, p: Parameters) -> None:
    storage = runtime.storage
    if storage is None or storage.node_capacity < 11 or storage.edge_capacity < 3:
        raise ValueError("P2 requires eleven graph nodes and three edges")
    rows = np.arange(p.subjects, dtype=np.int32)
    # Node 8 ingests recalled coordinate 27. Node 9 emits the next generation
    # on coordinate 27 and biases MOVE_RESOURCE. Node 10 supplies the opposite
    # MOVE_SOCIAL potential. All are non-retained operators.
    for node, phase in ((8, 0), (9, 1), (10, 2)):
        storage.node_expressed[rows, node] = True
        storage.node_operator_id[rows, node] = np.uint16(OP_LINEAR)
        storage.node_activation_phase[rows, node] = np.uint16(phase)
        storage.node_retention[rows, node] = np.float32(0.0)
        storage.node_input_port[rows, node] = np.int16(-1)
        storage.node_input_gate[rows, node] = np.float32(0.0)
        storage.node_bias[rows, node] = np.float32(0.0)
        storage.node_trace_port[rows, node] = np.int16(p.recall_port if node == 9 else -1)
        storage.node_trace_gate[rows, node] = np.float32(1.0 if node == 9 else 0.0)
        storage.node_recall_port[rows, node] = np.int16(-1)
        storage.node_recall_gate[rows, node] = np.float32(0.0)
        storage.node_output_port[rows, node] = np.int16(-1)
        storage.node_output_gate[rows, node] = np.float32(0.0)
    if runtime.cfg.thought_event_recall_enabled:
        storage.node_recall_port[rows, 8] = np.int16(p.recall_port)
        storage.node_recall_gate[rows, 8] = np.float32(1.0)
    storage.node_output_port[rows, 9] = np.int16(int(Action.MOVE_RESOURCE))
    storage.node_output_gate[rows, 9] = np.float32(p.output_gate)
    storage.node_output_port[rows, 10] = np.int16(int(Action.MOVE_SOCIAL))
    storage.node_output_gate[rows, 10] = np.float32(p.output_gate)
    for edge, source, target, gate in ((1, 8, 9, 1.0), (2, 9, 10, -1.0)):
        storage.edge_expressed[rows, edge] = True
        storage.edge_source[rows, edge] = np.int32(source)
        storage.edge_target[rows, edge] = np.int32(target)
        storage.edge_forward_gate[rows, edge] = np.float32(gate)
        storage.edge_delay[rows, edge] = np.uint16(0)
        storage.edge_bandwidth[rows, edge] = np.float32(8.0)
        storage.edge_phase_mask[rows, edge] = np.uint8(ACTIVATION_PHASE_MASK)
    storage.validate_internal()


def _root_event_ids(seed: int, subjects: int) -> np.ndarray:
    return np.uint64(seed) * np.uint64(1_000_000) + np.arange(1, subjects + 1, dtype=np.uint64)


def _event_ids(seed: int, tick: int, subjects: int) -> np.ndarray:
    return (
        np.uint64(seed) * np.uint64(1_000_000_000)
        + np.uint64(tick) * np.uint64(10_000)
        + np.arange(1, subjects + 1, dtype=np.uint64)
    )


def _objective_batch(
    runtime: SubjectVMRuntime,
    *,
    tick: int,
    event_ids: np.ndarray,
    action_ids: np.ndarray,
    sampled_probability: np.ndarray,
) -> SubjectVMObjectiveEventBatch:
    if runtime.storage is None:
        raise ValueError("P2 requires graph storage")
    rows = np.arange(event_ids.size, dtype=np.int32)
    return SubjectVMObjectiveEventBatch(
        tick=int(tick),
        rows=rows,
        event_ids=np.asarray(event_ids, dtype=np.uint64),
        entity_ids=runtime.storage.owner_entity_id[rows].copy(),
        subject_ids=runtime.storage.owner_subject_id[rows].copy(),
        action_ids=np.asarray(action_ids, dtype=np.int16),
        target_subject_ids=np.zeros(rows.size, dtype=np.uint64),
        success=np.ones(rows.size, dtype=bool),
        failure_reason=np.zeros(rows.size, dtype=np.uint8),
        sampled_probability=np.asarray(sampled_probability, dtype=np.float32),
        objective_delta=np.zeros((rows.size, len(OBJECTIVE_EVENT_DELTA_NAMES)), dtype=np.float32),
        resolution_resource_delta=np.zeros((rows.size, 4), dtype=np.float32),
        resolution_internal_resource_delta=np.zeros((rows.size, 4), dtype=np.float32),
        resolution_energy_cost=np.zeros(rows.size, dtype=np.float32),
    )


def _append_root(
    runtime: SubjectVMRuntime,
    *,
    seed: int,
    entity_ids: np.ndarray,
    subject_ids: np.ndarray,
    p: Parameters,
) -> tuple[np.ndarray, np.ndarray]:
    arena = runtime.thought_event_arena
    event_ids = _root_event_ids(seed, p.subjects)
    cues = _cue_assignment(event_ids, 1)
    if arena is None:
        return event_ids, cues
    from ..subject_vm import SubjectVMThoughtEventAppendBatch

    rows = np.arange(p.subjects, dtype=np.int32)
    tokens = np.zeros((p.subjects, p.token_width), dtype=np.float32)
    tokens[:, p.recall_port] = cues
    arena.append(
        SubjectVMThoughtEventAppendBatch(
            tick=0,
            rows=rows,
            event_ids=event_ids,
            entity_ids=entity_ids,
            subject_ids=subject_ids,
            emitted=np.ones(p.subjects, dtype=bool),
            tokens=tokens,
            parent_count=np.zeros(p.subjects, dtype=np.uint8),
            parent_event_ids=np.zeros((p.subjects, runtime.cfg.thought_event.max_parent_count), dtype=np.uint64),
            parent_weights=np.zeros((p.subjects, runtime.cfg.thought_event.max_parent_count), dtype=np.float32),
        ),
        owner_entity_ids=entity_ids,
        owner_subject_ids=subject_ids,
        accounting=runtime.thought_event_accounting,
    )
    return event_ids, cues


def _latest_events(runtime: SubjectVMRuntime, p: Parameters) -> dict[str, Any]:
    arena = runtime.thought_event_arena
    if arena is None:
        return {
            "event_ids": [],
            "event_ticks": [],
            "tokens": [],
            "parent_count": [],
            "parent_event_ids": [],
        }
    rows = np.arange(p.subjects, dtype=np.int32)
    event_ids: list[int] = []
    event_ticks: list[int] = []
    tokens: list[list[float]] = []
    parent_count: list[int] = []
    parent_event_ids: list[int] = []
    for row in rows.tolist():
        slot = arena.latest_slot(row)
        if slot is None:
            event_ids.append(0); event_ticks.append(-1); tokens.append([0.0] * p.token_width); parent_count.append(0); parent_event_ids.append(0)
            continue
        event_ids.append(int(arena.event_id[row, slot]))
        event_ticks.append(int(arena.event_tick[row, slot]))
        tokens.append([float(v) for v in arena.token[row, slot].tolist()])
        count = int(arena.parent_count[row, slot])
        parent_count.append(count)
        parent_event_ids.append(0 if count == 0 else int(arena.parent_event_id[row, slot, 0]))
    return {
        "event_ids": event_ids,
        "event_ticks": event_ticks,
        "tokens": tokens,
        "parent_count": parent_count,
        "parent_event_ids": parent_event_ids,
    }


def _run_arm(base: Any, *, seed: int, arm: str, hidden_ticks: int, p: Parameters) -> dict[str, Any]:
    svm = _arm_subject_vm(base, arm)
    cfg = replace(
        base,
        run=replace(base.run, seed=seed),
        policy=replace(base.policy, temperature=p.temperature),
        subject_vm=svm,
    )
    rows = np.arange(p.subjects, dtype=np.int32)
    entity_ids = np.arange(seed * 10_000 + 1, seed * 10_000 + 1 + p.subjects, dtype=np.uint64)
    subject_ids = np.arange(seed * 100_000 + 1, seed * 100_000 + 1 + p.subjects, dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        svm,
        entity_capacity=p.subjects,
        active_rows=rows,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    _configure_graph(runtime, p)
    root_event_ids, cues = _append_root(
        runtime,
        seed=seed,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
        p=p,
    )
    cut_tick = hidden_ticks // 2 + 1
    generations: list[dict[str, Any]] = []
    for tick in range(1, hidden_ticks + 1):
        if runtime.storage is not None:
            runtime.storage.node_state[rows, :, :] = np.float32(0.0)
            if arm == "cut-chain" and tick == cut_tick:
                runtime.storage.node_recall_gate[rows, 8] = np.float32(0.0)
            elif runtime.cfg.thought_event_recall_enabled:
                runtime.storage.node_recall_gate[rows, 8] = np.float32(1.0)
        result = runtime.activate(
            rows=rows,
            input_values=np.zeros((p.subjects, 16), dtype=np.float32),
            tick=tick,
            output_width=len(Action),
            contribution_trace_rows=rows,
        )
        ids = _event_ids(seed, tick, p.subjects)
        runtime.commit_objective_events(
            _objective_batch(
                runtime,
                tick=tick,
                event_ids=ids,
                action_ids=np.full(p.subjects, int(Action.REST), dtype=np.int16),
                sampled_probability=np.ones(p.subjects, dtype=np.float32),
            )
        )
        latest = _latest_events(runtime, p)
        latest["tick"] = tick
        latest["recalled_event_ids"] = (
            []
            if result.contribution_trace is None
            else [int(item["recalled_event_id"]) for item in result.contribution_trace.records]
        )
        generations.append(latest)

    decision_tick = hidden_ticks + 1
    if runtime.storage is not None:
        runtime.storage.node_state[rows, :, :] = np.float32(0.0)
        if runtime.cfg.thought_event_recall_enabled:
            runtime.storage.node_recall_gate[rows, 8] = np.float32(1.0)
    final_activation = runtime.activate(
        rows=rows,
        input_values=np.zeros((p.subjects, 16), dtype=np.float32),
        tick=decision_tick,
        output_width=len(Action),
        contribution_trace_rows=rows,
    )
    policy = ParametricPolicy(cfg)
    genotype = np.zeros((p.subjects, ParametricPolicy.genome_size_for_config(cfg)), dtype=np.float32)
    decision = policy.decide(
        active=rows,
        stable_ids=entity_ids,
        energy=np.ones(p.subjects, dtype=np.float32),
        integrity=np.ones(p.subjects, dtype=np.float32),
        fertility=np.zeros(p.subjects, dtype=np.float32),
        genotype=genotype,
        memory=np.zeros((p.subjects, 4), dtype=np.float32),
        local_resources=np.zeros((p.subjects, 4), dtype=np.float32),
        resource_gradient=(np.zeros(p.subjects, dtype=np.float32), np.zeros(p.subjects, dtype=np.float32)),
        danger_gradient=(np.zeros(p.subjects, dtype=np.float32), np.zeros(p.subjects, dtype=np.float32)),
        group_direction=(np.zeros(p.subjects, dtype=np.float32), np.zeros(p.subjects, dtype=np.float32)),
        partners=np.zeros((p.subjects, 0), dtype=np.int32),
        info=_empty_information(p.subjects),
        run_seed=seed,
        tick=decision_tick,
        subject_vm_potentials=final_activation.action_potentials,
        position_x=np.zeros(p.subjects, dtype=np.float32),
        position_y=np.zeros(p.subjects, dtype=np.float32),
        capture_categorical_sampling_trace=True,
    )
    runtime.commit_objective_events(
        _objective_batch(
            runtime,
            tick=decision_tick,
            event_ids=_event_ids(seed, decision_tick, p.subjects),
            action_ids=decision.action,
            sampled_probability=decision.probability,
        )
    )
    resource_weight = np.exp(decision.logits[:, int(Action.MOVE_RESOURCE)] / p.temperature)
    social_weight = np.exp(decision.logits[:, int(Action.MOVE_SOCIAL)] / p.temperature)
    preference = resource_weight / np.maximum(resource_weight + social_weight, 1e-12)
    expected_resource = cues > 0.0
    cue_consistent = np.where(
        expected_resource,
        decision.action == int(Action.MOVE_RESOURCE),
        decision.action == int(Action.MOVE_SOCIAL),
    )
    final_trace = () if final_activation.contribution_trace is None else final_activation.contribution_trace.records
    final_latest = _latest_events(runtime, p)
    return {
        "schema": RECORD_SCHEMA,
        "seed": seed,
        "arm": arm,
        "hidden_ticks": hidden_ticks,
        "decision_tick": decision_tick,
        "cut_tick": cut_tick if arm == "cut-chain" else None,
        "root_event_ids": root_event_ids.astype(int).tolist(),
        "root_cues": cues.astype(float).tolist(),
        "generation_records": generations,
        "final_recalled_event_ids": [int(item["recalled_event_id"]) for item in final_trace],
        "final_latest_events": final_latest,
        "action_potentials": final_activation.action_potentials.astype(float).tolist(),
        "policy_logits": decision.logits.astype(float).tolist(),
        "sampled_actions": decision.action.astype(int).tolist(),
        "sampled_probabilities": decision.probability.astype(float).tolist(),
        "resource_vs_social_preference": preference.astype(float).tolist(),
        "cue_consistent_action_count": int(np.count_nonzero(cue_consistent)),
        "thought_event_accounting": asdict(runtime.thought_event_accounting),
        "recall_accounting": asdict(runtime.thought_event_recall_accounting),
        "current_input_zero_every_activation": True,
        "policy_memory_zero": True,
        "node_state_cleared_before_every_activation": True,
        "non_retained_operators_only": True,
    }


def run(
    config: str | Path,
    output: str | Path,
    *,
    parameters: Parameters = Parameters(),
    overwrite: bool = False,
) -> dict[str, Any]:
    parameters.validate()
    config_path = Path(config).resolve()
    root = Path(output).resolve()
    if root.exists():
        if not overwrite:
            raise FileExistsError(root)
        import shutil
        shutil.rmtree(root)
    root.mkdir(parents=True)
    base = load_config(config_path)
    records = [
        _run_arm(base, seed=seed, arm=arm, hidden_ticks=delay, p=parameters)
        for seed in parameters.seeds
        for delay in parameters.hidden_ticks
        for arm in ARMS
    ]
    report = {
        "schema": SCHEMA,
        "project_version": __version__,
        "config": config_path.name,
        "config_file_sha256": _sha256_file(config_path),
        "parameters": asdict(parameters),
        "arms": list(ARMS),
        "records": records,
        "current_input_removed_for_all_hidden_and_decision_ticks": True,
        "ordinary_policy_memory_zero": True,
        "node_state_cleared_before_every_activation": True,
        "non_retained_graph_operators_only": True,
        "environment_outcome_interpretation": False,
        "reward_or_value_added": False,
        "communication_enabled": False,
        "temporal_contingency_environment_qualified": False,
        "long_horizon_effectiveness_authorized": False,
    }
    report["study_sha256"] = _canonical_sha256(report)
    _write_json(root / "study_report.json", report)
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    result = run(args.config, args.output, overwrite=args.overwrite)
    print(json.dumps({"study_sha256": result["study_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
