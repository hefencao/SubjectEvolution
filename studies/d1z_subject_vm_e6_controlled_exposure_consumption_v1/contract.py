"""Controlled downstream E6 exposure/consumption contract.

The graph emits the Action/argument operation.  Only a neutral live target
sidecar is supplied by this study before the ordinary world seam.  All E6
binding, staging and consumption remains runtime-owned.
"""
from __future__ import annotations

from dataclasses import replace
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
import sys

sys.path.insert(0, str(PROJECT / "src"))

from se.cfg import load_config
from se.execution import (
    ActionResolutionSnapshot,
    DeterministicActionConflictResolver,
    materialize_intent_targets,
)
from se.intents import build_intents
from se.policy import Action, PolicyDecision
from se.runtime.share_settlement import commit_shares
from se.runtime.subject_vm_trace import (
    capture_subject_vm_objective_snapshot,
    commit_subject_vm_objective_events,
)
from se.subject_vm import (
    OBJECTIVE_EVENT_DELTA_NAMES,
    OP_LINEAR,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_SCHEMA,
    SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
    SUBJECT_VM_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_DISABLED_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_OPERATION_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA,
    SUBJECT_VM_STAGE3B_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMEligibilityConfig,
    SubjectVMFeedbackIngressConfig,
    SubjectVMFeedbackPlasticityConfig,
    SubjectVMRecallRequestEmissionConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    SubjectVMThoughtEventConfig,
    SubjectVMThoughtEventRecallConfig,
    SubjectVMTraceConfig,
    evaluate_action_candidates,
    validate_subject_vm_config,
)
from se.subject_vm.action_candidate import SubjectVMActionCandidateBatch
from se.subject_vm.storage import LOCAL_ELIGIBILITY_FLAG


STUDY_ID = "SUBJECT-NN-E6-CONTROLLED-EXPOSURE-CONSUMPTION"
TARGET_SCHEMA = "se-subject-vm-e6-controlled-exposure-consumption-target-v1"
REPORT_SCHEMA = "se-subject-vm-e6-controlled-exposure-consumption-report-v1"
CONTRACT_SCHEMA = "se-subject-vm-e6-controlled-exposure-consumption-contract-v1"

ACTION_PORTS = tuple(range(8, 16))
ARGUMENT_PORTS = (16, 17, 18)
TOKEN_WIDTH = 24
OWNER_ROW = 0
TARGET_ROW = 1
OWNER_ENTITY_ID = 1101
TARGET_ENTITY_ID = 1102
OWNER_SUBJECT_ID = 2101
TARGET_SUBJECT_ID = 2102
CONTROLLED_TICK = 1
CONSUMPTION_TICK = 2
CONTROLLED_ARGUMENT_VALUE = 0.5
CONTROLLED_SUPPLY = 0.9
CONTROLLED_DEMAND = 0.5
CONDITIONS = ("intact", "target_cut", "argument_cut", "lifecycle_disabled")


def canonical_sha256(value: Any) -> str:
    payload = json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def target_source_paths() -> tuple[str, ...]:
    return (
        "docs/迭代/v0.265_E6受控联合暴露与消费合同.md",
        "studies/d1z_subject_vm_e6_controlled_exposure_consumption_v1/README.md",
        "studies/d1z_subject_vm_e6_controlled_exposure_consumption_v1/contract.py",
        "studies/d1z_subject_vm_e6_controlled_exposure_consumption_v1/run_controlled.py",
        "studies/d1z_subject_vm_e6_controlled_exposure_consumption_v1/study.json",
        "studies/d1z_subject_vm_e6_controlled_exposure_consumption_v1/test_contract.py",
        "src/se/policy.py",
        "src/se/intents.py",
        "src/se/execution.py",
        "src/se/runtime/share_settlement.py",
        "src/se/runtime/subject_vm_trace.py",
        "src/se/subject_vm/action_candidate.py",
        "src/se/subject_vm/config.py",
        "src/se/subject_vm/emission_credit.py",
        "src/se/subject_vm/feedback_plasticity.py",
        "src/se/subject_vm/runtime.py",
        "src/se/subject_vm/storage.py",
    )


def build_target(*, project: Path) -> dict[str, Any]:
    identities = [
        {"path": path, "sha256": file_sha256(project / path)}
        for path in target_source_paths()
    ]
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "DEVELOPMENT_CONTROLLED_CONTRACT",
        "contract_schema": CONTRACT_SCHEMA,
        "conditions": list(CONDITIONS),
        "fixture": {
            "owner_row": OWNER_ROW,
            "target_row": TARGET_ROW,
            "owner_entity_id": OWNER_ENTITY_ID,
            "target_entity_id": TARGET_ENTITY_ID,
            "owner_subject_id": OWNER_SUBJECT_ID,
            "target_subject_id": TARGET_SUBJECT_ID,
            "tick": CONTROLLED_TICK,
            "consumption_tick": CONSUMPTION_TICK,
            "action": "SHARE",
            "argument_coordinate": 0,
            "argument_value": CONTROLLED_ARGUMENT_VALUE,
            "supply": CONTROLLED_SUPPLY,
            "demand": CONTROLLED_DEMAND,
        },
        "source_identity": identities,
        "configuration_contract": {
            "graph_emits_action_and_argument": True,
            "controlled_target_sidecar_only": True,
            "ordinary_world_resolution": True,
            "ordinary_physical_settlement": True,
            "e4_exact_binding": True,
            "e6_runtime_owned_staging": True,
            "e6_next_activation_consumption": True,
            "observer_accounting_feed_back": False,
            "candidate_selection_or_ranking": False,
            "natural_capability_qualification": False,
            "lifecycle_selection_qualification": False,
            "catalytic_qualification": False,
        },
        "claim_boundary": (
            "controlled downstream E6 exposure/consumption contract only; no natural "
            "producer, natural learning, lifecycle selection or catalytic qualification"
        ),
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    if not target.is_file():
        raise FileNotFoundError(target)
    payload = json.loads(target.read_text(encoding="utf-8"))
    if payload.get("schema") != TARGET_SCHEMA or payload.get("study_id") != STUDY_ID:
        raise ValueError("controlled E6 target schema/study mismatch")
    canonical = payload.get("canonical_sha256")
    unsigned = {key: value for key, value in payload.items() if key != "canonical_sha256"}
    if not isinstance(canonical, str) or canonical_sha256(unsigned) != canonical:
        raise ValueError("controlled E6 target canonical identity mismatch")
    if tuple(payload.get("conditions", ())) != CONDITIONS:
        raise ValueError("controlled E6 condition panel mismatch")
    for entry in payload.get("source_identity", ()):
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
            raise ValueError("controlled E6 source identity entry is invalid")
        source = project / entry["path"]
        if not source.is_file() or file_sha256(source) != entry.get("sha256"):
            raise ValueError(
                f"controlled E6 source identity mismatch: {entry.get('path')}"
            )
    return {"target_sha256": canonical, "conditions": list(CONDITIONS)}


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    from se.subject_vm import SUBJECT_VM_REGION_NAMES

    return tuple(
        SubjectVMRegionConfig(
            name=name, node_capacity=3, edge_capacity=3, update_period=1
        )
        for name in SUBJECT_VM_REGION_NAMES
    )


def _config(*, lifecycle_enabled: bool) -> SubjectVMConfig:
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
            candidate_action_token_ports=ACTION_PORTS,
            candidate_argument_token_ports=ARGUMENT_PORTS,
            emission_credit_capture_enabled=True,
        ),
        trace=SubjectVMTraceConfig(
            schema=SUBJECT_VM_TRACE_SCHEMA,
            event_schema=SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
            token_width=TOKEN_WIDTH,
            token_clip=8.0,
            capacity_per_subject=8,
            retention_ticks=64,
        ),
        eligibility=SubjectVMEligibilityConfig(
            schema=SUBJECT_VM_ELIGIBILITY_SCHEMA,
            decay=0.9,
            clip=8.0,
            max_age_ticks=32,
        ),
        feedback_ingress=SubjectVMFeedbackIngressConfig(
            schema=SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
            enabled=True,
            fact_clip=4.0,
            max_ingress_paths=2,
            candidate_residual_schema=SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_SCHEMA,
            candidate_residual_clip=4.0,
        ),
        feedback_plasticity=SubjectVMFeedbackPlasticityConfig(
            schema=SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
            enabled=True,
            modulation_clip=1.0,
            step_scale=0.5,
            node_bias_delta_clip=0.5,
            edge_forward_gate_delta_clip=0.5,
            node_bias_bound=2.0,
            edge_forward_gate_bound=4.0,
            max_l1_delta_per_tick=16.0,
            modulation_readout_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
            emission_carrier_consumption_enabled=bool(lifecycle_enabled),
            emission_credit_binding_enabled=True,
            emission_carrier_lifecycle_schema=(
                SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_SCHEMA
                if lifecycle_enabled
                else SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_DISABLED_SCHEMA
            ),
        ),
        thought_event=SubjectVMThoughtEventConfig(
            schema=SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
            enabled=True,
            capacity_per_subject=8,
            max_parent_count=2,
            retention_ticks=64,
            recall=SubjectVMThoughtEventRecallConfig(
                schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA,
                enabled=True,
                min_age_ticks=1,
                max_ingress_paths=2,
                request_emission=SubjectVMRecallRequestEmissionConfig(
                    enabled=True,
                    schema=SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_OPERATION_SCHEMA,
                    query_token_ports=(20,),
                ),
            ),
        ),
    )
    validate_subject_vm_config(cfg)
    return cfg


def _runtime(*, lifecycle_enabled: bool) -> SubjectVMRuntime:
    return SubjectVMRuntime.initialize(
        _config(lifecycle_enabled=lifecycle_enabled),
        entity_capacity=2,
        active_rows=np.asarray([OWNER_ROW, TARGET_ROW], dtype=np.int32),
        entity_ids=np.asarray([OWNER_ENTITY_ID, TARGET_ENTITY_ID], dtype=np.uint64),
        subject_ids=np.asarray([OWNER_SUBJECT_ID, TARGET_SUBJECT_ID], dtype=np.uint64),
    )


def _express_graph(runtime: SubjectVMRuntime) -> None:
    storage = runtime.storage
    if storage is None:
        raise AssertionError("controlled fixture requires SubjectVM storage")
    # The graph operation emits SHARE (action-port index 4 -> token port 12)
    # and argument coordinate 0 (token port 16).  No target is encoded here.
    node_action, node_argument, node_mod = 0, 1, 2

    def express(node: int, *, bias: float, trace_port: int, phase: int, elig: bool) -> None:
        storage.node_expressed[OWNER_ROW, node] = True
        storage.node_operator_id[OWNER_ROW, node] = OP_LINEAR
        storage.node_activation_period[OWNER_ROW, node] = np.uint16(1)
        storage.node_activation_phase[OWNER_ROW, node] = np.uint8(phase)
        storage.node_bias[OWNER_ROW, node] = np.float32(bias)
        storage.node_trace_port[OWNER_ROW, node] = np.int16(trace_port)
        storage.node_trace_gate[OWNER_ROW, node] = np.float32(1.0)
        if elig:
            storage.node_plasticity_flags[OWNER_ROW, node] |= LOCAL_ELIGIBILITY_FLAG
            storage.node_eligibility_gate[OWNER_ROW, node] = np.float32(1.0)

    express(
        node_action,
        bias=0.20,
        trace_port=ACTION_PORTS[int(Action.SHARE)],
        phase=0,
        elig=True,
    )
    express(
        node_argument,
        bias=CONTROLLED_ARGUMENT_VALUE,
        trace_port=ARGUMENT_PORTS[0],
        phase=0,
        elig=False,
    )
    express(node_mod, bias=0.0, trace_port=-1, phase=1, elig=True)
    storage.node_modulation_gate[OWNER_ROW, node_mod] = np.float32(1.0)
    storage.node_feedback_port[OWNER_ROW, node_mod] = np.int16(len(ACTION_PORTS))
    storage.node_feedback_gate[OWNER_ROW, node_mod] = np.float32(1.0)
    storage.validate_internal()


def _activate(runtime: SubjectVMRuntime, *, tick: int) -> SubjectVMActionCandidateBatch:
    runtime.activate(
        rows=np.asarray([OWNER_ROW], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=int(tick),
        output_width=8,
        cognition_ordinal=1,
    )
    operation = runtime.last_emitted_cognition_operation
    candidates = runtime.last_emitted_action_candidates
    if operation is None or candidates is None:
        raise AssertionError("controlled graph did not emit an operation candidate")
    operation = operation.normalized(row_count=1, token_width=TOKEN_WIDTH)
    tokens = np.asarray(operation.operation_tokens, dtype=np.float32)
    emitted = np.asarray(operation.emitted, dtype=bool)
    if not bool(emitted[0]):
        raise AssertionError("controlled graph operation was not emitted")
    action_count = int(np.count_nonzero(tokens[0, list(ACTION_PORTS)] > 0.0))
    argument_count = int(np.count_nonzero(tokens[0, list(ARGUMENT_PORTS)] > 0.0))
    if action_count != 1 or argument_count != 1:
        raise AssertionError(
            f"controlled operation shape is not exact: action={action_count}, argument={argument_count}"
        )
    normalized = candidates.normalized()
    if normalized.rows.tolist() != [OWNER_ROW] or normalized.action_ids.tolist() != [int(Action.SHARE)]:
        raise AssertionError("controlled graph candidate is not the expected SHARE row")
    if normalized.argument_coordinates.tolist() != [[0]]:
        raise AssertionError("controlled graph candidate argument coordinate is not zero")
    # This is the only context supplied by the controlled fixture.  Action and
    # argument remain graph-derived; target is not inferred from the row.
    controlled = replace(
        normalized,
        entity_reference_slots=np.asarray([1], dtype=np.int16),
        entity_reference_entity_ids=np.asarray([TARGET_ENTITY_ID], dtype=np.uint64),
    ).normalized()
    runtime.last_emitted_action_candidates = controlled
    return controlled


def _entities() -> Any:
    return SimpleNamespace(
        entity_id=np.asarray([OWNER_ENTITY_ID, TARGET_ENTITY_ID], dtype=np.uint64),
        primary_subject_id=np.asarray([OWNER_SUBJECT_ID, TARGET_SUBJECT_ID], dtype=np.uint64),
        alive=np.asarray([True, True], dtype=bool),
        energy=np.asarray([3.0, 2.0], dtype=np.float32),
        integrity=np.ones(2, dtype=np.float32),
        fertility=np.ones(2, dtype=np.float32),
        x=np.zeros(2, dtype=np.float32),
        y=np.zeros(2, dtype=np.float32),
        vx=np.zeros(2, dtype=np.float32),
        vy=np.zeros(2, dtype=np.float32),
        information_store=np.zeros(2, dtype=np.float32),
        resource_store=np.zeros((2, 4), dtype=np.float32),
        resource_store_capacity=np.full((2, 4), 10.0, dtype=np.float32),
        shared_energy_received_total=np.zeros(2, dtype=np.float32),
    )


def _simulation(runtime: SubjectVMRuntime, entities: Any) -> Any:
    return SimpleNamespace(
        tick=CONTROLLED_TICK,
        entities=entities,
        subject_vm=runtime,
        cfg=SimpleNamespace(world=SimpleNamespace(periodic=False)),
        subject_vm_feedback_correspondence_ablation_enabled=False,
        subject_vm_feedback_consequence_correspondence_ablation_enabled=False,
    )


def _world_snapshot(entities: Any) -> ActionResolutionSnapshot:
    return ActionResolutionSnapshot(
        active=np.asarray([OWNER_ROW, TARGET_ROW], dtype=np.int32),
        cells=np.asarray([0, 0], dtype=np.int32),
        entity_id=entities.entity_id.copy(),
        alive=entities.alive.copy(),
        energy=entities.energy.copy(),
        fertility=entities.fertility.copy(),
        primary_subject_id=entities.primary_subject_id.copy(),
        free_slot_count=0,
    )


def _decision() -> PolicyDecision:
    return PolicyDecision(
        action=np.asarray([int(Action.SHARE)], dtype=np.int16),
        probability=np.ones(1, dtype=np.float32),
        entropy=np.zeros(1, dtype=np.float32),
        direction_x=np.zeros(1, dtype=np.float32),
        direction_y=np.zeros(1, dtype=np.float32),
        selected_partner=np.asarray([TARGET_ROW], dtype=np.int32),
        logits=np.zeros((1, len(Action)), dtype=np.float32),
    )


def _noop_harvest(_cells: np.ndarray, rates: np.ndarray) -> np.ndarray:
    return np.zeros_like(np.asarray(rates, dtype=np.float32))


def _condition_candidate(
    candidate: SubjectVMActionCandidateBatch, condition: str
) -> SubjectVMActionCandidateBatch:
    if condition == "intact" or condition == "lifecycle_disabled":
        return candidate
    if condition == "target_cut":
        return replace(
            candidate,
            entity_reference_slots=np.asarray([-1], dtype=np.int16),
            entity_reference_entity_ids=np.asarray([0], dtype=np.uint64),
        ).normalized()
    if condition == "argument_cut":
        return replace(
            candidate,
            argument_coordinates=np.asarray([[-1]], dtype=np.int16),
            argument_values=np.asarray([[0.0]], dtype=np.float32),
        ).normalized()
    raise ValueError(f"unknown controlled E6 condition: {condition}")


def _run_case(condition: str) -> dict[str, Any]:
    lifecycle_enabled = condition != "lifecycle_disabled"
    runtime = _runtime(lifecycle_enabled=lifecycle_enabled)
    _express_graph(runtime)
    candidate = _condition_candidate(_activate(runtime, tick=CONTROLLED_TICK), condition)
    runtime.last_emitted_action_candidates = candidate
    residual = runtime.evaluate_action_candidates(
        candidate,
        supply=np.asarray([CONTROLLED_SUPPLY], dtype=np.float32),
        demand=np.asarray([CONTROLLED_DEMAND], dtype=np.float32),
    )
    if condition != "argument_cut" and float(residual.residuals[0]) == 0.0:
        raise AssertionError("controlled intact/target-cut residual must remain non-zero")
    runtime.stage_candidate_residuals(residual)

    entities = _entities()
    simulation = _simulation(runtime, entities)
    stable_ids = entities.entity_id.copy()
    intents = build_intents(
        np.asarray([OWNER_ROW], dtype=np.int32),
        stable_ids,
        _decision(),
        CONTROLLED_TICK,
        parameterized_candidates=candidate,
    )
    materialized = materialize_intent_targets(_world_snapshot(entities), intents)
    resolver = DeterministicActionConflictResolver(load_config("configs/mvp_small.json"))
    plan = resolver.resolve(_world_snapshot(entities), materialized, _noop_harvest)
    snapshot = capture_subject_vm_objective_snapshot(simulation, materialized)
    if snapshot is None:
        raise AssertionError("ordinary ObjectiveEvent snapshot was not captured")
    commit_shares(
        entities=entities,
        social=None,
        social_connections_enabled=False,
        share=plan.share,
    )
    commit_subject_vm_objective_events(simulation, snapshot, plan.resolutions)
    runtime.discard_pending_activation_metadata()

    scheduling = dict(runtime.emission_credit_scheduling_accounting)
    lifecycle = dict(runtime.emission_carrier_lifecycle_accounting)
    pending = runtime._staged_emission_carrier_lifecycle
    physical_delta = float(entities.energy[OWNER_ROW] - 3.0)
    result: dict[str, Any] = {
        "condition": condition,
        "operation_shape": {
            "emitted": True,
            "action": "SHARE",
            "argument_coordinate": 0,
            "target_sidecar": int(candidate.entity_reference_entity_ids[0]),
        },
        "intent": {
            "candidate_route": bool(materialized.candidate_route[0]),
            "target_entity_id": int(materialized.target_entity_id[0]),
            "target_index": int(materialized.target_index[0]),
            "argument_coordinates": materialized.argument_coordinates.tolist(),
            "argument_values": materialized.argument_values.tolist(),
        },
        "ordinary_resolution": {
            "success": bool(plan.resolutions.success[0]),
            "physical_owner_energy_delta": physical_delta,
            "objective_delta": float(
                snapshot.state[0, 0] * 0.0 + entities.energy[OWNER_ROW] - 3.0
            ),
        },
        "scheduling": scheduling,
        "lifecycle_before_consumption": lifecycle,
        "pending_before_consumption": pending is not None,
        "observer_accounting_feed_back": False,
        "candidate_selection_or_ranking": False,
        "controlled_only": True,
        "natural_capability_qualification": False,
        "lifecycle_selection_qualification": False,
        "catalytic_qualification": False,
    }

    if condition in ("intact", "lifecycle_disabled") and not bool(plan.resolutions.success[0]):
        raise AssertionError(f"{condition} ordinary SHARE did not settle")
    if condition == "intact":
        if pending is None:
            raise AssertionError("intact E6 lifecycle did not stage a carrier")
        support = np.flatnonzero(
            np.asarray(pending.snapshots.net_node_eligibility[0], dtype=np.float32) != 0.0
        ).tolist()
        if not support:
            raise AssertionError("intact E6 carrier has no captured node support")
        before = runtime.storage.node_learned_bias_delta.copy()
        result_batch = runtime.activate(
            rows=np.asarray([OWNER_ROW], dtype=np.int32),
            input_values=np.zeros((1, 16), dtype=np.float32),
            tick=CONSUMPTION_TICK,
            output_width=8,
            cognition_ordinal=1,
        )
        runtime.discard_pending_activation_metadata()
        after = runtime.storage.node_learned_bias_delta.copy()
        node_changed = np.flatnonzero((after - before)[OWNER_ROW]).tolist()
        result["consumption"] = {
            "feedback_batch_present": result_batch.feedback_plasticity is not None,
            "updated_targets": (
                0
                if result_batch.feedback_plasticity is None
                else int(result_batch.feedback_plasticity.total_updated_targets)
            ),
            "captured_node_support": support,
            "changed_node_targets": node_changed,
            "support_confined": set(node_changed).issubset(set(support)),
            "pending_after_consumption": runtime._staged_emission_carrier_lifecycle is not None,
            "lifecycle_after_consumption": dict(runtime.emission_carrier_lifecycle_accounting),
        }
        if runtime._staged_emission_carrier_lifecycle is not None:
            raise AssertionError("intact E6 carrier was not consumed")
        if runtime.emission_carrier_lifecycle_accounting["consumed_rows"] != 1:
            raise AssertionError("intact E6 carrier consumed row count is not one")
        if not result["consumption"]["support_confined"]:
            raise AssertionError("controlled E6 plasticity escaped captured support")
        # A second activation cannot consume the same one-shot carrier.
        runtime.activate(
            rows=np.asarray([OWNER_ROW], dtype=np.int32),
            input_values=np.zeros((1, 16), dtype=np.float32),
            tick=CONSUMPTION_TICK + 1,
            output_width=8,
            cognition_ordinal=1,
        )
        runtime.discard_pending_activation_metadata()
        if runtime.emission_carrier_lifecycle_accounting["consumed_rows"] != 1:
            raise AssertionError("E6 one-shot carrier was consumed twice")
    else:
        if pending is not None:
            raise AssertionError(f"{condition} unexpectedly staged lifecycle carrier")
        result["consumption"] = {
            "feedback_batch_present": False,
            "updated_targets": 0,
            "captured_node_support": [],
            "changed_node_targets": [],
            "support_confined": True,
            "pending_after_consumption": False,
            "lifecycle_after_consumption": dict(runtime.emission_carrier_lifecycle_accounting),
        }

    return result


def evaluate_contract() -> dict[str, Any]:
    cases = [_run_case(condition) for condition in CONDITIONS]
    intact = cases[0]
    controls = {case["condition"]: case for case in cases[1:]}
    if intact["scheduling"]["matched"] != 1:
        raise AssertionError("intact controlled case did not exact-match once")
    if intact["lifecycle_before_consumption"]["staged_rows"] != 1:
        raise AssertionError("intact controlled case did not stage one row")
    if intact["consumption"]["lifecycle_after_consumption"]["consumed_rows"] != 1:
        raise AssertionError("intact controlled case did not consume one row")
    if controls["target_cut"]["scheduling"]["matched"] != 0:
        raise AssertionError("target cut unexpectedly matched")
    if controls["argument_cut"]["scheduling"]["matched"] != 0:
        raise AssertionError("argument cut unexpectedly matched")
    if controls["lifecycle_disabled"]["lifecycle_before_consumption"]["staged_rows"] != 0:
        raise AssertionError("lifecycle-disabled control staged lifecycle rows")
    return {
        "schema": CONTRACT_SCHEMA,
        "study_id": STUDY_ID,
        "controlled_only": True,
        "contract_validation_only": True,
        "natural_capability_qualification": False,
        "lifecycle_selection_qualification": False,
        "catalytic_qualification": False,
        "observer_accounting_feed_back": False,
        "candidate_selection_or_ranking": False,
        "conditions": cases,
        "interpretation_boundary": (
            "The intact controlled fixture closes only the downstream graph-operation → "
            "ordinary consequence → E4 exact bind → E6 next-activation consumption "
            "contract.  The target sidecar is supplied by the fixture, so natural producer "
            "exposure, natural lifetime learning and lifecycle selection remain untested."
        ),
    }


__all__ = [
    "CONDITIONS",
    "CONTRACT_SCHEMA",
    "REPORT_SCHEMA",
    "STUDY_ID",
    "TARGET_SCHEMA",
    "build_target",
    "canonical_sha256",
    "evaluate_contract",
    "file_sha256",
    "target_source_paths",
    "verify_target",
]
