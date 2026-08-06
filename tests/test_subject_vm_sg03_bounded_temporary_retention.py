from __future__ import annotations

import json
from pathlib import Path

import pytest

from se.analysis.subject_vm_sg03_bounded_temporary_retention import (
    _current_side,
    _proposal_match_ids,
    _sign,
)
from se.experiments.subject_vm_sg03_bounded_temporary_retention import (
    SG03TemporaryParameters,
    _context_from_event,
)
from se.experiments.subject_vm_short_paired_study import _canonical_sha256


def _event(*, event_id: int, tick: int, delta: float, delay: int = 2):
    return {
        "event_id": event_id,
        "event_tick": tick,
        "subject_id": 101,
        "action_id": 3,
        "success": True,
        "association": {"assigned": True},
        "historical_event_roles": [
            {
                "event_id": event_id - 1,
                "event_tick": tick - delay,
                "delay_ticks": delay,
                "action_id": 2,
                "success": True,
            }
        ],
        "edge_forward_gate_chain": {
            "target_kind": 2,
            "target_index": 0,
            "target_id": 1,
            "transaction_prepared": True,
            "bounded_delta": delta,
        },
    }


def test_parameters_are_frozen() -> None:
    SG03TemporaryParameters().validate()
    with pytest.raises(ValueError):
        SG03TemporaryParameters(horizon_ticks=25).validate()
    with pytest.raises(ValueError):
        SG03TemporaryParameters(temporary_write_ticks=7).validate()


def test_context_identity_is_categorical_and_delay_sensitive() -> None:
    first = _context_from_event(_event(event_id=10, tick=5, delta=0.1, delay=2))
    second = _context_from_event(_event(event_id=11, tick=6, delta=0.1, delay=1))
    assert first is not None and second is not None
    assert _current_side(first) == _current_side(second)
    assert first != second
    assert first["historical_delay_ticks"] == 2


def test_registered_matches_require_context_and_delta_direction() -> None:
    source = _event(event_id=10, tick=5, delta=-0.1)
    same = _event(event_id=11, tick=7, delta=-0.2)
    opposite = _event(event_id=12, tick=8, delta=0.2)
    branch = {"observed": {"event_records": [source, same, opposite]}}
    context = _context_from_event(source)
    assert context is not None
    assert _proposal_match_ids(
        branch,
        source_event_id=10,
        source_tick=5,
        context=context,
        source_delta_sign=_sign(-0.1),
    ) == {11}


def test_registry_is_preregistered_and_non_scalar() -> None:
    path = Path(
        "studies/d1z_subject_vm_sg03_bounded_temporary_retention_v1/context_registry.json"
    )
    payload = json.loads(path.read_text())
    unsigned = dict(payload)
    checksum = unsigned.pop("registry_sha256")
    assert checksum == _canonical_sha256(unsigned)
    assert payload["source_count"] == 3
    assert payload["branch_contract"]["branch_horizon_ticks"] == 24
    assert payload["context_identity"]["float_quantization"] is False
    assert payload["context_identity"]["objective_fact_scalarization"] is False
    assert payload["selection_changed_after_formal_run"] is False


def test_study_workflow_is_hold_and_scoped() -> None:
    study = json.loads(
        Path(
            "studies/d1z_subject_vm_sg03_bounded_temporary_retention_v1/study.json"
        ).read_text()
    )
    assert study["integration_disposition"] == "hold"
    assert study["validation_profile"] == "scoped"
    assert study["authorization"]["permanent_retention"] is False
    workflow = Path(
        "studies/d1z_subject_vm_sg03_bounded_temporary_retention_v1/workflow.toml"
    ).read_text()
    assert "subject_vm_sg03_bounded_temporary_retention" in workflow


def test_formal_fixture_freezes_natural_reencounter_absence() -> None:
    fixture = json.loads(
        Path("tests/fixtures/sg03_bounded_temporary_retention.json").read_text()
    )
    assert fixture["passed"] is True
    assert fixture["panel_outcome"] == "UNRESOLVED"
    assert fixture["integrity"]["source_count"] == 3
    assert fixture["integrity"]["branch_count"] == 12
    assert fixture["integrity"]["plain_replay_count"] == 12
    assert fixture["integrity"]["observer_final_state_exact"] is True
    assert fixture["integrity"]["source_proposal_control_live_exact"] is True
    assert fixture["integrity"]["rollback_integrity_exact"] is True
    assert all(
        len(item["registered_matched_event_ids"]) == 0
        and len(item["post_rollback_matched_event_ids"]) == 0
        and item["disjoint_source_exact"] is True
        for item in fixture["source_records"]
    )
    contract = fixture["retention_contract"]
    assert contract["qualified_source_count"] == 0
    assert contract["unresolved_source_count"] == 3
    assert contract["failed_source_count"] == 0
    assert fixture["automatic_keep_or_revert_authorized"] is False
    assert fixture["permanent_retention_authorized"] is False
