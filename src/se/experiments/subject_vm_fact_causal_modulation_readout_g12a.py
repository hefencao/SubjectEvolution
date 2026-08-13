"""SG-12A architecture control for fact-causal feedback modulation readout.

Compares the legacy mean-all-expressed modulation owner against the opt-in
Objective-Fact causal-subgraph readout. All arms keep the same graph capacity,
policy decision, own-Action readers, prior policy eligibility and feedback
plasticity bounds. Only the readout schema, objective fact sign, or the graph's
ordinary fact-ingress interpretation gate differ.
"""
from __future__ import annotations

from dataclasses import replace
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..cfg import load_config
from ..policy import Action
from ..subject_vm import OP_LINEAR, SubjectVMRuntime
from ..subject_vm.config import (
    SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_FACT_CAUSAL_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_MEAN_EXPRESSED_SCHEMA,
    validate_subject_vm_config,
)
from .subject_vm_short_paired_study import _write_json
from .subject_vm_unified_graph_delayed_learning_g0 import (
    Parameters as G0Parameters,
    _decide,
    _event_ids,
    _inputs,
    _objective_batch,
    _policy,
    _subject_vm_config,
)
from .subject_vm_value_action_context_generalization_g4 import (
    BASE_CONFIG,
    _configure_graph,
)

SCHEMA = "se-subject-vm-fact-causal-modulation-readout-g12a-v1"
SEED = 23002
SUBJECTS = 8
ACTION_READER_NODES = tuple(range(8))
FACT_INTERPRETATION_NODE = 11


def _arm(
    *,
    readout_schema: str,
    outcome: float,
    fact_interpretation_gate: float = 8.0,
) -> dict[str, Any]:
    base = load_config(BASE_CONFIG)
    svm = _subject_vm_config(base, G0Parameters(seeds=(SEED,)), "intact")
    svm = replace(
        svm,
        feedback_ingress=replace(svm.feedback_ingress, max_ingress_paths=9),
        feedback_plasticity=replace(
            svm.feedback_plasticity,
            modulation_readout_schema=readout_schema,
        ),
    )
    validate_subject_vm_config(svm)
    cfg = replace(
        base,
        run=replace(base.run, seed=SEED),
        policy=replace(base.policy, temperature=1.0),
        subject_vm=svm,
    )
    rows = np.arange(SUBJECTS, dtype=np.int32)
    entity_ids = np.arange(
        SEED * 100_000 + 1,
        SEED * 100_000 + 1 + SUBJECTS,
        dtype=np.uint64,
    )
    subject_ids = np.arange(
        SEED * 1_000_000 + 1,
        SEED * 1_000_000 + 1 + SUBJECTS,
        dtype=np.uint64,
    )
    runtime = SubjectVMRuntime.initialize(
        svm,
        entity_capacity=SUBJECTS,
        active_rows=rows,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    _configure_graph(
        runtime,
        rows,
        action_a=int(Action.MOVE_RESOURCE),
        action_b=int(Action.MOVE_SOCIAL),
    )
    storage = runtime.storage
    assert storage is not None
    storage.node_feedback_gate[rows, FACT_INTERPRETATION_NODE] = np.float32(
        fact_interpretation_gate
    )
    for node, action in zip(ACTION_READER_NODES, range(len(Action)), strict=True):
        storage.node_expressed[rows, node] = True
        storage.node_operator_id[rows, node] = np.uint16(OP_LINEAR)
        storage.node_activation_phase[rows, node] = np.uint16(0)
        storage.node_feedback_port[rows, node] = np.int16(action)
        storage.node_feedback_gate[rows, node] = np.float32(1.0)
    storage.validate_internal()

    policy = _policy(cfg)
    tick = 20
    storage.node_state[rows] = np.float32(0.0)
    activation = runtime.activate(
        rows=rows,
        input_values=_inputs(np.ones(SUBJECTS, dtype=np.float32), SUBJECTS),
        tick=tick,
        output_width=len(Action),
        contribution_trace_rows=rows,
    )
    decision = _decide(
        policy,
        cfg,
        runtime,
        rows,
        entity_ids,
        tick=tick,
        seed=SEED,
        potentials=activation.action_potentials,
    )
    runtime.commit_policy_decision_eligibility(
        rows=rows,
        sampled_actions=np.asarray(decision.action, dtype=np.int16),
        logits=np.asarray(decision.logits, dtype=np.float32),
        action_mask=np.asarray(decision.action_mask, dtype=bool),
        temperature=float(cfg.policy.temperature),
        tick=tick,
    )
    before = storage.edge_learned_forward_gate_delta[rows, :2].astype(
        np.float64
    ).copy()
    runtime.commit_objective_events(
        _objective_batch(
            runtime,
            tick=tick,
            event_ids=_event_ids(SEED, "g12a", 1, SUBJECTS),
            actions=np.asarray(decision.action, dtype=np.int16),
            probabilities=np.asarray(decision.probability, dtype=np.float32),
            outcome=np.full(SUBJECTS, float(outcome), dtype=np.float32),
        )
    )
    storage.node_state[rows] = np.float32(0.0)
    tick += 1
    feedback = runtime.activate(
        rows=rows,
        input_values=_inputs(None, SUBJECTS),
        tick=tick,
        output_width=len(Action),
        contribution_trace_rows=rows,
    )
    batch = feedback.feedback_plasticity
    assert batch is not None
    delta = (
        storage.edge_learned_forward_gate_delta[rows, :2].astype(np.float64)
        - before
    )
    return {
        "readout_schema": readout_schema,
        "objective_outcome": float(outcome),
        "fact_interpretation_gate": float(fact_interpretation_gate),
        "sampled_actions": [
            int(value)
            for value in np.asarray(decision.action, dtype=np.int16).tolist()
        ],
        "initial_logits": np.asarray(decision.logits, dtype=np.float64).tolist(),
        "routed_rows": int(np.count_nonzero(batch.feedback_routed)),
        "modulation": np.asarray(batch.modulation, dtype=np.float64).tolist(),
        "modulation_mean": float(np.mean(batch.modulation, dtype=np.float64)),
        "updated_edges": int(np.sum(batch.updated_edges, dtype=np.uint64)),
        "learned_edge_delta_abs_sum": float(
            np.sum(np.abs(delta), dtype=np.float64)
        ),
    }


def run(output: str | Path | None = None) -> dict[str, Any]:
    legacy_zero = _arm(
        readout_schema=(
            SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_MEAN_EXPRESSED_SCHEMA
        ),
        outcome=0.0,
    )
    causal_zero = _arm(
        readout_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_FACT_CAUSAL_SCHEMA,
        outcome=0.0,
    )
    causal_positive = _arm(
        readout_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_FACT_CAUSAL_SCHEMA,
        outcome=1.0,
    )
    causal_negative = _arm(
        readout_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_FACT_CAUSAL_SCHEMA,
        outcome=-1.0,
    )
    causal_positive_inverted = _arm(
        readout_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_FACT_CAUSAL_SCHEMA,
        outcome=1.0,
        fact_interpretation_gate=-8.0,
    )
    compared = (
        causal_zero,
        causal_positive,
        causal_negative,
        causal_positive_inverted,
    )
    initial_match = all(
        arm["sampled_actions"] == legacy_zero["sampled_actions"]
        and np.array_equal(
            np.asarray(arm["initial_logits"]),
            np.asarray(legacy_zero["initial_logits"]),
        )
        for arm in compared
    )
    qualified = bool(
        initial_match
        and legacy_zero["routed_rows"] == SUBJECTS
        and legacy_zero["learned_edge_delta_abs_sum"] > 0.0
        and causal_zero["routed_rows"] == 0
        and causal_zero["modulation_mean"] == 0.0
        and causal_zero["learned_edge_delta_abs_sum"] == 0.0
        and causal_positive["routed_rows"] == SUBJECTS
        and causal_positive["modulation_mean"] > 0.0
        and causal_positive["learned_edge_delta_abs_sum"] > 0.0
        and causal_negative["routed_rows"] == SUBJECTS
        and causal_negative["modulation_mean"] < 0.0
        and causal_negative["learned_edge_delta_abs_sum"] > 0.0
        and causal_positive_inverted["routed_rows"] == SUBJECTS
        and causal_positive_inverted["modulation_mean"] < 0.0
        and causal_positive_inverted["learned_edge_delta_abs_sum"] > 0.0
    )
    report = {
        "schema": SCHEMA,
        "status": (
            "QUALIFIED-FACT-CAUSAL-MODULATION-READOUT-CONTROL"
            if qualified
            else "NOT-QUALIFIED"
        ),
        "shared_runtime_candidate": True,
        "same_initial_policy_decision_all_arms": bool(initial_match),
        "legacy_zero": legacy_zero,
        "fact_causal_zero": causal_zero,
        "fact_causal_positive": causal_positive,
        "fact_causal_negative": causal_negative,
        "fact_causal_positive_inverted_graph_gate": causal_positive_inverted,
        "claim": (
            "The opt-in fact-causal readout blocks Action-only zero-objective "
            "modulation while retaining graph-interpreted Objective-Fact "
            "modulation; inverting the ordinary graph feedback gate reverses "
            "the modulation sign without changing the Objective-Fact sign."
            if qualified
            else None
        ),
    }
    if output is not None:
        _write_json(Path(output).resolve(), report)
    return report


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    output = Path(args.output).resolve()
    if output.exists() and not args.overwrite:
        raise FileExistsError(output)
    print(json.dumps(run(output), indent=2))


if __name__ == "__main__":
    main()
