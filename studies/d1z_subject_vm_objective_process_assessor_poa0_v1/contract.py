"""PRED-OA0 diagnostic: objective prediction evidence as process assessment.

This study composes existing P1 prediction settlement with the PRED-PC0
identity-bound process-credit carrier.  The adapter below is deliberately
study-local.  It creates no teacher, value, memory, or runtime owner.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm import (
    OBJECTIVE_EVENT_DELTA_NAMES,
    OP_LINEAR,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_PREDICTION_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE3B_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMEligibilityConfig,
    SubjectVMFeedbackIngressConfig,
    SubjectVMFeedbackPlasticityConfig,
    SubjectVMObjectiveEventBatch,
    SubjectVMPredictionConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    SubjectVMTraceConfig,
    validate_subject_vm_config,
)
from se.subject_vm.prediction import (
    SubjectVMPredictionSettlementBatch,
    project_predictions,
)
from se.subject_vm.process_supervision import (
    PROCESS_ASPECT_PREDICTION,
    PROCESS_ASSESSOR_MANUAL_TASK,
    PROCESS_ASSESSOR_OBJECTIVE,
    SubjectVMProcessAssessmentBatch,
    SubjectVMProcessEligibilitySnapshotBatch,
    apply_direct_process_supervision,
    capture_process_eligibility_delta,
)
from se.subject_vm.storage import ACTIVATION_PHASE_MASK, LOCAL_ELIGIBILITY_FLAG
from se.subject_vm.thought_event import make_internal_thought_event_ids
from se.experiments.subject_vm_short_paired_study import _canonical_sha256

STAGE = "PRED-OA0"
TARGET_SCHEMA = "se-subject-vm-pred-oa0-target-v1"
RECORD_SCHEMA = "se-subject-vm-pred-oa0-diagnostic-record-v1"
REPORT_SCHEMA = "se-subject-vm-pred-oa0-diagnostic-report-v1"
DEVELOPMENT_RECORD_SCHEMA = "se-subject-vm-pred-oa0-development-record-v1"
DEVELOPMENT_REPORT_SCHEMA = "se-subject-vm-pred-oa0-development-report-v1"
DIAGNOSTIC_SEEDS = tuple(range(74491, 74501))
DEVELOPMENT_SEEDS = tuple(range(74501, 74509))
# Kept as a compatibility alias for diagnostic tooling and the pre-freeze
# design language.  Fresh execution is authorized only through a verified
# canonical target, never by this alias alone.
FUTURE_FRESH_SEEDS = DEVELOPMENT_SEEDS
RECODINGS = ("basis-a", "basis-b")
ARMS = (
    "objective-assessment",
    "manual-reference",
    "shuffled-objective",
    "settlement-cut",
)

RESOURCE0_FACT = len(OBJECTIVE_EVENT_DELTA_NAMES)
POSITIVE_BASIS_EDGE = 0
NEGATIVE_BASIS_EDGE = 1


@dataclass(frozen=True)
class Parameters:
    training_pairs: int = 12
    target_magnitude: float = 0.8
    step_scale: float = 0.25
    intact_mae_ceiling: float = 0.05
    shuffled_mae_floor: float = 1.0
    cut_mae_floor: float = 0.75
    route_margin_floor: float = 0.5
    equality_tolerance: float = 1.0e-7

    def validate(self) -> None:
        if self != Parameters():
            raise ValueError("PRED-OA0 diagnostic parameter contract changed")


def _canonical_sha256(payload: Any) -> str:
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    """Verify the immutable OA0 target and all of its source identities."""
    if not target.is_file():
        raise FileNotFoundError(target)
    payload = json.loads(target.read_text(encoding="utf-8"))
    if payload.get("schema") != TARGET_SCHEMA or payload.get("stage") != STAGE:
        raise ValueError("PRED-OA0 target schema/stage mismatch")
    if payload.get("evidence_class") != "DEVELOPMENT":
        raise ValueError("PRED-OA0 target must be a development target")
    canonical = payload.get("canonical_sha256")
    if not isinstance(canonical, str):
        raise ValueError("PRED-OA0 target canonical identity is missing")
    unsigned = {key: value for key, value in payload.items() if key != "canonical_sha256"}
    if _canonical_sha256(unsigned) != canonical:
        raise ValueError("PRED-OA0 target canonical identity mismatch")
    if tuple(int(value) for value in payload.get("development_seeds", ())) != DEVELOPMENT_SEEDS:
        raise ValueError("PRED-OA0 development seed panel mismatch")
    if tuple(int(value) for value in payload.get("diagnostic_seeds_excluded", ())) != DIAGNOSTIC_SEEDS:
        raise ValueError("PRED-OA0 diagnostic exclusion panel mismatch")
    if payload.get("recodings") != list(RECODINGS) or payload.get("arms") != list(ARMS):
        raise ValueError("PRED-OA0 recoding/arm panel mismatch")
    if payload.get("parameters") != asdict(Parameters()):
        raise ValueError("PRED-OA0 target parameter contract mismatch")
    protocol = payload.get("protocol")
    if not isinstance(protocol, dict) or int(protocol.get("training_pairs", -1)) != Parameters().training_pairs:
        raise ValueError("PRED-OA0 target training-pair contract mismatch")
    identities = payload.get("source_identity")
    if not isinstance(identities, list) or not identities:
        raise ValueError("PRED-OA0 target source identity is missing")
    root = project.resolve()
    for entry in identities:
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
            raise ValueError("PRED-OA0 target source identity entry is invalid")
        source = root / entry["path"]
        if not source.is_file() or _file_sha256(source) != entry.get("sha256"):
            raise ValueError(f"PRED-OA0 target source identity mismatch: {entry.get('path')}")
    return {
        "target_sha256": canonical,
        "development_seeds": list(DEVELOPMENT_SEEDS),
        "diagnostic_seeds_excluded": list(DIAGNOSTIC_SEEDS),
        "parameters": asdict(Parameters()),
    }


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(
            name=name,
            node_capacity=2,
            edge_capacity=2,
            update_period=1,
        )
        for name in SUBJECT_VM_REGION_NAMES
    )


def _config() -> SubjectVMConfig:
    cfg = SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE3B_SCHEMA,
        node_state_width=2,
        regions=_regions(),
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
            retention_ticks=8,
        ),
        eligibility=SubjectVMEligibilityConfig(
            schema=SUBJECT_VM_ELIGIBILITY_SCHEMA,
            decay=0.99,
            clip=8.0,
            max_age_ticks=8,
        ),
        feedback_ingress=SubjectVMFeedbackIngressConfig(
            schema=SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
            enabled=True,
            fact_clip=8.0,
            max_ingress_paths=1,
        ),
        feedback_plasticity=SubjectVMFeedbackPlasticityConfig(
            schema=SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
            enabled=True,
            modulation_clip=4.0,
            step_scale=0.25,
            node_bias_delta_clip=0.5,
            edge_forward_gate_delta_clip=0.5,
            node_bias_bound=4.0,
            edge_forward_gate_bound=2.0,
            max_l1_delta_per_tick=2.0,
        ),
        prediction=SubjectVMPredictionConfig(
            schema=SUBJECT_VM_PREDICTION_SCHEMA,
            enabled=True,
            max_active_paths=2,
            prediction_clip=8.0,
            error_clip=8.0,
            learning_rate=0.5,
            learned_delta_clip=8.0,
            write_enabled=False,
        ),
    )
    validate_subject_vm_config(cfg)
    return cfg


def _runtime() -> SubjectVMRuntime:
    runtime = SubjectVMRuntime.initialize(
        _config(),
        entity_capacity=1,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=np.asarray([1001], dtype=np.uint64),
        subject_ids=np.asarray([2001], dtype=np.uint64),
    )
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("PRED-OA0 storage missing")

    # Two symmetric signed bases cancel before learning.  Reciprocal recoding
    # chooses which already-transmitting route should dominate; no edge must
    # cross the zero-transmission eligibility dead zone.
    storage.node_expressed[0, :3] = True
    storage.node_operator_id[0, :3] = OP_LINEAR
    storage.node_activation_phase[0, :2] = np.uint16(0)
    storage.node_activation_phase[0, 2] = np.uint16(1)
    storage.node_input_port[0, 0] = np.int16(0)
    storage.node_input_gate[0, 0] = np.float32(1.0)
    storage.node_input_port[0, 1] = np.int16(0)
    storage.node_input_gate[0, 1] = np.float32(-1.0)
    for edge, source in enumerate((0, 1)):
        storage.edge_expressed[0, edge] = True
        storage.edge_source[0, edge] = np.int32(source)
        storage.edge_target[0, edge] = np.int32(2)
        storage.edge_forward_gate[0, edge] = np.float32(0.5)
        storage.edge_bandwidth[0, edge] = np.float32(8.0)
        storage.edge_phase_mask[0, edge] = ACTIVATION_PHASE_MASK
        storage.plasticity_flags[0, edge] = LOCAL_ELIGIBILITY_FLAG
        storage.edge_eligibility_gate[0, edge] = np.float32(1.0)
    storage.node_prediction_port[0, 2] = np.int16(RESOURCE0_FACT)
    storage.node_prediction_gate[0, 2] = np.float32(1.0)
    storage.validate_internal()
    return runtime


def _clear_local_eligibility(runtime: SubjectVMRuntime) -> None:
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("PRED-OA0 storage missing")
    storage.node_eligibility_value[:] = 0.0
    storage.node_eligibility_fast_value[:] = 0.0
    storage.node_eligibility_age[:] = 0
    storage.eligibility_value[:] = 0.0
    storage.eligibility_fast_value[:] = 0.0
    storage.eligibility_age[:] = 0
    storage.eligibility_last_tick[:] = -1


def _objective_event(
    runtime: SubjectVMRuntime,
    *,
    tick: int,
    event_id: int,
    realized_resource0: float,
) -> SubjectVMObjectiveEventBatch:
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("PRED-OA0 storage missing")
    resource = np.zeros((1, 4), dtype=np.float32)
    resource[0, 0] = np.float32(realized_resource0)
    return SubjectVMObjectiveEventBatch(
        tick=int(tick),
        rows=np.asarray([0], dtype=np.int32),
        event_ids=np.asarray([event_id], dtype=np.uint64),
        entity_ids=storage.owner_entity_id[[0]].copy(),
        subject_ids=storage.owner_subject_id[[0]].copy(),
        action_ids=np.asarray([0], dtype=np.int16),
        target_subject_ids=np.asarray([0], dtype=np.uint64),
        success=np.asarray([True]),
        failure_reason=np.asarray([0], dtype=np.uint8),
        sampled_probability=np.asarray([0.5], dtype=np.float32),
        objective_delta=np.zeros(
            (1, len(OBJECTIVE_EVENT_DELTA_NAMES)), dtype=np.float32
        ),
        resolution_resource_delta=resource,
        resolution_internal_resource_delta=np.zeros((1, 4), dtype=np.float32),
        resolution_energy_cost=np.zeros(1, dtype=np.float32),
    )


def objective_prediction_process_assessment(
    storage: Any,
    *,
    snapshot: SubjectVMProcessEligibilitySnapshotBatch,
    settlement: SubjectVMPredictionSettlementBatch,
    expected_commitment_serial: np.ndarray,
    fact_coordinate: int,
) -> SubjectVMProcessAssessmentBatch:
    """Join one prior cognition carrier to later objective settlement evidence.

    The target cognition identity comes only from the PC0 snapshot.  The score
    and provenance come only from the later P1 settlement.  A caller must
    retain the commitment serial captured with the snapshot; row coincidence
    alone is insufficient evidence ownership.
    """
    snapshot.validate(storage)
    count = snapshot.size
    rows = np.asarray(settlement.rows, dtype=np.int32)
    settled = np.asarray(settlement.settled, dtype=bool)
    serials = np.asarray(settlement.commitment_serial, dtype=np.uint64)
    expected_serials = np.asarray(expected_commitment_serial, dtype=np.uint64)
    provenance = np.asarray(settlement.event_ids, dtype=np.uint64)
    errors = np.asarray(settlement.error_values, dtype=np.float32)
    if rows.shape != (count,) or not np.array_equal(rows, snapshot.rows):
        raise ValueError("objective process evidence rows differ from cognition snapshot")
    if settled.shape != (count,) or not np.all(settled):
        raise ValueError("objective process evidence requires completed settlement")
    if serials.shape != (count,) or expected_serials.shape != (count,):
        raise ValueError("objective process evidence commitment serials must align")
    if not np.array_equal(serials, expected_serials):
        raise ValueError("objective process evidence commitment serial mismatch")
    if int(settlement.tick) <= int(snapshot.tick):
        raise ValueError("objective process evidence must be time-separated")
    if provenance.shape != (count,) or np.any(provenance == 0):
        raise ValueError("objective process evidence requires world-event provenance")
    if np.any(provenance == np.asarray(snapshot.target_event_ids, dtype=np.uint64)):
        raise ValueError("objective evidence event must differ from target cognition event")
    if errors.ndim != 2 or errors.shape[0] != count:
        raise ValueError("objective process evidence error vectors must align")
    coordinate = int(fact_coordinate)
    if not 0 <= coordinate < errors.shape[1]:
        raise ValueError("objective process evidence fact coordinate is out of range")

    score_mask = np.zeros(errors.shape, dtype=bool)
    score_mask[:, coordinate] = True
    assessment = SubjectVMProcessAssessmentBatch(
        tick=int(settlement.tick),
        rows=snapshot.rows.copy(),
        target_event_ids=snapshot.target_event_ids.copy(),
        cognition_ordinals=snapshot.cognition_ordinals.copy(),
        aspect_kinds=np.full(count, PROCESS_ASPECT_PREDICTION, dtype=np.uint8),
        assessor_source_kinds=np.full(
            count, PROCESS_ASSESSOR_OBJECTIVE, dtype=np.uint8
        ),
        assessor_subject_ids=np.zeros(count, dtype=np.uint64),
        score_values=np.clip(errors, -1.0, 1.0).astype(np.float32),
        score_mask=score_mask,
        evidence=np.ones(count, dtype=np.float32),
        provenance_event_ids=provenance.copy(),
        delay_ticks=np.full(
            count, int(settlement.tick) - int(snapshot.tick), dtype=np.uint32
        ),
    )
    assessment.validate(storage)
    return assessment


def _manual_reference_assessment(
    snapshot: SubjectVMProcessEligibilitySnapshotBatch,
    *,
    residual: float,
    tick: int,
) -> SubjectVMProcessAssessmentBatch:
    scores = np.zeros((snapshot.size, RESOURCE0_FACT + 1), dtype=np.float32)
    mask = np.zeros_like(scores, dtype=bool)
    scores[:, RESOURCE0_FACT] = np.float32(np.clip(residual, -1.0, 1.0))
    mask[:, RESOURCE0_FACT] = True
    return SubjectVMProcessAssessmentBatch(
        tick=int(tick),
        rows=snapshot.rows.copy(),
        target_event_ids=snapshot.target_event_ids.copy(),
        cognition_ordinals=snapshot.cognition_ordinals.copy(),
        aspect_kinds=np.full(
            snapshot.size, PROCESS_ASPECT_PREDICTION, dtype=np.uint8
        ),
        assessor_source_kinds=np.full(
            snapshot.size, PROCESS_ASSESSOR_MANUAL_TASK, dtype=np.uint8
        ),
        assessor_subject_ids=np.zeros(snapshot.size, dtype=np.uint64),
        score_values=scores,
        score_mask=mask,
        evidence=np.ones(snapshot.size, dtype=np.float32),
        provenance_event_ids=np.zeros(snapshot.size, dtype=np.uint64),
        delay_ticks=np.full(snapshot.size, int(tick) - int(snapshot.tick), dtype=np.uint32),
    )


def _active_score(assessment: SubjectVMProcessAssessmentBatch) -> float:
    active = np.asarray(assessment.score_mask[0], dtype=bool)
    return float(np.asarray(assessment.score_values[0], dtype=np.float32)[active][0])


def _swap_assessment_payloads(
    left: SubjectVMProcessAssessmentBatch,
    right: SubjectVMProcessAssessmentBatch,
) -> tuple[SubjectVMProcessAssessmentBatch, SubjectVMProcessAssessmentBatch]:
    """Observer-only wrong-binding control with an unchanged score multiset."""
    return (
        replace(
            left,
            score_values=right.score_values.copy(),
            score_mask=right.score_mask.copy(),
            evidence=right.evidence.copy(),
            provenance_event_ids=right.provenance_event_ids.copy(),
            delay_ticks=right.delay_ticks.copy(),
        ),
        replace(
            right,
            score_values=left.score_values.copy(),
            score_mask=left.score_mask.copy(),
            evidence=left.evidence.copy(),
            provenance_event_ids=left.provenance_event_ids.copy(),
            delay_ticks=left.delay_ticks.copy(),
        ),
    )


def _capture_settlement(
    runtime: SubjectVMRuntime,
    *,
    input_value: float,
    realized_resource0: float,
    tick: int,
    world_event_id: int,
) -> dict[str, Any]:
    storage = runtime.storage
    owner = runtime.prediction_owner
    if storage is None or owner is None:
        raise RuntimeError("PRED-OA0 prediction owner missing")
    _clear_local_eligibility(runtime)
    rows = np.asarray([0], dtype=np.int32)
    before_node = storage.node_eligibility_value[rows].copy()
    before_edge = storage.eligibility_value[rows].copy()
    inputs = np.zeros((1, 16), dtype=np.float32)
    inputs[0, 0] = np.float32(input_value)
    activation = runtime.activate(
        rows=rows,
        input_values=inputs,
        tick=int(tick),
        output_width=8,
    )
    cognition_event_ids = make_internal_thought_event_ids(
        storage.owner_entity_id[rows], tick=int(tick), cognition_ordinal=1
    )
    snapshot = capture_process_eligibility_delta(
        storage,
        rows=rows,
        target_event_ids=cognition_event_ids,
        cognition_ordinals=np.asarray([1], dtype=np.uint8),
        before_node_values=before_node,
        before_edge_values=before_edge,
        tick=int(tick),
    )
    projection = runtime.commit_prediction(rows, tick=int(tick))
    expected_serial = owner.commitment_serial[rows].copy()
    runtime.discard_pending_activation_metadata()
    runtime.commit_objective_events(
        _objective_event(
            runtime,
            tick=int(tick) + 1,
            event_id=int(world_event_id),
            realized_resource0=float(realized_resource0),
        )
    )
    settlement = runtime.last_prediction_settlement_batch
    if settlement is None:
        raise RuntimeError("PRED-OA0 settlement missing")
    assessment = objective_prediction_process_assessment(
        storage,
        snapshot=snapshot,
        settlement=settlement,
        expected_commitment_serial=expected_serial,
        fact_coordinate=RESOURCE0_FACT,
    )
    prediction = float(projection.values[0, RESOURCE0_FACT])
    manual = _manual_reference_assessment(
        snapshot,
        residual=float(realized_resource0) - prediction,
        tick=int(settlement.tick),
    )
    return {
        "snapshot": snapshot,
        "settlement": settlement,
        "expected_serial": expected_serial,
        "assessment": assessment,
        "manual": manual,
        "prediction": prediction,
        "action_abs_max": float(
            np.max(np.abs(np.asarray(activation.action_potentials, dtype=np.float64)))
        ),
    }


def _guard_rejects(callable_: Any) -> bool:
    try:
        callable_()
    except ValueError:
        return True
    return False


def _train_arm(
    *,
    seed: int,
    recoding: str,
    arm: str,
    p: Parameters,
) -> dict[str, Any]:
    if recoding not in RECODINGS or arm not in ARMS:
        raise ValueError("PRED-OA0 recoding/arm is invalid")
    recoding_sign = 1.0 if recoding == "basis-a" else -1.0
    runtime = _runtime()
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("PRED-OA0 storage missing")
    rng = np.random.default_rng(int(seed) * 1009 + (0 if recoding == "basis-a" else 1))
    evidence_audit: list[dict[str, Any]] = []
    score_multiset_preserved = True
    manual_score_parity = True
    action_abs_max = 0.0
    first: dict[str, Any] | None = None

    for pair_index in range(p.training_pairs):
        order = [1.0, -1.0]
        rng.shuffle(order)
        pair: list[dict[str, Any]] = []
        for within_pair, input_value in enumerate(order):
            tick = 100 + pair_index * 6 + within_pair * 2
            target = recoding_sign * p.target_magnitude * input_value
            item = _capture_settlement(
                runtime,
                input_value=input_value,
                realized_resource0=target,
                tick=tick,
                world_event_id=1_000_000 + pair_index * 10 + within_pair + 1,
            )
            if first is None:
                first = item
            action_abs_max = max(action_abs_max, float(item["action_abs_max"]))
            objective = item["assessment"]
            manual = item["manual"]
            manual_score_parity &= bool(
                np.allclose(
                    np.asarray(objective.score_values)[:, RESOURCE0_FACT],
                    np.asarray(manual.score_values)[:, RESOURCE0_FACT],
                    rtol=0.0,
                    atol=p.equality_tolerance,
                )
            )
            settlement = item["settlement"]
            evidence_audit.append(
                {
                    "target_identity_exact": bool(
                        np.array_equal(
                            objective.target_event_ids,
                            item["snapshot"].target_event_ids,
                        )
                    ),
                    "serial_exact": bool(
                        np.array_equal(
                            settlement.commitment_serial, item["expected_serial"]
                        )
                    ),
                    "provenance_exact": bool(
                        np.array_equal(
                            objective.provenance_event_ids, settlement.event_ids
                        )
                    ),
                    "delay_positive": bool(np.all(objective.delay_ticks > 0)),
                    "objective_source": bool(
                        np.all(
                            objective.assessor_source_kinds
                            == PROCESS_ASSESSOR_OBJECTIVE
                        )
                    ),
                }
            )
            pair.append(item)

        objective_pair = (pair[0]["assessment"], pair[1]["assessment"])
        if arm == "shuffled-objective":
            selected = _swap_assessment_payloads(*objective_pair)
            original_scores = sorted(_active_score(value) for value in objective_pair)
            selected_scores = sorted(_active_score(value) for value in selected)
            score_multiset_preserved &= original_scores == selected_scores
        elif arm == "objective-assessment":
            selected = objective_pair
        elif arm == "manual-reference":
            selected = (pair[0]["manual"], pair[1]["manual"])
        else:
            selected = ()

        if selected:
            for item, assessment in zip(pair, selected, strict=True):
                apply_direct_process_supervision(
                    storage,
                    snapshot=item["snapshot"],
                    assessment=assessment,
                    step_scale=p.step_scale,
                )

    if first is None:
        raise RuntimeError("PRED-OA0 produced no diagnostic evidence")
    snapshot = first["snapshot"]
    settlement = first["settlement"]
    expected_serial = first["expected_serial"]
    same_tick_rejected = _guard_rejects(
        lambda: objective_prediction_process_assessment(
            storage,
            snapshot=snapshot,
            settlement=replace(settlement, tick=int(snapshot.tick)),
            expected_commitment_serial=expected_serial,
            fact_coordinate=RESOURCE0_FACT,
        )
    )
    serial_mismatch_rejected = _guard_rejects(
        lambda: objective_prediction_process_assessment(
            storage,
            snapshot=snapshot,
            settlement=settlement,
            expected_commitment_serial=expected_serial + np.uint64(1),
            fact_coordinate=RESOURCE0_FACT,
        )
    )
    provenance_cut_rejected = _guard_rejects(
        lambda: objective_prediction_process_assessment(
            storage,
            snapshot=snapshot,
            settlement=replace(
                settlement, event_ids=np.zeros_like(settlement.event_ids)
            ),
            expected_commitment_serial=expected_serial,
            fact_coordinate=RESOURCE0_FACT,
        )
    )

    evaluation: list[dict[str, float]] = []
    for offset, input_value in enumerate((-1.0, 1.0)):
        _clear_local_eligibility(runtime)
        inputs = np.zeros((1, 16), dtype=np.float32)
        inputs[0, 0] = np.float32(input_value)
        activation = runtime.activate(
            rows=np.asarray([0], dtype=np.int32),
            input_values=inputs,
            tick=10_000 + offset,
            output_width=8,
        )
        projection = project_predictions(
            storage,
            rows=np.asarray([0], dtype=np.int32),
            tick=10_000 + offset,
        )
        runtime.discard_pending_activation_metadata()
        target = recoding_sign * p.target_magnitude * input_value
        prediction = float(projection.values[0, RESOURCE0_FACT])
        evaluation.append(
            {
                "input": input_value,
                "target": target,
                "prediction": prediction,
                "absolute_error": abs(target - prediction),
            }
        )
        action_abs_max = max(
            action_abs_max,
            float(
                np.max(
                    np.abs(np.asarray(activation.action_potentials, dtype=np.float64))
                )
            ),
        )

    learned = storage.edge_learned_forward_gate_delta[
        0, [POSITIVE_BASIS_EDGE, NEGATIVE_BASIS_EDGE]
    ].astype(np.float64)
    desired_margin = (
        float(learned[0] - learned[1])
        if recoding_sign > 0
        else float(learned[1] - learned[0])
    )
    return {
        "evaluation": evaluation,
        "mean_absolute_error": float(
            np.mean([value["absolute_error"] for value in evaluation])
        ),
        "learned_edge_delta": learned.tolist(),
        "desired_route_margin": desired_margin,
        "evidence_contract": {
            "all_target_identity_exact": all(
                value["target_identity_exact"] for value in evidence_audit
            ),
            "all_commitment_serial_exact": all(
                value["serial_exact"] for value in evidence_audit
            ),
            "all_world_provenance_exact": all(
                value["provenance_exact"] for value in evidence_audit
            ),
            "all_delay_positive": all(
                value["delay_positive"] for value in evidence_audit
            ),
            "all_objective_source": all(
                value["objective_source"] for value in evidence_audit
            ),
            "manual_score_parity": bool(manual_score_parity),
            "same_tick_self_assessment_rejected": bool(same_tick_rejected),
            "commitment_serial_mismatch_rejected": bool(serial_mismatch_rejected),
            "world_provenance_cut_rejected": bool(provenance_cut_rejected),
            "shuffled_score_multiset_preserved": bool(score_multiset_preserved),
        },
        "action_abs_max": action_abs_max,
        "native_prediction_write_enabled": bool(
            storage.cfg.prediction.write_enabled
            or storage.cfg.prediction.edge_write_enabled
        ),
    }


def assess_record(
    record: dict[str, Any], p: Parameters = Parameters()
) -> dict[str, Any]:
    p.validate()
    gates: dict[str, bool] = {}
    for recoding in RECODINGS:
        by_arm = record["recodings"][recoding]
        objective = by_arm["objective-assessment"]
        manual = by_arm["manual-reference"]
        shuffled = by_arm["shuffled-objective"]
        cut = by_arm["settlement-cut"]
        gates[f"{recoding}|objective_learns_prediction"] = bool(
            objective["mean_absolute_error"] <= p.intact_mae_ceiling
            and objective["desired_route_margin"] >= p.route_margin_floor
        )
        gates[f"{recoding}|objective_matches_manual_reference"] = bool(
            np.allclose(
                objective["learned_edge_delta"],
                manual["learned_edge_delta"],
                rtol=0.0,
                atol=p.equality_tolerance,
            )
            and np.allclose(
                [value["prediction"] for value in objective["evaluation"]],
                [value["prediction"] for value in manual["evaluation"]],
                rtol=0.0,
                atol=p.equality_tolerance,
            )
        )
        gates[f"{recoding}|shuffled_identity_not_equivalent"] = bool(
            shuffled["mean_absolute_error"] >= p.shuffled_mae_floor
            and shuffled["evidence_contract"]["shuffled_score_multiset_preserved"]
        )
        gates[f"{recoding}|settlement_cut_not_equivalent"] = bool(
            cut["mean_absolute_error"] >= p.cut_mae_floor
            and np.count_nonzero(np.asarray(cut["learned_edge_delta"])) == 0
        )
        gates[f"{recoding}|objective_evidence_contract"] = bool(
            all(objective["evidence_contract"].values())
        )
        gates[f"{recoding}|action_neutral_native_write_cut"] = bool(
            all(
                float(by_arm[arm]["action_abs_max"]) == 0.0
                and not bool(by_arm[arm]["native_prediction_write_enabled"])
                for arm in ARMS
            )
        )
    a = record["recodings"]["basis-a"]["objective-assessment"][
        "learned_edge_delta"
    ]
    b = record["recodings"]["basis-b"]["objective-assessment"][
        "learned_edge_delta"
    ]
    gates["reciprocal_basis_route_swaps"] = bool(a[0] > a[1] and b[1] > b[0])
    supported = bool(all(gates.values()))
    return {
        "gates": gates,
        "supported": supported,
        "status": "SUPPORTED" if supported else "NOT_SUPPORTED",
    }


def _verified_checked_in_target() -> dict[str, Any]:
    here = Path(__file__).resolve().parent
    return verify_target(project=here.parents[1], target=here / "target.json")


def run_record(
    *, seed: int, p: Parameters = Parameters(), target_sha256: str | None = None
) -> dict[str, Any]:
    p.validate()
    seed = int(seed)
    if target_sha256 is None:
        if seed not in DIAGNOSTIC_SEEDS:
            raise ValueError("PRED-OA0 fresh seeds require a frozen canonical target")
        evidence_class = "DIAGNOSTIC"
        record_schema = RECORD_SCHEMA
        fresh_authorized = False
    else:
        verified = _verified_checked_in_target()
        if str(target_sha256) != str(verified["target_sha256"]):
            raise ValueError("PRED-OA0 target identity mismatch")
        if seed not in DEVELOPMENT_SEEDS:
            raise ValueError("PRED-OA0 diagnostic/fresh seed panels cannot be mixed")
        evidence_class = "DEVELOPMENT"
        record_schema = DEVELOPMENT_RECORD_SCHEMA
        fresh_authorized = True
    recodings = {
        recoding: {
            arm: _train_arm(
                seed=seed, recoding=recoding, arm=arm, p=p
            )
            for arm in ARMS
        }
        for recoding in RECODINGS
    }
    record: dict[str, Any] = {
        "schema": record_schema,
        "stage": STAGE,
        "evidence_class": evidence_class,
        "seed": seed,
        "parameters": asdict(p),
        "recodings": recodings,
        "fresh_seed_execution_authorized": fresh_authorized,
    }
    if target_sha256 is not None:
        record["target_sha256"] = str(target_sha256)
    record["assessment"] = assess_record(record, p)
    record["record_sha256"] = _canonical_sha256(
        {key: value for key, value in record.items() if key != "record_sha256"}
    )
    return record


def assemble_diagnostic(records: list[dict[str, Any]]) -> dict[str, Any]:
    by_seed = {int(record["seed"]): record for record in records}
    if set(by_seed) != set(DIAGNOSTIC_SEEDS):
        raise ValueError("PRED-OA0 diagnostic seed panel is incomplete or duplicated")
    statuses = {
        str(seed): by_seed[seed]["assessment"]["status"]
        for seed in DIAGNOSTIC_SEEDS
    }
    supported = sum(value == "SUPPORTED" for value in statuses.values())
    objective_cells = [
        by_seed[seed]["recodings"][recoding]["objective-assessment"]
        for seed in DIAGNOSTIC_SEEDS
        for recoding in RECODINGS
    ]
    shuffled_cells = [
        by_seed[seed]["recodings"][recoding]["shuffled-objective"]
        for seed in DIAGNOSTIC_SEEDS
        for recoding in RECODINGS
    ]
    cut_cells = [
        by_seed[seed]["recodings"][recoding]["settlement-cut"]
        for seed in DIAGNOSTIC_SEEDS
        for recoding in RECODINGS
    ]
    report: dict[str, Any] = {
        "schema": REPORT_SCHEMA,
        "stage": STAGE,
        "evidence_class": "DIAGNOSTIC",
        "diagnostic_seeds": list(DIAGNOSTIC_SEEDS),
        "future_fresh_seeds_not_authorized": list(FUTURE_FRESH_SEEDS),
        "record_count": len(records),
        "supported_source_count": supported,
        "all_supported": supported == len(DIAGNOSTIC_SEEDS),
        "statuses": statuses,
        "diagnostic_summary": {
            "max_objective_mae": max(
                float(value["mean_absolute_error"]) for value in objective_cells
            ),
            "min_objective_route_margin": min(
                float(value["desired_route_margin"]) for value in objective_cells
            ),
            "min_shuffled_mae": min(
                float(value["mean_absolute_error"]) for value in shuffled_cells
            ),
            "min_settlement_cut_mae": min(
                float(value["mean_absolute_error"]) for value in cut_cells
            ),
            "all_evidence_contracts": all(
                all(value["evidence_contract"].values())
                for value in objective_cells
            ),
            "all_action_neutral": all(
                float(
                    by_seed[seed]["recodings"][recoding][arm]["action_abs_max"]
                )
                == 0.0
                for seed in DIAGNOSTIC_SEEDS
                for recoding in RECODINGS
                for arm in ARMS
            ),
        },
        "claim_boundary": (
            "study-only composition of existing prediction settlement and "
            "identity-bound process credit for one prediction aspect; not "
            "request/Goal usefulness, autonomous self teacher, knowledge/social "
            "reliability, value/reward, planner/Q, or topology"
        ),
        "fresh_seed_execution_authorized": False,
    }
    report["report_sha256"] = _canonical_sha256(report)
    return report


def assemble_development(
    *, project: Path, target: Path, raw_root: Path, output: Path
) -> dict[str, Any]:
    """Assemble fresh records after independently checking target/raw identity."""
    verified = verify_target(project=project, target=target)
    records: list[dict[str, Any]] = []
    for seed in DEVELOPMENT_SEEDS:
        path = raw_root / f"seed_{seed}.json"
        if not path.is_file():
            raise FileNotFoundError(path)
        record = json.loads(path.read_text(encoding="utf-8"))
        if record.get("schema") != DEVELOPMENT_RECORD_SCHEMA:
            raise ValueError(f"PRED-OA0 development record schema mismatch: {seed}")
        if int(record.get("seed", -1)) != int(seed):
            raise ValueError(f"PRED-OA0 development record seed mismatch: {seed}")
        if record.get("target_sha256") != verified["target_sha256"]:
            raise ValueError(f"PRED-OA0 development record target mismatch: {seed}")
        digest = record.pop("record_sha256", None)
        if not isinstance(digest, str) or _canonical_sha256(record) != digest:
            raise ValueError(f"PRED-OA0 development record digest mismatch: {seed}")
        record["record_sha256"] = digest
        canonical = assess_record(record, Parameters())
        if canonical != record.get("assessment"):
            raise ValueError(f"PRED-OA0 canonical assessment mismatch: {seed}")
        records.append(record)

    statuses = {str(seed): record["assessment"]["status"] for seed, record in zip(DEVELOPMENT_SEEDS, records, strict=True)}
    objective_cells = [
        record["recodings"][recoding]["objective-assessment"]
        for record in records
        for recoding in RECODINGS
    ]
    shuffled_cells = [
        record["recodings"][recoding]["shuffled-objective"]
        for record in records
        for recoding in RECODINGS
    ]
    cut_cells = [
        record["recodings"][recoding]["settlement-cut"]
        for record in records
        for recoding in RECODINGS
    ]
    report: dict[str, Any] = {
        "schema": DEVELOPMENT_REPORT_SCHEMA,
        "stage": STAGE,
        "evidence_class": "DEVELOPMENT",
        "target_sha256": verified["target_sha256"],
        "development_seeds": list(DEVELOPMENT_SEEDS),
        "diagnostic_seeds_excluded": list(DIAGNOSTIC_SEEDS),
        "record_count": len(records),
        "supported_source_count": sum(value == "SUPPORTED" for value in statuses.values()),
        "all_supported": all(value == "SUPPORTED" for value in statuses.values()),
        "statuses": statuses,
        "development_summary": {
            "max_objective_mae": max(float(value["mean_absolute_error"]) for value in objective_cells),
            "min_objective_route_margin": min(float(value["desired_route_margin"]) for value in objective_cells),
            "min_shuffled_mae": min(float(value["mean_absolute_error"]) for value in shuffled_cells),
            "min_settlement_cut_mae": min(float(value["mean_absolute_error"]) for value in cut_cells),
            "all_action_neutral": all(
                float(record["recodings"][recoding][arm]["action_abs_max"]) == 0.0
                for record in records
                for recoding in RECODINGS
                for arm in ARMS
            ),
            "all_objective_evidence_contracts": all(
                all(value["evidence_contract"].values()) for value in objective_cells
            ),
        },
        "claim_boundary": (
            "fresh bounded composition of later objective prediction settlement with "
            "identity-bound process credit; not Goal semantics, natural solving, "
            "autonomous teacher, value/reward, planner/Q, or topology"
        ),
        "formal_evidence": False,
    }
    report["report_sha256"] = _canonical_sha256(report)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    return report


__all__ = [
    "ARMS",
    "DIAGNOSTIC_SEEDS",
    "DEVELOPMENT_SEEDS",
    "FUTURE_FRESH_SEEDS",
    "Parameters",
    "RECODINGS",
    "RESOURCE0_FACT",
    "assemble_diagnostic",
    "assemble_development",
    "assess_record",
    "objective_prediction_process_assessment",
    "run_record",
    "verify_target",
]
