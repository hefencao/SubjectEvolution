from __future__ import annotations

import numpy as np

from se.cfg import load_config
from se.subject_vm import (
    SubjectVMThoughtEventAppendBatch,
    SubjectVMRuntime,
    resolve_causal_action_thought_ancestry,
)


def _runtime() -> SubjectVMRuntime:
    cfg = load_config("configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json").subject_vm
    return SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=1,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=np.asarray([101], dtype=np.uint64),
        subject_ids=np.asarray([201], dtype=np.uint64),
    )


def _append(runtime: SubjectVMRuntime, *, tick: int, event_id: int, parents: tuple[int, ...]) -> None:
    arena = runtime.thought_event_arena
    assert arena is not None
    parent_ids = np.zeros((1, runtime.cfg.thought_event.max_parent_count), dtype=np.uint64)
    parent_weights = np.zeros_like(parent_ids, dtype=np.float32)
    if parents:
        parent_ids[0, : len(parents)] = np.asarray(parents, dtype=np.uint64)
        parent_weights[0, : len(parents)] = np.float32(1.0)
    arena.append(
        SubjectVMThoughtEventAppendBatch(
            tick=tick,
            rows=np.asarray([0], dtype=np.int32),
            event_ids=np.asarray([event_id], dtype=np.uint64),
            entity_ids=np.asarray([101], dtype=np.uint64),
            subject_ids=np.asarray([201], dtype=np.uint64),
            emitted=np.asarray([True]),
            tokens=np.zeros((1, runtime.cfg.trace.token_width), dtype=np.float32),
            parent_count=np.asarray([len(parents)], dtype=np.uint8),
            parent_event_ids=parent_ids,
            parent_weights=parent_weights,
        ),
        owner_entity_ids=np.asarray([101], dtype=np.uint64),
        owner_subject_ids=np.asarray([201], dtype=np.uint64),
        accounting=runtime.thought_event_accounting,
    )


def test_resolver_walks_only_exact_subject_parent_dag() -> None:
    runtime = _runtime()
    _append(runtime, tick=0, event_id=11, parents=())
    _append(runtime, tick=1, event_id=12, parents=(11,))
    _append(runtime, tick=2, event_id=13, parents=(12,))
    arena = runtime.thought_event_arena
    assert arena is not None
    out = resolve_causal_action_thought_ancestry(
        arena, subject_id=201, source_action_event_id=13, max_depth=8
    )
    assert out.source_thought_event_found
    assert out.resolved_event_ids == (13, 12, 11)
    assert [node.depth for node in out.nodes] == [0, 1, 2]
    assert out.max_resolved_depth == 2
    assert out.missing_parent_event_ids == ()


def test_resolver_never_falls_back_when_action_event_is_not_a_thought_event() -> None:
    runtime = _runtime()
    _append(runtime, tick=0, event_id=11, parents=())
    arena = runtime.thought_event_arena
    assert arena is not None
    out = resolve_causal_action_thought_ancestry(
        arena, subject_id=201, source_action_event_id=99, max_depth=8
    )
    assert not out.source_thought_event_found
    assert out.nodes == ()


def test_resolver_reports_missing_expired_parent_without_substitution() -> None:
    runtime = _runtime()
    _append(runtime, tick=0, event_id=11, parents=())
    _append(runtime, tick=1, event_id=12, parents=(11,))
    arena = runtime.thought_event_arena
    assert arena is not None
    # Preserve the child's immutable parent ID while simulating expiry of the parent slot.
    parent = np.argwhere(arena.event_valid & (arena.event_id == np.uint64(11)))[0]
    arena._clear_slot(int(parent[0]), int(parent[1]))
    out = resolve_causal_action_thought_ancestry(
        arena, subject_id=201, source_action_event_id=12, max_depth=8
    )
    assert out.resolved_event_ids == (12,)
    assert out.missing_parent_event_ids == (11,)


def test_depth_limit_is_explicit_not_silent() -> None:
    runtime = _runtime()
    _append(runtime, tick=0, event_id=11, parents=())
    _append(runtime, tick=1, event_id=12, parents=(11,))
    _append(runtime, tick=2, event_id=13, parents=(12,))
    arena = runtime.thought_event_arena
    assert arena is not None
    out = resolve_causal_action_thought_ancestry(
        arena, subject_id=201, source_action_event_id=13, max_depth=1
    )
    assert out.resolved_event_ids == (13, 12)
    assert out.truncated_by_depth_limit
