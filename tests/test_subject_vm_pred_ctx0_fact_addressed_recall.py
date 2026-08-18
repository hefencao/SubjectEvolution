from __future__ import annotations

from dataclasses import replace

import numpy as np

from se.cfg import load_config
from se.experiments.subject_vm_short_paired_study import prime_fixed_bootstrap_graph
from se.experiments.subject_vm_thought_event_t3_recall import (
    ThoughtEventT3Parameters,
    _run_config,
)
from se.subject_vm.config import SUBJECT_VM_THOUGHT_EVENT_RECALL_FACT_ADDRESSED_SCHEMA
from se.runtime.sim import Simulation
from se.subject_vm.thought_event import (
    THOUGHT_EVENT_ARENA_SCHEMA_V1,
    SubjectVMThoughtEventAccounting,
    SubjectVMThoughtEventAppendBatch,
    SubjectVMThoughtEventArena,
    SubjectVMThoughtEventRecallAccounting,
)


def _full_config(*, fact_addressed: bool):
    base = load_config("configs/mvp_short_subject_vm_thought_event_t3_recall.json")
    cfg = _run_config(
        base,
        seed=12601,
        parameters=ThoughtEventT3Parameters(seeds=(12601,), backend="cpu"),
        content_mode="identity",
    )
    if not fact_addressed:
        return cfg
    recall = replace(
        cfg.subject_vm.thought_event.recall,
        schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_FACT_ADDRESSED_SCHEMA,
    )
    thought_event = replace(cfg.subject_vm.thought_event, recall=recall)
    return replace(cfg, subject_vm=replace(cfg.subject_vm, thought_event=thought_event))


def _subject_vm_config(*, fact_addressed: bool):
    return _full_config(fact_addressed=fact_addressed).subject_vm


def _append(
    arena: SubjectVMThoughtEventArena,
    *,
    tick: int,
    event_id: int,
    token_coordinate: int,
    address_coordinate: int,
    accounting: SubjectVMThoughtEventAccounting,
) -> None:
    token = np.zeros((1, arena.token_width), dtype=np.float32)
    token[0, token_coordinate] = 1.0
    address = np.zeros((1, arena.address_width), dtype=np.float32)
    address[0, 0] = 1.0  # constant-one is present but excluded from address similarity
    address[0, address_coordinate] = 1.0
    arena.append(
        SubjectVMThoughtEventAppendBatch(
            tick=tick,
            rows=np.asarray([0], dtype=np.int32),
            event_ids=np.asarray([event_id], dtype=np.uint64),
            entity_ids=np.asarray([11], dtype=np.uint64),
            subject_ids=np.asarray([21], dtype=np.uint64),
            emitted=np.asarray([True]),
            tokens=token,
            parent_count=np.asarray([0], dtype=np.uint8),
            parent_event_ids=np.zeros((1, arena.max_parent_count), dtype=np.uint64),
            parent_weights=np.zeros((1, arena.max_parent_count), dtype=np.float32),
            address_keys=address,
        ),
        owner_entity_ids=np.asarray([11], dtype=np.uint64),
        owner_subject_ids=np.asarray([21], dtype=np.uint64),
        accounting=accounting,
    )


def test_pred_ctx0_fact_address_selects_older_match_over_newer_distractor() -> None:
    cfg = _subject_vm_config(fact_addressed=True)
    arena = SubjectVMThoughtEventArena(cfg, entity_capacity=1)
    arena.initialize_rows(np.asarray([0], dtype=np.int32))
    event_accounting = SubjectVMThoughtEventAccounting()
    _append(
        arena,
        tick=10,
        event_id=101,
        token_coordinate=3,
        address_coordinate=1,
        accounting=event_accounting,
    )
    _append(
        arena,
        tick=11,
        event_id=102,
        token_coordinate=4,
        address_coordinate=2,
        accounting=event_accounting,
    )

    current = np.zeros((1, arena.address_width), dtype=np.float32)
    current[0, 0] = 1.0
    current[0, 1] = 1.0
    recall_accounting = SubjectVMThoughtEventRecallAccounting()
    selected = arena.select_fact_addressed_prior(
        np.asarray([0], dtype=np.int32),
        tick=12,
        current_address_keys=current,
        accounting=recall_accounting,
    )

    assert selected.selected.tolist() == [True]
    assert selected.event_ids.tolist() == [101]
    assert selected.event_ticks.tolist() == [10]
    assert selected.recalled_tokens[0, 3] == np.float32(1.0)
    assert selected.recalled_tokens[0, 4] == np.float32(0.0)


def test_pred_ctx0_fact_address_never_selects_same_tick_and_snapshot_preserves_keys() -> None:
    cfg = _subject_vm_config(fact_addressed=True)
    arena = SubjectVMThoughtEventArena(cfg, entity_capacity=1)
    arena.initialize_rows(np.asarray([0], dtype=np.int32))
    event_accounting = SubjectVMThoughtEventAccounting()
    _append(
        arena,
        tick=20,
        event_id=201,
        token_coordinate=5,
        address_coordinate=1,
        accounting=event_accounting,
    )
    clone = arena.clone()
    np.testing.assert_array_equal(clone.address_key, arena.address_key)

    current = np.zeros((1, arena.address_width), dtype=np.float32)
    current[0, 0] = 1.0
    current[0, 1] = 1.0
    selected = arena.select_fact_addressed_prior(
        np.asarray([0], dtype=np.int32),
        tick=20,
        current_address_keys=current,
        accounting=SubjectVMThoughtEventRecallAccounting(),
    )
    assert selected.selected.tolist() == [False]
    assert selected.event_ids.tolist() == [0]


def test_pred_ctx0_legacy_latest_prior_schema_remains_recency_owned() -> None:
    cfg = _subject_vm_config(fact_addressed=False)
    arena = SubjectVMThoughtEventArena(cfg, entity_capacity=1)
    arena.initialize_rows(np.asarray([0], dtype=np.int32))
    event_accounting = SubjectVMThoughtEventAccounting()
    _append(
        arena,
        tick=10,
        event_id=301,
        token_coordinate=3,
        address_coordinate=1,
        accounting=event_accounting,
    )
    _append(
        arena,
        tick=11,
        event_id=302,
        token_coordinate=4,
        address_coordinate=2,
        accounting=event_accounting,
    )
    selected = arena.select_latest_prior(
        np.asarray([0], dtype=np.int32),
        tick=12,
        accounting=SubjectVMThoughtEventRecallAccounting(),
    )
    assert selected.event_ids.tolist() == [302]
    assert selected.recalled_tokens[0, 4] == np.float32(1.0)


def test_pred_ctx0_runtime_uses_current_fact_address_before_same_live_activation(tmp_path) -> None:
    cfg = _full_config(fact_addressed=True)
    parameters = ThoughtEventT3Parameters(seeds=(12601,), backend="cpu")
    simulation = Simulation(cfg, tmp_path / "run", backend="cpu")
    for _ in range(parameters.source_ticks):
        simulation.step()
    lineage = prime_fixed_bootstrap_graph(
        simulation,
        bootstrap_subjects=parameters.bootstrap_subjects,
        target_family="edge_forward_gate",
        edge_carrier_enabled=True,
        readout_input_port=11,
        second_readout_input_port=7,
        recall_ingress_node=9,
        recall_token_port=30,
        recall_gate=0.25,
    )
    for _ in range(3):
        simulation.step()

    runtime = simulation.subject_vm
    arena = runtime.thought_event_arena
    assert arena is not None
    subject_ids = np.asarray(lineage["primed_subject_ids"], dtype=np.uint64)
    rows = np.flatnonzero(
        simulation.entities.alive
        & np.isin(simulation.entities.primary_subject_id, subject_ids)
    )
    row = int(rows[0])
    valid = np.flatnonzero(arena.event_valid[row])
    assert valid.size >= 2
    ordered = valid[np.argsort(arena.event_tick[row, valid], kind="stable")]
    older = int(ordered[-2])
    newer = int(ordered[-1])
    assert int(arena.event_tick[row, newer]) < int(simulation.tick)

    arena.address_key[row, valid] = 0.0
    arena.address_key[row, older, 0] = 1.0
    arena.address_key[row, older, 1] = 1.0
    arena.address_key[row, newer, 0] = 1.0
    arena.address_key[row, newer, 2] = 1.0
    current = np.zeros((1, arena.address_width), dtype=np.float32)
    current[0, 0] = 1.0
    current[0, 1] = 1.0

    result = runtime.activate(
        rows=np.asarray([row], dtype=np.int32),
        input_values=current,
        tick=int(simulation.tick),
        output_width=8,
        contribution_trace_rows=np.asarray([row], dtype=np.int32),
    )
    pending = runtime._pending_thought_event_recall
    assert pending is not None
    selection, _ = pending
    assert selection.event_ids.tolist() == [int(arena.event_id[row, older])]
    assert int(selection.event_ticks[0]) < int(simulation.tick)
    assert result.contribution_trace is not None
    record = result.contribution_trace.records[0]
    assert record["recalled_event_id"] == int(arena.event_id[row, older])
    np.testing.assert_array_equal(np.asarray(record["input_values"], dtype=np.float32), current[0])
    runtime.discard_pending_thought_tokens()


def test_pred_ctx0_restores_legacy_t1_arena_snapshot_without_address_keys() -> None:
    cfg = _subject_vm_config(fact_addressed=True)
    arena = SubjectVMThoughtEventArena(cfg, entity_capacity=1)
    arena.initialize_rows(np.asarray([0], dtype=np.int32))
    _append(
        arena,
        tick=5,
        event_id=401,
        token_coordinate=6,
        address_coordinate=1,
        accounting=SubjectVMThoughtEventAccounting(),
    )
    payload = arena.snapshot_state()
    payload["schema"] = THOUGHT_EVENT_ARENA_SCHEMA_V1
    payload.pop("address_width", None)
    payload["arrays"].pop("address_key", None)
    restored = SubjectVMThoughtEventArena.from_snapshot(cfg, 1, payload)
    assert int(restored.event_id[0, restored.latest_slot(0)]) == 401
    assert np.count_nonzero(restored.address_key) == 0
