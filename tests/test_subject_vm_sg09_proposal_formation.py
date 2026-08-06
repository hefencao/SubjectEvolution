from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from se.analysis.subject_vm_sg09_proposal_formation import (
    SG09_PROPOSAL_FORMATION_ASSESSMENT_SCHEMA,
    _max_numeric_difference,
)
from se.experiments.subject_vm_sg09_proposal_formation import (
    SG09_PROPOSAL_FORMATION_STUDY_SCHEMA,
    SG09Parameters,
    _ledger_entries,
)


def test_sg09_registry_and_parameters_are_frozen() -> None:
    registry = json.loads(Path("protocols/targets/subject_vm_sg09_proposal_formation_targets_v1.json").read_text())
    assert registry["target_mode_event_count"] == 40
    assert registry["source_seeds"] == [12305, 12307, 12308, 12401]
    assert registry["selection_changed_after_sg09_observation"] is False
    parameters = SG09Parameters()
    parameters.validate()
    assert parameters.source_ticks == 2
    assert parameters.horizon_ticks == 11


def test_sg09_numeric_comparator_respects_registered_tolerance() -> None:
    maximum, mismatches = _max_numeric_difference(
        {"x": [1.0, 2.0]}, {"x": [1.0 + 1.0e-8, 2.0]}
    )
    assert maximum < 1.0e-6
    assert mismatches == []


def test_sg09_formal_fixture_freezes_compact_boundary() -> None:
    fixture = json.loads(Path("tests/fixtures/sg09_proposal_formation.json").read_text())
    assert fixture["schema"] == SG09_PROPOSAL_FORMATION_ASSESSMENT_SCHEMA
    assert fixture["passed"] is True
    integrity = fixture["integrity_contract"]
    assert integrity["actual_target_capture_count"] == 160
    assert integrity["active_write_source_identity_exact"] is True
    assert integrity["proposal_formation_exact_across_3_and_6_tick_exposure"] is True
    assert integrity["source_proposal_exact_between_control_and_live_before_commit"] is True
    assert fixture["linked_proposal_chain"]["unique_linked_source_event_count"] == 29
    modes = fixture["alignment_mode_comparison"]
    assert modes["association_identity_changed_count"] == 6
    assert modes["fact_weights_unchanged_count"] == 6
    assert modes["eligibility_value_unchanged_count"] == 6
    assert fixture["permanent_retention_authorized"] is False


def test_sg09_study_uses_python_modules_without_version_bump() -> None:
    study = json.loads(Path("studies/d1z_subject_vm_sg09_proposal_formation_v1/study.json").read_text())
    assert study["integration_disposition"] == "hold"
    workflow = Path("studies/d1z_subject_vm_sg09_proposal_formation_v1/workflow.toml").read_text()
    assert "python\", \"-m\", \"se.experiments.subject_vm_sg09_proposal_formation" in workflow
    assert "python\", \"-m\", \"se.analysis.subject_vm_sg09_proposal_formation" in workflow
    assert SG09_PROPOSAL_FORMATION_STUDY_SCHEMA.endswith("study-v1")


def test_sg09_ledger_event_filter_is_read_only() -> None:
    ledger = SimpleNamespace(
        entry_valid=np.array([[True, True, False]], dtype=bool),
        event_id=np.array([[11, 12, 0]], dtype=np.uint64),
        family_applied=np.zeros((1, 3, 8), dtype=bool),
        target_kind=np.zeros((1, 3, 8), dtype=np.int8),
        target_index=np.zeros((1, 3, 8), dtype=np.int16),
        target_id=np.zeros((1, 3, 8), dtype=np.int64),
        pre_value=np.zeros((1, 3, 8), dtype=np.float32),
        post_value=np.zeros((1, 3, 8), dtype=np.float32),
        status=np.zeros((1, 3), dtype=np.int8),
        applied_tick=np.zeros((1, 3), dtype=np.int64),
        rollback_due_tick=np.zeros((1, 3), dtype=np.int64),
        commit_cost_units=np.zeros((1, 3), dtype=np.int64),
        rollback_cost_units=np.zeros((1, 3), dtype=np.int64),
    )
    before = ledger.entry_valid.copy()
    records = _ledger_entries(ledger, row=0, event_id=11)
    assert [item["event_id"] for item in records] == [11]
    assert np.array_equal(ledger.entry_valid, before)
