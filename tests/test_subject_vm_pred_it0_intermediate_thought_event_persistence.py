from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pytest

import se.runtime.subject_vm_activation as adapter
from se.experiments import subject_vm_prediction_query_emission as qe0
from se.subject_vm import (
    SUBJECT_VM_COGNITIVE_MICROSTEP_SCHEMA,
    SUBJECT_VM_INTERMEDIATE_THOUGHT_EVENT_SCHEMA,
    OP_LINEAR,
    SubjectVMCognitiveMicrostepConfig,
    validate_subject_vm_config,
)
from se.subject_vm.thought_event import (
    THOUGHT_EVENT_ARENA_SCHEMA_V2,
    THOUGHT_EVENT_FINAL_COGNITION_ORDINAL,
    THOUGHT_EVENT_INTERNAL_DOMAIN_BIT,
    SubjectVMThoughtEventAccounting,
    SubjectVMThoughtEventAppendBatch,
    SubjectVMThoughtEventArena,
    SubjectVMThoughtEventRecallAccounting,
    make_internal_thought_event_ids,
)
from se.subject_vm.thought_event_causal_ancestry_v2 import resolve_causal_action_thought_ancestry


def _enable_persistence(runtime):
    micro = SubjectVMCognitiveMicrostepConfig(
        schema=SUBJECT_VM_COGNITIVE_MICROSTEP_SCHEMA,
        enabled=True,
        max_microsteps=1,
        exclude_previous_recalled_event=True,
        intermediate_thought_event_schema=SUBJECT_VM_INTERMEDIATE_THOUGHT_EVENT_SCHEMA,
        persist_intermediate_thought_events=True,
    )
    recall = replace(runtime.cfg.thought_event.recall, cognitive_microstep=micro)
    cfg = replace(runtime.cfg, thought_event=replace(runtime.cfg.thought_event, recall=recall))
    validate_subject_vm_config(cfg)
    runtime.cfg = cfg
    assert runtime.storage is not None
    runtime.storage.cfg = cfg
    assert runtime.thought_event_arena is not None
    runtime.thought_event_arena.cfg = cfg
    return runtime


def _simulation(runtime, p: qe0.Parameters):
    rows = np.arange(p.subjects, dtype=np.int32)
    assert runtime.storage is not None
    return SimpleNamespace(
        subject_vm=runtime,
        tick=p.activation_tick,
        execution_backend="cpu",
        requested_backend="cpu",
        cfg=SimpleNamespace(
            entities=SimpleNamespace(max_energy=10.0),
            environment=SimpleNamespace(resource_capacity=np.ones(4, dtype=np.float32) * 10.0),
        ),
        entities=SimpleNamespace(
            alive=np.ones(p.subjects, dtype=bool),
            entity_id=runtime.storage.owner_entity_id.copy(),
            primary_subject_id=runtime.storage.owner_subject_id.copy(),
            integrity=np.ones(p.subjects, dtype=np.float32),
            fertility=np.ones(p.subjects, dtype=np.float32),
            memory=np.zeros((p.subjects, 2), dtype=np.float32),
        ),
        knowledge=SimpleNamespace(observation=None),
        _stage_subject_vm_activation_contribution_trace=lambda _x: None,
        _subject_vm_activation_contribution_rows=lambda active: np.asarray(active, dtype=np.int32),
    ), rows


def _slot(arena: SubjectVMThoughtEventArena, row: int, event_id: int) -> int:
    slot = arena._event_slot(row, event_id)
    assert slot is not None
    return slot


def test_it0_internal_ids_are_bounded_and_domain_separated() -> None:
    ids = make_internal_thought_event_ids(
        np.asarray([1, 2, (1 << 31) - 1], dtype=np.uint64), tick=(1 << 28) - 1, cognition_ordinal=4
    )
    assert np.all((ids & THOUGHT_EVENT_INTERNAL_DOMAIN_BIT) != 0)
    assert np.unique(ids).size == 3
    with pytest.raises(OverflowError):
        make_internal_thought_event_ids(np.asarray([1 << 31], dtype=np.uint64), tick=1, cognition_ordinal=1)
    with pytest.raises(OverflowError):
        make_internal_thought_event_ids(np.asarray([1], dtype=np.uint64), tick=1 << 28, cognition_ordinal=1)
    with pytest.raises(ValueError):
        make_internal_thought_event_ids(np.asarray([1], dtype=np.uint64), tick=1, cognition_ordinal=0)


def test_it0_same_tick_parent_order_and_old_v2_restore() -> None:
    p = qe0.Parameters()
    rt = _enable_persistence(qe0._runtime(p))
    arena = rt.thought_event_arena
    assert arena is not None and rt.storage is not None
    row = np.asarray([0], dtype=np.int32)
    entity = rt.storage.owner_entity_id[row].copy()
    subject = rt.storage.owner_subject_id[row].copy()
    base_id = np.asarray([777001], dtype=np.uint64)
    internal_id = make_internal_thought_event_ids(entity, tick=12, cognition_ordinal=1)
    final_id = np.asarray([777003], dtype=np.uint64)
    zeros = np.zeros((1, arena.max_parent_count), dtype=np.uint64)
    zw = np.zeros((1, arena.max_parent_count), dtype=np.float32)
    for tick, eid, ordinal, parents in [
        (11, base_id, 255, ()),
        (12, internal_id, 1, (int(base_id[0]),)),
        (12, final_id, 255, (int(internal_id[0]),)),
    ]:
        parent_ids = zeros.copy(); weights = zw.copy(); count = np.zeros(1, dtype=np.uint8)
        if parents:
            count[0] = len(parents); parent_ids[0, :len(parents)] = parents; weights[0, :len(parents)] = 1.0
        arena.append(
            SubjectVMThoughtEventAppendBatch(
                tick=tick, rows=row, event_ids=eid, entity_ids=entity, subject_ids=subject,
                emitted=np.ones(1, dtype=bool), tokens=np.zeros((1, arena.token_width), dtype=np.float32),
                parent_count=count, parent_event_ids=parent_ids, parent_weights=weights,
                cognition_ordinals=np.asarray([ordinal], dtype=np.uint8),
            ),
            owner_entity_ids=rt.storage.owner_entity_id, owner_subject_ids=rt.storage.owner_subject_id,
            accounting=SubjectVMThoughtEventAccounting(),
        )
    assert arena.latest_slot(0) == _slot(arena, 0, int(final_id[0]))
    bad_ids = zeros.copy(); bad_weights = zw.copy(); bad_ids[0,0] = final_id[0]; bad_weights[0,0] = 1.0
    with pytest.raises(ValueError, match="precede child"):
        arena.append(
            SubjectVMThoughtEventAppendBatch(
                tick=12, rows=row, event_ids=np.asarray([777004],np.uint64), entity_ids=entity, subject_ids=subject,
                emitted=np.ones(1,bool), tokens=np.zeros((1,arena.token_width),np.float32), parent_count=np.ones(1,np.uint8),
                parent_event_ids=bad_ids, parent_weights=bad_weights, cognition_ordinals=np.asarray([2],np.uint8),
            ), owner_entity_ids=rt.storage.owner_entity_id, owner_subject_ids=rt.storage.owner_subject_id,
            accounting=SubjectVMThoughtEventAccounting(),
        )
    snap=arena.snapshot_state(); snap['schema']=THOUGHT_EVENT_ARENA_SCHEMA_V2; snap['arrays'].pop('cognition_ordinal')
    restored=SubjectVMThoughtEventArena.from_snapshot(rt.cfg, rt.entity_capacity, snap)
    assert np.all(restored.cognition_ordinal[restored.event_valid] == THOUGHT_EVENT_FINAL_COGNITION_ORDINAL)


def test_it0_qe0_two_hop_materializes_ordered_internal_chain(monkeypatch: pytest.MonkeyPatch) -> None:
    p = qe0.Parameters()
    rt = _enable_persistence(qe0._runtime(p))
    fixture = qe0._fixture(rt, 72101, p)
    # Add one isolated active recall-token path so selector identity E9 is an
    # actual graph input on the internal activation. It has no outgoing edge or
    # trace port, so it does not alter QE0 query-emission geometry.
    assert rt.storage is not None
    rt.storage.node_expressed[:, 4] = True
    rt.storage.node_operator_id[:, 4] = OP_LINEAR
    rt.storage.node_activation_period[:, 4] = np.uint16(1)
    rt.storage.node_activation_phase[:, 4] = np.uint8(0)
    rt.storage.node_recall_port[:, 4] = np.int16(0)
    rt.storage.node_recall_gate[:, 4] = np.float32(1.0)
    rt.storage.validate_internal()
    initial = qe0._initial_request(fixture, p, source="neutral-predictor")
    monkeypatch.setattr(rt, "consume_carried_recall_request", lambda **_kwargs: initial)
    monkeypatch.setattr(adapter, "build_objective_input_ports", lambda **_kwargs: np.zeros((p.subjects,16),np.float32))
    sim, rows = _simulation(rt, p)
    adapter.subject_vm_action_potentials(
        sim, rows, np.ones(p.subjects,np.float32)*5, np.zeros((p.subjects,4),np.float32),
        SimpleNamespace(signals=np.zeros((p.subjects,1),np.float32), subject_vm_signals=None, uncertainty=np.zeros(p.subjects,np.float32)),
    )
    trace=rt.last_cognitive_microstep_trace
    assert trace is not None and trace['executed_microsteps']==1
    internal_ids=np.asarray(trace['internal_thought_event_ids_by_step'][0],dtype=np.uint64)
    assert np.all(internal_ids != 0)
    arena=rt.thought_event_arena; assert arena is not None
    for i,row in enumerate(rows.tolist()):
        s=_slot(arena,row,int(internal_ids[i]))
        assert int(arena.event_tick[row,s]) == p.activation_tick
        assert int(arena.cognition_ordinal[row,s]) == 1
        assert int(arena.parent_count[row,s]) == 1
        assert int(arena.parent_event_id[row,s,0]) == int(fixture['match_ids'][i])
    # Final ordinary commit stays physical-event owned, but now links the last internal node and final recall.
    final_ids=np.asarray([5_000_000+i for i in range(p.subjects)],dtype=np.uint64)
    rt.commit_objective_events(qe0._objective(rt,tick=p.activation_tick,ids=final_ids))
    for i,row in enumerate(rows.tolist()):
        s=_slot(arena,row,int(final_ids[i]))
        assert int(arena.cognition_ordinal[row,s]) == 255
        assert int(arena.parent_count[row,s]) == 2
        assert int(arena.parent_event_id[row,s,0]) == int(internal_ids[i])
        assert int(arena.parent_event_id[row,s,1]) == int(fixture['target_ids'][i])
    sel=arena.select_latest_prior(rows,tick=p.activation_tick+1,accounting=SubjectVMThoughtEventRecallAccounting())
    np.testing.assert_array_equal(sel.event_ids,final_ids)
    ancestry = resolve_causal_action_thought_ancestry(
        arena, subject_id=int(rt.storage.owner_subject_id[0]),
        source_action_event_id=int(final_ids[0]), max_depth=3,
    )
    assert ancestry.source_thought_event_found is True
    assert ancestry.missing_parent_event_ids == ()
    assert {int(final_ids[0]), int(internal_ids[0]), int(fixture['match_ids'][0]), int(fixture['target_ids'][0])}.issubset(
        set(ancestry.resolved_event_ids)
    )
    node_by_id={node.event_id:node for node in ancestry.nodes}
    assert node_by_id[int(internal_ids[0])].cognition_ordinal == 1
    assert node_by_id[int(final_ids[0])].cognition_ordinal == 255


def test_it0_default_off_keeps_ms0_without_internal_events(monkeypatch: pytest.MonkeyPatch) -> None:
    p=qe0.Parameters(); rt=qe0._runtime(p); fixture=qe0._fixture(rt,72102,p)
    # enable ordinary MS0 but not persistence
    micro=SubjectVMCognitiveMicrostepConfig(schema=SUBJECT_VM_COGNITIVE_MICROSTEP_SCHEMA,enabled=True,max_microsteps=1,exclude_previous_recalled_event=True)
    cfg=replace(rt.cfg,thought_event=replace(rt.cfg.thought_event,recall=replace(rt.cfg.thought_event.recall,cognitive_microstep=micro)))
    validate_subject_vm_config(cfg); rt.cfg=cfg; rt.storage.cfg=cfg; rt.thought_event_arena.cfg=cfg
    initial=qe0._initial_request(fixture,p,source='neutral-predictor')
    monkeypatch.setattr(rt,'consume_carried_recall_request',lambda **_kwargs:initial)
    monkeypatch.setattr(adapter,'build_objective_input_ports',lambda **_kwargs:np.zeros((p.subjects,16),np.float32))
    sim,rows=_simulation(rt,p); before=int(np.count_nonzero(rt.thought_event_arena.event_valid))
    adapter.subject_vm_action_potentials(sim,rows,np.ones(p.subjects,np.float32)*5,np.zeros((p.subjects,4),np.float32),SimpleNamespace(signals=np.zeros((p.subjects,1),np.float32),subject_vm_signals=None,uncertainty=np.zeros(p.subjects,np.float32)))
    assert int(np.count_nonzero(rt.thought_event_arena.event_valid)) == before


def test_it0_row_selective_persistence_only_materializes_continuing_rows(monkeypatch: pytest.MonkeyPatch) -> None:
    p=qe0.Parameters(); base=_enable_persistence(qe0._runtime(p)); fixture=qe0._fixture(base,72103,p)
    rows=np.arange(p.subjects,dtype=np.int32); requesting=rows[::2]; stopped=rows[1::2]
    assert base.storage is not None
    base.storage.node_feedback_gate[stopped,0]=np.float32(0.0)
    base.storage.validate_internal()
    initial=qe0._initial_request(fixture,p,source='neutral-predictor')
    monkeypatch.setattr(base,'consume_carried_recall_request',lambda **_kwargs:initial)
    monkeypatch.setattr(adapter,'build_objective_input_ports',lambda **_kwargs:np.zeros((p.subjects,16),np.float32))
    sim,active=_simulation(base,p); arena=base.thought_event_arena; assert arena is not None
    before=arena.event_valid.copy()
    adapter.subject_vm_action_potentials(sim,active,np.ones(p.subjects,np.float32)*5,np.zeros((p.subjects,4),np.float32),SimpleNamespace(signals=np.zeros((p.subjects,1),np.float32),subject_vm_signals=None,uncertainty=np.zeros(p.subjects,np.float32)))
    trace=base.last_cognitive_microstep_trace; assert trace is not None
    ids=np.asarray(trace['internal_thought_event_ids_by_step'][0],np.uint64)
    assert ids.shape == (requesting.size,)
    assert np.all(ids != 0)
    for row in requesting.tolist():
        added=np.flatnonzero(arena.event_valid[row] & ~before[row])
        assert added.size == 1
        assert int(arena.cognition_ordinal[row,added[0]]) == 1
    for row in stopped.tolist():
        assert not np.any(arena.event_valid[row] & ~before[row])
