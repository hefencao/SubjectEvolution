"""SG-13A diagnostic: G4 fixture cuts retained node state every ordinary tick.

This is a task-identifiability diagnostic, not a reversal rescue.  It compares
an otherwise identical G4-compatible retained probe under the historical G0/G4
``_run_tick`` helper (which clears ``storage.node_state`` before activation)
with a study-local transaction twin that omits only that state clear.  The
probe is output-disconnected and is not a value/modulation owner.

The diagnostic also verifies two boundaries that matter for interpretation:
(1) the frozen G4 graph itself contains no expressed retained operator/nonzero
retention coefficient; and (2) ``_reset_episode_transients`` does *not* erase
the latest settled objective feedback carrier.  Therefore G4's negative does
not test graph-retained state, but it also must not be described as erasing all
cross-episode objective feedback.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..cfg import load_config
from ..policy import Action
from ..subject_vm import OP_RETAINED_LINEAR, OP_RETAINED_TANH, SubjectVMRuntime
from .subject_vm_short_paired_study import _write_json
from .subject_vm_unified_graph_delayed_learning_g0 import (
    CUE_INPUT_PORT,
    Parameters as G0Parameters,
    _decide,
    _event_ids,
    _inputs,
    _objective_batch,
    _policy,
    _reset_episode_transients,
    _run_tick,
    _subject_vm_config,
)
from .subject_vm_value_action_context_generalization_g4 import _configure_graph

SCHEMA = "se-subject-vm-g4-retained-state-cut-identifiability-sg13a-v1"
BASE_CONFIG = "configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json"
SEED = 20001
PROBE_NODE = 0
PROBE_RETENTION = 0.5


@dataclass(frozen=True)
class Parameters:
    seed: int = SEED
    subjects: int = 1
    retention: float = PROBE_RETENTION

    def validate(self) -> None:
        if int(self.seed) != SEED or int(self.subjects) != 1:
            raise ValueError("SG-13A deterministic diagnostic contract changed")
        if float(self.retention) != PROBE_RETENTION:
            raise ValueError("SG-13A retained probe coefficient changed")


def _runtime(base: Any, p: Parameters) -> tuple[Any, SubjectVMRuntime, np.ndarray, np.ndarray]:
    g0p = G0Parameters(seeds=(int(p.seed),))
    svm = _subject_vm_config(base, g0p, "intact")
    cfg = replace(
        base,
        run=replace(base.run, seed=int(p.seed)),
        policy=replace(base.policy, temperature=1.0),
        subject_vm=svm,
    )
    rows = np.arange(p.subjects, dtype=np.int32)
    entity_ids = np.arange(
        p.seed * 100_000 + 1,
        p.seed * 100_000 + 1 + p.subjects,
        dtype=np.uint64,
    )
    subject_ids = np.arange(
        p.seed * 1_000_000 + 1,
        p.seed * 1_000_000 + 1 + p.subjects,
        dtype=np.uint64,
    )
    runtime = SubjectVMRuntime.initialize(
        svm,
        entity_capacity=p.subjects,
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
    return cfg, runtime, rows, entity_ids


def _add_output_disconnected_retained_probe(
    runtime: SubjectVMRuntime, rows: np.ndarray, *, retention: float
) -> None:
    storage = runtime.storage
    assert storage is not None
    storage.node_expressed[rows, PROBE_NODE] = True
    storage.node_operator_id[rows, PROBE_NODE] = np.uint16(OP_RETAINED_LINEAR)
    storage.node_activation_phase[rows, PROBE_NODE] = np.uint16(0)
    storage.node_retention[rows, PROBE_NODE] = np.float32(retention)
    storage.node_input_port[rows, PROBE_NODE] = np.int16(CUE_INPUT_PORT)
    storage.node_input_gate[rows, PROBE_NODE] = np.float32(1.0)
    storage.node_output_port[rows, PROBE_NODE] = np.int16(-1)
    storage.node_output_gate[rows, PROBE_NODE] = np.float32(0.0)
    storage.node_feedback_port[rows, PROBE_NODE] = np.int16(-1)
    storage.node_feedback_gate[rows, PROBE_NODE] = np.float32(0.0)
    storage.node_modulation_gate[rows, PROBE_NODE] = np.float32(0.0)
    storage.validate_internal()


def _run_tick_without_node_state_cut(
    runtime: SubjectVMRuntime,
    policy: Any,
    cfg: Any,
    rows: np.ndarray,
    entity_ids: np.ndarray,
    *,
    tick: int,
    seed: int,
    inputs: np.ndarray,
    serial: int,
    arm: str,
) -> None:
    """Study-local twin of G0 ``_run_tick`` omitting only ``node_state=0``."""
    activation = runtime.activate(
        rows=rows,
        input_values=inputs,
        tick=int(tick),
        output_width=len(Action),
        contribution_trace_rows=rows,
    )
    decision = _decide(
        policy,
        cfg,
        runtime,
        rows,
        entity_ids,
        tick=int(tick),
        seed=int(seed),
        potentials=activation.action_potentials,
    )
    runtime.commit_policy_decision_eligibility(
        rows=rows,
        sampled_actions=np.asarray(decision.action, dtype=np.int16),
        logits=np.asarray(decision.logits, dtype=np.float32),
        action_mask=np.asarray(decision.action_mask, dtype=bool),
        temperature=float(cfg.policy.temperature),
        tick=int(tick),
    )
    runtime.commit_objective_events(
        _objective_batch(
            runtime,
            tick=int(tick),
            event_ids=_event_ids(seed, arm, serial, rows.size),
            actions=np.asarray(decision.action, dtype=np.int16),
            probabilities=np.asarray(decision.probability, dtype=np.float32),
            outcome=None,
        )
    )


def _probe_pair(base: Any, p: Parameters, *, historical_cut: bool) -> dict[str, float]:
    cfg, runtime, rows, entity_ids = _runtime(base, p)
    _add_output_disconnected_retained_probe(runtime, rows, retention=p.retention)
    policy = _policy(cfg)
    first_inputs = _inputs(np.ones(rows.size, dtype=np.float32), rows.size)
    zero_inputs = _inputs(None, rows.size)
    if historical_cut:
        _run_tick(
            runtime,
            policy,
            cfg,
            rows,
            entity_ids,
            tick=10,
            seed=p.seed,
            inputs=first_inputs,
            serial=1,
            arm="sg13a-historical-cut",
        )
        first = float(runtime.storage.node_state[0, PROBE_NODE, 0])  # type: ignore[union-attr]
        _run_tick(
            runtime,
            policy,
            cfg,
            rows,
            entity_ids,
            tick=11,
            seed=p.seed,
            inputs=zero_inputs,
            serial=2,
            arm="sg13a-historical-cut",
        )
    else:
        _run_tick_without_node_state_cut(
            runtime,
            policy,
            cfg,
            rows,
            entity_ids,
            tick=10,
            seed=p.seed,
            inputs=first_inputs,
            serial=1,
            arm="sg13a-continuity",
        )
        first = float(runtime.storage.node_state[0, PROBE_NODE, 0])  # type: ignore[union-attr]
        _run_tick_without_node_state_cut(
            runtime,
            policy,
            cfg,
            rows,
            entity_ids,
            tick=11,
            seed=p.seed,
            inputs=zero_inputs,
            serial=2,
            arm="sg13a-continuity",
        )
    second = float(runtime.storage.node_state[0, PROBE_NODE, 0])  # type: ignore[union-attr]
    return {"tick1_state": first, "tick2_zero_input_state": second}


def _frozen_g4_graph_audit(base: Any, p: Parameters) -> dict[str, int | bool]:
    _, runtime, rows, _ = _runtime(base, p)
    storage = runtime.storage
    assert storage is not None
    expressed = storage.node_expressed[rows]
    retained_ops = np.isin(storage.node_operator_id[rows], np.asarray([OP_RETAINED_LINEAR, OP_RETAINED_TANH], dtype=np.uint16))
    nonzero_retention = np.abs(storage.node_retention[rows]) > 0.0
    return {
        "expressed_nodes": int(np.count_nonzero(expressed)),
        "expressed_retained_operator_nodes": int(np.count_nonzero(expressed & retained_ops)),
        "expressed_nonzero_retention_nodes": int(np.count_nonzero(expressed & nonzero_retention)),
        "g4_graph_has_retained_state_substrate": bool(np.any(expressed & retained_ops & nonzero_retention)),
    }


def _feedback_reset_audit(base: Any, p: Parameters) -> dict[str, Any]:
    _, runtime, rows, _ = _runtime(base, p)
    storage = runtime.storage
    assert storage is not None
    runtime.commit_objective_events(
        _objective_batch(
            runtime,
            tick=20,
            event_ids=_event_ids(p.seed, "sg13a-feedback", 1, rows.size),
            actions=np.full(rows.size, int(Action.MOVE_RESOURCE), dtype=np.int16),
            probabilities=np.ones(rows.size, dtype=np.float32),
            outcome=-np.ones(rows.size, dtype=np.float32),
        )
    )
    before = {
        "valid": bool(storage.feedback_valid[0]),
        "action_id": int(storage.feedback_action_id[0]),
        "fact": storage.feedback_fact[0].astype(np.float64).tolist(),
    }
    _reset_episode_transients(runtime, rows)
    after = {
        "valid": bool(storage.feedback_valid[0]),
        "action_id": int(storage.feedback_action_id[0]),
        "fact": storage.feedback_fact[0].astype(np.float64).tolist(),
    }
    return {
        "before": before,
        "after": after,
        "latest_feedback_exactly_preserved_by_episode_reset": before == after,
    }


def run_component(
    config: str | Path = BASE_CONFIG,
    *,
    parameters: Parameters = Parameters(),
    output: str | Path | None = None,
) -> dict[str, Any]:
    parameters.validate()
    base = load_config(Path(config))
    historical = _probe_pair(base, parameters, historical_cut=True)
    continuity = _probe_pair(base, parameters, historical_cut=False)
    graph = _frozen_g4_graph_audit(base, parameters)
    feedback = _feedback_reset_audit(base, parameters)
    qualified = bool(
        np.isclose(historical["tick1_state"], 1.0)
        and np.isclose(historical["tick2_zero_input_state"], 0.0)
        and np.isclose(continuity["tick1_state"], 1.0)
        and np.isclose(continuity["tick2_zero_input_state"], parameters.retention)
        and not bool(graph["g4_graph_has_retained_state_substrate"])
        and bool(feedback["latest_feedback_exactly_preserved_by_episode_reset"])
    )
    report = {
        "schema": SCHEMA,
        "parameters": asdict(parameters),
        "historical_g0_g4_tick_helper": historical,
        "continuity_counterfactual_same_transaction_without_node_state_cut": continuity,
        "frozen_g4_graph_audit": graph,
        "episode_reset_feedback_carrier_audit": feedback,
        "qualified": qualified,
        "status": (
            "QUALIFIED-G4-RETAINED-STATE-CUT-IDENTIFIABILITY-BOUNDARY"
            if qualified
            else "G4-RETAINED-STATE-CUT-IDENTIFIABILITY-NOT-QUALIFIED"
        ),
        "observer_or_component_only": True,
        "changes_subject_learning_rule": False,
        "claims_g4_reversal_solved": False,
        "claims_all_cross_episode_feedback_is_erased": False,
    }
    if output is not None:
        _write_json(Path(output), report)
    return report


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default=BASE_CONFIG)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    report = run_component(args.config, output=args.output)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
