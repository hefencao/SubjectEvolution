"""SG-11R6 fixed-seed null-rejection audit over the frozen R5 DAG task.

R5 established that parent->child relation information can beat frozen token-only
linear baselines, but one of five causal-candidate cuts still fell back to a
distractor.  R6 does not retune R5.  It tests one separately frozen, label-free
abstention proposal and then applies the unchanged rule to deterministic holdout
seeds derived from the R5 authoritative baseline SHA.

The calibration proposal is experiment-only.  It is not an automatic Subject VM
owner and does not authorize live-write or behavior learning even if the gate
passes.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from ..subject_vm.attribution_candidates import (
    SubjectVMHistoricalAttributionCandidateBatch,
    snapshot_runtime_historical_attribution_candidates,
)
from ..subject_vm.attribution_dag_scoring import (
    score_runtime_dag_historical_attribution_candidates,
)
from . import subject_vm_thought_event_sg11r5_dag_conditioned_credit as r5

SCHEMA = "se-subject-vm-thought-event-sg11r6-null-rejection-smoke-v1"
PREREG_SCHEMA = "se-subject-vm-thought-event-sg11r6-null-rejection-preregister-v1"
BASELINE_MAIN = "b5b6910d3087666671ddfefe57ddb7042ef953ab"
DEVELOPMENT_SEED = 15101
HOLDOUT_COUNT = 8
FIT_EPISODES = 48
CALIBRATION_EPISODES = 16
TRAINING_EPISODES = FIT_EPISODES + CALIBRATION_EPISODES
EVALUATION_EPISODES = r5.EVALUATION_EPISODES
TOTAL_EPISODES = TRAINING_EPISODES + EVALUATION_EPISODES
MIN_SCORE = r5.MIN_SCORE
MIN_MARGIN = r5.MIN_MARGIN
PREREGISTER_SHA256 = "2ff02ef213313a4b9d4fa9840b5873a45e33c131bab7851a098d07700c5fa11c"


@dataclass(frozen=True)
class _CalibrationModel:
    fit_before_tick: int
    null_residual_max: float
    calibration_residuals: np.ndarray


@dataclass(frozen=True)
class _CalibratedSelection:
    selected: bool
    selected_event_id: int
    reason: str
    base_selected: bool
    base_selected_event_id: int
    best_score: float
    null_residual_max: float
    evidence_excess: float
    calibration_outcomes: int
    calibration_residuals: np.ndarray
    candidate_event_ids: np.ndarray
    candidate_scores: np.ndarray


def _holdout_seed(index: int) -> int:
    if not 0 <= int(index) < HOLDOUT_COUNT:
        raise ValueError("SG-11R6 holdout index outside frozen range")
    digest = hashlib.sha256(
        f"{BASELINE_MAIN}:SG-11R6:holdout:{int(index)}".encode()
    ).digest()
    return int.from_bytes(digest[:4], "big")


HOLDOUT_SEEDS = tuple(_holdout_seed(index) for index in range(HOLDOUT_COUNT))


def _root_bits(seed: int) -> np.ndarray:
    return np.random.default_rng(int(seed)).choice(
        np.asarray([-1.0, 1.0], dtype=np.float32),
        size=(TOTAL_EPISODES, r5.RELATION_BITS),
    )


def _run_episode(
    runtime: Any,
    *,
    episode: int,
    roots: np.ndarray,
) -> tuple[SubjectVMHistoricalAttributionCandidateBatch, int, dict[int, int]]:
    base_tick = int(episode) * 7
    signs = r5._relation_signs(episode)
    parent_bits = np.asarray(roots[int(episode)], dtype=np.float32).copy()
    r5._commit_event(
        runtime,
        tick=base_tick + 1,
        event_id=10_000_000 + base_tick + 1,
        bits=parent_bits,
        recall_gate=0.0,
        consequence_sign=None,
    )
    event_role: dict[int, int] = {}
    for position, role_value in enumerate(r5._role_order(episode).tolist()):
        role = int(role_value)
        relation = signs[role] * r5.RELATION_CODES[role]
        child_bits = parent_bits * relation
        tick = base_tick + 2 + position
        event_id = 10_000_000 + tick
        r5._commit_event(
            runtime,
            tick=tick,
            event_id=event_id,
            bits=child_bits,
            recall_gate=r5.RECALL_GATE,
            consequence_sign=None,
        )
        event_role[event_id] = role
        parent_bits = child_bits
    outcome_tick = base_tick + 7
    outcome_id = 10_000_000 + outcome_tick
    r5._commit_event(
        runtime,
        tick=outcome_tick,
        event_id=outcome_id,
        bits=np.zeros(r5.RELATION_BITS, dtype=np.float32),
        recall_gate=0.0,
        consequence_sign=r5._episode_consequence_sign(episode),
    )
    batch = snapshot_runtime_historical_attribution_candidates(
        runtime.thought_event_arena,
        0,
        tick=outcome_tick,
        min_delay_ticks=r5.MIN_DELAY_TICKS,
        max_delay_ticks=r5.MAX_DELAY_TICKS,
    )
    return batch, outcome_id, event_role


def _score_fit(
    trace: Any,
    arena: Any,
    batch: SubjectVMHistoricalAttributionCandidateBatch,
    outcome_id: int,
    *,
    fit_before_tick: int,
) -> Any:
    return score_runtime_dag_historical_attribution_candidates(
        trace,
        arena,
        batch,
        consequence_event_id=outcome_id,
        min_delay_ticks=r5.MIN_DELAY_TICKS,
        max_delay_ticks=r5.MAX_DELAY_TICKS,
        min_training_outcomes=FIT_EPISODES,
        min_score=MIN_SCORE,
        min_margin=MIN_MARGIN,
        training_before_tick=fit_before_tick,
    )


def _nonzero_outcome_slots(trace: Any, *, row: int, before_tick: int) -> list[int]:
    slots = np.flatnonzero(
        trace.event_valid[row] & (trace.event_tick[row] < int(before_tick))
    )
    ordered = slots[np.argsort(trace.event_tick[row, slots], kind="stable")]
    result: list[int] = []
    for slot in ordered.tolist():
        magnitude = float(np.linalg.norm(trace.objective_delta[row, slot]))
        magnitude += float(np.linalg.norm(trace.resolution_resource_delta[row, slot]))
        magnitude += float(
            np.linalg.norm(trace.resolution_internal_resource_delta[row, slot])
        )
        magnitude += abs(float(trace.resolution_energy_cost[row, slot]))
        if magnitude > 1.0e-12:
            result.append(int(slot))
    return result


def _build_calibration_model(
    trace: Any,
    arena: Any,
    *,
    row: int,
    history_before_tick: int,
) -> _CalibrationModel:
    """Freeze the label-free 48-fit/16-residual calibration model once."""
    outcome_slots = _nonzero_outcome_slots(
        trace, row=int(row), before_tick=int(history_before_tick)
    )
    needed = FIT_EPISODES + CALIBRATION_EPISODES
    if len(outcome_slots) < needed:
        raise ValueError("SG-11R6 requires 64 pre-query nonzero historical outcomes")
    selected_slots = outcome_slots[-needed:]
    fit_slots = selected_slots[:FIT_EPISODES]
    calibration_slots = selected_slots[FIT_EPISODES:]
    fit_before_tick = int(trace.event_tick[int(row), calibration_slots[0]])
    if len(fit_slots) != FIT_EPISODES or len(calibration_slots) != CALIBRATION_EPISODES:
        raise AssertionError("SG-11R6 frozen history partition changed")

    residuals: list[float] = []
    for slot in calibration_slots:
        tick = int(trace.event_tick[int(row), slot])
        calibration_batch = snapshot_runtime_historical_attribution_candidates(
            arena,
            int(row),
            tick=tick,
            min_delay_ticks=r5.MIN_DELAY_TICKS,
            max_delay_ticks=r5.MAX_DELAY_TICKS,
        )
        selection = _score_fit(
            trace,
            arena,
            calibration_batch,
            int(trace.event_id[int(row), slot]),
            fit_before_tick=fit_before_tick,
        )
        valid = np.flatnonzero(selection.candidate_edge_valid)
        if valid.size < 2:
            raise ValueError("SG-11R6 calibration outcome lacks two valid candidates")
        ranked = valid[np.argsort(-selection.candidate_scores[valid], kind="stable")]
        residuals.append(float(selection.candidate_scores[int(ranked[1])]))

    residual_array = np.asarray(residuals, dtype=np.float64)
    residual_array.setflags(write=False)
    return _CalibrationModel(
        fit_before_tick=fit_before_tick,
        null_residual_max=float(max(residuals)),
        calibration_residuals=residual_array,
    )


def _apply_calibration_model(
    trace: Any,
    arena: Any,
    batch: SubjectVMHistoricalAttributionCandidateBatch,
    outcome_id: int,
    model: _CalibrationModel,
) -> _CalibratedSelection:
    base = _score_fit(
        trace,
        arena,
        batch,
        int(outcome_id),
        fit_before_tick=int(model.fit_before_tick),
    )
    valid = np.flatnonzero(base.candidate_edge_valid)
    best_score = (
        float(np.max(base.candidate_scores[valid])) if valid.size else float("-inf")
    )
    evidence_excess = best_score - float(model.null_residual_max)
    selected = bool(base.selected and best_score > float(model.null_residual_max))
    if not base.selected:
        reason = f"base-{base.reason}"
    elif not selected:
        reason = "calibration-null-overlap"
    else:
        reason = "selected"
    candidate_ids = np.asarray(base.candidate_event_ids).copy()
    candidate_ids.setflags(write=False)
    candidate_scores = np.asarray(base.candidate_scores).copy()
    candidate_scores.setflags(write=False)
    return _CalibratedSelection(
        selected=selected,
        selected_event_id=int(base.selected_event_id) if selected else 0,
        reason=reason,
        base_selected=bool(base.selected),
        base_selected_event_id=int(base.selected_event_id),
        best_score=best_score,
        null_residual_max=float(model.null_residual_max),
        evidence_excess=evidence_excess,
        calibration_outcomes=int(model.calibration_residuals.size),
        calibration_residuals=model.calibration_residuals,
        candidate_event_ids=candidate_ids,
        candidate_scores=candidate_scores,
    )


def _calibrated_selection(
    trace: Any,
    arena: Any,
    batch: SubjectVMHistoricalAttributionCandidateBatch,
    outcome_id: int,
    *,
    history_before_tick: int,
) -> _CalibratedSelection:
    """Apply the frozen R6 self-null calibration without causal-role labels.

    The most recent 64 non-zero historical outcomes before ``history_before_tick``
    are partitioned chronologically into 48 fit and 16 calibration outcomes.  A
    single R5 DAG model is fit only on the first 48.  Each of the 16 calibration
    outcomes is scored without labels; its top candidate is dropped and the
    second-best score becomes a residual null sample.  The query is accepted only
    when the unchanged base R5 gate selects and its best score is strictly above
    the maximum residual observed in calibration.
    """
    model = _build_calibration_model(
        trace,
        arena,
        row=int(batch.row),
        history_before_tick=int(history_before_tick),
    )
    return _apply_calibration_model(trace, arena, batch, outcome_id, model)


def _reindex_batch(
    batch: SubjectVMHistoricalAttributionCandidateBatch, indices: np.ndarray
) -> SubjectVMHistoricalAttributionCandidateBatch:
    return r5._reindex_batch(batch, np.asarray(indices, dtype=np.int64))


def _run_seed(seed: int, *, include_invariance: bool) -> dict[str, Any]:
    runtime = r5._configure_runtime()
    roots = _root_bits(seed)
    evaluation: list[
        tuple[int, SubjectVMHistoricalAttributionCandidateBatch, int, dict[int, int]]
    ] = []
    for episode in range(TOTAL_EPISODES):
        batch, outcome_id, roles = _run_episode(runtime, episode=episode, roots=roots)
        if episode >= TRAINING_EPISODES:
            evaluation.append((episode, batch, outcome_id, roles))
    trace = runtime.trace_storage
    arena = runtime.thought_event_arena
    if trace is None or arena is None:
        raise RuntimeError("SG-11R6 runtime history unavailable")
    history_before_tick = TRAINING_EPISODES * 7 + 1
    calibration_model = _build_calibration_model(
        trace, arena, row=0, history_before_tick=history_before_tick
    )
    token_trace = token_arena = fact_trace = id_trace = id_arena = None
    token_model = fact_model = id_model = None
    if include_invariance:
        token_trace = copy.deepcopy(trace)
        token_arena = copy.deepcopy(arena)
        transform = r5._householder(trace.token_width)
        for subject_row in range(token_trace.entity_capacity):
            slots = np.flatnonzero(token_trace.event_valid[subject_row])
            token_trace.thought_token[subject_row, slots] = (
                np.asarray(token_trace.thought_token[subject_row, slots], dtype=np.float64)
                @ transform
            ).astype(np.float32)
            arena_slots = np.flatnonzero(token_arena.event_valid[subject_row])
            token_arena.token[subject_row, arena_slots] = (
                np.asarray(token_arena.token[subject_row, arena_slots], dtype=np.float64)
                @ transform
            ).astype(np.float32)
        token_model = _build_calibration_model(
            token_trace, token_arena, row=0, history_before_tick=history_before_tick
        )
        fact_trace = r5._recode_facts(trace)
        fact_model = _build_calibration_model(
            fact_trace, arena, row=0, history_before_tick=history_before_tick
        )
        id_trace = copy.deepcopy(trace)
        id_arena = copy.deepcopy(arena)
        for subject_row in range(id_trace.entity_capacity):
            mask = id_trace.event_valid[subject_row]
            id_trace.event_id[subject_row, mask] += np.uint64(1_000_000_000)
            arena_mask = id_arena.event_valid[subject_row]
            id_arena.event_id[subject_row, arena_mask] += np.uint64(1_000_000_000)
            parents = id_arena.parent_event_id[subject_row]
            parents[parents != 0] += np.uint64(1_000_000_000)
        id_model = _build_calibration_model(
            id_trace, id_arena, row=0, history_before_tick=history_before_tick
        )

    intact_correct = 0
    cut_none = 0
    evaluations: list[dict[str, Any]] = []
    invariance = {
        "candidate_permutation_invariant": True,
        "token_orthogonal_recoding_invariant": True,
        "fact_orthogonal_recoding_invariant": True,
        "event_id_affine_recoding_invariant": True,
    }
    for episode, batch, outcome_id, roles in evaluation:
        causal_id = next(event_id for event_id, role in roles.items() if role == 0)
        causal_index = batch.event_ids.astype(int).tolist().index(causal_id)
        intact = _apply_calibration_model(
            trace, arena, batch, outcome_id, calibration_model
        )
        intact_correct += int(intact.selected_event_id == causal_id)
        keep = np.asarray(
            [index for index in range(batch.candidate_count) if index != causal_index],
            dtype=np.int64,
        )
        cut = _apply_calibration_model(
            trace, arena, _reindex_batch(batch, keep), outcome_id, calibration_model
        )
        cut_none += int(not cut.selected)

        row: dict[str, Any] = {
            "episode": episode,
            "causal_candidate_position_ground_truth_only": causal_index,
            "intact_selected_event_id": intact.selected_event_id,
            "intact_correct": intact.selected_event_id == causal_id,
            "intact_reason": intact.reason,
            "best_score": intact.best_score,
            "null_residual_max": intact.null_residual_max,
            "evidence_excess": intact.evidence_excess,
            "causal_cut_selected": cut.selected,
            "causal_cut_reason": cut.reason,
            "causal_cut_best_score": cut.best_score,
            "calibration_threshold_same_after_cut": abs(
                intact.null_residual_max - cut.null_residual_max
            )
            <= 1.0e-12,
        }
        if include_invariance:
            permutation = np.asarray([3, 0, 4, 1, 2], dtype=np.int64)
            permuted = _apply_calibration_model(
                trace, arena, _reindex_batch(batch, permutation), outcome_id, calibration_model
            )
            assert token_trace is not None and token_arena is not None and token_model is not None
            transform = r5._householder(trace.token_width)
            token_batch = _reindex_batch(batch, np.arange(batch.candidate_count))
            token_batch = type(token_batch)(
                schema=token_batch.schema, tick=token_batch.tick, row=token_batch.row,
                event_ids=token_batch.event_ids, event_ticks=token_batch.event_ticks,
                delay_ticks=token_batch.delay_ticks,
                tokens=(np.asarray(token_batch.tokens, dtype=np.float64) @ transform).astype(np.float32),
                parent_count=token_batch.parent_count,
                parent_event_ids=token_batch.parent_event_ids, parent_weights=token_batch.parent_weights,
            )
            token_recoded = _apply_calibration_model(
                token_trace, token_arena, token_batch, outcome_id, token_model
            )
            assert fact_trace is not None and fact_model is not None
            fact_recoded = _apply_calibration_model(
                fact_trace, arena, batch, outcome_id, fact_model
            )
            assert id_trace is not None and id_arena is not None and id_model is not None
            id_batch = _reindex_batch(batch, np.arange(batch.candidate_count))
            parent_ids = id_batch.parent_event_ids.copy()
            parent_ids[parent_ids != 0] += np.uint64(1_000_000_000)
            id_batch = type(id_batch)(
                schema=id_batch.schema, tick=id_batch.tick, row=id_batch.row,
                event_ids=id_batch.event_ids + np.uint64(1_000_000_000),
                event_ticks=id_batch.event_ticks, delay_ticks=id_batch.delay_ticks,
                tokens=id_batch.tokens, parent_count=id_batch.parent_count,
                parent_event_ids=parent_ids, parent_weights=id_batch.parent_weights,
            )
            id_outcome = int(outcome_id + 1_000_000_000)
            id_recoded = _apply_calibration_model(
                id_trace, id_arena, id_batch, id_outcome, id_model
            )
            checks = {
                "candidate_permutation_invariant": (
                    permuted.selected_event_id == intact.selected_event_id
                    and abs(permuted.null_residual_max - intact.null_residual_max)
                    <= 1.0e-10
                ),
                "token_orthogonal_recoding_invariant": (
                    token_recoded.selected_event_id == intact.selected_event_id
                    and abs(token_recoded.null_residual_max - intact.null_residual_max)
                    <= 3.0e-6
                ),
                "fact_orthogonal_recoding_invariant": (
                    fact_recoded.selected_event_id == intact.selected_event_id
                    and abs(fact_recoded.null_residual_max - intact.null_residual_max)
                    <= 3.0e-6
                ),
                "event_id_affine_recoding_invariant": (
                    id_recoded.selected_event_id - 1_000_000_000
                    == intact.selected_event_id
                    and abs(id_recoded.null_residual_max - intact.null_residual_max)
                    <= 1.0e-10
                ),
            }
            for key, value in checks.items():
                invariance[key] = bool(invariance[key] and value)
            row.update(checks)
        evaluations.append(row)

    return {
        "seed": int(seed),
        "intact_top1_correct": intact_correct,
        "causal_cut_none": cut_none,
        "seed_gate_pass": bool(
            intact_correct == EVALUATION_EPISODES
            and cut_none == EVALUATION_EPISODES
        ),
        "evaluations": evaluations,
        "invariance": invariance if include_invariance else None,
    }


def audit_payload() -> dict[str, Any]:
    return {
        "schema": "se-subject-vm-thought-event-sg11r6-shortcut-audit-v1",
        "development_seed_is_not_holdout_evidence": True,
        "holdout_seed_derivation": (
            'uint32_be(sha256(f"<baseline>:SG-11R6:holdout:<index>")[0:4])'
        ),
        "holdout_seeds": list(HOLDOUT_SEEDS),
        "candidate_roles_used_to_fit_or_calibrate": False,
        "calibration_uses_model_top_then_second_best_residual": True,
        "calibration_threshold": "maximum-of-16-label-free-residuals",
        "fit_calibration_split": [FIT_EPISODES, CALIBRATION_EPISODES],
        "r5_min_score_unchanged": MIN_SCORE,
        "r5_min_margin_unchanged": MIN_MARGIN,
        "r5_relation_codes_unchanged": True,
        "automatic_runtime_owner_built": False,
        "live_write_authorized": False,
        "behavior_owner_unlocked": False,
        "single-dominant-candidate_assumption_remains": True,
    }


def run_smoke(*, output: str | Path | None = None) -> dict[str, Any]:
    development = _run_seed(DEVELOPMENT_SEED, include_invariance=False)
    holdouts = [
        _run_seed(seed, include_invariance=index == 0)
        for index, seed in enumerate(HOLDOUT_SEEDS)
    ]
    canonical_invariance = holdouts[0]["invariance"]
    all_holdouts_pass = all(item["seed_gate_pass"] for item in holdouts)
    invariance_pass = bool(
        canonical_invariance is not None
        and all(bool(value) for value in canonical_invariance.values())
    )
    gate = bool(all_holdouts_pass and invariance_pass)
    report = {
        "schema": SCHEMA,
        "stage": "SG-11R6",
        "formal_evidence": False,
        "preregister_schema": PREREG_SCHEMA,
        "preregister_sha256": PREREGISTER_SHA256,
        "candidate_space_task_difficulty_shortcut_audit": audit_payload(),
        "frozen_parameters": {
            "baseline_main": BASELINE_MAIN,
            "development_seed": DEVELOPMENT_SEED,
            "holdout_seeds": list(HOLDOUT_SEEDS),
            "fit_episodes": FIT_EPISODES,
            "calibration_episodes": CALIBRATION_EPISODES,
            "evaluation_episodes": EVALUATION_EPISODES,
            "candidate_count": r5.CANDIDATES_PER_EPISODE,
            "min_score": MIN_SCORE,
            "min_margin": MIN_MARGIN,
        },
        "development": development,
        "holdouts": holdouts,
        "checks": {
            "development_seed_gate_pass": development["seed_gate_pass"],
            "holdout_seed_pass_count": sum(
                int(item["seed_gate_pass"]) for item in holdouts
            ),
            "holdout_seed_count": len(holdouts),
            "canonical_holdout_invariance_pass": invariance_pass,
            "all_holdouts_pass": all_holdouts_pass,
        },
        "authorization": {
            "experiment_only_null_rejection_substrate_qualified": gate,
            "general_no_fallback_attribution": False,
            "automatic_runtime_credit_owner": False,
            "sg11c_live_write_requalification": False,
            "ordinary_runtime_behavioral_learning": False,
        },
        "claim_boundary": (
            "R6 tests one frozen label-free residual calibration rule.  A development-seed "
            "success cannot qualify it; every deterministic holdout seed and invariance "
            "control must pass.  Any holdout failure is a negative result and must not be "
            "rescued by changing seeds, split, thresholds, relation codes, or dropping cases."
        ),
    }
    if output is not None:
        path = Path(output)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    print(json.dumps(run_smoke(output=args.output), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
