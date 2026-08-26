from __future__ import annotations

from pathlib import Path
import sys

import pytest


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from contract import (  # noqa: E402
    OPERATION_AUDIT_SCHEMA,
    PANEL_TICKS,
    classify_operation_rows,
    summarize_records,
)


def test_classify_counts_only_same_row_joint() -> None:
    counts = classify_operation_rows(
        emitted=[True, True, True, False],
        entity_bound=[True, True, False, True],
        action_positive_counts=[1, 1, 1, 1],
        argument_positive_counts=[1, 2, 1, 1],
    )
    assert counts["emitted_rows"] == 3
    assert counts["emitted_entity_reference_bound_rows"] == 2
    assert counts["emitted_exact_one_action_exactly_one_argument_rows"] == 2
    assert counts["emitted_entity_exact_one_action_exactly_one_argument_rows"] == 1
    assert counts["structural_positive_histogram"] == {
        "entity=1,action=1,argument=1": 1,
        "entity=1,action=1,argument=2": 1,
        "entity=0,action=1,argument=1": 1,
    }


def test_classify_rejects_mismatched_shapes() -> None:
    with pytest.raises(ValueError, match="one row shape"):
        classify_operation_rows(
            emitted=[True, True],
            entity_bound=[True],
            action_positive_counts=[1, 1],
            argument_positive_counts=[0, 0],
        )


def _audit(*, present: bool = True, joint_row: bool = False, reconciled: bool = True) -> dict:
    return {
        "schema": OPERATION_AUDIT_SCHEMA,
        "operation_present": present,
        "rows_seen": 2,
        "emitted_rows": 2 if present else 0,
        "emitted_entity_reference_bound_rows": 1 if (present and joint_row) else 0,
        "emitted_exact_one_action_exactly_one_argument_rows": 1 if (present and joint_row) else 0,
        "emitted_entity_exact_one_action_exactly_one_argument_rows": 1 if (present and joint_row) else 0,
        "structural_positive_histogram": {},
        "candidate_keys_reconciled": reconciled,
        "candidate_rows": 1,
    }


def test_summarize_reports_candidate_levels_halves_and_first_tick() -> None:
    records = []
    for tick in range(PANEL_TICKS):
        joint = tick == 700
        if joint:
            candidates = [
                {"row": 1, "cognition_ordinal": 0, "target_entity_id": 5, "argument_coordinates": [0]}
            ]
        else:
            candidates = [
                {"row": 1, "cognition_ordinal": 0, "target_entity_id": 5, "argument_coordinates": []}
            ]
        records.append(
            {"tick": tick, "candidate_emissions": candidates, "producer_audit": _audit(joint_row=joint)}
        )
    summary = summarize_records(records)
    assert summary["ticks"] == PANEL_TICKS
    assert summary["candidate_target_only_rows"] == PANEL_TICKS - 1
    assert summary["candidate_joint_rows"] == 1
    assert summary["joint_candidate_halves"]["second_half_joint_candidates"] == 1
    assert summary["first_joint_candidate_tick"] == 700
    assert summary["emitted_entity_exact_one_action_exactly_one_argument_rows"] == 1
    assert summary["candidate_key_reconciliation_failures"] == 0
    assert summary["recording_only"] is True
    assert summary["catalytic_qualification"] is False


def test_summarize_rejects_missing_schema() -> None:
    record = {"tick": 0, "candidate_emissions": [], "producer_audit": {"operation_present": False}}
    with pytest.raises(ValueError, match="producer audit"):
        summarize_records([record])


def test_summarize_tracks_reconciliation_failures() -> None:
    records = [{"tick": 0, "candidate_emissions": [], "producer_audit": _audit(reconciled=False)}]
    summary = summarize_records(records)
    assert summary["candidate_key_reconciliation_failures"] == 1
