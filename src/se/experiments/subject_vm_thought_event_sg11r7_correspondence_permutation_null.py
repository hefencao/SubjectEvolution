"""SG-11R7 preregistered correspondence-permutation null rejection audit.

R6 showed that a second-best residual maximum can remove a development-seed
fallback but over-reject intact candidates across independent root/token
realizations.  R7 therefore tests a different, independently motivated null:
preserve the runtime-owned ThoughtEvent/DAG history and the marginal committed
Objective-Fact multiset, but destroy which training outcome fact corresponds to
which historical edge context via preregistered derangements.

The null remains experiment-side and read-only.  Passing would qualify only the
correspondence-null rejection substrate, not an automatic runtime owner,
SG-11C live-write, behavior learning, or general causal attribution.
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
from ..subject_vm import attribution_dag_scoring as dag
from ..subject_vm.attribution_dag_scoring import (
    score_runtime_dag_historical_attribution_candidates,
)
from . import subject_vm_thought_event_sg11r5_dag_conditioned_credit as r5

SCHEMA = "se-subject-vm-thought-event-sg11r7-correspondence-permutation-null-smoke-v1"
PREREG_SCHEMA = "se-subject-vm-thought-event-sg11r7-correspondence-permutation-null-preregister-v1"
BASELINE_MAIN = "ae4dd247b38becdb6c529a5dbebdadc85288e62f"
PREREGISTER_SHA256 = "7c560d1142b6fc1c7933144b190dea5fb0ab86d5fe33d553833ae9a2f554cc4c"
DEVELOPMENT_SEED = 16101
HOLDOUT_COUNT = 8
TRAINING_EPISODES = 48
EVALUATION_EPISODES = 5
TOTAL_EPISODES = TRAINING_EPISODES + EVALUATION_EPISODES
NULL_PERMUTATION_COUNT = 31
MIN_SCORE = r5.MIN_SCORE
MIN_MARGIN = r5.MIN_MARGIN


@dataclass(frozen=True)
class _FrozenNullDAGModel:
    cross: np.ndarray
    cross_norm: float
    token_center: np.ndarray
    training_outcomes: int


@dataclass(frozen=True)
class _CorrespondenceNullSelection:
    selected: bool
    selected_event_id: int
    reason: str
    base_selected: bool
    base_selected_event_id: int
    observed_best_score: float
    null_family_max_score: float
    evidence_excess: float
    null_permutation_count: int
    candidate_event_ids: np.ndarray
    candidate_scores: np.ndarray


def _holdout_seed(index: int) -> int:
    if not 0 <= int(index) < HOLDOUT_COUNT:
        raise ValueError("SG-11R7 holdout index outside frozen range")
    digest = hashlib.sha256(
        f"{BASELINE_MAIN}:SG-11R7:holdout:{int(index)}".encode()
    ).digest()
    return int.from_bytes(digest[:4], "big")


HOLDOUT_SEEDS = tuple(_holdout_seed(index) for index in range(HOLDOUT_COUNT))


def _null_permutations() -> tuple[np.ndarray, ...]:
    """Build the 31 preregistered SHA-ranked unique derangements."""
    result: list[np.ndarray] = []
    seen: set[tuple[int, ...]] = set()
    width = TRAINING_EPISODES
    identity = np.arange(width, dtype=np.int64)
    for null_index in range(NULL_PERMUTATION_COUNT):
        ranked = sorted(
            range(width),
            key=lambda slot: hashlib.sha256(
                f"{BASELINE_MAIN}:SG-11R7:null:{null_index}:slot:{slot}".encode()
            ).digest(),
        )
        base = np.asarray(ranked, dtype=np.int64)
        chosen: np.ndarray | None = None
        for rotation in range(width):
            candidate = np.roll(base, -rotation)
            if np.all(candidate != identity):
                chosen = candidate.copy()
                break
        if chosen is None:
            raise AssertionError("SG-11R7 SHA-ranked permutation has no derangement rotation")
        key = tuple(int(value) for value in chosen.tolist())
        if key in seen:
            raise AssertionError("SG-11R7 null permutations must be unique")
        seen.add(key)
        chosen.setflags(write=False)
        result.append(chosen)
    return tuple(result)


NULL_PERMUTATIONS = _null_permutations()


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


def _nonzero_outcome_slots(trace: Any, *, row: int, before_tick: int) -> list[int]:
    slots = np.flatnonzero(
        trace.event_valid[row] & (trace.event_tick[row] < int(before_tick))
    )
    ordered = slots[np.argsort(trace.event_tick[row, slots], kind="stable")]
    result: list[int] = []
    for slot in ordered.tolist():
        magnitude = float(np.linalg.norm(trace.objective_delta[row, slot]))
        magnitude += float(np.linalg.norm(trace.resolution_resource_delta[row, slot]))
        magnitude += float(np.linalg.norm(trace.resolution_internal_resource_delta[row, slot]))
        magnitude += abs(float(trace.resolution_energy_cost[row, slot]))
        if magnitude > 1.0e-12:
            result.append(int(slot))
    return result


def _score(trace: Any, arena: Any, batch: SubjectVMHistoricalAttributionCandidateBatch, outcome_id: int, *, training_before_tick: int) -> Any:
    return score_runtime_dag_historical_attribution_candidates(
        trace,
        arena,
        batch,
        consequence_event_id=int(outcome_id),
        min_delay_ticks=r5.MIN_DELAY_TICKS,
        max_delay_ticks=r5.MAX_DELAY_TICKS,
        min_training_outcomes=TRAINING_EPISODES,
        min_score=MIN_SCORE,
        min_margin=MIN_MARGIN,
        training_before_tick=int(training_before_tick),
    )


def _permuted_training_trace(trace: Any, *, outcome_slots: list[int], permutation: np.ndarray) -> Any:
    if len(outcome_slots) != TRAINING_EPISODES:
        raise ValueError("SG-11R7 requires exactly 48 frozen training outcomes")
    mapping = np.asarray(permutation, dtype=np.int64)
    if mapping.shape != (TRAINING_EPISODES,) or np.unique(mapping).size != TRAINING_EPISODES:
        raise ValueError("SG-11R7 null mapping must be a permutation of training outcomes")
    if np.any(mapping == np.arange(TRAINING_EPISODES)):
        raise ValueError("SG-11R7 null mapping must be a derangement")
    result = copy.deepcopy(trace)
    slots = np.asarray(outcome_slots, dtype=np.int64)
    source = slots[mapping]
    # Copy the complete Objective-Fact source fields used by objective_fact_vector.
    for field in (
        "objective_delta",
        "resolution_resource_delta",
        "resolution_internal_resource_delta",
        "resolution_energy_cost",
    ):
        original = np.asarray(getattr(trace, field)[0, slots]).copy()
        getattr(result, field)[0, slots] = original[mapping]
    # Mechanical multiset preservation guard for every fact-bearing field.
    for field in (
        "objective_delta",
        "resolution_resource_delta",
        "resolution_internal_resource_delta",
        "resolution_energy_cost",
    ):
        before = np.asarray(getattr(trace, field)[0, slots])
        after = np.asarray(getattr(result, field)[0, slots])
        before_rows = sorted(np.asarray(row).tobytes() for row in before)
        after_rows = sorted(np.asarray(row).tobytes() for row in after)
        if before_rows != after_rows:
            raise AssertionError(f"SG-11R7 null permutation changed {field} multiset")
    if not np.array_equal(source, slots[mapping]):
        raise AssertionError("SG-11R7 null source mapping changed unexpectedly")
    return result


def _fit_null_dag_model(
    trace: Any,
    arena: Any,
    *,
    row: int,
    training_before_tick: int,
) -> _FrozenNullDAGModel:
    """Fit the exact R5 bilinear training statistic once for a null history."""
    cutoff = int(training_before_tick)
    token_center = dag._training_token_center(trace, row=int(row), cutoff_tick=cutoff)
    chronological = dag._chronological_slots(trace, int(row))
    if chronological.size == 0:
        raise ValueError("SG-11R7 null history has no committed events")
    fact_width = int(dag._trace_fact_vector(trace, int(row), int(chronological[0])).size)
    cross = np.zeros((trace.token_width, trace.token_width, fact_width), dtype=np.float64)
    training_outcomes = 0
    for outcome_slot in chronological.tolist():
        outcome_tick = int(trace.event_tick[int(row), outcome_slot])
        if outcome_tick >= cutoff:
            continue
        outcome_facts = dag._normalized(dag._trace_fact_vector(trace, int(row), outcome_slot))
        if outcome_facts is None:
            continue
        edges: list[np.ndarray] = []
        for candidate_slot in chronological.tolist():
            candidate_tick = int(trace.event_tick[int(row), candidate_slot])
            delay = outcome_tick - candidate_tick
            if r5.MIN_DELAY_TICKS <= delay <= r5.MAX_DELAY_TICKS:
                edge = dag._edge_feature(
                    trace,
                    arena,
                    row=int(row),
                    child_event_id=int(trace.event_id[int(row), candidate_slot]),
                    token_center=token_center,
                )
                if edge is not None:
                    edges.append(edge)
        if not edges:
            continue
        weight = 1.0 / float(len(edges))
        for edge in edges:
            cross += weight * edge[:, :, None] * outcome_facts
        training_outcomes += 1
    if training_outcomes < TRAINING_EPISODES:
        raise ValueError("SG-11R7 null model has insufficient training outcomes")
    cross /= float(training_outcomes)
    cross_norm = float(np.linalg.norm(cross))
    if cross_norm <= 1.0e-12:
        raise ValueError("SG-11R7 null model has zero training association")
    cross.setflags(write=False)
    center = np.asarray(token_center, dtype=np.float64).copy()
    center.setflags(write=False)
    return _FrozenNullDAGModel(
        cross=cross,
        cross_norm=cross_norm,
        token_center=center,
        training_outcomes=training_outcomes,
    )


def _null_models(
    trace: Any,
    arena: Any,
    *,
    row: int,
    history_before_tick: int,
) -> tuple[_FrozenNullDAGModel, ...]:
    outcome_slots = _nonzero_outcome_slots(
        trace, row=int(row), before_tick=int(history_before_tick)
    )
    if len(outcome_slots) < TRAINING_EPISODES:
        raise ValueError("SG-11R7 requires 48 pre-query nonzero historical outcomes")
    selected = outcome_slots[-TRAINING_EPISODES:]
    models: list[_FrozenNullDAGModel] = []
    for permutation in NULL_PERMUTATIONS:
        null_trace = _permuted_training_trace(
            trace, outcome_slots=selected, permutation=permutation
        )
        models.append(
            _fit_null_dag_model(
                null_trace,
                arena,
                row=int(row),
                training_before_tick=int(history_before_tick),
            )
        )
    return tuple(models)


def _null_model_max_score(
    trace: Any,
    arena: Any,
    batch: SubjectVMHistoricalAttributionCandidateBatch,
    outcome_id: int,
    model: _FrozenNullDAGModel,
) -> float:
    row = int(batch.row)
    query_slot = dag._trace_slot(trace, row, int(outcome_id))
    query_facts = dag._normalized(dag._trace_fact_vector(trace, row, query_slot))
    if query_facts is None:
        return float("-inf")
    scores: list[float] = []
    for raw_event_id in batch.event_ids.tolist():
        edge = dag._edge_feature(
            trace,
            arena,
            row=row,
            child_event_id=int(raw_event_id),
            token_center=model.token_center,
        )
        if edge is None:
            continue
        predicted_facts = np.tensordot(edge, model.cross, axes=([0, 1], [0, 1]))
        scores.append(
            float(
                np.clip(
                    float(np.dot(predicted_facts, query_facts) / model.cross_norm),
                    -1.0,
                    1.0,
                )
            )
        )
    return max(scores) if scores else float("-inf")


def _correspondence_null_selection(
    trace: Any,
    arena: Any,
    batch: SubjectVMHistoricalAttributionCandidateBatch,
    outcome_id: int,
    *,
    training_before_tick: int,
    null_models: tuple[_FrozenNullDAGModel, ...],
) -> _CorrespondenceNullSelection:
    base = _score(
        trace,
        arena,
        batch,
        outcome_id,
        training_before_tick=training_before_tick,
    )
    valid = np.flatnonzero(base.candidate_edge_valid)
    observed_best = float(np.max(base.candidate_scores[valid])) if valid.size else float("-inf")
    null_maxima = [
        _null_model_max_score(trace, arena, batch, outcome_id, model)
        for model in null_models
    ]
    null_family_max = max(null_maxima)
    selected = bool(base.selected and observed_best > null_family_max)
    if not base.selected:
        reason = f"base-{base.reason}"
    elif not selected:
        reason = "correspondence-null-overlap"
    else:
        reason = "selected"
    candidate_ids = np.asarray(base.candidate_event_ids).copy()
    candidate_ids.setflags(write=False)
    candidate_scores = np.asarray(base.candidate_scores).copy()
    candidate_scores.setflags(write=False)
    return _CorrespondenceNullSelection(
        selected=selected,
        selected_event_id=int(base.selected_event_id) if selected else 0,
        reason=reason,
        base_selected=bool(base.selected),
        base_selected_event_id=int(base.selected_event_id),
        observed_best_score=observed_best,
        null_family_max_score=float(null_family_max),
        evidence_excess=float(observed_best - null_family_max),
        null_permutation_count=len(null_models),
        candidate_event_ids=candidate_ids,
        candidate_scores=candidate_scores,
    )


def _reindex_batch(batch: SubjectVMHistoricalAttributionCandidateBatch, indices: np.ndarray) -> SubjectVMHistoricalAttributionCandidateBatch:
    return r5._reindex_batch(batch, np.asarray(indices, dtype=np.int64))


def _run_seed(seed: int, *, include_invariance: bool) -> dict[str, Any]:
    runtime = r5._configure_runtime()
    roots = _root_bits(seed)
    evaluation: list[tuple[int, SubjectVMHistoricalAttributionCandidateBatch, int, dict[int, int]]] = []
    for episode in range(TOTAL_EPISODES):
        batch, outcome_id, roles = _run_episode(runtime, episode=episode, roots=roots)
        if episode >= TRAINING_EPISODES:
            evaluation.append((episode, batch, outcome_id, roles))
    trace = runtime.trace_storage
    arena = runtime.thought_event_arena
    if trace is None or arena is None:
        raise RuntimeError("SG-11R7 runtime history unavailable")
    training_before_tick = TRAINING_EPISODES * 7 + 1
    null_models = _null_models(trace, arena, row=0, history_before_tick=training_before_tick)

    token_trace = token_arena = fact_trace = id_trace = id_arena = None
    token_nulls = fact_nulls = id_nulls = None
    if include_invariance:
        token_trace = copy.deepcopy(trace)
        token_arena = copy.deepcopy(arena)
        transform = r5._householder(trace.token_width)
        for subject_row in range(token_trace.entity_capacity):
            slots = np.flatnonzero(token_trace.event_valid[subject_row])
            token_trace.thought_token[subject_row, slots] = (
                np.asarray(token_trace.thought_token[subject_row, slots], dtype=np.float64) @ transform
            ).astype(np.float32)
            arena_slots = np.flatnonzero(token_arena.event_valid[subject_row])
            token_arena.token[subject_row, arena_slots] = (
                np.asarray(token_arena.token[subject_row, arena_slots], dtype=np.float64) @ transform
            ).astype(np.float32)
        token_nulls = _null_models(token_trace, token_arena, row=0, history_before_tick=training_before_tick)

        fact_trace = r5._recode_facts(trace)
        fact_nulls = _null_models(fact_trace, arena, row=0, history_before_tick=training_before_tick)

        id_trace = copy.deepcopy(trace)
        id_arena = copy.deepcopy(arena)
        for subject_row in range(id_trace.entity_capacity):
            mask = id_trace.event_valid[subject_row]
            id_trace.event_id[subject_row, mask] += np.uint64(1_000_000_000)
            arena_mask = id_arena.event_valid[subject_row]
            id_arena.event_id[subject_row, arena_mask] += np.uint64(1_000_000_000)
            parents = id_arena.parent_event_id[subject_row]
            parents[parents != 0] += np.uint64(1_000_000_000)
        id_nulls = _null_models(id_trace, id_arena, row=0, history_before_tick=training_before_tick)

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
        intact = _correspondence_null_selection(
            trace,
            arena,
            batch,
            outcome_id,
            training_before_tick=training_before_tick,
            null_models=null_models,
        )
        intact_correct += int(intact.selected_event_id == causal_id)
        keep = np.asarray(
            [index for index in range(batch.candidate_count) if index != causal_index],
            dtype=np.int64,
        )
        cut = _correspondence_null_selection(
            trace,
            arena,
            _reindex_batch(batch, keep),
            outcome_id,
            training_before_tick=training_before_tick,
            null_models=null_models,
        )
        cut_none += int(not cut.selected)
        row: dict[str, Any] = {
            "episode": int(episode),
            "causal_candidate_position_ground_truth_only": int(causal_index),
            "intact_selected_event_id": int(intact.selected_event_id),
            "intact_correct": bool(intact.selected_event_id == causal_id),
            "intact_reason": intact.reason,
            "observed_best_score": intact.observed_best_score,
            "null_family_max_score": intact.null_family_max_score,
            "evidence_excess": intact.evidence_excess,
            "causal_cut_selected": bool(cut.selected),
            "causal_cut_reason": cut.reason,
            "causal_cut_observed_best_score": cut.observed_best_score,
            "causal_cut_null_family_max_score": cut.null_family_max_score,
        }
        if include_invariance:
            permutation = np.asarray([3, 0, 4, 1, 2], dtype=np.int64)
            permuted = _correspondence_null_selection(
                trace,
                arena,
                _reindex_batch(batch, permutation),
                outcome_id,
                training_before_tick=training_before_tick,
                null_models=null_models,
            )
            assert token_trace is not None and token_arena is not None and token_nulls is not None
            transform = r5._householder(trace.token_width)
            token_batch = _reindex_batch(batch, np.arange(batch.candidate_count))
            token_batch = type(token_batch)(
                schema=token_batch.schema,
                tick=token_batch.tick,
                row=token_batch.row,
                event_ids=token_batch.event_ids,
                event_ticks=token_batch.event_ticks,
                delay_ticks=token_batch.delay_ticks,
                tokens=(np.asarray(token_batch.tokens, dtype=np.float64) @ transform).astype(np.float32),
                parent_count=token_batch.parent_count,
                parent_event_ids=token_batch.parent_event_ids,
                parent_weights=token_batch.parent_weights,
            )
            token_recoded = _correspondence_null_selection(
                token_trace,
                token_arena,
                token_batch,
                outcome_id,
                training_before_tick=training_before_tick,
                null_models=token_nulls,
            )
            assert fact_trace is not None and fact_nulls is not None
            fact_recoded = _correspondence_null_selection(
                fact_trace,
                arena,
                batch,
                outcome_id,
                training_before_tick=training_before_tick,
                null_models=fact_nulls,
            )
            assert id_trace is not None and id_arena is not None and id_nulls is not None
            id_batch = _reindex_batch(batch, np.arange(batch.candidate_count))
            parent_ids = id_batch.parent_event_ids.copy()
            parent_ids[parent_ids != 0] += np.uint64(1_000_000_000)
            id_batch = type(id_batch)(
                schema=id_batch.schema,
                tick=id_batch.tick,
                row=id_batch.row,
                event_ids=id_batch.event_ids + np.uint64(1_000_000_000),
                event_ticks=id_batch.event_ticks,
                delay_ticks=id_batch.delay_ticks,
                tokens=id_batch.tokens,
                parent_count=id_batch.parent_count,
                parent_event_ids=parent_ids,
                parent_weights=id_batch.parent_weights,
            )
            id_recoded = _correspondence_null_selection(
                id_trace,
                id_arena,
                id_batch,
                int(outcome_id + 1_000_000_000),
                training_before_tick=training_before_tick,
                null_models=id_nulls,
            )
            checks = {
                "candidate_permutation_invariant": (
                    permuted.selected_event_id == intact.selected_event_id
                    and abs(permuted.null_family_max_score - intact.null_family_max_score) <= 1.0e-10
                ),
                "token_orthogonal_recoding_invariant": (
                    token_recoded.selected_event_id == intact.selected_event_id
                    and abs(token_recoded.null_family_max_score - intact.null_family_max_score) <= 5.0e-6
                ),
                "fact_orthogonal_recoding_invariant": (
                    fact_recoded.selected_event_id == intact.selected_event_id
                    and abs(fact_recoded.null_family_max_score - intact.null_family_max_score) <= 5.0e-6
                ),
                "event_id_affine_recoding_invariant": (
                    id_recoded.selected == intact.selected
                    and (
                        not intact.selected
                        or id_recoded.selected_event_id - 1_000_000_000 == intact.selected_event_id
                    )
                    and abs(id_recoded.null_family_max_score - intact.null_family_max_score) <= 1.0e-10
                ),
            }
            for key, value in checks.items():
                invariance[key] = bool(invariance[key] and value)
            row.update(checks)
        evaluations.append(row)

    return {
        "seed": int(seed),
        "intact_top1_correct": int(intact_correct),
        "causal_cut_none": int(cut_none),
        "seed_gate_pass": bool(
            intact_correct == EVALUATION_EPISODES and cut_none == EVALUATION_EPISODES
        ),
        "evaluations": evaluations,
        "invariance": invariance if include_invariance else None,
    }


def audit_payload() -> dict[str, Any]:
    identity = np.arange(TRAINING_EPISODES, dtype=np.int64)
    return {
        "schema": "se-subject-vm-thought-event-sg11r7-shortcut-audit-v1",
        "development_seed_is_not_holdout_evidence": True,
        "holdout_seed_derivation": 'uint32_be(sha256(f"<baseline>:SG-11R7:holdout:<index>")[0:4])',
        "holdout_seeds": list(HOLDOUT_SEEDS),
        "candidate_roles_used_to_construct_or_score_null": False,
        "null_family": "31-preregistered-history-correspondence-derangements",
        "null_permutation_count": len(NULL_PERMUTATIONS),
        "all_null_permutations_are_derangements": all(np.all(p != identity) for p in NULL_PERMUTATIONS),
        "all_null_permutations_unique": len({tuple(p.tolist()) for p in NULL_PERMUTATIONS}) == len(NULL_PERMUTATIONS),
        "training_fact_multiset_preserved": True,
        "query_fact_permuted": False,
        "candidate_dag_or_tokens_permuted": False,
        "r5_min_score_unchanged": MIN_SCORE,
        "r5_min_margin_unchanged": MIN_MARGIN,
        "r5_relation_codes_unchanged": True,
        "automatic_runtime_owner_built": False,
        "live_write_authorized": False,
        "behavior_owner_unlocked": False,
    }


def run_smoke(*, output: str | Path | None = None) -> dict[str, Any]:
    development = _run_seed(DEVELOPMENT_SEED, include_invariance=False)
    holdouts = [
        _run_seed(seed, include_invariance=index == 0)
        for index, seed in enumerate(HOLDOUT_SEEDS)
    ]
    canonical_invariance = holdouts[0]["invariance"]
    invariance_pass = bool(
        canonical_invariance is not None
        and all(bool(value) for value in canonical_invariance.values())
    )
    all_holdouts_pass = all(bool(item["seed_gate_pass"]) for item in holdouts)
    gate = bool(all_holdouts_pass and invariance_pass)
    report = {
        "schema": SCHEMA,
        "stage": "SG-11R7",
        "formal_evidence": False,
        "preregister_schema": PREREG_SCHEMA,
        "preregister_sha256": PREREGISTER_SHA256,
        "candidate_space_task_difficulty_shortcut_audit": audit_payload(),
        "frozen_parameters": {
            "baseline_main": BASELINE_MAIN,
            "development_seed": DEVELOPMENT_SEED,
            "holdout_seeds": list(HOLDOUT_SEEDS),
            "training_episodes": TRAINING_EPISODES,
            "evaluation_episodes": EVALUATION_EPISODES,
            "candidate_count": r5.CANDIDATES_PER_EPISODE,
            "null_permutation_count": NULL_PERMUTATION_COUNT,
            "min_score": MIN_SCORE,
            "min_margin": MIN_MARGIN,
        },
        "development": development,
        "holdouts": holdouts,
        "checks": {
            "development_seed_gate_pass": bool(development["seed_gate_pass"]),
            "holdout_seed_pass_count": sum(int(item["seed_gate_pass"]) for item in holdouts),
            "holdout_seed_count": len(holdouts),
            "canonical_holdout_invariance_pass": invariance_pass,
            "all_holdouts_pass": all_holdouts_pass,
        },
        "authorization": {
            "experiment_only_correspondence_null_substrate_qualified": gate,
            "general_no_fallback_attribution": False,
            "automatic_runtime_credit_owner": False,
            "sg11c_live_write_requalification": False,
            "ordinary_runtime_behavioral_learning": False,
        },
        "claim_boundary": (
            "R7 tests one preregistered label-free correspondence-permutation null family. "
            "The null preserves candidate DAG/token history and the training Objective-Fact "
            "multiset while destroying their pairing. Every holdout and recoding control must "
            "pass; failure must be frozen without changing seeds, permutations, R5 gates, or "
            "replacing max-null with a fitted percentile."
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
