"""Focused tests for the study-local E6 support mediation contract."""
from __future__ import annotations

from contract import CONDITIONS, evaluate_contract


def test_support_cut_preserves_lifecycle_and_isolates_plasticity_gate() -> None:
    report = evaluate_contract()
    assert tuple(case["condition"] for case in report["conditions"]) == CONDITIONS
    by_condition = {case["condition"]: case for case in report["conditions"]}

    for name in ("intact", "ordinary_feedback_cut", "emission_support_cut"):
        lifecycle = by_condition[name]["lifecycle"]
        assert lifecycle["staged_rows"] == 2
        assert lifecycle["consumed_rows"] == 2
    disabled = by_condition["lifecycle_disabled"]["lifecycle"]
    assert disabled["staged_rows"] == 0
    assert disabled["consumed_rows"] == 0

    support_cut = by_condition["emission_support_cut"]
    assert all(
        item["support_cut_applied"] and item["passed_support_zero"]
        for item in [
            round_result["consumption"]
            for round_result in support_cut["rounds"]
            if round_result["consumption"] is not None
        ]
        + [support_cut["final_consumption"]]
    )
    assert report["support_cut_zero_plasticity_on_consumption"] is True
    assert report["support_mediation_status"] in {
        "IDENTIFIED_STRUCTURAL_MEDIATION",
        "NOT_IDENTIFIED",
    }
    assert report["natural_lifetime_learning"] is False
    assert report["lifecycle_selection_qualification"] is False
    assert report["catalytic_qualification"] is False
