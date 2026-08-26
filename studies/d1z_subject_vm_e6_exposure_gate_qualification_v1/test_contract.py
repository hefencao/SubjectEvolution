from __future__ import annotations

import sys
from pathlib import Path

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
    assert counts["emitted_entity_exact_one_action_exactly_one_argument_rows"] == 1


def test_diff_series_reports_finals_and_histograms_without_summing() -> None:
    snapshots = [
        {"matched": 0, "staged_rows": 0},
        {"matched": 1, "staged_rows": 1},
        {"matched": 1, "staged_rows": 3},
    ]
    out = summarize_records([]) if False else None
    from contract import _diff_counter_series

    diffed = _diff_counter_series(snapshots)
    assert diffed["finals"] == {"matched": 1, "staged_rows": 3}
    # A cumulative series must NOT be summed: matched stays 1.
    assert sum(v for v in diffed["finals"].values()) == 4
    assert diffed["delta_histograms"]["matched"] == {"0": 2, "1": 1}
    assert diffed["nonzero_ticks"]["staged_rows"] == 2


def _tick(*, tick: int, candidates: list[dict], sched: dict, life: dict) -> dict:
    return {
        "tick": tick,
        "candidate_emissions": candidates,
        "e6_scheduling_accounting_snapshot": sched,
        "e6_lifecycle_accounting_snapshot": life,
        "e6_carrier_accounting_snapshot": {},
        "producer_audit": {
            "schema": OPERATION_AUDIT_SCHEMA,
            "operation_present": True,
            "rows_seen": 1,
            "emitted_rows": 1,
            "emitted_entity_reference_bound_rows": 0,
            "emitted_exact_one_action_exactly_one_argument_rows": 0,
            "emitted_entity_exact_one_action_exactly_one_argument_rows": 0,
            "structural_positive_histogram": {},
            "candidate_keys_reconciled": True,
            "candidate_rows": len(candidates),
        },
    }


def test_summarize_uses_diffed_counters_and_reports_joints() -> None:
    records = []
    for tick in range(PANEL_TICKS):
        joint = tick == PANEL_TICKS - 1
        cand = (
            [{"row": 0, "target_entity_id": 7, "argument_coordinates": [0]}]
            if joint
            else [{"row": 0, "target_entity_id": 7, "argument_coordinates": []}]
        )
        records.append(
            _tick(
                tick=tick,
                candidates=cand,
                sched={"matched": 1 if joint else 0},
                life={"staged_batches": 1 if joint else 0, "staged_rows": 1 if joint else 0},
            )
        )
    summary = summarize_records(records)
    assert summary["ticks"] == PANEL_TICKS
    assert summary["candidate_joint_rows"] == 1
    assert summary["first_joint_candidate_tick"] == PANEL_TICKS - 1
    assert summary["scheduling_accounting"]["finals"]["matched"] == 1
    assert summary["carrier_lifecycle_accounting"]["finals"]["staged_rows"] == 1
    assert summary["candidate_key_reconciliation_failures"] == 0
    assert summary["recording_only"] is True
    assert summary["catalytic_qualification"] is False


def test_summarize_requires_schema() -> None:
    bad = {
        "tick": 0,
        "candidate_emissions": [],
        "producer_audit": {"operation_present": False},
    }
    with pytest.raises(ValueError, match="producer audit"):
        summarize_records([bad])
