"""Controlled prerequisite for chain-mediated Subject VM action routing.

This is not the long-horizon effectiveness experiment.  It establishes the
causal bridge that experiment needs: a retained ThoughtEvent is recalled through
an ordinary graph path, reaches action-output ports, and changes the real
categorical policy distribution.  Five arms separate content, continuity and
cost:

* intact-chain;
* cut-chain (ThoughtEvent exists, recall disabled);
* shuffled-chain-equal-cost;
* zero-content-equal-cost;
* no-thought-no-cost.

The probe has no reward and no environmental outcome interpretation.  It uses a
single root event followed by one decision activation so action divergence
cannot feed back into later observations.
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
from ..information import InformationObservation
from ..policy import Action, ParametricPolicy
from ..subject_vm import (
    OP_LINEAR,
    OP_TANH,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
    SubjectVMRuntime,
    SubjectVMThoughtEventAppendBatch,
    SubjectVMThoughtEventConfig,
    SubjectVMThoughtEventRecallConfig,
)
from ..subject_vm.storage import ACTIVATION_PHASE_MASK
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json

SCHEMA = "se-subject-vm-thought-chain-action-prerequisite-study-v1"
RECORD_SCHEMA = "se-subject-vm-thought-chain-action-prerequisite-seed-record-v1"
ARMS = (
    "intact-chain",
    "cut-chain",
    "shuffled-chain-equal-cost",
    "zero-content-equal-cost",
    "no-thought-no-cost",
)


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = (14101, 14102, 14103, 14104, 14105, 14106)
    subjects: int = 16
    token_width: int = 32
    recall_port: int = 27
    output_gate: float = 8.0
    temperature: float = 0.8

    def validate(self) -> None:
        if len(self.seeds) != 6 or len(set(self.seeds)) != 6:
            raise ValueError("thought-chain action prerequisite requires six unique seeds")
        if self.subjects != 16 or self.token_width != 32 or self.recall_port != 27:
            raise ValueError("thought-chain action prerequisite panel changed")
        if float(self.output_gate) != 8.0 or float(self.temperature) != 0.8:
            raise ValueError("thought-chain action prerequisite output contract changed")


def _thought_event(enabled: bool, content_mode: str | None) -> SubjectVMThoughtEventConfig:
    if not enabled:
        return SubjectVMThoughtEventConfig()
    recall = SubjectVMThoughtEventRecallConfig()
    if content_mode is not None:
        recall = SubjectVMThoughtEventRecallConfig(
            schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_SCHEMA,
            enabled=True,
            content_mode=content_mode,
            min_age_ticks=1,
            max_ingress_paths=1,
            search_per_slot_cost_units=1,
            read_base_cost_units=1,
            read_per_coordinate_cost_units=1,
            ingress_per_path_cost_units=1,
        )
    return SubjectVMThoughtEventConfig(
        schema=SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
        enabled=True,
        capacity_per_subject=16,
        max_parent_count=4,
        retention_ticks=8,
        emission_base_cost_units=1,
        emission_per_coordinate_cost_units=1,
        parent_link_cost_units=1,
        retention_per_event_tick_cost_units=1,
        recall=recall,
    )


def _arm_subject_vm(base: Any, arm: str) -> Any:
    if arm == "intact-chain":
        thought = _thought_event(True, "identity")
    elif arm == "cut-chain":
        # Keep ordinary identity recall enabled.  P2/P3 apply the declared
        # intervention by closing the recall ingress gate at exactly cut_tick;
        # disabling recall here would turn the arm into a whole-run no-recall
        # control and make the mid-chain cut label scientifically false.
        thought = _thought_event(True, "identity")
    elif arm == "shuffled-chain-equal-cost":
        thought = _thought_event(True, "deterministic-cross-subject-shuffle-control")
    elif arm == "zero-content-equal-cost":
        thought = _thought_event(True, "zero-content-control")
    elif arm == "no-thought-no-cost":
        thought = _thought_event(False, None)
    else:
        raise ValueError(f"unsupported arm: {arm}")
    return replace(base.subject_vm, thought_event=thought, live_write=replace(base.subject_vm.live_write, enabled=False))


def _configure_graph(runtime: SubjectVMRuntime, p: Parameters) -> None:
    storage = runtime.storage
    if storage is None or storage.node_capacity < 11 or storage.edge_capacity < 3:
        raise ValueError("thought-chain action prerequisite lacks graph capacity")
    rows = np.arange(p.subjects, dtype=np.int32)
    for node, phase, operator in ((8, 0, OP_LINEAR), (9, 1, OP_TANH), (10, 2, OP_LINEAR)):
        storage.node_expressed[rows, node] = True
        storage.node_operator_id[rows, node] = np.uint16(operator)
        storage.node_activation_phase[rows, node] = np.uint16(phase)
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


def _cue_assignment(event_ids: np.ndarray, tick: int) -> np.ndarray:
    keys = event_ids.astype(np.uint64, copy=True)
    with np.errstate(over="ignore"):
        keys ^= np.uint64(tick) * np.uint64(0x9E3779B97F4A7C15)
        keys ^= keys >> np.uint64(30)
        keys *= np.uint64(0xBF58476D1CE4E5B9)
        keys ^= keys >> np.uint64(27)
    order = np.argsort(keys, kind="stable")
    cues = np.zeros(event_ids.size, dtype=np.float32)
    cues[order] = np.asarray([(-1.0 if i % 2 == 0 else 1.0) for i in range(event_ids.size)], dtype=np.float32)
    return cues


def _append_root(runtime: SubjectVMRuntime, entity_ids: np.ndarray, subject_ids: np.ndarray, seed: int, p: Parameters) -> tuple[np.ndarray, np.ndarray]:
    arena = runtime.thought_event_arena
    if arena is None:
        return np.zeros(p.subjects, dtype=np.uint64), np.zeros(p.subjects, dtype=np.float32)
    rows = np.arange(p.subjects, dtype=np.int32)
    event_ids = (np.uint64(seed) * np.uint64(1_000_000) + np.arange(1, p.subjects + 1, dtype=np.uint64))
    cues = _cue_assignment(event_ids, 1)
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


def _empty_information(n: int) -> InformationObservation:
    return InformationObservation(
        signals=np.zeros((n, 3), dtype=np.float32),
        signal_mask=np.zeros((n, 3), dtype=bool),
        signal_age=np.zeros((n, 3), dtype=np.int32),
        messages=np.zeros((n, 0, 3), dtype=np.float32),
        message_mask=np.zeros((n, 0), dtype=bool),
        message_age=np.zeros((n, 0), dtype=np.int32),
        message_confidence=np.zeros((n, 0), dtype=np.float32),
        message_source_id=np.zeros((n, 0), dtype=np.uint64),
        message_corruption=np.zeros((n, 0), dtype=np.float32),
        partner_energy=np.zeros((n, 0), dtype=np.float32),
        partner_group_match=np.zeros((n, 0), dtype=bool),
        partner_mask=np.zeros((n, 0), dtype=bool),
        uncertainty=np.zeros((n, 3), dtype=np.float32),
    )


def _run_arm(base: Any, seed: int, arm: str, p: Parameters) -> dict[str, Any]:
    svm = _arm_subject_vm(base, arm)
    cfg = replace(base, run=replace(base.run, seed=seed), policy=replace(base.policy, temperature=p.temperature), subject_vm=svm)
    rows = np.arange(p.subjects, dtype=np.int32)
    entity_ids = np.arange(seed * 10_000 + 1, seed * 10_000 + 1 + p.subjects, dtype=np.uint64)
    subject_ids = np.arange(seed * 100_000 + 1, seed * 100_000 + 1 + p.subjects, dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(svm, entity_capacity=p.subjects, active_rows=rows, entity_ids=entity_ids, subject_ids=subject_ids)
    _configure_graph(runtime, p)
    event_ids, cues = _append_root(runtime, entity_ids, subject_ids, seed, p)
    result = runtime.activate(
        rows=rows,
        input_values=np.zeros((p.subjects, 16), dtype=np.float32),
        tick=1,
        output_width=len(Action),
        contribution_trace_rows=rows,
    )
    potentials = result.action_potentials.copy()
    policy = ParametricPolicy(cfg)
    genome_width = ParametricPolicy.genome_size_for_config(cfg)
    genotype = np.zeros((p.subjects, genome_width), dtype=np.float32)
    energy = np.ones(p.subjects, dtype=np.float32)
    decision = policy.decide(
        active=rows,
        stable_ids=entity_ids,
        energy=energy,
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
        tick=1,
        subject_vm_potentials=potentials,
        position_x=np.zeros(p.subjects, dtype=np.float32),
        position_y=np.zeros(p.subjects, dtype=np.float32),
        capture_categorical_sampling_trace=True,
    )
    trace_records = () if result.contribution_trace is None else result.contribution_trace.records
    recalled_ids = [int(record["recalled_event_id"]) for record in trace_records]
    recall_modes = [record["recall_content_mode"] for record in trace_records]
    resource_probability = np.exp(decision.logits[:, int(Action.MOVE_RESOURCE)] / p.temperature)
    social_probability = np.exp(decision.logits[:, int(Action.MOVE_SOCIAL)] / p.temperature)
    preference = resource_probability / np.maximum(resource_probability + social_probability, 1e-12)
    expected_resource = cues > 0.0
    selected_resource = decision.action == int(Action.MOVE_RESOURCE)
    selected_social = decision.action == int(Action.MOVE_SOCIAL)
    cue_consistent = np.where(expected_resource, selected_resource, selected_social)
    return {
        "schema": RECORD_SCHEMA,
        "seed": seed,
        "arm": arm,
        "content_mode": None if not recall_modes else recall_modes[0],
        "root_event_ids": event_ids.astype(int).tolist(),
        "root_cues": cues.astype(float).tolist(),
        "recalled_event_ids": recalled_ids,
        "action_potentials": potentials.astype(float).tolist(),
        "policy_logits": decision.logits.astype(float).tolist(),
        "sampled_actions": decision.action.astype(int).tolist(),
        "sampled_probabilities": decision.probability.astype(float).tolist(),
        "resource_vs_social_preference": preference.astype(float).tolist(),
        "cue_consistent_action_count": int(np.count_nonzero(cue_consistent)),
        "thought_event_accounting": asdict(runtime.thought_event_accounting),
        "recall_accounting": asdict(runtime.thought_event_recall_accounting),
    }


def run(config: str | Path, output: str | Path, *, parameters: Parameters = Parameters(), overwrite: bool = False) -> dict[str, Any]:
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
    records = [_run_arm(base, seed, arm, parameters) for seed in parameters.seeds for arm in ARMS]
    report = {
        "schema": SCHEMA,
        "project_version": __version__,
        "config": config_path.name,
        "config_file_sha256": _sha256_file(config_path),
        "parameters": asdict(parameters),
        "arms": list(ARMS),
        "records": records,
        "single_root_then_single_decision": True,
        "environment_outcome_interpretation": False,
        "reward_or_value_added": False,
        "communication_enabled": False,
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
