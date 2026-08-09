"""SG-11R3 runtime-state historical ThoughtEvent candidate substrate.

This prerequisite deliberately stops before historical credit scoring.  It
asks ordinary Subject VM runtime for the full bounded retained ThoughtEvent set
of one subject, including real token content and immutable parent-DAG metadata.
Experiment code does not supply causal/distractor candidate identities.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..cfg import load_config
from ..policy import Action
from ..subject_vm.attribution_candidates import (
    HISTORICAL_ATTRIBUTION_CANDIDATE_SCHEMA,
    SubjectVMHistoricalAttributionCandidateBatch,
    snapshot_runtime_historical_attribution_candidates,
)
from ..subject_vm import SubjectVMRuntime
from .subject_vm_thought_chain_action_prerequisite import _arm_subject_vm
from .subject_vm_thought_chain_delayed_action_prerequisite import (
    Parameters,
    _append_root,
    _configure_graph,
    _event_ids,
    _objective_batch,
)

SCHEMA = "se-subject-vm-thought-event-sg11r3-runtime-candidate-owner-smoke-v1"
DEFAULT_CONFIG = "configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json"


def _candidate_payload(batch: SubjectVMHistoricalAttributionCandidateBatch) -> dict[str, Any]:
    return {
        "schema": batch.schema,
        "tick": batch.tick,
        "row": batch.row,
        "candidate_count": batch.candidate_count,
        "event_ids": batch.event_ids.astype(int).tolist(),
        "event_ticks": batch.event_ticks.astype(int).tolist(),
        "delay_ticks": batch.delay_ticks.astype(int).tolist(),
        "token_norms": np.linalg.norm(batch.tokens, axis=1).astype(float).tolist(),
        "parent_count": batch.parent_count.astype(int).tolist(),
        "parent_event_ids": batch.parent_event_ids.astype(int).tolist(),
        "parent_weights": batch.parent_weights.astype(float).tolist(),
    }


def _build_history(
    *,
    arm: str,
    seed: int = 14101,
    subjects: int = 8,
    hidden_ticks: int = 6,
    initial_ring_cursor: int = 0,
    config: str | Path = DEFAULT_CONFIG,
) -> tuple[SubjectVMRuntime, dict[str, Any]]:
    base = load_config(config)
    p = Parameters(subjects=subjects, hidden_ticks=(hidden_ticks,))
    svm = _arm_subject_vm(base, arm)
    rows = np.arange(subjects, dtype=np.int32)
    entity_ids = np.arange(seed * 10_000 + 1, seed * 10_000 + 1 + subjects, dtype=np.uint64)
    subject_ids = np.arange(seed * 100_000 + 1, seed * 100_000 + 1 + subjects, dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        svm,
        entity_capacity=subjects,
        active_rows=rows,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    if runtime.thought_event_arena is None or runtime.storage is None:
        raise RuntimeError("SG-11R3 requires ThoughtEvent arena and graph storage")
    runtime.thought_event_arena.write_cursor[rows] = np.uint32(initial_ring_cursor)
    _configure_graph(runtime, p)
    root_ids, _ = _append_root(
        runtime,
        seed=seed,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
        p=p,
    )
    cut_tick = hidden_ticks // 2 + 1
    for tick in range(1, hidden_ticks + 1):
        runtime.storage.node_state[rows, :, :] = np.float32(0.0)
        if arm == "cut-chain" and tick == cut_tick:
            runtime.storage.node_recall_gate[rows, 8] = np.float32(0.0)
        elif runtime.cfg.thought_event_recall_enabled:
            runtime.storage.node_recall_gate[rows, 8] = np.float32(1.0)
        runtime.activate(
            rows=rows,
            input_values=np.zeros((subjects, 16), dtype=np.float32),
            tick=tick,
            output_width=len(Action),
        )
        runtime.commit_objective_events(
            _objective_batch(
                runtime,
                tick=tick,
                event_ids=_event_ids(seed, tick, subjects),
                action_ids=np.full(subjects, int(Action.REST), dtype=np.int16),
                sampled_probability=np.ones(subjects, dtype=np.float32),
            )
        )
    return runtime, {
        "arm": arm,
        "seed": seed,
        "subjects": subjects,
        "hidden_ticks": hidden_ticks,
        "cut_tick": cut_tick if arm == "cut-chain" else None,
        "root_event_ids": root_ids.astype(int).tolist(),
    }


def audit_payload() -> dict[str, Any]:
    return {
        "schema": "se-subject-vm-thought-event-sg11r3-shortcut-audit-v1",
        "pre_r3_observer_side_credit_selector": True,
        "pre_r3_ordinary_runtime_credit_selector": False,
        "candidate_source": "ordinary-runtime-retained-ThoughtEvent-arena",
        "experiment_supplied_candidate_membership": False,
        "experiment_supplied_candidate_roles": False,
        "runtime_candidate_truncation": False,
        "candidate_metadata": ["token", "parent_count", "parent_event_ids", "parent_weights"],
        "storage_ring_slot_exposed": False,
        "future_scoring_forbidden_features": [
            "candidate-array-position",
            "event-id-numeric-magnitude",
            "event-tick-or-delay-as-causal-label",
            "experiment-arm-or-candidate-role-label",
        ],
        "candidate_permutation_invariance_required_for_future_selector": True,
        "true_noncausal_similar_distractors_present": False,
        "credit_scoring_owner_built": False,
        "attribution_breadth_claim_authorized": False,
        "task_difficulty_claim_authorized": False,
        "behavioral_learning_claim_authorized": False,
    }


def run_smoke(*, output: str | Path | None = None, config: str | Path = DEFAULT_CONFIG) -> dict[str, Any]:
    arm_payloads: dict[str, Any] = {}
    for arm in (
        "intact-chain",
        "shuffled-chain-equal-cost",
        "zero-content-equal-cost",
        "cut-chain",
    ):
        runtime, metadata = _build_history(arm=arm, config=config)
        batch = snapshot_runtime_historical_attribution_candidates(
            runtime.thought_event_arena, 0, tick=7, min_delay_ticks=1, max_delay_ticks=7
        )
        arm_payloads[arm] = {**metadata, "candidates": _candidate_payload(batch)}

    canonical_runtime, _ = _build_history(
        arm="intact-chain", initial_ring_cursor=0, config=config
    )
    shifted_runtime, _ = _build_history(
        arm="intact-chain", initial_ring_cursor=5, config=config
    )
    canonical = snapshot_runtime_historical_attribution_candidates(canonical_runtime.thought_event_arena, 0, tick=7, max_delay_ticks=7)
    shifted = snapshot_runtime_historical_attribution_candidates(shifted_runtime.thought_event_arena, 0, tick=7, max_delay_ticks=7)
    ring_invariant = bool(
        np.array_equal(canonical.event_ids, shifted.event_ids)
        and np.array_equal(canonical.event_ticks, shifted.event_ticks)
        and np.array_equal(canonical.tokens, shifted.tokens)
        and np.array_equal(canonical.parent_count, shifted.parent_count)
        and np.array_equal(canonical.parent_event_ids, shifted.parent_event_ids)
        and np.array_equal(canonical.parent_weights, shifted.parent_weights)
    )

    intact = canonical
    cut = arm_payloads["cut-chain"]["candidates"]
    report = {
        "schema": SCHEMA,
        "candidate_schema": HISTORICAL_ATTRIBUTION_CANDIDATE_SCHEMA,
        "candidate_space_task_difficulty_shortcut_audit": audit_payload(),
        "arms": arm_payloads,
        "checks": {
            "intact_candidate_count": intact.candidate_count,
            "intact_nonempty_token_count": int(np.count_nonzero(np.linalg.norm(intact.tokens, axis=1) > 0.0)),
            "intact_parent_linked_candidate_count": int(np.count_nonzero(intact.parent_count > 0)),
            "storage_ring_permutation_invariant": ring_invariant,
            "zero_content_descendants_are_empty": arm_payloads["zero-content-equal-cost"]["candidates"]["token_norms"][1:] == [0.0] * 6,
            "corrected_cut_chain_parent_counts": cut["parent_count"],
            "corrected_cut_is_single_missing_parent_link": cut["parent_count"].count(0) == 2,
        },
        "authorization": {
            "runtime_state_candidate_substrate": True,
            "real_thought_event_content_and_parent_metadata": True,
            "historical_credit_selection": False,
            "realistic_distractor_attribution": False,
            "sg11c_live_write_requalification": False,
            "ordinary_runtime_behavioral_learning": False,
        },
    }
    if output is not None:
        path = Path(output)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    args = parser.parse_args()
    run_smoke(output=args.output, config=args.config)


if __name__ == "__main__":
    main()
