from __future__ import annotations

from dataclasses import asdict, replace

import numpy as np
import pytest

from se.experiments import subject_vm_prediction_query_emission as qe0
from se.subject_vm import (
    SUBJECT_VM_RECALL_REQUEST_CARRY_NEXT_ACTIVATION_SCHEMA,
    SubjectVMRecallRequestCarryConfig,
    SubjectVMRuntime,
    SubjectVMThoughtEventRecallRequest,
    load_subject_vm_config,
    validate_subject_vm_config,
)
from se.subject_vm.runtime import (
    RUNTIME_SCHEMA,
    RUNTIME_SCHEMA_V21,
    RUNTIME_SCHEMA_V28,
    RUNTIME_SCHEMA_V29,
    RUNTIME_SCHEMA_V30,
    RUNTIME_SCHEMA_V31,
)
from se.subject_vm.thought_event import SubjectVMThoughtEventRecallAccounting


def _carry_cfg(base):
    carry = SubjectVMRecallRequestCarryConfig(
        schema=SUBJECT_VM_RECALL_REQUEST_CARRY_NEXT_ACTIVATION_SCHEMA,
        enabled=True,
        max_age_ticks=1,
        exclude_source_event=True,
    )
    cfg = replace(
        base,
        thought_event=replace(
            base.thought_event,
            recall=replace(base.thought_event.recall, request_carry=carry),
        ),
    )
    validate_subject_vm_config(cfg)
    return cfg


def _prepared(seed: int = 71501):
    p = qe0.Parameters()
    rt = qe0._runtime(p)
    f = qe0._fixture(rt, seed, p)
    rt.cfg = _carry_cfg(rt.cfg)
    assert rt.storage is not None
    rt.storage.cfg = rt.cfg
    rows = f["rows"]
    result = rt.activate(
        rows=rows,
        input_values=np.zeros((p.subjects, 16), dtype=np.float32),
        tick=p.activation_tick,
        output_width=8,
        thought_event_recall_request=qe0._initial_request(
            f, p, source="neutral-predictor", requested=True
        ),
    )
    assert result.emitted_recall_request is not None
    source_ids = f["target_ids"] + np.uint64(100_000_000)
    rt.commit_objective_events(qe0._objective(rt, tick=p.activation_tick, ids=source_ids))
    assert rt.carried_recall_request is not None
    return p, rt, f, source_ids


def test_qc0_carry_is_default_off_and_requires_frozen_safety_contract() -> None:
    p = qe0.Parameters()
    base = qe0._config(p)
    assert base.thought_event.recall.request_carry == SubjectVMRecallRequestCarryConfig()
    restored = load_subject_vm_config(asdict(base))
    assert restored.thought_event.recall.request_carry == SubjectVMRecallRequestCarryConfig()

    enabled = _carry_cfg(base)
    assert load_subject_vm_config(asdict(enabled)).thought_event.recall.request_carry == enabled.thought_event.recall.request_carry

    with pytest.raises(ValueError, match="max_age_ticks"):
        validate_subject_vm_config(
            replace(
                enabled,
                thought_event=replace(
                    enabled.thought_event,
                    recall=replace(
                        enabled.thought_event.recall,
                        request_carry=replace(
                            enabled.thought_event.recall.request_carry,
                            max_age_ticks=2,
                        ),
                    ),
                ),
            )
        )
    with pytest.raises(ValueError, match="source-event exclusion"):
        validate_subject_vm_config(
            replace(
                enabled,
                thought_event=replace(
                    enabled.thought_event,
                    recall=replace(
                        enabled.thought_event.recall,
                        request_carry=replace(
                            enabled.thought_event.recall.request_carry,
                            exclude_source_event=False,
                        ),
                    ),
                ),
            )
        )


def test_qc0_source_exclusion_prevents_immediate_self_recall() -> None:
    p, rt, f, source_ids = _prepared()
    assert rt.storage is not None and rt.thought_event_arena is not None
    rows = f["rows"]
    carried = rt.consume_carried_recall_request(
        rows=rows,
        entity_ids=rt.storage.owner_entity_id,
        subject_ids=rt.storage.owner_subject_id,
        tick=p.activation_tick + 1,
    )
    assert carried is not None
    assert np.array_equal(carried.excluded_event_ids, source_ids)

    with_exclusion = rt.thought_event_arena.select_latent_token_query_prior(
        rows,
        tick=p.activation_tick + 1,
        request=carried,
        accounting=SubjectVMThoughtEventRecallAccounting(),
    )
    assert np.array_equal(with_exclusion.event_ids, f["target_ids"])

    without_exclusion = SubjectVMThoughtEventRecallRequest(
        query_schema=carried.query_schema,
        request_source="control-no-source-exclusion",
        requested=carried.requested,
        query_tokens=carried.query_tokens,
        query_coordinate_mask=carried.query_coordinate_mask,
        excluded_event_ids=np.zeros(rows.size, dtype=np.uint64),
    )
    self_selection = rt.thought_event_arena.select_latent_token_query_prior(
        rows,
        tick=p.activation_tick + 1,
        request=without_exclusion,
        accounting=SubjectVMThoughtEventRecallAccounting(),
    )
    assert np.array_equal(self_selection.event_ids, source_ids)


def test_qc0_carry_is_one_shot_age_one_and_owner_matched() -> None:
    p, rt, f, _source_ids = _prepared(seed=71502)
    assert rt.storage is not None
    rows = f["rows"]
    owners = rt.storage.owner_entity_id.copy()
    subjects = rt.storage.owner_subject_id.copy()

    # Early/same-tick call does not consume the pending request.
    assert rt.consume_carried_recall_request(
        rows=rows, entity_ids=owners, subject_ids=subjects, tick=p.activation_tick
    ) is None
    assert rt.carried_recall_request is not None

    # Row order may change: transport is remapped by entity+subject identity.
    reversed_rows = rows[::-1].copy()
    request = rt.consume_carried_recall_request(
        rows=reversed_rows,
        entity_ids=owners,
        subject_ids=subjects,
        tick=p.activation_tick + 1,
    )
    assert request is not None
    assert request.requested.all()
    assert rt.carried_recall_request is None
    assert rt.consume_carried_recall_request(
        rows=reversed_rows,
        entity_ids=owners,
        subject_ids=subjects,
        tick=p.activation_tick + 1,
    ) is None

    # A fresh carry expires rather than leaking beyond one world tick.
    _p2, expired, f2, _ = _prepared(seed=71503)
    assert expired.storage is not None
    assert expired.consume_carried_recall_request(
        rows=f2["rows"],
        entity_ids=expired.storage.owner_entity_id,
        subject_ids=expired.storage.owner_subject_id,
        tick=p.activation_tick + 2,
    ) is None
    assert expired.carried_recall_request is None

    # Entity id match alone is not enough; subject-owner mismatch suppresses the row.
    _p3, mismatch, f3, _ = _prepared(seed=71504)
    assert mismatch.storage is not None
    wrong_subjects = mismatch.storage.owner_subject_id.copy()
    wrong_subjects[f3["rows"][0]] += np.uint64(999)
    request = mismatch.consume_carried_recall_request(
        rows=f3["rows"],
        entity_ids=mismatch.storage.owner_entity_id,
        subject_ids=wrong_subjects,
        tick=p.activation_tick + 1,
    )
    assert request is not None
    assert not bool(request.requested[0])
    assert np.all(request.query_tokens[0] == 0.0)
    assert request.requested[1:].all()


def test_qc0_pending_carry_survives_clone_and_checkpoint_but_old_v21_restores_empty() -> None:
    p, rt, f, source_ids = _prepared(seed=71505)
    assert rt.storage is not None
    clone = rt.clone()
    assert clone.carried_recall_request is not None
    clone_req = clone.consume_carried_recall_request(
        rows=f["rows"],
        entity_ids=clone.storage.owner_entity_id,  # type: ignore[union-attr]
        subject_ids=clone.storage.owner_subject_id,  # type: ignore[union-attr]
        tick=p.activation_tick + 1,
    )
    assert clone_req is not None
    assert np.array_equal(clone_req.excluded_event_ids, source_ids)

    payload = rt.snapshot_state()
    assert payload is not None and "carried_recall_request" in payload
    alive = np.ones(p.subjects, dtype=bool)
    restored = SubjectVMRuntime.restore(
        rt.cfg,
        entity_capacity=p.subjects,
        payload=payload,
        alive=alive,
        entity_ids=rt.storage.owner_entity_id.copy(),
        subject_ids=rt.storage.owner_subject_id.copy(),
    )
    assert restored.carried_recall_request is not None
    restored_req = restored.consume_carried_recall_request(
        rows=f["rows"],
        entity_ids=restored.storage.owner_entity_id,  # type: ignore[union-attr]
        subject_ids=restored.storage.owner_subject_id,  # type: ignore[union-attr]
        tick=p.activation_tick + 1,
    )
    assert restored_req is not None
    assert np.array_equal(restored_req.excluded_event_ids, source_ids)

    legacy = dict(payload)
    legacy["schema"] = RUNTIME_SCHEMA_V21
    legacy.pop("carried_recall_request", None)
    legacy.pop("carried_recall_request_pending", None)
    old = SubjectVMRuntime.restore(
        rt.cfg,
        entity_capacity=p.subjects,
        payload=legacy,
        alive=alive,
        entity_ids=rt.storage.owner_entity_id.copy(),
        subject_ids=rt.storage.owner_subject_id.copy(),
    )
    assert old.carried_recall_request is None


def test_v29_carried_exact_event_address_roundtrips_and_v28_missing_fields_restore_empty() -> None:
    p, rt, f, _source_ids = _prepared(seed=71515)
    assert rt.storage is not None and rt.carried_recall_request is not None
    carried = rt.carried_recall_request
    exact_ids = np.zeros(p.subjects, dtype=np.uint64)
    exact_ticks = np.full(p.subjects, -1, dtype=np.int64)
    exact_ids[0] = np.uint64(f["target_ids"][0])
    exact_ticks[0] = np.int64(p.activation_tick - 1)
    rt.carried_recall_request = replace(
        carried,
        request=replace(
            carried.request,
            address_event_ids=exact_ids,
            address_event_ticks=exact_ticks,
        ),
    ).normalized(token_width=rt.cfg.trace.token_width)

    payload = rt.snapshot_state()
    assert payload is not None
    assert payload["schema"] == RUNTIME_SCHEMA == "se-subject-vm-runtime-v32"
    request_payload = payload["carried_recall_request"]["request"]
    assert request_payload["address_event_ids"][0] == int(f["target_ids"][0])
    assert request_payload["address_event_ticks"][0] == p.activation_tick - 1

    alive = np.ones(p.subjects, dtype=bool)
    restored = SubjectVMRuntime.restore(
        rt.cfg,
        entity_capacity=p.subjects,
        payload=payload,
        alive=alive,
        entity_ids=rt.storage.owner_entity_id.copy(),
        subject_ids=rt.storage.owner_subject_id.copy(),
    )
    assert restored.carried_recall_request is not None
    np.testing.assert_array_equal(
        restored.carried_recall_request.request.address_event_ids, exact_ids
    )
    np.testing.assert_array_equal(
        restored.carried_recall_request.request.address_event_ticks, exact_ticks
    )

    v29 = dict(payload)
    v29["schema"] = RUNTIME_SCHEMA_V29
    v29.pop("epistemic_readback_accounting", None)
    restored_v29 = SubjectVMRuntime.restore(
        rt.cfg,
        entity_capacity=p.subjects,
        payload=v29,
        alive=alive,
        entity_ids=rt.storage.owner_entity_id.copy(),
        subject_ids=rt.storage.owner_subject_id.copy(),
    )
    assert restored_v29.carried_recall_request is not None
    np.testing.assert_array_equal(
        restored_v29.carried_recall_request.request.address_event_ids, exact_ids
    )
    np.testing.assert_array_equal(
        restored_v29.carried_recall_request.request.address_event_ticks, exact_ticks
    )

    legacy = dict(payload)
    legacy["schema"] = RUNTIME_SCHEMA_V28
    legacy_carry = dict(legacy["carried_recall_request"])
    legacy_request = dict(legacy_carry["request"])
    legacy_request.pop("address_event_ids", None)
    legacy_request.pop("address_event_ticks", None)
    legacy_carry["request"] = legacy_request
    legacy["carried_recall_request"] = legacy_carry
    old = SubjectVMRuntime.restore(
        rt.cfg,
        entity_capacity=p.subjects,
        payload=legacy,
        alive=alive,
        entity_ids=rt.storage.owner_entity_id.copy(),
        subject_ids=rt.storage.owner_subject_id.copy(),
    )
    assert old.carried_recall_request is not None
    np.testing.assert_array_equal(
        old.carried_recall_request.request.address_event_ids,
        np.zeros(p.subjects, dtype=np.uint64),
    )
    np.testing.assert_array_equal(
        old.carried_recall_request.request.address_event_ticks,
        np.full(p.subjects, -1, dtype=np.int64),
    )


def test_qc0_simulation_adapter_consumes_carry_before_activation(monkeypatch: pytest.MonkeyPatch) -> None:
    from types import SimpleNamespace
    import se.runtime.subject_vm_activation as adapter

    sentinel = SubjectVMThoughtEventRecallRequest(
        query_schema="latent-token-query-v1",
        request_source="qc0-sentinel",
        requested=np.asarray([True]),
        query_tokens=np.ones((1, 8), dtype=np.float32),
        query_coordinate_mask=np.ones((1, 8), dtype=bool),
    )

    class FakeRuntime:
        def __init__(self) -> None:
            self.cfg = SimpleNamespace(
                feedback_ingress=SimpleNamespace(knowledge_response_slots=0)
            )
            self.seen = None
            self.consume_args = None

        def advance_interaction_event_reception(self, **_kwargs): pass
        def advance_thought_events(self, *_args, **_kwargs): pass
        def clear_recall_physical_cost_batch(self): pass
        def has_expressed_graph(self, _active): return True
        def require_execution_backend(self, *_args, **_kwargs): pass
        def consume_carried_recall_request(self, **kwargs):
            self.consume_args = kwargs
            return sentinel
        def activate(self, **kwargs):
            self.seen = kwargs["thought_event_recall_request"]
            return SimpleNamespace(
                action_potentials=np.zeros((1, len(qe0.Action)), dtype=np.float32),
                contribution_trace=None,
            )

    runtime = FakeRuntime()
    simulation = SimpleNamespace(
        subject_vm=runtime,
        tick=13,
        execution_backend="cpu",
        requested_backend="cpu",
        cfg=SimpleNamespace(
            entities=SimpleNamespace(max_energy=10.0),
            environment=SimpleNamespace(resource_capacity=10.0),
        ),
        entities=SimpleNamespace(
            alive=np.asarray([True]),
            entity_id=np.asarray([51], dtype=np.uint64),
            primary_subject_id=np.asarray([61], dtype=np.uint64),
            integrity=np.asarray([1.0], dtype=np.float32),
            fertility=np.asarray([1.0], dtype=np.float32),
            memory=np.zeros((1, 2), dtype=np.float32),
        ),
        knowledge=SimpleNamespace(observation=None),
        _stage_subject_vm_activation_contribution_trace=lambda _x: None,
        _subject_vm_activation_contribution_rows=lambda active: active,
    )
    information = SimpleNamespace(
        signals=np.zeros((1, 1), dtype=np.float32),
        subject_vm_signals=None,
        uncertainty=np.zeros(1, dtype=np.float32),
    )
    monkeypatch.setattr(
        adapter,
        "build_objective_input_ports",
        lambda **_kwargs: np.zeros((1, 16), dtype=np.float32),
    )
    result = adapter.subject_vm_action_potentials(
        simulation,
        np.asarray([0], dtype=np.int32),
        np.asarray([5.0], dtype=np.float32),
        np.zeros((1, 4), dtype=np.float32),
        information,
    )
    assert result is not None
    assert runtime.seen is sentinel
    assert runtime.consume_args is not None
    assert int(runtime.consume_args["tick"]) == 13
    assert np.array_equal(runtime.consume_args["entity_ids"], simulation.entities.entity_id)
    assert np.array_equal(runtime.consume_args["subject_ids"], simulation.entities.primary_subject_id)
