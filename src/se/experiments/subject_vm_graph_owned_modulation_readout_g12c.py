"""SG-12C architecture control for a graph-owned modulation readout.

The candidate keeps SG-12A's Objective-Fact causal-root restriction but stops
assigning readout ownership to every downstream fact-causal node.  Each node
instead carries an inherited ``node_modulation_gate``.  The modulation scalar
is the absolute-weight-normalized sum of current fact-causal node state through
those gates.  A gate of zero therefore leaves ordinary computation in the graph
without making that node an implicit value-readout owner.

The study is deliberately a component/architecture control.  It does not claim
that evolution has already selected a useful readout.  It checks that the
substrate can express the needed ownership boundary without using outcome
identity, correct Action, phase labels, terminal/latest selectors, or an
observer-side winner.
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
    SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_MEAN_EXPRESSED_SCHEMA,
    validate_subject_vm_config,
)
from ..subject_vm.storage import ACTIVATION_PHASE_MASK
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
from .subject_vm_value_action_context_generalization_g4 import BASE_CONFIG, _configure_graph

SCHEMA = "se-subject-vm-graph-owned-modulation-readout-g12c-v1"
SEED = 23004
SUBJECTS = 8
ACTION_READER_NODES = tuple(range(8))
FACT_NODE = 11
MIRROR_NODE = 12
MIRROR_EDGE = 2


def _arm(
    *,
    name: str,
    readout_schema: str,
    outcome: float,
    fact_interpretation_gate: float = 8.0,
    fact_readout_gate: float = 0.0,
    add_action_readers: bool = False,
    add_mirror: bool = False,
    mirror_readout_gate: float = 0.0,
) -> dict[str, Any]:
    base = load_config(BASE_CONFIG)
    svm = _subject_vm_config(base, G0Parameters(seeds=(SEED,)), "intact")
    svm = replace(
        svm,
        feedback_ingress=replace(
            svm.feedback_ingress,
            max_ingress_paths=(9 if add_action_readers else svm.feedback_ingress.max_ingress_paths),
        ),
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
    storage.node_feedback_gate[rows, FACT_NODE] = np.float32(fact_interpretation_gate)
    storage.node_modulation_gate[rows, FACT_NODE] = np.float32(fact_readout_gate)

    if add_action_readers:
        for node, action in zip(ACTION_READER_NODES, range(len(Action)), strict=True):
            storage.node_expressed[rows, node] = True
            storage.node_operator_id[rows, node] = np.uint16(OP_LINEAR)
            storage.node_activation_phase[rows, node] = np.uint16(0)
            storage.node_feedback_port[rows, node] = np.int16(action)
            storage.node_feedback_gate[rows, node] = np.float32(1.0)
            storage.node_modulation_gate[rows, node] = np.float32(0.0)

    if add_mirror:
        storage.node_expressed[rows, MIRROR_NODE] = True
        storage.node_operator_id[rows, MIRROR_NODE] = np.uint16(OP_LINEAR)
        storage.node_activation_phase[rows, MIRROR_NODE] = np.uint16(1)
        storage.node_modulation_gate[rows, MIRROR_NODE] = np.float32(mirror_readout_gate)
        storage.edge_expressed[rows, MIRROR_EDGE] = True
        storage.edge_source[rows, MIRROR_EDGE] = np.int32(FACT_NODE)
        storage.edge_target[rows, MIRROR_EDGE] = np.int32(MIRROR_NODE)
        storage.edge_forward_gate[rows, MIRROR_EDGE] = np.float32(-1.0)
        storage.edge_delay[rows, MIRROR_EDGE] = np.uint16(0)
        storage.edge_bandwidth[rows, MIRROR_EDGE] = np.float32(8.0)
        storage.edge_phase_mask[rows, MIRROR_EDGE] = np.uint8(ACTIVATION_PHASE_MASK)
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
    before = storage.edge_learned_forward_gate_delta[rows, :2].astype(np.float64).copy()
    runtime.commit_objective_events(
        _objective_batch(
            runtime,
            tick=tick,
            event_ids=_event_ids(SEED, f"g12c-{name}", 1, SUBJECTS),
            actions=np.asarray(decision.action, dtype=np.int16),
            probabilities=np.asarray(decision.probability, dtype=np.float32),
            outcome=np.full(SUBJECTS, float(outcome), dtype=np.float32),
        )
    )
    storage.node_state[rows] = np.float32(0.0)
    feedback = runtime.activate(
        rows=rows,
        input_values=_inputs(None, SUBJECTS),
        tick=tick + 1,
        output_width=len(Action),
        contribution_trace_rows=rows,
    )
    batch = feedback.feedback_plasticity
    assert batch is not None
    delta = storage.edge_learned_forward_gate_delta[rows, :2].astype(np.float64) - before
    return {
        "arm": name,
        "readout_schema": readout_schema,
        "objective_outcome": float(outcome),
        "fact_interpretation_gate": float(fact_interpretation_gate),
        "fact_readout_gate": float(fact_readout_gate),
        "mirror_present": bool(add_mirror),
        "mirror_readout_gate": float(mirror_readout_gate),
        "sampled_actions": [int(v) for v in np.asarray(decision.action, dtype=np.int16).tolist()],
        "initial_logits": np.asarray(decision.logits, dtype=np.float64).tolist(),
        "routed_rows": int(np.count_nonzero(batch.feedback_routed)),
        "modulation": np.asarray(batch.modulation, dtype=np.float64).tolist(),
        "modulation_mean": float(np.mean(batch.modulation, dtype=np.float64)),
        "updated_edges": int(np.sum(batch.updated_edges, dtype=np.uint64)),
        "learned_edge_delta_abs_sum": float(np.sum(np.abs(delta), dtype=np.float64)),
    }


def run(output: str | Path | None = None) -> dict[str, Any]:
    arms = {
        "legacy_zero_action_readers": _arm(
            name="legacy-zero-action-readers",
            readout_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_MEAN_EXPRESSED_SCHEMA,
            outcome=0.0,
            add_action_readers=True,
        ),
        "fact_causal_zero_action_readers": _arm(
            name="fact-causal-zero-action-readers",
            readout_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_FACT_CAUSAL_SCHEMA,
            outcome=0.0,
            add_action_readers=True,
        ),
        "graph_owned_zero_action_readers": _arm(
            name="graph-owned-zero-action-readers",
            readout_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
            outcome=0.0,
            fact_readout_gate=1.0,
            add_action_readers=True,
        ),
        "fact_causal_positive_mirror": _arm(
            name="fact-causal-positive-mirror",
            readout_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_FACT_CAUSAL_SCHEMA,
            outcome=1.0,
            add_mirror=True,
        ),
        "graph_owned_positive_root": _arm(
            name="graph-owned-positive-root",
            readout_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
            outcome=1.0,
            fact_readout_gate=1.0,
        ),
        "graph_owned_positive_unowned_mirror": _arm(
            name="graph-owned-positive-unowned-mirror",
            readout_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
            outcome=1.0,
            fact_readout_gate=1.0,
            add_mirror=True,
            mirror_readout_gate=0.0,
        ),
        "graph_owned_positive_owned_mirror": _arm(
            name="graph-owned-positive-owned-mirror",
            readout_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
            outcome=1.0,
            fact_readout_gate=1.0,
            add_mirror=True,
            mirror_readout_gate=1.0,
        ),
        "graph_owned_negative_root": _arm(
            name="graph-owned-negative-root",
            readout_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
            outcome=-1.0,
            fact_readout_gate=1.0,
        ),
        "graph_owned_positive_inverted_fact_gate": _arm(
            name="graph-owned-positive-inverted-fact-gate",
            readout_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
            outcome=1.0,
            fact_interpretation_gate=-8.0,
            fact_readout_gate=1.0,
        ),
        "graph_owned_positive_inverted_readout_gate": _arm(
            name="graph-owned-positive-inverted-readout-gate",
            readout_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
            outcome=1.0,
            fact_readout_gate=-1.0,
        ),
    }
    reference = arms["legacy_zero_action_readers"]
    initial_match = all(
        arm["sampled_actions"] == reference["sampled_actions"]
        and np.array_equal(np.asarray(arm["initial_logits"]), np.asarray(reference["initial_logits"]))
        for arm in arms.values()
    )
    root = arms["graph_owned_positive_root"]
    unowned = arms["graph_owned_positive_unowned_mirror"]
    owned = arms["graph_owned_positive_owned_mirror"]
    qualified = bool(
        initial_match
        and arms["legacy_zero_action_readers"]["learned_edge_delta_abs_sum"] > 0.0
        and arms["fact_causal_zero_action_readers"]["learned_edge_delta_abs_sum"] == 0.0
        and arms["graph_owned_zero_action_readers"]["learned_edge_delta_abs_sum"] == 0.0
        and abs(float(arms["fact_causal_positive_mirror"]["modulation_mean"])) < 1e-12
        and root["modulation_mean"] > 0.0
        and root["learned_edge_delta_abs_sum"] > 0.0
        and unowned["modulation_mean"] == root["modulation_mean"]
        and unowned["updated_edges"] == root["updated_edges"]
        and unowned["learned_edge_delta_abs_sum"] == root["learned_edge_delta_abs_sum"]
        and abs(float(owned["modulation_mean"])) < 1e-12
        and owned["learned_edge_delta_abs_sum"] == 0.0
        and arms["graph_owned_negative_root"]["modulation_mean"] < 0.0
        and arms["graph_owned_positive_inverted_fact_gate"]["modulation_mean"] < 0.0
        and arms["graph_owned_positive_inverted_readout_gate"]["modulation_mean"] < 0.0
    )
    report = {
        "schema": SCHEMA,
        "status": (
            "QUALIFIED-GRAPH-OWNED-MODULATION-READOUT-SUBSTRATE-CONTROL"
            if qualified
            else "NOT-QUALIFIED"
        ),
        "shared_runtime_candidate": True,
        "same_initial_policy_decision_all_arms": bool(initial_match),
        "readout_formula": "sum(gate_i * state_i) / sum(abs(gate_i)) over fact-causal nodes with nonzero node_modulation_gate",
        "objective_fact_is_value_authority": False,
        "observer_or_selector_in_subject_path": False,
        "arms": arms,
        "claim": (
            "A heritable graph node gate can own the modulation readout without making every fact-causal descendant an implicit co-owner; zero-gated downstream computation is behaviorally present but readout-neutral, while graph feedback/readout gate signs retain endogenous value interpretation."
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
