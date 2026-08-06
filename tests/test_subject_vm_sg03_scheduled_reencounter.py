from __future__ import annotations

import json
from pathlib import Path

import pytest

from se.analysis.subject_vm_sg03_scheduled_reencounter import (
    _source_candidate,
    assess_scheduled_reencounter,
)
from se.experiments.subject_vm_short_paired_study import _canonical_sha256
from se.experiments.subject_vm_sg03_scheduled_reencounter import SG03ScheduledParameters


def _event(*, event_id: int, tick: int, prepared: bool, action: int = 1, delay: int = 1):
    return {
        "event_id": event_id,
        "event_tick": tick,
        "subject_id": 100,
        "action_id": action,
        "success": True,
        "association": {"assigned": True},
        "historical_event_roles": [
            {
                "event_id": event_id - 1,
                "event_tick": tick - delay,
                "delay_ticks": delay,
                "action_id": action,
                "success": True,
            }
        ],
        "edge_forward_gate_chain": {
            "target_kind": 2,
            "target_index": 0,
            "target_id": 1,
            "transaction_prepared": prepared,
            "bounded_delta": -0.1,
        },
    }


def test_parameters_and_schedule_are_frozen() -> None:
    SG03ScheduledParameters().validate()
    with pytest.raises(ValueError):
        SG03ScheduledParameters(horizon_ticks=33).validate()
    with pytest.raises(ValueError):
        SG03ScheduledParameters(temporary_write_ticks=7).validate()


def test_source_rule_uses_first_prepared_delay_one_event() -> None:
    branch = {
        "observed": {
            "event_records": [
                _event(event_id=4, tick=4, prepared=False),
                _event(event_id=5, tick=5, prepared=True, delay=2),
                _event(event_id=6, tick=6, prepared=True),
                _event(event_id=7, tick=7, prepared=True),
            ]
        }
    }
    assert _source_candidate(branch, 1)["event_id"] == 6


def test_source_rule_does_not_posthoc_require_ledger_commit() -> None:
    branch = {
        "observed": {
            "event_records": [
                _event(event_id=6, tick=6, prepared=True),
                _event(event_id=7, tick=7, prepared=True),
            ],
            "ledger_timeline": [
                {"event_id": 7, "subject_id": 100, "status_name": "guarded-live-pending"}
            ],
        }
    }
    # The frozen rule selects event 6 even though only event 7 has a ledger entry.
    assert _source_candidate(branch, 1)["event_id"] == 6


def test_registry_is_independent_and_nonadaptive() -> None:
    path = Path("studies/d1z_subject_vm_sg03_scheduled_reencounter_v1/schedule_registry.json")
    payload = json.loads(path.read_text())
    unsigned = dict(payload)
    checksum = unsigned.pop("registry_sha256")
    assert checksum == _canonical_sha256(unsigned)
    schedule = payload["schedule_contract"]
    selection = payload["selection_contract"]
    assert schedule["horizon_ticks"] == 32
    assert schedule["matched_action"] == "MOVE_RESOURCE"
    assert schedule["disjoint_action"] == "MOVE_SOCIAL"
    assert schedule["uses_prior_event_identity"] is False
    assert schedule["uses_prior_delta_or_outcome"] is False
    assert selection["source_selection_uses_delta_sign_or_magnitude"] is False
    assert selection["source_selection_uses_future_reencounter_count"] is False
    assert payload["selection_changed_after_formal_run"] is False


def test_formal_fixture_rejects_panel_without_reselecting_source() -> None:
    fixture = json.loads(Path("tests/fixtures/sg03_scheduled_reencounter.json").read_text())
    assert fixture["passed"] is True
    assert fixture["panel_outcome"] == "REVERT_REQUIRED"
    assert fixture["integrity"]["source_count"] == 3
    assert fixture["integrity"]["branch_count"] == 12
    assert fixture["integrity"]["plain_replay_count"] == 12
    assert fixture["integrity"]["source_write_commit_count"] == 2
    assert fixture["integrity"]["overlap_blocked_source_count"] == 1
    records = {item["seed"]: item for item in fixture["source_records"]}
    assert len(records[12307]["registered_matched_event_ids"]) == 9
    assert len(records[12307]["post_rollback_matched_event_ids"]) == 8
    assert len(records[12308]["registered_matched_event_ids"]) == 14
    assert len(records[12308]["post_rollback_matched_event_ids"]) == 10
    assert records[12401]["source_event_id"] == 55834574863
    assert records[12401]["source_write_committed"] is False
    assert records[12401]["source_write_blocked_by_overlapping_temporary_target"] is True
    contract = fixture["retention_contract"]
    assert contract["qualified_sources"] == [12307, 12308]
    assert contract["failed_sources"] == [12401]
    assert fixture["scientific_interpretation"]["post_hoc_reselection_of_seed_12401_tick10_forbidden"] is True
    assert fixture["permanent_retention_authorized"] is False


def test_fixture_checksum_recomputes() -> None:
    fixture = json.loads(Path("tests/fixtures/sg03_scheduled_reencounter.json").read_text())
    unsigned = dict(fixture)
    checksum = unsigned.pop("assessment_sha256")
    assert checksum == _canonical_sha256(unsigned)
