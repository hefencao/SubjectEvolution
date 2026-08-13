from se.experiments.subject_vm_graph_owned_modulation_readout_g12c import run


def test_g12c_graph_owned_readout_stops_automatic_descendant_ownership() -> None:
    result = run()
    assert result["status"] == "QUALIFIED-GRAPH-OWNED-MODULATION-READOUT-SUBSTRATE-CONTROL"
    assert result["same_initial_policy_decision_all_arms"] is True
    arms = result["arms"]
    assert arms["legacy_zero_action_readers"]["learned_edge_delta_abs_sum"] > 0.0
    assert arms["fact_causal_zero_action_readers"]["learned_edge_delta_abs_sum"] == 0.0
    assert arms["graph_owned_zero_action_readers"]["learned_edge_delta_abs_sum"] == 0.0
    root = arms["graph_owned_positive_root"]
    unowned = arms["graph_owned_positive_unowned_mirror"]
    assert unowned["modulation_mean"] == root["modulation_mean"]
    assert unowned["learned_edge_delta_abs_sum"] == root["learned_edge_delta_abs_sum"]
    assert arms["graph_owned_positive_owned_mirror"]["modulation_mean"] == 0.0
    assert arms["graph_owned_positive_inverted_fact_gate"]["modulation_mean"] < 0.0
    assert arms["graph_owned_positive_inverted_readout_gate"]["modulation_mean"] < 0.0
