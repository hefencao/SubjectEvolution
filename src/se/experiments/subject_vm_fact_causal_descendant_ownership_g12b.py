"""SG-12B minimal diagnostic for fact-causal descendant ownership.

SG-12A excludes Action-only computation from value modulation when no
Objective-Fact is present.  This diagnostic keeps the same fact, policy,
eligibility and action path, then adds exactly one output-disconnected,
non-plastic zero-delay descendant of the fact-interpretation node.  If the
current fact-causal-subgraph mean changes modulation/write, downstream ordinary
computation is still implicitly co-owner of the value readout.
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

SCHEMA = "se-subject-vm-fact-causal-descendant-ownership-g12b-v1"
SEED = 23003
SUBJECTS = 8
FACT_NODE = 11
MIRROR_NODE = 12
MIRROR_EDGE = 2


def _arm(*, add_mirror: bool) -> dict[str, Any]:
    base = load_config(BASE_CONFIG)
    svm = _subject_vm_config(base, G0Parameters(seeds=(SEED,)), "intact")
    svm = replace(
        svm,
        feedback_plasticity=replace(
            svm.feedback_plasticity,
            modulation_readout_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_FACT_CAUSAL_SCHEMA,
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
    entity_ids = np.arange(SEED * 100_000 + 1, SEED * 100_000 + 1 + SUBJECTS, dtype=np.uint64)
    subject_ids = np.arange(SEED * 1_000_000 + 1, SEED * 1_000_000 + 1 + SUBJECTS, dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        svm, entity_capacity=SUBJECTS, active_rows=rows,
        entity_ids=entity_ids, subject_ids=subject_ids,
    )
    _configure_graph(
        runtime, rows,
        action_a=int(Action.MOVE_RESOURCE), action_b=int(Action.MOVE_SOCIAL),
    )
    storage = runtime.storage
    assert storage is not None
    storage.node_feedback_gate[rows, FACT_NODE] = np.float32(8.0)
    if add_mirror:
        storage.node_expressed[rows, MIRROR_NODE] = True
        storage.node_operator_id[rows, MIRROR_NODE] = np.uint16(OP_LINEAR)
        storage.node_activation_phase[rows, MIRROR_NODE] = np.uint16(1)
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
        policy, cfg, runtime, rows, entity_ids,
        tick=tick, seed=SEED, potentials=activation.action_potentials,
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
            event_ids=_event_ids(SEED, "g12b", 1, SUBJECTS),
            actions=np.asarray(decision.action, dtype=np.int16),
            probabilities=np.asarray(decision.probability, dtype=np.float32),
            outcome=np.ones(SUBJECTS, dtype=np.float32),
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
        "arm": "output-disconnected-mirror" if add_mirror else "fact-root-only-control",
        "sampled_actions": [int(v) for v in np.asarray(decision.action, dtype=np.int16).tolist()],
        "initial_logits": np.asarray(decision.logits, dtype=np.float64).tolist(),
        "routed_rows": int(np.count_nonzero(batch.feedback_routed)),
        "modulation": np.asarray(batch.modulation, dtype=np.float64).tolist(),
        "modulation_mean": float(np.mean(batch.modulation, dtype=np.float64)),
        "updated_edges": int(np.sum(batch.updated_edges, dtype=np.uint64)),
        "learned_edge_delta_abs_sum": float(np.sum(np.abs(delta), dtype=np.float64)),
        "mirror_output_disconnected": bool(add_mirror),
        "mirror_non_plastic": bool(add_mirror),
    }


def run(output: str | Path | None = None) -> dict[str, Any]:
    control = _arm(add_mirror=False)
    mirror = _arm(add_mirror=True)
    initial_match = bool(
        control["sampled_actions"] == mirror["sampled_actions"]
        and np.array_equal(np.asarray(control["initial_logits"]), np.asarray(mirror["initial_logits"]))
    )
    qualified = bool(
        initial_match
        and control["routed_rows"] == SUBJECTS
        and mirror["routed_rows"] == SUBJECTS
        and control["modulation_mean"] > 0.0
        and control["learned_edge_delta_abs_sum"] > 0.0
        and abs(float(mirror["modulation_mean"])) < abs(float(control["modulation_mean"]))
        and float(mirror["learned_edge_delta_abs_sum"]) < float(control["learned_edge_delta_abs_sum"])
    )
    report = {
        "schema": SCHEMA,
        "status": "QUALIFIED-FACT-CAUSAL-DESCENDANT-OWNERSHIP-COUPLING" if qualified else "NOT-QUALIFIED",
        "shared_runtime_changed": False,
        "same_initial_policy_decision": initial_match,
        "objective_fact_identical": True,
        "policy_output_path_identical": True,
        "control": control,
        "output_disconnected_mirror": mirror,
        "claim": (
            "The SG-12A readout still gives ordinary zero-delay descendants of an Objective-Fact root implicit ownership of value modulation; an output-disconnected non-plastic mirror can change the modulation/write while policy and objective fact are held fixed."
            if qualified else None
        ),
    }
    if output is not None:
        _write_json(Path(output), report)
    return report


def main() -> None:
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--output", required=True)
    p.add_argument("--overwrite", action="store_true")
    a = p.parse_args()
    out = Path(a.output).resolve()
    if out.exists() and not a.overwrite:
        raise FileExistsError(out)
    report = run(out)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
