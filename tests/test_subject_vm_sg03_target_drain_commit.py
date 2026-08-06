import json
from pathlib import Path

import pytest

from se.analysis.subject_vm_sg03_target_drain_commit import _source_candidate
from se.experiments.subject_vm_sg03_bounded_temporary_retention import _context_from_event
from se.experiments.subject_vm_sg03_target_drain_commit import (
    SG03TargetDrainParameters,
    _validate_registry,
)
from se.policy import Action

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "studies/d1z_subject_vm_sg03_target_drain_commit_v1/schedule_registry.json"
FIXTURE = ROOT / "tests/fixtures/sg03_target_drain_commit.json"
DECISION = ROOT / "protocols/decisions/subject_vm_sg03_target_drain_commit_v1.json"
EPOCH = ROOT / "protocols/epochs/subject_graph_vm_v1.json"


def _event(event_id: int, *, available: bool = True, backed: bool = True) -> dict:
    return {
        "event_id": event_id,
        "event_tick": 10,
        "subject_id": 7,
        "action_id": int(Action.MOVE_RESOURCE),
        "success": True,
        "association": {"assigned": True},
        "historical_event_roles": [
            {
                "action_id": int(Action.SIGNAL),
                "success": True,
                "delay_ticks": 1,
            }
        ],
        "edge_forward_gate_chain": {
            "transaction_prepared": True,
            "target_kind": 2,
            "target_index": 0,
            "target_id": 1,
        },
        "pre_step_target_available": available,
        "post_step_ledger_backed": backed,
    }


def test_target_drain_parameters_are_frozen() -> None:
    SG03TargetDrainParameters().validate()
    with pytest.raises(ValueError, match="duration contract"):
        SG03TargetDrainParameters(drain_ticks=6).validate()
    with pytest.raises(ValueError, match="horizon contract"):
        SG03TargetDrainParameters(horizon_ticks=40).validate()


def test_target_drain_registry_is_preregistered_and_nonadaptive() -> None:
    registry = json.loads(REGISTRY.read_text())
    _validate_registry(registry)
    schedule = registry["schedule_contract"]
    selection = registry["selection_contract"]
    assert schedule["drain_ticks"] == 7
    assert schedule["recurrence_ticks"] == 32
    assert schedule["horizon_ticks"] == 39
    assert schedule["drain_action"] == "SIGNAL"
    assert schedule["uses_prior_event_identity_for_selection"] is False
    assert schedule["result_adaptive_extension"] is False
    assert selection["requires_pre_step_target_available"] is True
    assert selection["requires_post_step_ledger_backed_source"] is True
    assert selection["source_selection_uses_delta_sign_or_magnitude"] is False
    assert selection["source_selection_uses_future_reencounter_count"] is False
    assert selection["forbidden_prior_source_event_ids"] == [
        17179869189,
        34359738372,
        55834574863,
    ]


def test_source_candidate_requires_availability_commit_and_new_identity() -> None:
    good = _event(100)
    branch = {"observed": {"event_records": [good]}}
    assert _context_from_event(good) is not None
    selected = _source_candidate(
        branch,
        move_action_id=int(Action.MOVE_RESOURCE),
        signal_action_id=int(Action.SIGNAL),
        forbidden_ids=set(),
    )
    assert selected["event_id"] == 100
    assert _source_candidate(
        {"observed": {"event_records": [_event(100, available=False)]}},
        move_action_id=int(Action.MOVE_RESOURCE),
        signal_action_id=int(Action.SIGNAL),
        forbidden_ids=set(),
    ) is None
    assert _source_candidate(
        {"observed": {"event_records": [_event(100, backed=False)]}},
        move_action_id=int(Action.MOVE_RESOURCE),
        signal_action_id=int(Action.SIGNAL),
        forbidden_ids=set(),
    ) is None
    assert _source_candidate(
        branch,
        move_action_id=int(Action.MOVE_RESOURCE),
        signal_action_id=int(Action.SIGNAL),
        forbidden_ids={100},
    ) is None


def test_formal_target_drain_boundary_is_frozen() -> None:
    fixture = json.loads(FIXTURE.read_text())
    assert fixture["passed"] is True
    assert fixture["panel_outcome"] == "REVERT_REQUIRED"
    assert fixture["status"] == (
        "sg03-target-drain-commit-available-but-source-history-isolation-failed"
    )
    integrity = fixture["integrity"]
    assert integrity["target_available_source_count"] == 3
    assert integrity["ledger_backed_source_count"] == 3
    assert integrity["prior_event_reuse_count"] == 0
    assert integrity["control_live_source_proposal_exact_count"] == 1
    assert integrity["pre_source_branch_history_contaminated_count"] == 2
    records = {int(item["seed"]): item for item in fixture["source_records"]}
    assert records[12307]["source_event_tick"] == 34
    assert records[12308]["source_event_tick"] == 34
    assert records[12401]["source_event_tick"] == 10
    assert records[12307]["source_proposal_control_live_exact"] is False
    assert records[12308]["source_proposal_control_live_exact"] is False
    assert records[12401]["source_proposal_control_live_exact"] is True
    assert len(records[12401]["registered_matched_event_ids"]) == 3
    assert len(records[12401]["post_rollback_matched_event_ids"]) == 2
    assert len(records[12401]["source_attributed_nonzero_event_ids"]) == 1


def test_decision_and_epoch_forbid_posthoc_reselection_or_persistence() -> None:
    fixture = json.loads(FIXTURE.read_text())
    decision = json.loads(DECISION.read_text())
    epoch = json.loads(EPOCH.read_text())
    assert decision["assessment_sha256"] == fixture["assessment_sha256"]
    assert decision["study_sha256"] == fixture["study_sha256"]
    assert decision["panel_outcome"] == "REVERT_REQUIRED"
    assert decision["interpretation"]["posthoc_timing_or_source_reselection_authorized"] is False
    assert decision["interpretation"]["automatic_persistence_authorized"] is False
    contract = epoch["sg03_target_drain_commit_contract"]
    assert contract["assessment_sha256"] == fixture["assessment_sha256"]
    assert contract["target_available_source_count"] == 3
    assert contract["ledger_backed_source_count"] == 3
    assert contract["control_live_source_proposal_exact_count"] == 1
    assert contract["posthoc_source_reselection_authorized"] is False
