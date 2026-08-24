from __future__ import annotations

from contract import CONDITIONS, evaluate_contract


def test_neutral_argument_proposals_serialize_without_relaxing_e4() -> None:
    report = evaluate_contract()
    assert tuple(case["condition"] for case in report["conditions"]) == CONDITIONS
    intact = report["conditions"][0]
    assert intact["proposal_count"] == 2
    assert intact["active_candidates_per_materialization"] == 1
    assert intact["e4_exact_join"] is True
    assert [item["argument_coordinate"] for item in intact["proposals"]] == [0, 2]
    assert all(item["exact_bind"]["matched_index"] == 0 for item in intact["proposals"])
    assert all(item["wrong_argument_cut"]["matched_index"] == -1 for item in intact["proposals"])
    assert report["winner_selection"] is False
    assert report["candidate_comparison"] is False
    assert report["policy_action_override"] is False
    assert report["natural_capability_qualification"] is False
    assert report["catalytic_qualification"] is False
