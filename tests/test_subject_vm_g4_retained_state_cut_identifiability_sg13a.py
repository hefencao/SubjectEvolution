from __future__ import annotations

import pytest

from se.experiments.subject_vm_g4_retained_state_cut_identifiability_sg13a import (
    run_component,
)


def test_g4_fixture_explicitly_cuts_retained_state_but_not_latest_feedback() -> None:
    report = run_component()
    assert report["qualified"] is True
    assert report["status"] == "QUALIFIED-G4-RETAINED-STATE-CUT-IDENTIFIABILITY-BOUNDARY"
    cut = report["historical_g0_g4_tick_helper"]
    intact = report["continuity_counterfactual_same_transaction_without_node_state_cut"]
    assert cut["tick1_state"] == pytest.approx(1.0)
    assert cut["tick2_zero_input_state"] == pytest.approx(0.0)
    assert intact["tick1_state"] == pytest.approx(1.0)
    assert intact["tick2_zero_input_state"] == pytest.approx(0.5)
    graph = report["frozen_g4_graph_audit"]
    assert graph["g4_graph_has_retained_state_substrate"] is False
    assert graph["expressed_retained_operator_nodes"] == 0
    assert graph["expressed_nonzero_retention_nodes"] == 0
    feedback = report["episode_reset_feedback_carrier_audit"]
    assert feedback["latest_feedback_exactly_preserved_by_episode_reset"] is True
    assert report["claims_g4_reversal_solved"] is False
    assert report["claims_all_cross_episode_feedback_is_erased"] is False
