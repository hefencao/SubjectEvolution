"""Focused tests for the controlled repeated E6 lifecycle contract."""
from __future__ import annotations

from contract import CONDITIONS, evaluate_contract


def test_repeated_contract_preserves_two_distinct_lifecycle_consumptions() -> None:
    report = evaluate_contract()
    assert tuple(case["condition"] for case in report["conditions"]) == CONDITIONS
    intact = report["conditions"][0]
    feedback_cut = report["conditions"][1]
    disabled = report["conditions"][2]

    assert intact["round_count"] == 2
    assert intact["lifecycle"]["staged_batches"] == 2
    assert intact["lifecycle"]["staged_rows"] == 2
    assert intact["lifecycle"]["consumed_batches"] == 2
    assert intact["lifecycle"]["consumed_rows"] == 2
    assert [
        round_result["consumption"]["serial"]
        for round_result in intact["rounds"]
        if round_result["consumption"] is not None
    ] == [1]
    assert intact["final_consumption"]["serial"] == 2
    assert intact["final_consumption"]["exact_node_support"] is True
    assert feedback_cut["lifecycle"]["consumed_rows"] == 2
    assert feedback_cut["ordinary_feedback_and_e6_support_separate"] is True
    assert disabled["lifecycle"]["staged_rows"] == 0
    assert disabled["lifecycle"]["consumed_rows"] == 0
    assert report["natural_lifetime_learning"] is False
    assert report["lifecycle_selection_qualification"] is False
    assert report["catalytic_qualification"] is False
