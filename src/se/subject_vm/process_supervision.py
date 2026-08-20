"""Bounded training-time process supervision for cognition-step credit.

This module is deliberately outside the ordinary Simulation feedback loop.  It
provides a default-off training scaffold that can bind an assessor record to the
local eligibility contribution of one already-identified cognition step.

It is not a Teacher/Q/value owner.  Manual/task and objective assessors may be
used as direct supervision in this first contract.  Knowledge/social/self
assessments remain provenance-bearing evidence and are rejected by the direct
update helper until a learned reliability/interpretation route is qualified.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .storage import LOCAL_ELIGIBILITY_FLAG, SubjectVMStorage

PROCESS_ASSESSOR_MANUAL_TASK = np.uint8(1)
PROCESS_ASSESSOR_OBJECTIVE = np.uint8(2)
PROCESS_ASSESSOR_KNOWLEDGE_ENTITY = np.uint8(3)
PROCESS_ASSESSOR_SELF = np.uint8(4)
PROCESS_ASSESSOR_KINDS = (
    PROCESS_ASSESSOR_MANUAL_TASK,
    PROCESS_ASSESSOR_OBJECTIVE,
    PROCESS_ASSESSOR_KNOWLEDGE_ENTITY,
    PROCESS_ASSESSOR_SELF,
)

PROCESS_ASPECT_THOUGHT = np.uint8(1)
PROCESS_ASPECT_REQUEST = np.uint8(2)
PROCESS_ASPECT_PREDICTION = np.uint8(3)
PROCESS_ASPECT_TERMINAL = np.uint8(4)
PROCESS_ASPECT_KINDS = (
    PROCESS_ASPECT_THOUGHT,
    PROCESS_ASPECT_REQUEST,
    PROCESS_ASPECT_PREDICTION,
    PROCESS_ASPECT_TERMINAL,
)


@dataclass(frozen=True)
class SubjectVMProcessEligibilitySnapshotBatch:
    """Ephemeral step-local eligibility contribution keyed by cognition identity."""

    tick: int
    rows: np.ndarray
    target_event_ids: np.ndarray
    cognition_ordinals: np.ndarray
    node_values: np.ndarray
    edge_values: np.ndarray

    @property
    def size(self) -> int:
        return int(np.asarray(self.rows).size)

    def validate(self, storage: SubjectVMStorage) -> None:
        count = self.size
        rows = np.asarray(self.rows, dtype=np.int32)
        event_ids = np.asarray(self.target_event_ids, dtype=np.uint64)
        ordinals = np.asarray(self.cognition_ordinals, dtype=np.uint8)
        node = np.asarray(self.node_values, dtype=np.float32)
        edge = np.asarray(self.edge_values, dtype=np.float32)
        if self.tick < 0:
            raise ValueError("process eligibility tick must be nonnegative")
        if rows.shape != (count,) or event_ids.shape != (count,) or ordinals.shape != (count,):
            raise ValueError("process eligibility identity vectors must align")
        if node.shape != (count, storage.node_capacity):
            raise ValueError("process eligibility node shape mismatch")
        if edge.shape != (count, storage.edge_capacity):
            raise ValueError("process eligibility edge shape mismatch")
        if count and (
            np.any(rows < 0)
            or np.any(rows >= storage.entity_capacity)
            or np.any(event_ids == 0)
            or np.any(ordinals == 0)
            or np.any(~np.isfinite(node))
            or np.any(~np.isfinite(edge))
        ):
            raise ValueError("process eligibility snapshot contains invalid values")
        keys = list(zip(rows.tolist(), event_ids.astype(object).tolist(), ordinals.astype(int).tolist()))
        if len(set(keys)) != len(keys):
            raise ValueError("process eligibility cognition identities must be unique")


@dataclass(frozen=True)
class SubjectVMProcessAssessmentBatch:
    """Provenance-bearing assessment of already-produced cognition steps."""

    tick: int
    rows: np.ndarray
    target_event_ids: np.ndarray
    cognition_ordinals: np.ndarray
    aspect_kinds: np.ndarray
    assessor_source_kinds: np.ndarray
    assessor_subject_ids: np.ndarray
    score_values: np.ndarray
    score_mask: np.ndarray
    evidence: np.ndarray
    provenance_event_ids: np.ndarray
    delay_ticks: np.ndarray

    @property
    def size(self) -> int:
        return int(np.asarray(self.rows).size)

    def validate(self, storage: SubjectVMStorage) -> None:
        count = self.size
        rows = np.asarray(self.rows, dtype=np.int32)
        event_ids = np.asarray(self.target_event_ids, dtype=np.uint64)
        ordinals = np.asarray(self.cognition_ordinals, dtype=np.uint8)
        aspects = np.asarray(self.aspect_kinds, dtype=np.uint8)
        sources = np.asarray(self.assessor_source_kinds, dtype=np.uint8)
        source_subjects = np.asarray(self.assessor_subject_ids, dtype=np.uint64)
        scores = np.asarray(self.score_values, dtype=np.float32)
        mask = np.asarray(self.score_mask, dtype=bool)
        evidence = np.asarray(self.evidence, dtype=np.float32)
        provenance = np.asarray(self.provenance_event_ids, dtype=np.uint64)
        delays = np.asarray(self.delay_ticks, dtype=np.uint32)
        if self.tick < 0:
            raise ValueError("process assessment tick must be nonnegative")
        vectors = (rows, event_ids, ordinals, aspects, sources, source_subjects, evidence, provenance, delays)
        if any(value.shape != (count,) for value in vectors):
            raise ValueError("process assessment identity/provenance vectors must align")
        if scores.ndim != 2 or scores.shape[0] != count or mask.shape != scores.shape or scores.shape[1] == 0:
            raise ValueError("process assessment score vector/mask shape mismatch")
        if count and (
            np.any(rows < 0)
            or np.any(rows >= storage.entity_capacity)
            or np.any(event_ids == 0)
            or np.any(ordinals == 0)
            or np.any(~np.isin(aspects, np.asarray(PROCESS_ASPECT_KINDS, dtype=np.uint8)))
            or np.any(~np.isin(sources, np.asarray(PROCESS_ASSESSOR_KINDS, dtype=np.uint8)))
            or np.any(~np.isfinite(scores))
            or np.any((scores < -1.0) | (scores > 1.0))
            or np.any(~np.isfinite(evidence))
            or np.any((evidence <= 0.0) | (evidence > 1.0))
            or np.any(np.sum(mask, axis=1) != 1)
        ):
            raise ValueError("process assessment contains invalid values")
        # Non-entity assessors use subject id 0; knowledge/self require an explicit source subject.
        entity_source = np.isin(
            sources,
            np.asarray((PROCESS_ASSESSOR_KNOWLEDGE_ENTITY, PROCESS_ASSESSOR_SELF), dtype=np.uint8),
        )
        if np.any(entity_source & (source_subjects == 0)):
            raise ValueError("knowledge/self process assessor requires source subject identity")
        keys = list(zip(rows.tolist(), event_ids.astype(object).tolist(), ordinals.astype(int).tolist()))
        if len(set(keys)) != len(keys):
            raise ValueError("process assessment cognition identities must be unique")


@dataclass(frozen=True)
class SubjectVMDirectProcessSupervisionBatch:
    tick: int
    rows: np.ndarray
    target_event_ids: np.ndarray
    cognition_ordinals: np.ndarray
    signed_scores: np.ndarray
    updated_nodes: np.ndarray
    updated_edges: np.ndarray
    applied_l1_delta: np.ndarray


def capture_process_eligibility_delta(
    storage: SubjectVMStorage,
    *,
    rows: np.ndarray,
    target_event_ids: np.ndarray,
    cognition_ordinals: np.ndarray,
    before_node_values: np.ndarray,
    before_edge_values: np.ndarray,
    tick: int,
) -> SubjectVMProcessEligibilitySnapshotBatch:
    """Capture only the net local-eligibility contribution of one cognition step."""
    normalized = storage._rows(np.asarray(rows, dtype=np.int32))
    before_node = np.asarray(before_node_values, dtype=np.float32)
    before_edge = np.asarray(before_edge_values, dtype=np.float32)
    if before_node.shape != (normalized.size, storage.node_capacity):
        raise ValueError("process eligibility before-node shape mismatch")
    if before_edge.shape != (normalized.size, storage.edge_capacity):
        raise ValueError("process eligibility before-edge shape mismatch")
    batch = SubjectVMProcessEligibilitySnapshotBatch(
        tick=int(tick),
        rows=normalized.copy(),
        target_event_ids=np.asarray(target_event_ids, dtype=np.uint64).copy(),
        cognition_ordinals=np.asarray(cognition_ordinals, dtype=np.uint8).copy(),
        node_values=(storage.node_eligibility_value[normalized] - before_node).astype(np.float32),
        edge_values=(storage.eligibility_value[normalized] - before_edge).astype(np.float32),
    )
    batch.validate(storage)
    return batch


def _single_active_score(assessment: SubjectVMProcessAssessmentBatch, index: int) -> float:
    mask = np.asarray(assessment.score_mask[index], dtype=bool)
    scores = np.asarray(assessment.score_values[index], dtype=np.float32)
    return float(scores[np.flatnonzero(mask)[0]])


def apply_direct_process_supervision(
    storage: SubjectVMStorage,
    *,
    snapshot: SubjectVMProcessEligibilitySnapshotBatch,
    assessment: SubjectVMProcessAssessmentBatch,
    step_scale: float,
) -> SubjectVMDirectProcessSupervisionBatch:
    """Apply explicit training-only process supervision to exact step-local credit.

    Only manual/task and objective assessors are directly authoritative in this
    contract.  Knowledge/social/self assessments must first obtain a learned or
    otherwise separately qualified reliability/interpretation route.
    """
    snapshot.validate(storage)
    assessment.validate(storage)
    if not np.isfinite(step_scale) or float(step_scale) <= 0.0:
        raise ValueError("direct process supervision step_scale must be positive and finite")
    if snapshot.size != assessment.size:
        raise ValueError("process supervision snapshot/assessment size mismatch")
    skeys = list(zip(snapshot.rows.tolist(), snapshot.target_event_ids.astype(object).tolist(), snapshot.cognition_ordinals.astype(int).tolist()))
    akeys = list(zip(assessment.rows.tolist(), assessment.target_event_ids.astype(object).tolist(), assessment.cognition_ordinals.astype(int).tolist()))
    if skeys != akeys:
        raise ValueError("process supervision assessment must bind exact cognition identity")
    direct_sources = np.isin(
        np.asarray(assessment.assessor_source_kinds, dtype=np.uint8),
        np.asarray((PROCESS_ASSESSOR_MANUAL_TASK, PROCESS_ASSESSOR_OBJECTIVE), dtype=np.uint8),
    )
    if not np.all(direct_sources):
        raise ValueError("knowledge/self assessment is evidence-only until reliability route is qualified")

    cfg = storage.cfg.feedback_plasticity
    if not cfg.enabled:
        raise ValueError("direct process supervision requires configured learned-delta bounds")
    count = snapshot.size
    updated_nodes = np.zeros(count, dtype=np.uint32)
    updated_edges = np.zeros(count, dtype=np.uint32)
    applied_l1 = np.zeros(count, dtype=np.float32)
    signed_scores = np.zeros(count, dtype=np.float32)

    for i in range(count):
        row = int(snapshot.rows[i])
        score = _single_active_score(assessment, i) * float(assessment.evidence[i])
        signed_scores[i] = np.float32(score)
        node_eff = np.asarray(snapshot.node_values[i], dtype=np.float64)
        edge_eff = np.asarray(snapshot.edge_values[i], dtype=np.float64)
        node_mask = (
            storage.node_expressed[row]
            & ((storage.node_plasticity_flags[row] & LOCAL_ELIGIBILITY_FLAG) != 0)
            & (node_eff != 0.0)
        )
        edge_mask = (
            storage.edge_expressed[row]
            & ((storage.plasticity_flags[row] & LOCAL_ELIGIBILITY_FLAG) != 0)
            & (edge_eff != 0.0)
        )
        node_indices = np.flatnonzero(node_mask)
        edge_indices = np.flatnonzero(edge_mask)
        node_delta = node_eff[node_indices] * score * float(step_scale)
        edge_delta = edge_eff[edge_indices] * score * float(step_scale)
        if node_delta.size:
            node_delta = np.clip(node_delta, -float(cfg.node_bias_delta_clip), float(cfg.node_bias_delta_clip))
        if edge_delta.size:
            edge_delta = np.clip(edge_delta, -float(cfg.edge_forward_gate_delta_clip), float(cfg.edge_forward_gate_delta_clip))
        l1 = float(np.sum(np.abs(node_delta), dtype=np.float64) + np.sum(np.abs(edge_delta), dtype=np.float64))
        scale = 1.0 if l1 == 0.0 or l1 <= float(cfg.max_l1_delta_per_tick) else float(cfg.max_l1_delta_per_tick) / l1
        node_delta *= scale
        edge_delta *= scale
        row_l1 = 0.0
        for j, node in enumerate(node_indices.tolist()):
            base = float(storage.node_bias[row, node])
            current = base + float(storage.node_learned_bias_delta[row, node])
            next_value = float(np.clip(current + float(node_delta[j]), -float(cfg.node_bias_bound), float(cfg.node_bias_bound)))
            applied = next_value - current
            if applied:
                storage.node_learned_bias_delta[row, node] = np.float32(next_value - base)
                updated_nodes[i] += np.uint32(1)
                row_l1 += abs(applied)
        for j, edge in enumerate(edge_indices.tolist()):
            base = float(storage.edge_forward_gate[row, edge])
            current = base + float(storage.edge_learned_forward_gate_delta[row, edge])
            next_value = float(np.clip(current + float(edge_delta[j]), -float(cfg.edge_forward_gate_bound), float(cfg.edge_forward_gate_bound)))
            applied = next_value - current
            if applied:
                storage.edge_learned_forward_gate_delta[row, edge] = np.float32(next_value - base)
                updated_edges[i] += np.uint32(1)
                row_l1 += abs(applied)
        applied_l1[i] = np.float32(row_l1)

    return SubjectVMDirectProcessSupervisionBatch(
        tick=int(assessment.tick),
        rows=np.asarray(snapshot.rows, dtype=np.int32).copy(),
        target_event_ids=np.asarray(snapshot.target_event_ids, dtype=np.uint64).copy(),
        cognition_ordinals=np.asarray(snapshot.cognition_ordinals, dtype=np.uint8).copy(),
        signed_scores=signed_scores,
        updated_nodes=updated_nodes,
        updated_edges=updated_edges,
        applied_l1_delta=applied_l1,
    )


__all__ = [
    "PROCESS_ASSESSOR_MANUAL_TASK",
    "PROCESS_ASSESSOR_OBJECTIVE",
    "PROCESS_ASSESSOR_KNOWLEDGE_ENTITY",
    "PROCESS_ASSESSOR_SELF",
    "PROCESS_ASPECT_THOUGHT",
    "PROCESS_ASPECT_REQUEST",
    "PROCESS_ASPECT_PREDICTION",
    "PROCESS_ASPECT_TERMINAL",
    "SubjectVMProcessEligibilitySnapshotBatch",
    "SubjectVMProcessAssessmentBatch",
    "SubjectVMDirectProcessSupervisionBatch",
    "capture_process_eligibility_delta",
    "apply_direct_process_supervision",
]
