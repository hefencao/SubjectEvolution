from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import numpy as np

from se.cfg import load_config, validate_config
from se.policy import Action
from se.runtime.sim import Simulation
from se.subject_vm import (
    OP_LINEAR,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_PREDICTION_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE3_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMPredictionConfig,
    SubjectVMRegionConfig,
    SubjectVMThoughtEventConfig,
    SubjectVMTraceConfig,
)
from se.subject_vm.trace import TRACE_STORAGE_SCHEMA_V10, SubjectVMTraceStorage


def _cfg(seed: int):
    project = Path(__file__).resolve().parents[1]
    base = load_config(project / "configs/mvp_short_subject_vm_stage1_smoke.json")
    regions = tuple(
        SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=2, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )
    svm = SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE3_SCHEMA,
        node_state_width=3,
        regions=regions,
        activation=SubjectVMActivationConfig(
            schema=SUBJECT_VM_ACTIVATION_SCHEMA,
            input_port_schema=SUBJECT_VM_INPUT_PORT_SCHEMA,
            output_port_schema=SUBJECT_VM_OUTPUT_PORT_SCHEMA,
            activation_clip=8.0,
            output_clip=8.0,
        ),
        trace=SubjectVMTraceConfig(
            schema=SUBJECT_VM_TRACE_SCHEMA,
            event_schema=SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
            token_width=4,
            token_clip=8.0,
            capacity_per_subject=8,
            retention_ticks=16,
        ),
        thought_event=SubjectVMThoughtEventConfig(
            schema=SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
            enabled=True,
            capacity_per_subject=8,
            max_parent_count=2,
            retention_ticks=16,
        ),
        prediction=SubjectVMPredictionConfig(
            schema=SUBJECT_VM_PREDICTION_SCHEMA,
            enabled=True,
            max_active_paths=1,
            prediction_clip=8.0,
            error_clip=8.0,
            learning_rate=0.5,
            learned_delta_clip=8.0,
            write_enabled=False,
            action_conditioning_enabled=True,
        ),
    )
    cfg = replace(
        base,
        run=replace(base.run, seed=seed, ticks=2),
        world=replace(base.world, initial_entities=16, max_entities=16),
        subject_vm=svm,
    )
    validate_config(cfg)
    return cfg


def _sim(tmp_path: Path, seed: int = 70900) -> Simulation:
    sim = Simulation(_cfg(seed), tmp_path, backend="cpu")
    storage = sim.subject_vm.storage
    assert storage is not None
    storage.node_expressed[:, 0] = True
    storage.node_operator_id[:, 0] = OP_LINEAR
    storage.node_prediction_port[:, 0] = np.int16(0)
    storage.node_prediction_gate[:, 0] = np.float32(1.0)
    storage.node_expressed[:, 1] = True
    storage.node_operator_id[:, 1] = OP_LINEAR
    storage.node_trace_port[:, 1] = np.int16(0)
    storage.node_trace_gate[:, 1] = np.float32(1.0)
    storage.validate_internal()
    return sim


def test_pred_pfe0_ordinary_runtime_histories_settlement_on_same_trace_event(tmp_path: Path) -> None:
    sim = _sim(tmp_path / "runtime")
    sim.step()
    settlement = sim.subject_vm.last_prediction_settlement_batch
    trace = sim.subject_vm.trace_storage
    assert settlement is not None and trace is not None
    evidence = trace.read_prediction_evidence(
        rows=np.asarray(settlement.rows, dtype=np.int32),
        event_ids=np.asarray(settlement.event_ids, dtype=np.uint64),
    )
    assert np.all(evidence.available == settlement.settled)
    np.testing.assert_array_equal(evidence.commitment_action_ids, settlement.commitment_action_ids)
    np.testing.assert_allclose(evidence.prediction_values, settlement.prediction_values, rtol=0, atol=0)
    np.testing.assert_allclose(evidence.realized_values, settlement.realized_values, rtol=0, atol=0)
    np.testing.assert_allclose(evidence.error_values, settlement.error_values, rtol=0, atol=0)
    np.testing.assert_array_equal(evidence.success, np.asarray(sim.last_resolutions.success, dtype=bool))
    np.testing.assert_array_equal(evidence.failure_reason, np.asarray(sim.last_resolutions.failure_reason, dtype=np.uint8))


def test_pred_pfe0_v10_trace_snapshot_restores_without_fabricated_prediction_history(tmp_path: Path) -> None:
    sim = _sim(tmp_path / "legacy")
    trace = sim.subject_vm.trace_storage
    assert trace is not None
    payload = trace.snapshot_state()
    payload["schema"] = TRACE_STORAGE_SCHEMA_V10
    for name in trace.prediction_evidence_snapshot_array_names():
        payload["arrays"].pop(name, None)
    restored = SubjectVMTraceStorage.from_snapshot(trace.cfg, trace.entity_capacity, payload)
    assert restored.prediction_evidence_valid is not None
    assert not np.any(restored.prediction_evidence_valid)
    assert restored.prediction_values is not None
    assert restored.prediction_error_values is not None
    assert not np.any(restored.prediction_values)
    assert not np.any(restored.prediction_error_values)


def test_pred_pfe0_shared_recall_event_identity_reads_same_evidence_across_branch_sources() -> None:
    from se.subject_vm import (
        SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA,
        SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA,
        SubjectVMObjectiveEventBatch,
        SubjectVMPredictionSettlementBatch,
        SubjectVMRuntime,
        SubjectVMThoughtEventAppendBatch,
        SubjectVMThoughtEventRecallConfig,
        SubjectVMThoughtEventRecallRequest,
        SubjectVMThoughtTokenBatch,
    )
    from se.subject_vm.thought_event import SubjectVMThoughtEventAccounting

    cfg = _cfg(70901).subject_vm
    cfg = replace(
        cfg,
        thought_event=replace(
            cfg.thought_event,
            recall=SubjectVMThoughtEventRecallConfig(
                schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA,
                enabled=True,
                content_mode="identity",
                min_age_ticks=1,
                max_ingress_paths=1,
                query_similarity_threshold=0.8,
            ),
        ),
    )

    def make_runtime(source: str):
        runtime = SubjectVMRuntime.initialize(
            cfg,
            entity_capacity=1,
            active_rows=np.asarray([0], dtype=np.int32),
            entity_ids=np.asarray([11], dtype=np.uint64),
            subject_ids=np.asarray([21], dtype=np.uint64),
        )
        storage = runtime.storage
        trace = runtime.trace_storage
        arena = runtime.thought_event_arena
        assert storage is not None and trace is not None and arena is not None
        storage.node_expressed[0, 0] = True
        storage.node_operator_id[0, 0] = OP_LINEAR
        storage.node_recall_port[0, 0] = np.int16(0)
        storage.node_recall_gate[0, 0] = np.float32(1.0)
        storage.validate_internal()
        # Two historical events share the same existing event identity across trace/ThoughtEvent.
        batch = SubjectVMObjectiveEventBatch(
            tick=4,
            rows=np.asarray([0], dtype=np.int32),
            event_ids=np.asarray([401], dtype=np.uint64),
            entity_ids=np.asarray([11], dtype=np.uint64),
            subject_ids=np.asarray([21], dtype=np.uint64),
            action_ids=np.asarray([int(Action.HARVEST)], dtype=np.int16),
            target_subject_ids=np.asarray([0], dtype=np.uint64),
            success=np.asarray([False]),
            failure_reason=np.asarray([3], dtype=np.uint8),
            sampled_probability=np.asarray([0.25], dtype=np.float32),
            objective_delta=np.asarray([[-1.0] + [0.0] * 11], dtype=np.float32),
            resolution_resource_delta=np.asarray([[0.0, 0.0, 0.0, 0.0]], dtype=np.float32),
            resolution_internal_resource_delta=np.asarray([[0.0, 0.0, 0.0, 0.0]], dtype=np.float32),
            resolution_energy_cost=np.asarray([0.5], dtype=np.float32),
        )
        tokens = SubjectVMThoughtTokenBatch(
            tick=4,
            rows=np.asarray([0], dtype=np.int32),
            emitted=np.asarray([True]),
            tokens=np.asarray([[0.25, 2.0, 7.0, 4.0]], dtype=np.float32),
            action_potentials=np.zeros((1, len(Action)), dtype=np.float32),
        )
        trace.append(
            batch,
            tokens,
            owner_entity_ids=storage.owner_entity_id,
            owner_subject_ids=storage.owner_subject_id,
            accounting=runtime.trace_accounting,
        )
        prediction = np.arange(21, dtype=np.float32)[None, :] / 10.0
        error = np.linspace(-1.0, 1.0, 21, dtype=np.float32)[None, :]
        trace.record_prediction_settlement(
            SubjectVMPredictionSettlementBatch(
                tick=4,
                rows=np.asarray([0], dtype=np.int32),
                settled=np.asarray([True]),
                commitment_serial=np.asarray([9], dtype=np.uint64),
                commitment_action_ids=np.asarray([int(Action.HARVEST)], dtype=np.int16),
                event_ids=np.asarray([401], dtype=np.uint64),
                prediction_values=prediction,
                realized_values=np.zeros((1, 21), dtype=np.float32),
                error_values=error,
                write_applied=np.asarray([False]),
                updated_node_count=np.asarray([0], dtype=np.uint16),
                updated_edge_count=np.asarray([0], dtype=np.uint16),
            )
        )
        for tick, event_id, token in (
            (4, 401, [0.25, 2.0, 7.0, 4.0]),
            (5, 402, [7.5, -2.0, 0.5, -4.0]),
        ):
            arena.append(
                SubjectVMThoughtEventAppendBatch(
                    tick=tick,
                    rows=np.asarray([0], dtype=np.int32),
                    event_ids=np.asarray([event_id], dtype=np.uint64),
                    entity_ids=np.asarray([11], dtype=np.uint64),
                    subject_ids=np.asarray([21], dtype=np.uint64),
                    emitted=np.asarray([True]),
                    tokens=np.asarray([token], dtype=np.float32),
                    parent_count=np.asarray([0], dtype=np.uint8),
                    parent_event_ids=np.zeros((1, arena.max_parent_count), dtype=np.uint64),
                    parent_weights=np.zeros((1, arena.max_parent_count), dtype=np.float32),
                    address_keys=np.zeros((1, arena.address_width), dtype=np.float32),
                ),
                owner_entity_ids=np.asarray([11], dtype=np.uint64),
                owner_subject_ids=np.asarray([21], dtype=np.uint64),
                accounting=SubjectVMThoughtEventAccounting(),
            )
        request = SubjectVMThoughtEventRecallRequest(
            query_schema=SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA,
            request_source=source,
            requested=np.asarray([True]),
            query_tokens=np.asarray([[99.0, 1.0, -99.0, 2.0]], dtype=np.float32),
            query_coordinate_mask=np.asarray([[False, True, False, True]], dtype=bool),
        )
        runtime.activate(
            rows=np.asarray([0], dtype=np.int32),
            input_values=np.zeros((1, 16), dtype=np.float32),
            tick=6,
            output_width=len(Action),
            thought_event_recall_request=request,
        )
        assert int(runtime.last_thought_event_recall_selection.event_ids[0]) == 401  # type: ignore[union-attr]
        return runtime.read_recalled_prediction_evidence()

    predictor = make_runtime("neutral-predictor")
    solver = make_runtime("general-solver")
    assert bool(predictor.available[0]) and bool(solver.available[0])
    np.testing.assert_array_equal(predictor.requested_event_ids, solver.requested_event_ids)
    np.testing.assert_array_equal(predictor.prediction_values, solver.prediction_values)
    np.testing.assert_array_equal(predictor.realized_values, solver.realized_values)
    np.testing.assert_array_equal(predictor.error_values, solver.error_values)
    np.testing.assert_array_equal(predictor.failure_reason, solver.failure_reason)
