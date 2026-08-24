"""Study-local validation of the existing parameterized evaluation-context seam.

This module supplies one neutral, bounded SHARE proposal as a fixture and then
exercises the already-owned candidate -> intent -> world-resolution -> ordinary
ObjectiveEvent -> E4 exact-binding path.  It does not add a runtime owner, a
semantic consumer, a selector, or a learning/selection rule.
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
STUDY_ID = "SUBJECT-NN-PARAMETERIZED-EVALUATION-CONTEXT"
CONTRACT_SCHEMA = "se-subject-vm-parameterized-evaluation-context-contract-v1"
TARGET_SCHEMA = "se-subject-vm-parameterized-evaluation-context-target-v1"
CONTRACT_TICK = 7
OWNER_ENTITY_ID = 1001
TARGET_ENTITY_ID = 1002
OWNER_SUBJECT_ID = 2001
TARGET_SUBJECT_ID = 2002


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
        "docs/迭代/v0.263_参数化evaluation_context与world_intent合同验证.md",
        "studies/d1z_subject_vm_parameterized_evaluation_context_v1/contract.py",
        "studies/d1z_subject_vm_parameterized_evaluation_context_v1/run_contract.py",
        "studies/d1z_subject_vm_parameterized_evaluation_context_v1/study.json",
        "tests/test_subject_vm_parameterized_evaluation_context_contract.py",
    )


def build_target(*, project: Path) -> dict[str, Any]:
    identities = [
        {"path": path, "sha256": file_sha256(project / path)}
        for path in target_source_paths()
    ]
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "CONTRACT_VALIDATION",
        "contract_schema": CONTRACT_SCHEMA,
        "source_identity": identities,
        "fixture": {
            "tick": CONTRACT_TICK,
            "owner_entity_id": OWNER_ENTITY_ID,
            "target_entity_id": TARGET_ENTITY_ID,
            "owner_subject_id": OWNER_SUBJECT_ID,
            "target_subject_id": TARGET_SUBJECT_ID,
            "action": "SHARE",
            "argument_coordinate": 0,
            "argument_value": 1.0,
            "residual": 0.5,
        },
        "configuration_contract": {
            "reuse_existing_candidate_route": True,
            "reuse_existing_intent_owner": True,
            "reuse_existing_share_resolver": True,
            "reuse_existing_objective_event_bridge": True,
            "reuse_existing_e4_exact_binding": True,
            "observer_accounting_feed_back": False,
            "candidate_selection_or_ranking": False,
            "natural_capability_qualification": False,
            "catalytic_qualification": False,
        },
        "claim_boundary": (
            "study-local parameterized owner/transport contract validation only; "
            "does not establish natural exposure, learning, lifecycle selection or "
            "catalytic qualification"
        ),
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    if not target.is_file():
        raise FileNotFoundError(target)
    payload = json.loads(target.read_text(encoding="utf-8"))
    if payload.get("schema") != TARGET_SCHEMA or payload.get("study_id") != STUDY_ID:
        raise ValueError("parameterized evaluation target schema/study mismatch")
    canonical = payload.get("canonical_sha256")
    unsigned = {key: value for key, value in payload.items() if key != "canonical_sha256"}
    if not isinstance(canonical, str) or canonical_sha256(unsigned) != canonical:
        raise ValueError("parameterized evaluation target canonical identity mismatch")
    for entry in payload.get("source_identity", ()):
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
            raise ValueError("parameterized evaluation source identity entry is invalid")
        source = project / entry["path"]
        if not source.is_file() or file_sha256(source) != entry.get("sha256"):
            raise ValueError(
                f"parameterized evaluation source identity mismatch: {entry.get('path')}"
            )
    return {"target_sha256": canonical, "source_identity": payload["source_identity"]}


def _decision(*, action: Any, target: int) -> Any:
    from se.policy import Action
    from se.policy import PolicyDecision

    return PolicyDecision(
        action=np.asarray([int(action)], dtype=np.int16),
        probability=np.ones(1, dtype=np.float32),
        entropy=np.zeros(1, dtype=np.float32),
        direction_x=np.zeros(1, dtype=np.float32),
        direction_y=np.zeros(1, dtype=np.float32),
        selected_partner=np.asarray([target], dtype=np.int32),
        logits=np.zeros((1, len(Action)), dtype=np.float32),
    )


def _candidate(*, rows: list[int] | np.ndarray = (0,), target_id: int = TARGET_ENTITY_ID):
    from se.policy import Action
    from se.subject_vm.action_candidate import (
        SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
        SubjectVMActionCandidateBatch,
    )

    row_values = np.asarray(rows, dtype=np.int32)
    count = int(row_values.size)
    return SubjectVMActionCandidateBatch(
        schema=SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
        rows=row_values,
        action_ids=np.full(count, int(Action.SHARE), dtype=np.int16),
        entity_reference_slots=np.ones(count, dtype=np.int16),
        argument_coordinates=np.zeros((count, 1), dtype=np.int16),
        cognition_ordinals=np.arange(1, count + 1, dtype=np.int32),
        entity_reference_entity_ids=np.full(count, target_id, dtype=np.uint64),
        argument_values=np.ones((count, 1), dtype=np.float32),
    )


def _world_snapshot(*, alive: tuple[bool, bool] = (True, True), entity_ids=None):
    from se.execution import ActionResolutionSnapshot

    ids = np.asarray(
        [OWNER_ENTITY_ID, TARGET_ENTITY_ID] if entity_ids is None else entity_ids,
        dtype=np.uint64,
    )
    alive_values = np.asarray(alive, dtype=bool)
    return ActionResolutionSnapshot(
        active=np.asarray([0, 1], dtype=np.int32),
        cells=np.asarray([0, 0], dtype=np.int32),
        entity_id=ids,
        alive=alive_values,
        energy=np.asarray([3.0, 2.0], dtype=np.float32),
        fertility=np.ones(2, dtype=np.float32),
        primary_subject_id=np.asarray([OWNER_SUBJECT_ID, TARGET_SUBJECT_ID], dtype=np.uint64),
        free_slot_count=0,
    )


def _noop_harvest(_cells: Any, rates: np.ndarray) -> np.ndarray:
    return np.zeros_like(np.asarray(rates, dtype=np.float32))


def _intents(*, target_id: int = TARGET_ENTITY_ID):
    from se.intents import build_intents
    from se.policy import Action

    return build_intents(
        np.asarray([0], dtype=np.int32),
        np.asarray([OWNER_ENTITY_ID, TARGET_ENTITY_ID], dtype=np.uint64),
        _decision(action=Action.SHARE, target=1),
        CONTRACT_TICK,
        parameterized_candidates=_candidate(target_id=target_id),
    )


def _probe_simulation() -> Any:
    """Return the minimum world/trace owner surface used by the bridge."""

    class _SubjectVM:
        has_pending_thought_tokens = True
        has_active_evaluation_windows = False
        feedback_ingress_enabled = False
        prediction_enabled = False

        def __init__(self) -> None:
            self.last_batch = None

        def commit_objective_events(self, batch, *, feedback_batch=None):
            self.last_batch = batch
            self.last_feedback_batch = feedback_batch
            return None

    entities = SimpleNamespace(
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
        shared_energy_received_total=np.zeros(2, dtype=np.float32),
    )
    return SimpleNamespace(
        tick=CONTRACT_TICK,
        entities=entities,
        subject_vm=_SubjectVM(),
        cfg=SimpleNamespace(world=SimpleNamespace(periodic=False)),
        subject_vm_feedback_correspondence_ablation_enabled=False,
        subject_vm_feedback_consequence_correspondence_ablation_enabled=False,
    )


def _positive_context_result() -> dict[str, Any]:
    from se.execution import DeterministicActionConflictResolver, materialize_intent_targets
    from se.runtime.share_settlement import commit_shares
    from se.runtime.subject_vm_trace import (
        capture_subject_vm_objective_snapshot,
        commit_subject_vm_objective_events,
    )
    from se.cfg import load_config
    from se.subject_vm.settlement_credit_binding import (
        SubjectVMSettlementFact,
        bind_settlement_to_emission,
    )

    simulation = _probe_simulation()
    intents = _intents()
    immutable_world = _world_snapshot()
    materialized = materialize_intent_targets(immutable_world, intents)
    if int(materialized.target_index[0]) != 1:
        raise AssertionError("stable target did not resolve to the live target row")
    if int(materialized.target_entity_id[0]) != TARGET_ENTITY_ID:
        raise AssertionError("stable target provenance was lost before resolution")
    if materialized.argument_coordinates.tolist() != [[0]]:
        raise AssertionError("bounded argument coordinate was lost before resolution")

    resolver = DeterministicActionConflictResolver(load_config("configs/mvp_small.json"))
    plan = resolver.resolve(immutable_world, intents, _noop_harvest)
    if not bool(plan.share.success[0]) or not bool(plan.resolutions.success[0]):
        raise AssertionError("compatible parameterized SHARE did not settle ordinarily")

    objective_snapshot = capture_subject_vm_objective_snapshot(simulation, intents)
    if objective_snapshot is None:
        raise AssertionError("objective snapshot owner did not accept parameterized intent")
    commit_shares(
        entities=simulation.entities,
        social=None,
        social_connections_enabled=False,
        share=plan.share,
    )
    commit_subject_vm_objective_events(simulation, objective_snapshot, plan.resolutions)
    event = simulation.subject_vm.last_batch
    if event is None:
        raise AssertionError("ordinary ObjectiveEvent bridge did not receive the settlement")
    if event.target_entity_ids.tolist() != [TARGET_ENTITY_ID]:
        raise AssertionError("ObjectiveEvent lost stable target provenance")
    if event.argument_coordinates.tolist() != [[0]]:
        raise AssertionError("ObjectiveEvent lost argument coordinate provenance")
    if event.argument_values.tolist() != [[1.0]]:
        raise AssertionError("ObjectiveEvent lost bounded argument value provenance")
    signed_delta = float(event.objective_delta[0, 0])
    if not np.isfinite(signed_delta) or signed_delta == 0.0:
        raise AssertionError("ordinary settlement did not produce a finite non-zero fact")

    settlement = SubjectVMSettlementFact(
        row=int(event.rows[0]),
        target_entity_id=int(event.target_entity_ids[0]),
        argument_coordinate=int(event.argument_coordinates[0, 0]),
        signed_delta=signed_delta,
    )
    binding = bind_settlement_to_emission(
        candidates=_candidate(),
        settlement=settlement,
        row_world_entity_ids=np.asarray([TARGET_ENTITY_ID], dtype=np.uint64),
        emitted_residuals=np.asarray([0.5], dtype=np.float32),
    )
    if binding.matched_index != 0 or binding.reason != "matched":
        raise AssertionError("exact target/argument/row E4 join did not match")
    return {
        "intent_target_entity_id": int(materialized.target_entity_id[0]),
        "intent_argument_coordinates": materialized.argument_coordinates.tolist(),
        "intent_argument_values": materialized.argument_values.tolist(),
        "resolved_target_index": int(materialized.target_index[0]),
        "share_success": bool(plan.share.success[0]),
        "committed_energy": float(simulation.entities.energy[0] - 3.0),
        "objective_event_target_entity_ids": event.target_entity_ids.tolist(),
        "objective_event_argument_coordinates": event.argument_coordinates.tolist(),
        "objective_event_argument_values": event.argument_values.tolist(),
        "objective_event_signed_delta": signed_delta,
        "e4_matched_index": int(binding.matched_index),
        "e4_reason": binding.reason,
        "e4_score": float(binding.score),
    }


def _fail_closed_result() -> dict[str, Any]:
    from se.execution import DeterministicActionConflictResolver, materialize_intent_targets
    from se.cfg import load_config
    from se.subject_vm.action_candidate import (
        SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
        SubjectVMActionCandidateBatch,
    )
    from se.subject_vm.settlement_credit_binding import (
        SubjectVMSettlementFact,
        bind_settlement_to_emission,
    )

    resolver = DeterministicActionConflictResolver(load_config("configs/mvp_small.json"))
    failure_reasons: dict[str, int] = {}
    for name, target_id, snapshot in (
        ("stale", 9999, _world_snapshot()),
        ("dead", TARGET_ENTITY_ID, _world_snapshot(alive=(True, False))),
        (
            "remapped",
            TARGET_ENTITY_ID,
            _world_snapshot(entity_ids=np.asarray([OWNER_ENTITY_ID, 9002], dtype=np.uint64)),
        ),
    ):
        intents = _intents(target_id=target_id)
        materialized = materialize_intent_targets(snapshot, intents)
        if int(materialized.target_index[0]) != -1:
            raise AssertionError(f"{name} target was not fail-closed at materialization")
        plan = resolver.resolve(snapshot, intents, _noop_harvest)
        failure_reasons[name] = int(plan.resolutions.failure_reason[0])
        if bool(plan.resolutions.success[0]):
            raise AssertionError(f"{name} target unexpectedly settled")

    ambiguous = SubjectVMActionCandidateBatch(
        schema=SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
        rows=np.asarray([0, 0], dtype=np.int32),
        action_ids=np.asarray([4, 4], dtype=np.int16),
        entity_reference_slots=np.asarray([1, 1], dtype=np.int16),
        argument_coordinates=np.asarray([[0], [0]], dtype=np.int16),
        cognition_ordinals=np.asarray([1, 2], dtype=np.int32),
        entity_reference_entity_ids=np.asarray([TARGET_ENTITY_ID, TARGET_ENTITY_ID], dtype=np.uint64),
        argument_values=np.ones((2, 1), dtype=np.float32),
    )
    settlement = SubjectVMSettlementFact(
        row=0,
        target_entity_id=TARGET_ENTITY_ID,
        argument_coordinate=0,
        signed_delta=0.25,
    )
    ambiguous_binding = bind_settlement_to_emission(
        candidates=ambiguous,
        settlement=settlement,
        row_world_entity_ids=np.asarray([TARGET_ENTITY_ID, TARGET_ENTITY_ID], dtype=np.uint64),
        emitted_residuals=np.asarray([0.5, -0.5], dtype=np.float32),
    )
    if ambiguous_binding.reason != "ambiguous_binding_matches":
        raise AssertionError("ambiguous E4 binding did not fail closed")
    row_drift_binding = bind_settlement_to_emission(
        candidates=_candidate(),
        settlement=replace(settlement, row=1),
        row_world_entity_ids=np.asarray([TARGET_ENTITY_ID], dtype=np.uint64),
        emitted_residuals=np.asarray([0.5], dtype=np.float32),
    )
    if row_drift_binding.reason != "no_matching_emission":
        raise AssertionError("row drift was rebound to the candidate row")
    return {
        "materialization_failure_reasons": failure_reasons,
        "ambiguous_binding_reason": ambiguous_binding.reason,
        "row_drift_binding_reason": row_drift_binding.reason,
    }


def _legacy_equivalence_result() -> dict[str, Any]:
    from se.cfg import load_config
    from se.execution import DeterministicActionConflictResolver

    from se.intents import build_intents
    from se.policy import Action

    policy_only = build_intents(
        np.asarray([0], dtype=np.int32),
        np.asarray([OWNER_ENTITY_ID, TARGET_ENTITY_ID], dtype=np.uint64),
        _decision(action=Action.SHARE, target=1),
        CONTRACT_TICK,
    )
    if any(
        value is not None
        for value in (
            policy_only.target_entity_id,
            policy_only.argument_coordinates,
            policy_only.argument_values,
            policy_only.candidate_route,
            policy_only.policy_intent_id,
        )
    ):
        raise AssertionError("disabled parameterized route changed legacy sidecar presence")
    padded = replace(
        policy_only,
        argument_coordinates=np.full((1, 1), -1, dtype=np.int16),
        argument_values=np.zeros((1, 1), dtype=np.float32),
    )
    resolver = DeterministicActionConflictResolver(load_config("configs/mvp_small.json"))
    legacy_plan = resolver.resolve(_world_snapshot(), policy_only, _noop_harvest)
    padded_plan = resolver.resolve(_world_snapshot(), padded, _noop_harvest)
    for field in ("rows", "owner_indices", "target_indices", "amounts", "success", "valid_target"):
        left = np.asarray(getattr(legacy_plan.share, field))
        right = np.asarray(getattr(padded_plan.share, field))
        if not np.array_equal(left, right):
            raise AssertionError(f"legacy/padded SHARE divergence in {field}")
    return {
        "legacy_sidecars_absent": True,
        "legacy_share_rows": legacy_plan.share.rows.tolist(),
        "legacy_share_amounts": legacy_plan.share.amounts.tolist(),
        "legacy_share_success": legacy_plan.share.success.tolist(),
        "padded_equivalent": True,
    }


def evaluate_contract() -> dict[str, Any]:
    positive = _positive_context_result()
    fail_closed = _fail_closed_result()
    legacy = _legacy_equivalence_result()
    return {
        "schema": CONTRACT_SCHEMA,
        "study_id": STUDY_ID,
        "contract_validation_only": True,
        "parameterized_fixture_supplied": True,
        "observer_accounting_feed_back": False,
        "candidate_selection_or_ranking": False,
        "natural_capability_qualification": False,
        "learning_or_selection_evidence": False,
        "catalytic_qualification": False,
        "positive_context": positive,
        "fail_closed_controls": fail_closed,
        "legacy_disabled_equivalence": legacy,
        "claim_boundary": (
            "Existing world owners can carry a supplied, bounded target+argument "
            "context through ordinary SHARE settlement and exact E4 binding. "
            "This does not show that the natural network generates that context, "
            "learns from it, or undergoes catalytic selection."
        ),
    }


__all__ = [
    "CONTRACT_SCHEMA",
    "PROJECT",
    "STUDY_ID",
    "build_target",
    "canonical_sha256",
    "evaluate_contract",
    "file_sha256",
    "target_source_paths",
    "verify_target",
]
