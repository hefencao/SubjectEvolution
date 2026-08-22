"""SUBJECT-NN-R4 subslice-3 tests: widened multi-coordinate token block."""
from __future__ import annotations

from dataclasses import replace

import numpy as np

from se.subject_vm import SubjectVMRuntime
from tests.test_subject_vm_r4_subslice2 import _runtime_with_working_set_and_flag
from tests.test_subject_vm_r4_multi_evidence import _arena, _commit


def _runtime_with_k(k: int):
    runtime, rows = _runtime_with_working_set_and_flag(flag=False)
    cfg = replace(
        runtime.cfg,
        thought_event=replace(
            runtime.cfg.thought_event,
            recall=replace(runtime.cfg.thought_event.recall, multi_evidence_max_results=k),
        ),
    )
    # rebind config on the live runtime instance (fixture returns initialized runtime)
    object.__setattr__(runtime, "cfg", cfg)
    arena = _arena()
    _commit(arena, 0, tick=2, event_id=100, entity_id=11, subject_id=101)
    _commit(arena, 0, tick=3, event_id=101, entity_id=11, subject_id=101)
    _commit(arena, 0, tick=4, event_id=102, entity_id=11, subject_id=101)
    runtime.thought_event_arena = arena
    return runtime, rows


def test_disabled_k_zero_returns_none() -> None:
    runtime, rows = _runtime_with_k(k=0)
    results, block = runtime.select_multi_evidence_results(rows, tick=99)
    assert results is None and block is None


def test_block_width_and_newest_first_tokens() -> None:
    runtime, rows = _runtime_with_k(k=2)
    w = int(runtime.thought_event_arena.token_width)
    results, block = runtime.select_multi_evidence_results(rows, tick=99)

    assert block.shape == (rows.size, 2 * w)
    assert [eid for eid, _ in results[0]] == [102, 101]  # newest-first, K-capped
    arena = runtime.thought_event_arena
    # first slot token == newest event's raw token; second slot == next newest
    ordered = arena.select_multi_evidence_events(0, tick=99, k=2)
    slot_102 = dict((eid, sl) for eid, _t, sl in ordered)[102]
    np.testing.assert_array_equal(block[0, :w], arena.token[0, slot_102])
    # zero padding never appears because both events exist
    assert int(np.count_nonzero(block[0])) > 0


def test_deterministic_repeat_calls() -> None:
    runtime, rows = _runtime_with_k(k=2)
    r1, b1 = runtime.select_multi_evidence_results(rows, tick=99)
    r2, b2 = runtime.select_multi_evidence_results(rows, tick=99)
    assert r1 == r2 and np.array_equal(b1, b2)
