"""Read-only bridge from objective action-effect attribution to ThoughtEvent ancestry.

CAT-A7 can bind a received interaction consequence to the historical canonical
Action event whose objective effect was causally prior at interaction time.
Ordinary Subject VM commits an emitted ThoughtEvent with that same immutable
objective event ID.  This module resolves that identity into the retained
ThoughtEvent DAG and walks only immutable parent links.

The resolver is deliberately not a credit owner.  It does not inspect token
content, consequence values, action semantics, reward/value/fitness, policy
outputs, or graph parameters, and it performs no write or modulation.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from .thought_event import SubjectVMThoughtEventArena

THOUGHT_EVENT_CAUSAL_ANCESTRY_SCHEMA = "se-subject-vm-thought-event-causal-ancestry-v2"


@dataclass(frozen=True)
class SubjectVMThoughtEventAncestryNode:
    event_id: int
    tick: int
    cognition_ordinal: int
    depth: int
    parent_event_ids: tuple[int, ...]
    parent_weights: tuple[float, ...]


@dataclass(frozen=True)
class SubjectVMThoughtEventCausalAncestry:
    subject_id: int
    source_action_event_id: int
    source_thought_event_found: bool
    nodes: tuple[SubjectVMThoughtEventAncestryNode, ...]
    missing_parent_event_ids: tuple[int, ...]
    max_resolved_depth: int
    truncated_by_depth_limit: bool

    @property
    def resolved_event_ids(self) -> tuple[int, ...]:
        return tuple(node.event_id for node in self.nodes)


def _slot_for_subject_event(
    arena: SubjectVMThoughtEventArena, *, subject_id: int, event_id: int
) -> tuple[int, int] | None:
    matches = np.argwhere(
        arena.event_valid
        & (arena.subject_id == np.uint64(int(subject_id)))
        & (arena.event_id == np.uint64(int(event_id)))
    )
    if matches.size == 0:
        return None
    if matches.shape != (1, 2):
        raise ValueError("ThoughtEvent causal ancestry identity is not unique")
    return int(matches[0, 0]), int(matches[0, 1])


def resolve_causal_action_thought_ancestry(
    arena: SubjectVMThoughtEventArena,
    *,
    subject_id: int,
    source_action_event_id: int,
    max_depth: int,
) -> SubjectVMThoughtEventCausalAncestry:
    """Resolve one A7-bound action event into retained ThoughtEvent ancestry.

    Depth 0 is the ThoughtEvent committed with the causal canonical Action
    event itself.  Depth 1+ follows only immutable ``parent_event_id`` links.
    Missing/expired parents are reported and never replaced by a nearby event.
    """

    subject_id = int(subject_id)
    source_action_event_id = int(source_action_event_id)
    max_depth = int(max_depth)
    if subject_id <= 0 or source_action_event_id <= 0:
        return SubjectVMThoughtEventCausalAncestry(
            subject_id=subject_id,
            source_action_event_id=source_action_event_id,
            source_thought_event_found=False,
            nodes=(),
            missing_parent_event_ids=(),
            max_resolved_depth=-1,
            truncated_by_depth_limit=False,
        )
    if not 0 <= max_depth <= 65535:
        raise ValueError("ThoughtEvent causal ancestry max_depth must be in [0, 65535]")

    root = _slot_for_subject_event(
        arena, subject_id=subject_id, event_id=source_action_event_id
    )
    if root is None:
        return SubjectVMThoughtEventCausalAncestry(
            subject_id=subject_id,
            source_action_event_id=source_action_event_id,
            source_thought_event_found=False,
            nodes=(),
            missing_parent_event_ids=(),
            max_resolved_depth=-1,
            truncated_by_depth_limit=False,
        )

    queue: list[tuple[int, int]] = [(source_action_event_id, 0)]
    seen: set[int] = set()
    nodes: list[SubjectVMThoughtEventAncestryNode] = []
    missing: set[int] = set()
    truncated = False

    while queue:
        event_id, depth = queue.pop(0)
        if event_id in seen:
            continue
        seen.add(event_id)
        located = _slot_for_subject_event(arena, subject_id=subject_id, event_id=event_id)
        if located is None:
            missing.add(event_id)
            continue
        row, slot = located
        count = int(arena.parent_count[row, slot])
        parent_ids = tuple(
            int(value) for value in arena.parent_event_id[row, slot, :count].tolist()
        )
        parent_weights = tuple(
            float(value) for value in arena.parent_weight[row, slot, :count].tolist()
        )
        nodes.append(
            SubjectVMThoughtEventAncestryNode(
                event_id=event_id,
                tick=int(arena.event_tick[row, slot]),
                cognition_ordinal=int(arena.cognition_ordinal[row, slot]),
                depth=depth,
                parent_event_ids=parent_ids,
                parent_weights=parent_weights,
            )
        )
        if depth >= max_depth:
            if parent_ids:
                truncated = True
            continue
        for parent_id in parent_ids:
            if parent_id not in seen:
                queue.append((parent_id, depth + 1))

    nodes.sort(key=lambda node: (node.depth, node.tick, node.cognition_ordinal, node.event_id))
    max_resolved_depth = max((node.depth for node in nodes), default=-1)
    return SubjectVMThoughtEventCausalAncestry(
        subject_id=subject_id,
        source_action_event_id=source_action_event_id,
        source_thought_event_found=True,
        nodes=tuple(nodes),
        missing_parent_event_ids=tuple(sorted(missing)),
        max_resolved_depth=max_resolved_depth,
        truncated_by_depth_limit=truncated,
    )


def audit_payload() -> dict[str, Any]:
    return {
        "schema": THOUGHT_EVENT_CAUSAL_ANCESTRY_SCHEMA,
        "root_identity": "a7-bound-canonical-action-event-id-equals-committed-ThoughtEvent-event-id",
        "ancestry_edges": "retained-ThoughtEvent-parent-event-id-only",
        "event_time_order": "world-tick-plus-cognition-ordinal",
        "token_content_selector_input": False,
        "action_semantics_selector_input": False,
        "consequence_value_selector_input": False,
        "conditioning_event_identity_selector_input": False,
        "reward_value_fitness_selector_input": False,
        "subject_graph_write": False,
        "policy_consumer": False,
        "credit_magnitude_or_sign": False,
        "modulation_or_live_write": False,
    }


__all__ = [
    "THOUGHT_EVENT_CAUSAL_ANCESTRY_SCHEMA",
    "SubjectVMThoughtEventAncestryNode",
    "SubjectVMThoughtEventCausalAncestry",
    "resolve_causal_action_thought_ancestry",
    "audit_payload",
]
