"""P3 controlled temporal-contingency environment prerequisite.

The primary panel crosses the five thought-chain arms with matched reactive and
delayed conditions.  A balanced early cue selects the safe terminal in a
symmetric two-corridor environment.  Reactive decisions expose the cue again;
delayed decisions expose no cue after 4, 6 or 8 hidden ticks.  Both terminal
zones contain the same four-resource bundle and only the mirrored hazard field
changes with the latent cue.

This is a short controlled environment qualification, not the 480/1920-tick
ecological effectiveness experiment.  It adds no scalar reward and does not
authorize communication, language, value, fitness or long-horizon claims.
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
from ..env.temporal_contingency import (
    CHOICE_LEFT,
    CHOICE_RIGHT,
    TemporalContingencyConfig,
    build_episode,
    two_cue_composition_episodes,
)
from ..policy import Action, ParametricPolicy
from ..subject_vm import OP_LINEAR, SubjectVMRuntime
from ..subject_vm.storage import ACTIVATION_PHASE_MASK
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_chain_action_prerequisite import ARMS, _arm_subject_vm, _cue_assignment, _empty_information
from .subject_vm_thought_chain_delayed_action_prerequisite import (
    _append_root,
    _event_ids,
    _latest_events,
    _objective_batch,
)

SCHEMA = "se-subject-vm-thought-chain-temporal-contingency-prerequisite-study-v1"
RECORD_SCHEMA = "se-subject-vm-thought-chain-temporal-contingency-record-v1"
CONDITIONS = ("reactive-current-visible", "delayed-single-cue")


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = (14101, 14102, 14103, 14104, 14105, 14106)
    subjects: int = 16
    hidden_ticks: tuple[int, ...] = (4, 6, 8)
    token_width: int = 32
    recall_port: int = 27
    current_input_port: int = 8
    output_gate: float = 8.0
    temperature: float = 0.8

    def validate(self) -> None:
        if self.seeds != (14101, 14102, 14103, 14104, 14105, 14106):
            raise ValueError("P3 requires the frozen six-seed panel")
        if self.subjects != 16 or self.hidden_ticks != (4, 6, 8):
            raise ValueError("P3 subject/delay panel changed")
        if (self.token_width, self.recall_port, self.current_input_port) != (32, 27, 8):
            raise ValueError("P3 input/token contract changed")
        if (self.output_gate, self.temperature) != (8.0, 0.8):
            raise ValueError("P3 policy-output contract changed")


def _configure_graph(runtime: SubjectVMRuntime, p: Parameters) -> None:
    storage = runtime.storage
    if storage is None or storage.node_capacity < 12 or storage.edge_capacity < 4:
        raise ValueError("P3 requires twelve graph nodes and four edges")
    rows = np.arange(p.subjects, dtype=np.int32)
    # recall node 8 and current-observation node 11 converge on integrator 9.
    # Integrator 9 both emits coordinate 27 and biases the right-choice action;
    # node 10 supplies the opposite left-choice action.
    for node, phase in ((8, 0), (11, 0), (9, 1), (10, 2)):
        storage.node_expressed[rows, node] = True
        storage.node_operator_id[rows, node] = np.uint16(OP_LINEAR)
        storage.node_activation_phase[rows, node] = np.uint16(phase)
        storage.node_retention[rows, node] = np.float32(0.0)
        storage.node_input_port[rows, node] = np.int16(p.current_input_port if node == 11 else -1)
        storage.node_input_gate[rows, node] = np.float32(1.0 if node == 11 else 0.0)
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
    # MOVE_RESOURCE is the registered right choice; MOVE_SOCIAL is left.
    storage.node_output_port[rows, 9] = np.int16(int(Action.MOVE_RESOURCE))
    storage.node_output_gate[rows, 9] = np.float32(p.output_gate)
    storage.node_output_port[rows, 10] = np.int16(int(Action.MOVE_SOCIAL))
    storage.node_output_gate[rows, 10] = np.float32(p.output_gate)
    for edge, source, target, gate in (
        (1, 8, 9, 1.0),
        (2, 11, 9, 1.0),
        (3, 9, 10, -1.0),
    ):
        storage.edge_expressed[rows, edge] = True
        storage.edge_source[rows, edge] = np.int32(source)
        storage.edge_target[rows, edge] = np.int32(target)
        storage.edge_forward_gate[rows, edge] = np.float32(gate)
        storage.edge_delay[rows, edge] = np.uint16(0)
        storage.edge_bandwidth[rows, edge] = np.float32(8.0)
        storage.edge_phase_mask[rows, edge] = np.uint8(ACTIVATION_PHASE_MASK)
    storage.validate_internal()


def _run_arm(
    base: Any,
    *,
    seed: int,
    arm: str,
    hidden_ticks: int,
    condition: str,
    p: Parameters,
) -> dict[str, Any]:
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
    root_event_ids, cues = _append_root(runtime, seed=seed, entity_ids=entity_ids, subject_ids=subject_ids, p=p)
    cut_tick = hidden_ticks // 2 + 1
    for tick in range(1, hidden_ticks + 1):
        if runtime.storage is not None:
            runtime.storage.node_state[rows, :, :] = np.float32(0.0)
            if arm == "cut-chain" and tick == cut_tick:
                runtime.storage.node_recall_gate[rows, 8] = np.float32(0.0)
            elif runtime.cfg.thought_event_recall_enabled:
                runtime.storage.node_recall_gate[rows, 8] = np.float32(1.0)
        runtime.activate(
            rows=rows,
            input_values=np.zeros((p.subjects, 16), dtype=np.float32),
            tick=tick,
            output_width=len(Action),
        )
        runtime.commit_objective_events(
            _objective_batch(
                runtime,
                tick=tick,
                event_ids=_event_ids(seed, tick, p.subjects),
                action_ids=np.full(p.subjects, int(Action.REST), dtype=np.int16),
                sampled_probability=np.ones(p.subjects, dtype=np.float32),
            )
        )

    decision_tick = hidden_ticks + 1
    if runtime.storage is not None:
        runtime.storage.node_state[rows, :, :] = np.float32(0.0)
        if runtime.cfg.thought_event_recall_enabled:
            runtime.storage.node_recall_gate[rows, 8] = np.float32(1.0)
        # Reactive is the preregistered no-memory-demand control.  Recall still
        # performs the same selection/read/ingress work, but its decision edge
        # is causally silenced so shuffled history cannot contaminate the
        # directly visible cue.  Delayed keeps the history edge active.
        runtime.storage.edge_forward_gate[rows, 1] = np.float32(
            0.0 if condition == "reactive-current-visible" else 1.0
        )
    inputs = np.zeros((p.subjects, 16), dtype=np.float32)
    if condition == "reactive-current-visible":
        inputs[:, p.current_input_port] = cues
    elif condition != "delayed-single-cue":
        raise ValueError(f"unsupported P3 condition: {condition}")
    activation = runtime.activate(
        rows=rows,
        input_values=inputs,
        tick=decision_tick,
        output_width=len(Action),
        contribution_trace_rows=rows,
    )
    policy = ParametricPolicy(cfg)
    decision = policy.decide(
        active=rows,
        stable_ids=entity_ids,
        energy=np.ones(p.subjects, dtype=np.float32),
        integrity=np.ones(p.subjects, dtype=np.float32),
        fertility=np.zeros(p.subjects, dtype=np.float32),
        genotype=np.zeros((p.subjects, ParametricPolicy.genome_size_for_config(cfg)), dtype=np.float32),
        memory=np.zeros((p.subjects, 4), dtype=np.float32),
        local_resources=np.zeros((p.subjects, 4), dtype=np.float32),
        resource_gradient=(np.zeros(p.subjects, dtype=np.float32), np.zeros(p.subjects, dtype=np.float32)),
        danger_gradient=(np.zeros(p.subjects, dtype=np.float32), np.zeros(p.subjects, dtype=np.float32)),
        group_direction=(np.zeros(p.subjects, dtype=np.float32), np.zeros(p.subjects, dtype=np.float32)),
        partners=np.zeros((p.subjects, 0), dtype=np.int32),
        info=_empty_information(p.subjects),
        run_seed=seed,
        tick=decision_tick,
        subject_vm_potentials=activation.action_potentials,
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

    choices = np.full(p.subjects, -1, dtype=np.int8)
    choices[decision.action == int(Action.MOVE_SOCIAL)] = CHOICE_LEFT
    choices[decision.action == int(Action.MOVE_RESOURCE)] = CHOICE_RIGHT
    consequences = []
    correct = np.zeros(p.subjects, dtype=bool)
    for index, cue in enumerate(cues.tolist()):
        episode = build_episode(
            condition=condition,
            cue_a=-1 if cue < 0 else 1,
            config=TemporalContingencyConfig(hidden_ticks=hidden_ticks),
        )
        choice = int(choices[index])
        if choice in {CHOICE_LEFT, CHOICE_RIGHT}:
            outcome = episode.consequence(choice)
        else:
            outcome = {
                "choice": choice,
                "correct": False,
                "terminal_cell": -1,
                "resource_exposure": [0.0, 0.0, 0.0, 0.0],
                "hazard_exposure": 0.0,
                "integrity_delta": 0.0,
            }
        consequences.append(outcome)
        correct[index] = bool(outcome["correct"])
    final_trace = () if activation.contribution_trace is None else activation.contribution_trace.records
    return {
        "schema": RECORD_SCHEMA,
        "seed": seed,
        "arm": arm,
        "condition": condition,
        "hidden_ticks": hidden_ticks,
        "decision_tick": decision_tick,
        "root_event_ids": root_event_ids.astype(int).tolist(),
        "root_cues": cues.astype(float).tolist(),
        "decision_input_values": inputs[:, p.current_input_port].astype(float).tolist(),
        "final_recalled_event_ids": [int(item["recalled_event_id"]) for item in final_trace],
        "final_latest_events": _latest_events(runtime, p),
        "action_potentials": activation.action_potentials.astype(float).tolist(),
        "policy_logits": decision.logits.astype(float).tolist(),
        "sampled_actions": decision.action.astype(int).tolist(),
        "choices": choices.astype(int).tolist(),
        "correct_choice_count": int(np.count_nonzero(correct)),
        "consequences": consequences,
        "thought_event_accounting": asdict(runtime.thought_event_accounting),
        "recall_accounting": asdict(runtime.thought_event_recall_accounting),
        "ordinary_policy_memory_zero": True,
        "node_state_cleared_before_every_activation": True,
        "non_retained_graph_operators_only": True,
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
    environment_manifests = {
        delay: [
            build_episode(
                condition=condition,
                cue_a=cue,
                config=TemporalContingencyConfig(hidden_ticks=delay),
            ).manifest()
            for cue in (-1, 1)
            for condition in CONDITIONS
        ]
        for delay in parameters.hidden_ticks
    }
    complex_manifests = {
        delay: [episode.manifest() for episode in two_cue_composition_episodes(delay)]
        for delay in parameters.hidden_ticks
    }
    records = [
        _run_arm(base, seed=seed, arm=arm, hidden_ticks=delay, condition=condition, p=parameters)
        for seed in parameters.seeds
        for delay in parameters.hidden_ticks
        for condition in CONDITIONS
        for arm in ARMS
    ]
    report = {
        "schema": SCHEMA,
        "project_version": __version__,
        "config": config_path.name,
        "config_file_sha256": _sha256_file(config_path),
        "parameters": asdict(parameters),
        "arms": list(ARMS),
        "conditions": list(CONDITIONS),
        "records": records,
        "environment_manifests": environment_manifests,
        "two_cue_complexity_manifests": complex_manifests,
        "single_cue_primary_panel": True,
        "two_cue_complexity_executed_with_policy": False,
        "resource_supply_matched": True,
        "hazard_load_matched": True,
        "movement_distance_and_terrain_matched": True,
        "reactive_decision_history_edge_silenced_with_recall_cost_preserved": True,
        "single_resource_feedback_used": False,
        "entity_or_lineage_feedback_used": False,
        "scalar_reward_added": False,
        "communication_enabled": False,
        "long_horizon_ecological_integration_authorized": False,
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
