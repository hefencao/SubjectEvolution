"""Controlled contract for neutral multi-argument proposal enumeration.

This study is deliberately study-local.  It tests whether a graph operation
that contains more than one positive argument port can be serialized into
one-at-a-time exact proposals without selecting a winner or relaxing the E4
join.  It does not change the shared runtime and does not claim natural
exposure, learning, selection, or catalytic readiness.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np

from se.policy import Action
from se.subject_vm import (
    SubjectVMActionCandidateBatch,
    SubjectVMSettlementFact,
    bind_settlement_to_emission,
)


STUDY_ID = "SUBJECT-NN-E6-NEUTRAL-ARGUMENT-PROPOSAL"
TARGET_SCHEMA = "se-subject-vm-e6-neutral-argument-proposal-target-v1"
REPORT_SCHEMA = "se-subject-vm-e6-neutral-argument-proposal-report-v1"
CONTRACT_SCHEMA = "se-subject-vm-e6-neutral-argument-proposal-contract-v1"
ACTION_PORTS = tuple(range(8, 16))
ARGUMENT_PORTS = (16, 17, 18)
SOURCE_ROW = 1
SOURCE_TICK = 7
SOURCE_ORDINAL = 1
TARGET_ENTITY_ID = 1102
TARGET_SUBJECT_ID = 2102
POLICY_ACTION_ID = int(Action.SHARE)
CONDITIONS = (
    "intact",
    "target_cut",
    "argument_cut",
    "policy_action_cut",
    "row_drift",
    "tick_drift",
)


@dataclass(frozen=True)
class OperationEnvelope:
    """One row-local graph operation and its neutral structural sidecars."""

    row: int
    tick: int
    cognition_ordinal: int
    emitted: bool
    operation_tokens: tuple[float, ...]
    target_entity_id: int
    target_subject_id: int


@dataclass(frozen=True)
class NeutralArgumentProposal:
    """One serialized argument alternative, before ordinary policy admission."""

    source_row: int
    source_tick: int
    source_cognition_ordinal: int
    proposal_ordinal: int
    action_id: int
    target_entity_id: int
    target_subject_id: int
    argument_coordinate: int
    argument_value: float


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
        "docs/迭代/v0.266_E6中性argument_proposal序列化受控合同.md",
        "studies/d1z_subject_vm_e6_neutral_argument_proposal_v1/README.md",
        "studies/d1z_subject_vm_e6_neutral_argument_proposal_v1/contract.py",
        "studies/d1z_subject_vm_e6_neutral_argument_proposal_v1/run_controlled.py",
        "studies/d1z_subject_vm_e6_neutral_argument_proposal_v1/study.json",
        "studies/d1z_subject_vm_e6_neutral_argument_proposal_v1/test_contract.py",
        "src/se/intents.py",
        "src/se/execution.py",
        "src/se/subject_vm/settlement_credit_binding.py",
    )


def build_target(*, project: Path) -> dict[str, Any]:
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "CONTROLLED_CONTRACT_VALIDATION",
        "conditions": list(CONDITIONS),
        "source_identity": [
            {"path": path, "sha256": file_sha256(project / path)}
            for path in target_source_paths()
        ],
        "fixture": {
            "row": SOURCE_ROW,
            "tick": SOURCE_TICK,
            "cognition_ordinal": SOURCE_ORDINAL,
            "target_entity_id": TARGET_ENTITY_ID,
            "target_subject_id": TARGET_SUBJECT_ID,
            "action": "SHARE",
            "action_port": ACTION_PORTS[POLICY_ACTION_ID],
            "argument_ports": [ARGUMENT_PORTS[0], ARGUMENT_PORTS[2]],
            "argument_values": [0.5, 0.25],
        },
        "configuration_contract": {
            "proposal_order": "declared argument port order only",
            "winner_selection": False,
            "candidate_comparison": False,
            "policy_action_override": False,
            "cross_row_join": False,
            "cross_tick_manufacture": False,
            "e4_exact_join": True,
            "shared_runtime_change": False,
            "natural_capability_qualification": False,
            "natural_lifetime_learning": False,
            "lifecycle_selection_qualification": False,
            "catalytic_qualification": False,
        },
        "claim_boundary": (
            "study-local controlled neutral proposal enumeration only; no shared "
            "runtime owner, natural producer, learning, selection, or catalytic claim"
        ),
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    if not target.is_file():
        raise FileNotFoundError(target)
    payload = json.loads(target.read_text(encoding="utf-8"))
    if payload.get("schema") != TARGET_SCHEMA or payload.get("study_id") != STUDY_ID:
        raise ValueError("neutral argument target schema/study mismatch")
    canonical = payload.get("canonical_sha256")
    unsigned = {key: value for key, value in payload.items() if key != "canonical_sha256"}
    if not isinstance(canonical, str) or canonical_sha256(unsigned) != canonical:
        raise ValueError("neutral argument target canonical identity mismatch")
    if tuple(payload.get("conditions", ())) != CONDITIONS:
        raise ValueError("neutral argument target condition order mismatch")
    for entry in payload.get("source_identity", ()):
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
            raise ValueError("neutral argument source identity entry is invalid")
        source = project / entry["path"]
        if not source.is_file() or file_sha256(source) != entry.get("sha256"):
            raise ValueError(
                f"neutral argument source identity mismatch: {entry.get('path')}"
            )
    return {"target_sha256": canonical, "conditions": list(CONDITIONS)}


def _fixture_tokens(*, include_arguments: bool = True, target: int = TARGET_ENTITY_ID) -> OperationEnvelope:
    tokens = np.zeros(24, dtype=np.float32)
    tokens[ACTION_PORTS[POLICY_ACTION_ID]] = 0.20
    if include_arguments:
        tokens[ARGUMENT_PORTS[0]] = 0.50
        tokens[ARGUMENT_PORTS[2]] = 0.25
    return OperationEnvelope(
        row=SOURCE_ROW,
        tick=SOURCE_TICK,
        cognition_ordinal=SOURCE_ORDINAL,
        emitted=True,
        operation_tokens=tuple(float(value) for value in tokens.tolist()),
        target_entity_id=int(target),
        target_subject_id=TARGET_SUBJECT_ID if int(target) else 0,
    )


def enumerate_argument_proposals(
    operation: OperationEnvelope,
) -> tuple[tuple[NeutralArgumentProposal, ...], str]:
    """Enumerate all row-local positive arguments without choosing one.

    The declared port order is used only as a serialization order.  No value,
    residual, success, target, or policy outcome is inspected.
    """

    tokens = np.asarray(operation.operation_tokens, dtype=np.float32)
    if tokens.shape != (24,) or not np.all(np.isfinite(tokens)):
        return (), "invalid_operation_tokens"
    if not operation.emitted:
        return (), "silent_operation"
    if int(operation.target_entity_id) == 0 or int(operation.target_subject_id) == 0:
        return (), "missing_target_provenance"
    actions = np.flatnonzero(tokens[np.asarray(ACTION_PORTS)] > 0.0)
    if actions.size != 1:
        return (), "action_not_exactly_one"
    arguments = np.flatnonzero(tokens[np.asarray(ARGUMENT_PORTS)] > 0.0)
    if arguments.size == 0:
        return (), "argument_missing"
    proposals = tuple(
        NeutralArgumentProposal(
            source_row=int(operation.row),
            source_tick=int(operation.tick),
            source_cognition_ordinal=int(operation.cognition_ordinal),
            proposal_ordinal=index + 1,
            action_id=int(actions[0]),
            target_entity_id=int(operation.target_entity_id),
            target_subject_id=int(operation.target_subject_id),
            argument_coordinate=int(argument),
            argument_value=float(tokens[ARGUMENT_PORTS[int(argument)]]),
        )
        for index, argument in enumerate(arguments.tolist())
    )
    return proposals, "enumerated"


def materialize_one_proposal(
    proposal: NeutralArgumentProposal,
    *,
    policy_action_id: int,
    expected_row: int,
    expected_tick: int,
) -> tuple[SubjectVMActionCandidateBatch | None, str]:
    """Create one row-unique candidate only after structural checks pass."""

    if proposal.source_row != int(expected_row):
        return None, "row_drift"
    if proposal.source_tick != int(expected_tick):
        return None, "tick_drift"
    if proposal.action_id != int(policy_action_id):
        return None, "policy_action_mismatch"
    candidate = SubjectVMActionCandidateBatch(
        schema="se-subject-vm-action-candidate-v1",
        rows=np.asarray([proposal.source_row], dtype=np.int32),
        action_ids=np.asarray([proposal.action_id], dtype=np.int16),
        entity_reference_slots=np.asarray([1], dtype=np.int16),
        argument_coordinates=np.asarray([[proposal.argument_coordinate]], dtype=np.int16),
        cognition_ordinals=np.asarray([proposal.source_cognition_ordinal], dtype=np.int32),
        entity_reference_entity_ids=np.asarray([proposal.target_entity_id], dtype=np.uint64),
        argument_values=np.asarray([[proposal.argument_value]], dtype=np.float32),
    ).normalized()
    return candidate, "materialized"


def exact_bind(
    candidate: SubjectVMActionCandidateBatch,
    *,
    settlement_argument: int,
    settlement_row: int = SOURCE_ROW,
    settlement_target: int = TARGET_ENTITY_ID,
) -> dict[str, Any]:
    normalized = candidate.normalized()
    settlement = SubjectVMSettlementFact(
        row=int(settlement_row),
        target_entity_id=int(settlement_target),
        argument_coordinate=int(settlement_argument),
        signed_delta=-0.4,
    )
    result = bind_settlement_to_emission(
        candidates=normalized,
        settlement=settlement,
        row_world_entity_ids=np.asarray([TARGET_ENTITY_ID], dtype=np.uint64),
        emitted_residuals=np.asarray([-0.3], dtype=np.float32),
    )
    return {
        "matched_index": int(result.matched_index),
        "reason": str(result.reason),
        "score": float(result.score),
    }


def _case_intact() -> dict[str, Any]:
    proposals, reason = enumerate_argument_proposals(_fixture_tokens())
    if reason != "enumerated" or len(proposals) != 2:
        raise AssertionError(f"intact proposal enumeration failed: {reason}, {len(proposals)}")
    materialized: list[dict[str, Any]] = []
    for proposal in proposals:
        candidate, materialize_reason = materialize_one_proposal(
            proposal,
            policy_action_id=POLICY_ACTION_ID,
            expected_row=SOURCE_ROW,
            expected_tick=SOURCE_TICK,
        )
        if candidate is None:
            raise AssertionError(f"intact proposal did not materialize: {materialize_reason}")
        bound = exact_bind(candidate, settlement_argument=proposal.argument_coordinate)
        wrong = exact_bind(
            candidate,
            settlement_argument=(proposal.argument_coordinate + 1) % len(ARGUMENT_PORTS),
        )
        if bound["matched_index"] != 0 or wrong["matched_index"] != -1:
            raise AssertionError("proposal did not preserve exact argument binding")
        materialized.append(
            {
                "proposal_ordinal": proposal.proposal_ordinal,
                "argument_coordinate": proposal.argument_coordinate,
                "argument_value": proposal.argument_value,
                "candidate_rows": candidate.rows.tolist(),
                "exact_bind": bound,
                "wrong_argument_cut": wrong,
            }
        )
    return {
        "condition": "intact",
        "source_identity": {
            "row": SOURCE_ROW,
            "tick": SOURCE_TICK,
            "cognition_ordinal": SOURCE_ORDINAL,
            "target_entity_id": TARGET_ENTITY_ID,
        },
        "proposal_count": len(proposals),
        "proposals": materialized,
        "active_candidates_per_materialization": 1,
        "winner_selection": False,
        "policy_action_override": False,
        "e4_exact_join": True,
    }


def evaluate_contract() -> dict[str, Any]:
    intact = _case_intact()
    target_cut_proposals, target_cut_reason = enumerate_argument_proposals(
        _fixture_tokens(target=0)
    )
    argument_cut_proposals, argument_cut_reason = enumerate_argument_proposals(
        _fixture_tokens(include_arguments=False)
    )
    all_proposals, _ = enumerate_argument_proposals(_fixture_tokens())
    policy_cut = [
        materialize_one_proposal(
            proposal,
            policy_action_id=(POLICY_ACTION_ID + 1) % len(Action),
            expected_row=SOURCE_ROW,
            expected_tick=SOURCE_TICK,
        )[1]
        for proposal in all_proposals
    ]
    row_cut = [
        materialize_one_proposal(
            proposal,
            policy_action_id=POLICY_ACTION_ID,
            expected_row=SOURCE_ROW + 1,
            expected_tick=SOURCE_TICK,
        )[1]
        for proposal in all_proposals
    ]
    tick_cut = [
        materialize_one_proposal(
            proposal,
            policy_action_id=POLICY_ACTION_ID,
            expected_row=SOURCE_ROW,
            expected_tick=SOURCE_TICK + 1,
        )[1]
        for proposal in all_proposals
    ]
    if target_cut_proposals or target_cut_reason != "missing_target_provenance":
        raise AssertionError("target cut did not fail closed")
    if argument_cut_proposals or argument_cut_reason != "argument_missing":
        raise AssertionError("argument cut did not fail closed")
    if set(policy_cut) != {"policy_action_mismatch"}:
        raise AssertionError("policy action cut changed ordinary arbitration")
    if set(row_cut) != {"row_drift"} or set(tick_cut) != {"tick_drift"}:
        raise AssertionError("proposal lifecycle identity cuts did not fail closed")
    return {
        "schema": CONTRACT_SCHEMA,
        "study_id": STUDY_ID,
        "controlled_only": True,
        "contract_validation_only": True,
        "conditions": [
            intact,
            {
                "condition": "target_cut",
                "proposal_count": 0,
                "reason": target_cut_reason,
            },
            {
                "condition": "argument_cut",
                "proposal_count": 0,
                "reason": argument_cut_reason,
            },
            {
                "condition": "policy_action_cut",
                "proposal_count": len(all_proposals),
                "materialization_reasons": policy_cut,
            },
            {
                "condition": "row_drift",
                "proposal_count": len(all_proposals),
                "materialization_reasons": row_cut,
            },
            {
                "condition": "tick_drift",
                "proposal_count": len(all_proposals),
                "materialization_reasons": tick_cut,
            },
        ],
        "winner_selection": False,
        "candidate_comparison": False,
        "policy_action_override": False,
        "cross_row_join": False,
        "cross_tick_manufacture": False,
        "observer_accounting_feed_back": False,
        "natural_capability_qualification": False,
        "natural_lifetime_learning": False,
        "lifecycle_selection_qualification": False,
        "catalytic_qualification": False,
        "interpretation_boundary": (
            "The study only validates a possible row-local proposal serialization "
            "contract.  It does not admit a shared-runtime owner and does not prove "
            "natural producer exposure, learning, selection, or catalytic readiness."
        ),
    }


__all__ = [
    "ACTION_PORTS",
    "ARGUMENT_PORTS",
    "CONDITIONS",
    "CONTRACT_SCHEMA",
    "NeutralArgumentProposal",
    "OperationEnvelope",
    "REPORT_SCHEMA",
    "STUDY_ID",
    "TARGET_SCHEMA",
    "build_target",
    "canonical_sha256",
    "enumerate_argument_proposals",
    "evaluate_contract",
    "exact_bind",
    "materialize_one_proposal",
    "target_source_paths",
    "verify_target",
]
