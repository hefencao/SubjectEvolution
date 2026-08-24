"""Focused tests for the controlled downstream E6 contract."""
from __future__ import annotations

from contract import CONDITIONS, evaluate_contract


def test_controlled_contract_has_intact_and_fail_closed_controls() -> None:
    report = evaluate_contract()
    assert tuple(case["condition"] for case in report["conditions"]) == CONDITIONS
    intact = report["conditions"][0]
    assert intact["scheduling"]["matched"] == 1
    assert intact["lifecycle_before_consumption"]["staged_rows"] == 1
    assert intact["consumption"]["lifecycle_after_consumption"]["consumed_rows"] == 1
    controls = {case["condition"]: case for case in report["conditions"][1:]}
    assert controls["target_cut"]["scheduling"]["matched"] == 0
    assert controls["argument_cut"]["scheduling"]["matched"] == 0
    assert controls["lifecycle_disabled"]["lifecycle_before_consumption"]["staged_rows"] == 0
    assert report["controlled_only"] is True
    assert report["natural_capability_qualification"] is False
    assert report["lifecycle_selection_qualification"] is False
    assert report["catalytic_qualification"] is False
