"""SG-11R8 preregistered disjoint-history support agreement audit.

R8 does not fit a new scalar rejection threshold.  It keeps the frozen R5
full-history DAG scorer unchanged, then asks whether that same selected runtime
candidate receives repeated evidence from four chronological, non-overlapping
16-episode support blocks.  A candidate is accepted only when its signed score
is positive in every block and it is the strict local winner in at least two
blocks.

The rule is experiment-side and read-only.  Candidate roles are used only for
held-out causal intervention/audit and are never inputs to scoring or acceptance.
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
from . import subject_vm_thought_event_sg11r5_dag_conditioned_credit as r5

SCHEMA = "se-subject-vm-thought-event-sg11r8-disjoint-support-agreement-smoke-v1"
PREREG_SCHEMA = "se-subject-vm-thought-event-sg11r8-disjoint-support-agreement-preregister-v1"
BASELINE_MAIN = "4a29f48b6cd93635c36e3dc155075f861efd14f1"
PREREGISTER_SHA256 = "5be7abcf5046684d28ba1faa720d8e1a5f8d8b4fba9bce27a6196e97058a5b5e"
DEVELOPMENT_SEED = 17101
HOLDOUT_COUNT = 8
TRAINING_EPISODES = 64
EVALUATION_EPISODES = 5
TOTAL_EPISODES = TRAINING_EPISODES + EVALUATION_EPISODES
SUPPORT_BLOCK_EPISODES = 16
SUPPORT_BLOCK_COUNT = 4
MIN_SUPPORT_WINS = 2
MIN_SCORE = r5.MIN_SCORE
MIN_MARGIN = r5.MIN_MARGIN


@dataclass(frozen=True)
class _SupportDAGModel:
    start_tick: int
    stop_tick: int
    cross: np.ndarray
    cross_norm: float
    token_center: np.ndarray
    training_outcomes: int
    training_edge_pairs: int


@dataclass(frozen=True)
class _DisjointSupportSelection:
    selected: bool
    selected_event_id: int
    reason: str
    base_selected: bool
    base_selected_event_id: int
    support_scores_for_base: np.ndarray
    support_winner_event_ids: np.ndarray
    positive_support_count: int
    support_win_count: int
    candidate_event_ids: np.ndarray
    support_score_matrix: np.ndarray


def _holdout_seed(index: int) -> int:
    if not 0 <= int(index) < HOLDOUT_COUNT:
        raise ValueError("SG-11R8 holdout index outside frozen range")
    digest = hashlib.sha256(
        f"{BASELINE_MAIN}:SG-11R8:holdout:{int(index)}".encode()
    ).digest()
    return int.from_bytes(digest[:4], "big")


HOLDOUT_SEEDS = tuple(_holdout_seed(index) for index in range(HOLDOUT_COUNT))
SUPPORT_BLOCKS = tuple(
    (index * SUPPORT_BLOCK_EPISODES, (index + 1) * SUPPORT_BLOCK_EPISODES)
    for index in range(SUPPORT_BLOCK_COUNT)
)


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


def _support_tick_bounds(episode_start: int, episode_stop: int) -> tuple[int, int]:
    if not 0 <= int(episode_start) < int(episode_stop) <= TRAINING_EPISODES:
        raise ValueError("SG-11R8 support episode range is invalid")
    return int(episode_start) * 7 + 1, int(episode_stop) * 7 + 1


def _fit_support_model(
    trace: Any,
    arena: Any,
    *,
    row: int,
    episode_start: int,
    episode_stop: int,
) -> _SupportDAGModel:
    start_tick, stop_tick = _support_tick_bounds(episode_start, episode_stop)
    mask = (
        trace.event_valid[int(row)]
        & (trace.event_tick[int(row)] >= int(start_tick))
        & (trace.event_tick[int(row)] < int(stop_tick))
    )
    slots = np.flatnonzero(mask)
    if slots.size == 0:
        raise ValueError("SG-11R8 support block has no committed events")
    ordered = slots[np.argsort(trace.event_tick[int(row), slots], kind="stable")]
    token_center = np.mean(
        np.asarray(trace.thought_token[int(row), ordered], dtype=np.float64), axis=0
    )
    cross: np.ndarray | None = None
    training_outcomes = 0
    training_pairs = 0
    for outcome_slot in ordered.tolist():
        outcome_tick = int(trace.event_tick[int(row), outcome_slot])
        facts = dag._normalized(dag._trace_fact_vector(trace, int(row), outcome_slot))
        if facts is None:
            continue
        if cross is None:
            cross = np.zeros(
                (trace.token_width, trace.token_width, int(facts.size)),
                dtype=np.float64,
            )
        edges: list[np.ndarray] = []
        for candidate_slot in ordered.tolist():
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
            cross += weight * edge[:, :, None] * facts
        training_outcomes += 1
        training_pairs += len(edges)
    expected = int(episode_stop) - int(episode_start)
    if training_outcomes != expected:
        raise ValueError(
            f"SG-11R8 support block requires exactly {expected} nonzero outcomes; "
            f"observed {training_outcomes}"
        )
    if cross is None:
        raise ValueError("SG-11R8 support block has zero training association")
    cross /= float(training_outcomes)
    cross_norm = float(np.linalg.norm(cross))
    if cross_norm <= 1.0e-12:
        raise ValueError("SG-11R8 support block has zero training association")
    frozen_cross = np.asarray(cross, dtype=np.float64).copy()
    frozen_cross.setflags(write=False)
    frozen_center = np.asarray(token_center, dtype=np.float64).copy()
    frozen_center.setflags(write=False)
    return _SupportDAGModel(
        start_tick=start_tick,
        stop_tick=stop_tick,
        cross=frozen_cross,
        cross_norm=cross_norm,
        token_center=frozen_center,
        training_outcomes=training_outcomes,
        training_edge_pairs=training_pairs,
    )


def _support_scores(
    trace: Any,
    arena: Any,
    batch: SubjectVMHistoricalAttributionCandidateBatch,
    outcome_id: int,
    model: _SupportDAGModel,
) -> np.ndarray:
    row = int(batch.row)
    query_slot = dag._trace_slot(trace, row, int(outcome_id))
    query_facts = dag._normalized(dag._trace_fact_vector(trace, row, query_slot))
    if query_facts is None:
        return np.full(batch.candidate_count, -np.inf, dtype=np.float64)
    result = np.full(batch.candidate_count, -np.inf, dtype=np.float64)
    for index, raw_event_id in enumerate(batch.event_ids.tolist()):
        edge = dag._edge_feature(
            trace,
            arena,
            row=row,
            child_event_id=int(raw_event_id),
            token_center=model.token_center,
        )
        if edge is None:
            continue
        predicted = np.tensordot(edge, model.cross, axes=([0, 1], [0, 1]))
        result[index] = float(
            np.clip(
                float(np.dot(predicted, query_facts) / model.cross_norm),
                -1.0,
                1.0,
            )
        )
    result.setflags(write=False)
    return result


def _base_score(
    trace: Any,
    arena: Any,
    batch: SubjectVMHistoricalAttributionCandidateBatch,
    outcome_id: int,
) -> Any:
    return r5._dag_score(
        trace,
        arena,
        batch,
        outcome_id,
        training_before_tick=TRAINING_EPISODES * 7 + 1,
    )


def _strict_winner_event_id(batch: SubjectVMHistoricalAttributionCandidateBatch, scores: np.ndarray) -> int:
    finite = np.flatnonzero(np.isfinite(scores))
    if finite.size == 0:
        return 0
    ranked = finite[np.argsort(-scores[finite], kind="stable")]
    best = int(ranked[0])
    if ranked.size > 1 and not float(scores[best]) > float(scores[int(ranked[1])]):
        return 0
    return int(batch.event_ids[best])


def _disjoint_support_selection(
    trace: Any,
    arena: Any,
    batch: SubjectVMHistoricalAttributionCandidateBatch,
    outcome_id: int,
    *,
    support_models: tuple[_SupportDAGModel, ...],
) -> _DisjointSupportSelection:
    base = _base_score(trace, arena, batch, outcome_id)
    candidate_ids = np.asarray(batch.event_ids, dtype=np.uint64).copy()
    candidate_ids.setflags(write=False)
    if len(support_models) != SUPPORT_BLOCK_COUNT:
        raise ValueError("SG-11R8 requires exactly four frozen support models")
    score_matrix = np.vstack(
        [_support_scores(trace, arena, batch, outcome_id, model) for model in support_models]
    )
    score_matrix.setflags(write=False)
    winners = np.asarray(
        [_strict_winner_event_id(batch, score_matrix[index]) for index in range(SUPPORT_BLOCK_COUNT)],
        dtype=np.uint64,
    )
    winners.setflags(write=False)
    if not base.selected:
        empty = np.full(SUPPORT_BLOCK_COUNT, -np.inf, dtype=np.float64)
        empty.setflags(write=False)
        return _DisjointSupportSelection(
            selected=False,
            selected_event_id=0,
            reason=f"base-{base.reason}",
            base_selected=False,
            base_selected_event_id=0,
            support_scores_for_base=empty,
            support_winner_event_ids=winners,
            positive_support_count=0,
            support_win_count=0,
            candidate_event_ids=candidate_ids,
            support_score_matrix=score_matrix,
        )
    selected_id = int(base.selected_event_id)
    positions = np.flatnonzero(candidate_ids == np.uint64(selected_id))
    if positions.size != 1:
        raise ValueError("SG-11R8 base selection must resolve exactly once in candidate batch")
    selected_index = int(positions[0])
    selected_scores = np.asarray(score_matrix[:, selected_index], dtype=np.float64).copy()
    selected_scores.setflags(write=False)
    positive_count = int(np.count_nonzero(selected_scores > 0.0))
    win_count = int(np.count_nonzero(winners == np.uint64(selected_id)))
    accepted = bool(
        positive_count == SUPPORT_BLOCK_COUNT and win_count >= MIN_SUPPORT_WINS
    )
    if positive_count != SUPPORT_BLOCK_COUNT:
        reason = "support-sign-disagreement"
    elif win_count < MIN_SUPPORT_WINS:
        reason = "insufficient-disjoint-wins"
    else:
        reason = "selected"
    return _DisjointSupportSelection(
        selected=accepted,
        selected_event_id=selected_id if accepted else 0,
        reason=reason,
        base_selected=True,
        base_selected_event_id=selected_id,
        support_scores_for_base=selected_scores,
        support_winner_event_ids=winners,
        positive_support_count=positive_count,
        support_win_count=win_count,
        candidate_event_ids=candidate_ids,
        support_score_matrix=score_matrix,
    )


def _reindex_batch(
    batch: SubjectVMHistoricalAttributionCandidateBatch, indices: np.ndarray
) -> SubjectVMHistoricalAttributionCandidateBatch:
    return r5._reindex_batch(batch, np.asarray(indices, dtype=np.int64))


def _fit_support_models(trace: Any, arena: Any) -> tuple[_SupportDAGModel, ...]:
    return tuple(
        _fit_support_model(
            trace,
            arena,
            row=0,
            episode_start=start,
            episode_stop=stop,
        )
        for start, stop in SUPPORT_BLOCKS
    )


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
        raise RuntimeError("SG-11R8 runtime history unavailable")
    support_models = _fit_support_models(trace, arena)

    token_trace = token_arena = fact_trace = id_trace = id_arena = None
    token_models = fact_models = id_models = None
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
        token_models = _fit_support_models(token_trace, token_arena)

        fact_trace = r5._recode_facts(trace)
        fact_models = _fit_support_models(fact_trace, arena)

        id_trace = copy.deepcopy(trace)
        id_arena = copy.deepcopy(arena)
        for subject_row in range(id_trace.entity_capacity):
            mask = id_trace.event_valid[subject_row]
            id_trace.event_id[subject_row, mask] += np.uint64(1_000_000_000)
            arena_mask = id_arena.event_valid[subject_row]
            id_arena.event_id[subject_row, arena_mask] += np.uint64(1_000_000_000)
            parents = id_arena.parent_event_id[subject_row]
            parents[parents != 0] += np.uint64(1_000_000_000)
        id_models = _fit_support_models(id_trace, id_arena)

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
        intact = _disjoint_support_selection(
            trace, arena, batch, outcome_id, support_models=support_models
        )
        intact_correct += int(intact.selected_event_id == causal_id)
        keep = np.asarray(
            [index for index in range(batch.candidate_count) if index != causal_index],
            dtype=np.int64,
        )
        cut = _disjoint_support_selection(
            trace,
            arena,
            _reindex_batch(batch, keep),
            outcome_id,
            support_models=support_models,
        )
        cut_none += int(not cut.selected)
        row: dict[str, Any] = {
            "episode": int(episode),
            "causal_candidate_position_ground_truth_only": int(causal_index),
            "intact_selected_event_id": int(intact.selected_event_id),
            "intact_correct": bool(intact.selected_event_id == causal_id),
            "intact_reason": intact.reason,
            "base_selected_event_id": int(intact.base_selected_event_id),
            "support_scores_for_base": intact.support_scores_for_base.astype(float).tolist(),
            "support_winner_event_ids": intact.support_winner_event_ids.astype(int).tolist(),
            "positive_support_count": int(intact.positive_support_count),
            "support_win_count": int(intact.support_win_count),
            "causal_cut_selected": bool(cut.selected),
            "causal_cut_selected_event_id": int(cut.selected_event_id),
            "causal_cut_reason": cut.reason,
            "causal_cut_base_selected_event_id": int(cut.base_selected_event_id),
            "causal_cut_positive_support_count": int(cut.positive_support_count),
            "causal_cut_support_win_count": int(cut.support_win_count),
        }
        if include_invariance:
            permutation = np.asarray([3, 0, 4, 1, 2], dtype=np.int64)
            permuted = _disjoint_support_selection(
                trace,
                arena,
                _reindex_batch(batch, permutation),
                outcome_id,
                support_models=support_models,
            )
            assert token_trace is not None and token_arena is not None and token_models is not None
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
            token_recoded = _disjoint_support_selection(
                token_trace,
                token_arena,
                token_batch,
                outcome_id,
                support_models=token_models,
            )
            assert fact_trace is not None and fact_models is not None
            fact_recoded = _disjoint_support_selection(
                fact_trace, arena, batch, outcome_id, support_models=fact_models
            )
            assert id_trace is not None and id_arena is not None and id_models is not None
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
            id_recoded = _disjoint_support_selection(
                id_trace,
                id_arena,
                id_batch,
                int(outcome_id + 1_000_000_000),
                support_models=id_models,
            )
            checks = {
                "candidate_permutation_invariant": permuted.selected_event_id == intact.selected_event_id,
                "token_orthogonal_recoding_invariant": token_recoded.selected_event_id == intact.selected_event_id,
                "fact_orthogonal_recoding_invariant": fact_recoded.selected_event_id == intact.selected_event_id,
                "event_id_affine_recoding_invariant": (
                    (id_recoded.selected_event_id == 0 and intact.selected_event_id == 0)
                    or id_recoded.selected_event_id - 1_000_000_000 == intact.selected_event_id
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
        "support_training_outcomes": [model.training_outcomes for model in support_models],
        "support_training_edge_pairs": [model.training_edge_pairs for model in support_models],
        "evaluations": evaluations,
        "invariance": invariance if include_invariance else None,
    }


def audit_payload() -> dict[str, Any]:
    relation_block_correlations = []
    for start, stop in SUPPORT_BLOCKS:
        relation_block_correlations.append(
            [
                float(
                    np.mean(
                        r5._TRAINING_RELATION_SIGN[start:stop, role]
                        * r5._TRAINING_CONSEQUENCE[start:stop]
                    )
                )
                for role in range(r5.CANDIDATES_PER_EPISODE)
            ]
        )
    return {
        "schema": "se-subject-vm-thought-event-sg11r8-disjoint-support-shortcut-audit-v1",
        "development_seed_is_not_holdout_evidence": True,
        "holdout_seed_derivation": 'uint32_be(sha256(f"<baseline>:SG-11R8:holdout:<index>")[0:4])',
        "holdout_seeds": list(HOLDOUT_SEEDS),
        "support_blocks": [list(block) for block in SUPPORT_BLOCKS],
        "support_blocks_are_disjoint": True,
        "support_block_outcomes": SUPPORT_BLOCK_EPISODES,
        "support_block_relation_consequence_correlations_ground_truth_audit_only": relation_block_correlations,
        "candidate_roles_used_to_fit_or_accept": False,
        "new_fitted_numeric_threshold": False,
        "all_support_scores_must_be_strictly_positive": True,
        "minimum_independent_support_wins": MIN_SUPPORT_WINS,
        "r5_min_score_unchanged": MIN_SCORE,
        "r5_min_margin_unchanged": MIN_MARGIN,
        "automatic_runtime_owner_built": False,
        "live_write_authorized": False,
        "behavior_owner_unlocked": False,
    }


def run_smoke(*, output: str | Path | None = None) -> dict[str, Any]:
    prereg_path = Path("protocols/decisions/subject_vm_thought_event_sg11r8_disjoint_support_agreement_preregister_v1.json")
    actual_prereg = hashlib.sha256(prereg_path.read_bytes()).hexdigest()
    if actual_prereg != PREREGISTER_SHA256:
        raise ValueError("SG-11R8 preregistration checksum mismatch")
    development = _run_seed(DEVELOPMENT_SEED, include_invariance=False)
    holdouts = [
        _run_seed(seed, include_invariance=index == 0)
        for index, seed in enumerate(HOLDOUT_SEEDS)
    ]
    canonical = holdouts[0]
    pass_count = sum(int(item["seed_gate_pass"]) for item in holdouts)
    canonical_invariance = bool(
        canonical["invariance"] is not None
        and all(bool(value) for value in canonical["invariance"].values())
    )
    support_counts_exact = all(
        item["support_training_outcomes"]
        == [SUPPORT_BLOCK_EPISODES] * SUPPORT_BLOCK_COUNT
        for item in [development, *holdouts]
    )
    all_holdouts_pass = bool(
        pass_count == HOLDOUT_COUNT and canonical_invariance and support_counts_exact
    )
    report = {
        "schema": SCHEMA,
        "stage": "SG-11R8",
        "formal_evidence": False,
        "baseline_main": BASELINE_MAIN,
        "preregister_sha256": PREREGISTER_SHA256,
        "candidate_space_task_difficulty_shortcut_audit": audit_payload(),
        "development": development,
        "holdouts": holdouts,
        "checks": {
            "holdout_seed_count": len(holdouts),
            "holdout_seed_pass_count": pass_count,
            "canonical_holdout_invariance_pass": canonical_invariance,
            "all_support_blocks_have_exactly_16_nonzero_outcomes": support_counts_exact,
            "all_holdouts_pass": all_holdouts_pass,
        },
        "authorization": {
            "experiment_only_disjoint_support_competition_substrate_qualified": all_holdouts_pass,
            "automatic_runtime_credit_owner": False,
            "sg11c_live_write_requalification": False,
            "ordinary_runtime_behavioral_learning": False,
            "general_causal_attribution": False,
        },
        "claim_boundary": (
            "R8 tests whether the same R5 credit repeats across disjoint endogenous history support. "
            "A passing holdout panel would authorize only an experiment-side evidence-competition "
            "substrate; a failing seed freezes a negative result and forbids block/gate/seed rescue."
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
