from __future__ import annotations

import json
from pathlib import Path

import pytest

from se.experiments.subject_vm_short_paired_study import _canonical_sha256
from se.experiments.subject_vm_sg03_pre_source_admission import (
    SG03PreSourceAdmissionParameters,
    _candidate_event,
    _validate_registry,
)
from se.policy import Action

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "studies/d1z_subject_vm_sg03_pre_source_admission_v1/schedule_registry.json"
FIXTURE = ROOT / "tests/fixtures/sg03_pre_source_admission.json"
DECISION = ROOT / "protocols/decisions/subject_vm_sg03_pre_source_admission_v1.json"
EPOCH = ROOT / "protocols/epochs/subject_graph_vm_v1.json"


def _event(event_id: int, *, backed: bool = True, available: bool = True) -> dict:
    return {
        "event_id": event_id,
        "event_tick": 10,
        "subject_id": 7,
        "action_id": int(Action.MOVE_RESOURCE),
        "success": True,
        "association": {"assigned": True},
        "historical_event_roles": [
            {
                "event_id": event_id - 1,
                "event_tick": 9,
                "delay_ticks": 1,
                "action_id": int(Action.SIGNAL),
                "success": True,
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


def test_parameters_and_registry_are_frozen() -> None:
    SG03PreSourceAdmissionParameters().validate()
    with pytest.raises(ValueError, match="admission schedule"):
        SG03PreSourceAdmissionParameters(maximum_admission_ticks=40).validate()
    with pytest.raises(ValueError, match="post-source contract"):
        SG03PreSourceAdmissionParameters(post_source_ticks=33).validate()
    registry = json.loads(REGISTRY.read_text())
    _validate_registry(registry)
    assert registry["admission_contract"]["role"] == "read-only-control"
    assert registry["admission_contract"]["guarded_live_write_before_source"] is False
    assert registry["split_contract"]["pre_source_state_shared_exactly"] is True
    assert registry["post_source_contract"]["ticks"] == 32
    assert registry["selection_changed_after_formal_run"] is False


def test_candidate_rule_is_first_available_backed_and_nonadaptive() -> None:
    events = [
        _event(100, available=False),
        _event(101, backed=False),
        _event(102),
        _event(103),
    ]
    selected = _candidate_event(
        events,
        subject_id=7,
        drain_tick_exclusive=8,
        forbidden_ids=set(),
    )
    assert selected is not None and selected["event_id"] == 102
    assert _candidate_event(
        [_event(102)],
        subject_id=7,
        drain_tick_exclusive=8,
        forbidden_ids={102},
    ) is None


def test_formal_fixture_freezes_exact_admission_and_unresolved_support() -> None:
    fixture = json.loads(FIXTURE.read_text())
    assert fixture["passed"] is False
    assert fixture["panel_outcome"] == "UNRESOLVED"
    assert fixture["status"] == (
        "sg03-pre-source-admission-exact-but-support-unresolved"
    )
    assert fixture["qualified_sources"] == [12401]
    assert fixture["unresolved_sources"] == [12307, 12308]
    assert fixture["failed_sources"] == []
    details = {int(item["seed"]): item for item in fixture["source_details"]}
    assert all(item["pre_source_shared_exact"] for item in details.values())
    assert all(
        item["source_replay_exact_across_four_branches"]
        for item in details.values()
    )
    assert all(item["source_control_live_delta_exact"] for item in details.values())
    assert len(details[12307]["matched_event_ids"]) == 1
    assert len(details[12308]["matched_event_ids"]) == 1
    assert len(details[12401]["matched_event_ids"]) == 4
    assert len(details[12401]["source_attributed_nonzero_event_ids"]) == 1
    assert fixture["automatic_persistence_authorized"] is False
    assert fixture["permanent_retention_authorized"] is False


def test_fixture_decision_and_epoch_checksums_align() -> None:
    fixture = json.loads(FIXTURE.read_text())
    unsigned = dict(fixture)
    checksum = unsigned.pop("assessment_sha256")
    assert checksum == _canonical_sha256(unsigned)
    decision = json.loads(DECISION.read_text())
    epoch = json.loads(EPOCH.read_text())
    assert decision["assessment_sha256"] == fixture["assessment_sha256"]
    assert decision["study_sha256"] == fixture["study_sha256"]
    assert decision["panel_outcome"] == "UNRESOLVED"
    contract = epoch["sg03_pre_source_admission_contract"]
    assert contract["assessment_sha256"] == fixture["assessment_sha256"]
    assert contract["source_replay_exact_count"] == 3
    assert contract["qualified_sources"] == [12401]
    assert contract["unresolved_sources"] == [12307, 12308]
    assert contract["automatic_persistence_authorized"] is False
