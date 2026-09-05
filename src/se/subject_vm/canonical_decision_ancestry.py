"""Value-neutral provenance for one final canonical Action decision.

The carrier reuses the existing sampled-policy causal-ancestry eligibility
calculation.  It captures only the net policy-eligibility marks produced by one
body-policy sample, then binds those marks to the ordinary canonical Action
intent identity after control arbitration.  It never reads world consequence,
interprets value, updates learned parameters, or changes Action/world state.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np




def _immutable_array(value: Any, *, dtype: Any) -> np.ndarray:
    out = np.asarray(value, dtype=dtype).copy()
    out.setflags(write=False)
    return out


@dataclass(frozen=True)
class SubjectVMCanonicalDecisionCausalAncestryPendingBatch:
    """Step-local net causal marks awaiting canonical intent identity."""

    tick: int
    rows: np.ndarray
    owner_entity_ids: np.ndarray
    owner_subject_ids: np.ndarray
    sampled_actions: np.ndarray
    node_marks: np.ndarray
    node_fast_marks: np.ndarray
    edge_marks: np.ndarray
    edge_fast_marks: np.ndarray

    @property
    def size(self) -> int:
        return int(np.asarray(self.rows).size)

    def validate(self) -> None:
        count = self.size
        rows = np.asarray(self.rows, dtype=np.int32)
        entities = np.asarray(self.owner_entity_ids, dtype=np.uint64)
        subjects = np.asarray(self.owner_subject_ids, dtype=np.uint64)
        sampled = np.asarray(self.sampled_actions, dtype=np.int16)
        node = np.asarray(self.node_marks, dtype=np.float32)
        node_fast = np.asarray(self.node_fast_marks, dtype=np.float32)
        edge = np.asarray(self.edge_marks, dtype=np.float32)
        edge_fast = np.asarray(self.edge_fast_marks, dtype=np.float32)
        if self.tick < 0:
            raise ValueError("canonical decision ancestry tick must be non-negative")
        if (
            rows.shape != (count,)
            or entities.shape != (count,)
            or subjects.shape != (count,)
            or sampled.shape != (count,)
        ):
            raise ValueError("canonical decision ancestry identity vectors must align")
        if node.ndim != 2 or node.shape[0] != count or node_fast.shape != node.shape:
            raise ValueError("canonical decision ancestry node marks must align")
        if edge.ndim != 2 or edge.shape[0] != count or edge_fast.shape != edge.shape:
            raise ValueError("canonical decision ancestry edge marks must align")
        if count and (
            np.any(rows < 0)
            or np.unique(rows).size != count
            or np.any(entities == 0)
            or np.any(subjects == 0)
            or np.any(sampled < 0)
            or np.any(sampled >= 8)
            or np.any(~np.isfinite(node))
            or np.any(~np.isfinite(node_fast))
            or np.any(~np.isfinite(edge))
            or np.any(~np.isfinite(edge_fast))
        ):
            raise ValueError("canonical decision ancestry pending batch is invalid")


@dataclass(frozen=True)
class SubjectVMCanonicalDecisionCausalAncestryBatch:
    """Canonical event-keyed causal ancestry for exact body-owned Actions."""

    tick: int
    rows: np.ndarray
    owner_entity_ids: np.ndarray
    owner_subject_ids: np.ndarray
    event_ids: np.ndarray
    sampled_actions: np.ndarray
    final_actions: np.ndarray
    controller_kinds: np.ndarray
    node_marks: np.ndarray
    node_fast_marks: np.ndarray
    edge_marks: np.ndarray
    edge_fast_marks: np.ndarray

    @property
    def size(self) -> int:
        return int(np.asarray(self.rows).size)

    def validate(self) -> None:
        count = self.size
        rows = np.asarray(self.rows, dtype=np.int32)
        entities = np.asarray(self.owner_entity_ids, dtype=np.uint64)
        subjects = np.asarray(self.owner_subject_ids, dtype=np.uint64)
        events = np.asarray(self.event_ids, dtype=np.uint64)
        sampled = np.asarray(self.sampled_actions, dtype=np.int16)
        final = np.asarray(self.final_actions, dtype=np.int16)
        kinds = np.asarray(self.controller_kinds, dtype=np.uint8)
        vectors = (rows, entities, subjects, events, sampled, final, kinds)
        if any(value.shape != (count,) for value in vectors):
            raise ValueError("canonical decision ancestry vectors must align")
        node = np.asarray(self.node_marks, dtype=np.float32)
        node_fast = np.asarray(self.node_fast_marks, dtype=np.float32)
        edge = np.asarray(self.edge_marks, dtype=np.float32)
        edge_fast = np.asarray(self.edge_fast_marks, dtype=np.float32)
        if node.ndim != 2 or node.shape[0] != count or node_fast.shape != node.shape:
            raise ValueError("canonical decision ancestry node marks must align")
        if edge.ndim != 2 or edge.shape[0] != count or edge_fast.shape != edge.shape:
            raise ValueError("canonical decision ancestry edge marks must align")
        if count and (
            np.any(rows < 0)
            or np.unique(rows).size != count
            or np.any(entities == 0)
            or np.any(subjects == 0)
            or np.any(events == 0)
            or np.unique(events).size != count
            or np.any(sampled != final)
            or np.any(~np.isfinite(node))
            or np.any(~np.isfinite(node_fast))
            or np.any(~np.isfinite(edge))
            or np.any(~np.isfinite(edge_fast))
        ):
            raise ValueError("canonical decision ancestry batch is invalid")


def capture_canonical_decision_causal_ancestry(
    *,
    tick: int,
    rows: np.ndarray,
    sampled_actions: np.ndarray,
    owner_entity_ids: np.ndarray,
    owner_subject_ids: np.ndarray,
    before_node: np.ndarray,
    after_node: np.ndarray,
    before_node_fast: np.ndarray,
    after_node_fast: np.ndarray,
    before_edge: np.ndarray,
    after_edge: np.ndarray,
    before_edge_fast: np.ndarray,
    after_edge_fast: np.ndarray,
) -> SubjectVMCanonicalDecisionCausalAncestryPendingBatch:
    """Capture only the net marks written by one existing policy commit."""
    batch = SubjectVMCanonicalDecisionCausalAncestryPendingBatch(
        tick=int(tick),
        rows=_immutable_array(rows, dtype=np.int32),
        owner_entity_ids=_immutable_array(owner_entity_ids, dtype=np.uint64),
        owner_subject_ids=_immutable_array(owner_subject_ids, dtype=np.uint64),
        sampled_actions=_immutable_array(sampled_actions, dtype=np.int16),
        node_marks=_immutable_array(
            np.asarray(after_node, dtype=np.float32) - np.asarray(before_node, dtype=np.float32),
            dtype=np.float32,
        ),
        node_fast_marks=_immutable_array(
            np.asarray(after_node_fast, dtype=np.float32)
            - np.asarray(before_node_fast, dtype=np.float32),
            dtype=np.float32,
        ),
        edge_marks=_immutable_array(
            np.asarray(after_edge, dtype=np.float32) - np.asarray(before_edge, dtype=np.float32),
            dtype=np.float32,
        ),
        edge_fast_marks=_immutable_array(
            np.asarray(after_edge_fast, dtype=np.float32)
            - np.asarray(before_edge_fast, dtype=np.float32),
            dtype=np.float32,
        ),
    )
    batch.validate()
    return batch


def exact_body_owned_intent_mask(
    intents: Any, *, body_controller_kind: int
) -> np.ndarray:
    """Return rows with exact single-contributor post-arbitration body ownership.

    This is the canonical fail-closed ownership predicate for consumers that
    need to know whether an already-finalized Action is exclusively owned by
    the body's ordinary Subject controller.  It deliberately assigns no value
    to the Action or contributor; incomplete/mixed provenance simply yields
    ``False`` while ordinary Action execution remains untouched.
    """
    count = int(np.asarray(getattr(intents, "intent_id", ())).size)
    mask = np.zeros(count, dtype=bool)
    if count == 0:
        return mask
    intent_rows = np.asarray(getattr(intents, "carrier_index", ()), dtype=np.int32)
    event_ids = np.asarray(getattr(intents, "intent_id", ()), dtype=np.uint64)
    entity_ids = np.asarray(getattr(intents, "carrier_id", ()), dtype=np.uint64)
    final_actions = np.asarray(getattr(intents, "action", ()), dtype=np.int16)
    proposer = getattr(intents, "proposer_subject_id", None)
    kinds = getattr(intents, "controller_kind", None)
    contributors = getattr(intents, "contributor_subject_ids", None)
    contributor_kinds = getattr(intents, "contributor_controller_kinds", None)
    weights = getattr(intents, "contribution_weights", None)
    heuristic = getattr(intents, "heuristic_control", None)
    autonomy = getattr(intents, "autonomy_control", None)
    if (
        intent_rows.shape != (count,)
        or event_ids.shape != (count,)
        or entity_ids.shape != (count,)
        or final_actions.shape != (count,)
        or np.unique(intent_rows).size != count
        or np.any(event_ids == 0)
        or np.unique(event_ids).size != count
        or proposer is None
        or kinds is None
        or contributors is None
        or contributor_kinds is None
        or weights is None
    ):
        return mask
    proposer = np.asarray(proposer, dtype=np.uint64)
    kinds = np.asarray(kinds, dtype=np.uint8)
    contributors = np.asarray(contributors, dtype=np.uint64)
    contributor_kinds = np.asarray(contributor_kinds, dtype=np.uint8)
    weights = np.asarray(weights, dtype=np.float32)
    heuristic_values = (
        np.zeros(count, dtype=bool)
        if heuristic is None
        else np.asarray(heuristic, dtype=bool)
    )
    autonomy_values = (
        np.zeros(count, dtype=bool)
        if autonomy is None
        else np.asarray(autonomy, dtype=bool)
    )
    if not (
        proposer.shape == (count,)
        and kinds.shape == (count,)
        and contributors.ndim == 2
        and contributors.shape[0] == count
        and contributor_kinds.shape == contributors.shape
        and weights.shape == contributors.shape
        and heuristic_values.shape == (count,)
        and autonomy_values.shape == (count,)
    ):
        return mask
    for pos in range(count):
        if (
            int(entity_ids[pos]) == 0
            or int(proposer[pos]) == 0
            or int(kinds[pos]) != int(body_controller_kind)
            or bool(heuristic_values[pos])
            or bool(autonomy_values[pos])
        ):
            continue
        row_weights = weights[pos]
        nonzero = np.flatnonzero(row_weights > 0.0)
        if nonzero.size != 1:
            continue
        source = int(nonzero[0])
        if (
            np.isfinite(row_weights[source])
            and float(row_weights[source]) == 1.0
            and int(contributors[pos, source]) == int(proposer[pos])
            and int(contributor_kinds[pos, source]) == int(body_controller_kind)
        ):
            mask[pos] = True
    return mask


def bind_canonical_decision_causal_ancestry(
    pending: SubjectVMCanonicalDecisionCausalAncestryPendingBatch,
    intents: Any,
    *,
    body_controller_kind: int,
) -> SubjectVMCanonicalDecisionCausalAncestryBatch:
    """Bind exact body-owned rows to the existing canonical Action intent ID.

    Rows with incomplete/ambiguous controller provenance, controller replacement,
    changed Action, or invalid event identity are omitted rather than guessed.
    """
    pending.validate()
    count = int(np.asarray(intents.intent_id).size)
    intent_rows = np.asarray(intents.carrier_index, dtype=np.int32)
    event_ids = np.asarray(intents.intent_id, dtype=np.uint64)
    entity_ids = np.asarray(intents.carrier_id, dtype=np.uint64)
    final_actions = np.asarray(intents.action, dtype=np.int16)
    proposer = getattr(intents, "proposer_subject_id", None)
    kinds = getattr(intents, "controller_kind", None)
    exact_owner = exact_body_owned_intent_mask(
        intents, body_controller_kind=body_controller_kind
    )
    position_by_row = (
        {int(row): pos for pos, row in enumerate(intent_rows.tolist())}
        if intent_rows.shape == (count,) and np.unique(intent_rows).size == count
        else {}
    )
    accepted_positions: list[int] = []
    pending_positions: list[int] = []
    pending_entities = np.asarray(pending.owner_entity_ids, dtype=np.uint64)
    pending_subjects = np.asarray(pending.owner_subject_ids, dtype=np.uint64)
    pending_actions = np.asarray(pending.sampled_actions, dtype=np.int16)
    proposer_values = (
        np.asarray(proposer, dtype=np.uint64)
        if proposer is not None and np.asarray(proposer).shape == (count,)
        else np.zeros(count, dtype=np.uint64)
    )
    for pending_pos, row in enumerate(np.asarray(pending.rows, dtype=np.int32).tolist()):
        intent_pos = position_by_row.get(int(row))
        if intent_pos is None or not bool(exact_owner[intent_pos]):
            continue
        if (
            int(final_actions[intent_pos]) != int(pending_actions[pending_pos])
            or int(entity_ids[intent_pos]) != int(pending_entities[pending_pos])
            or int(proposer_values[intent_pos]) != int(pending_subjects[pending_pos])
        ):
            continue
        accepted_positions.append(intent_pos)
        pending_positions.append(pending_pos)

    ip = np.asarray(accepted_positions, dtype=np.int32)
    pp = np.asarray(pending_positions, dtype=np.int32)
    if ip.size:
        rows_out = intent_rows[ip]
        entities_out = entity_ids[ip]
        subjects_out = proposer_values[ip]
        events_out = event_ids[ip]
        final_out = final_actions[ip]
        sampled_out = pending_actions[pp]
        kind_values = np.asarray(kinds, dtype=np.uint8)
    else:
        rows_out = np.empty(0, dtype=np.int32)
        entities_out = np.empty(0, dtype=np.uint64)
        subjects_out = np.empty(0, dtype=np.uint64)
        events_out = np.empty(0, dtype=np.uint64)
        sampled_out = np.empty(0, dtype=np.int16)
        final_out = np.empty(0, dtype=np.int16)
        kind_values = np.empty(0, dtype=np.uint8)

    batch = SubjectVMCanonicalDecisionCausalAncestryBatch(
        tick=int(pending.tick),
        rows=_immutable_array(rows_out, dtype=np.int32),
        owner_entity_ids=_immutable_array(entities_out, dtype=np.uint64),
        owner_subject_ids=_immutable_array(subjects_out, dtype=np.uint64),
        event_ids=_immutable_array(events_out, dtype=np.uint64),
        sampled_actions=_immutable_array(sampled_out, dtype=np.int16),
        final_actions=_immutable_array(final_out, dtype=np.int16),
        controller_kinds=_immutable_array(
            kind_values[ip] if ip.size else np.empty(0, dtype=np.uint8), dtype=np.uint8
        ),
        node_marks=_immutable_array(np.asarray(pending.node_marks)[pp], dtype=np.float32),
        node_fast_marks=_immutable_array(np.asarray(pending.node_fast_marks)[pp], dtype=np.float32),
        edge_marks=_immutable_array(np.asarray(pending.edge_marks)[pp], dtype=np.float32),
        edge_fast_marks=_immutable_array(np.asarray(pending.edge_fast_marks)[pp], dtype=np.float32),
    )
    batch.validate()
    return batch


__all__ = [
    "SubjectVMCanonicalDecisionCausalAncestryPendingBatch",
    "SubjectVMCanonicalDecisionCausalAncestryBatch",
    "capture_canonical_decision_causal_ancestry",
    "exact_body_owned_intent_mask",
    "bind_canonical_decision_causal_ancestry",
]
