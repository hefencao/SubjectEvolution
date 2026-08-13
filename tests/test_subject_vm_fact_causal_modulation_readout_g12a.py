from se.experiments.subject_vm_fact_causal_modulation_readout_g12a import run


def test_g12a_fact_causal_readout_blocks_action_only_value_leakage_but_keeps_graph_interpretation():
    result = run()
    assert result["status"] == "QUALIFIED-FACT-CAUSAL-MODULATION-READOUT-CONTROL"
    assert result["same_initial_policy_decision_all_arms"] is True
    assert result["fact_causal_zero"]["routed_rows"] == 0
    assert result["fact_causal_zero"]["learned_edge_delta_abs_sum"] == 0.0
    assert result["fact_causal_positive"]["modulation_mean"] > 0.0
    assert result["fact_causal_negative"]["modulation_mean"] < 0.0
    assert result["fact_causal_positive_inverted_graph_gate"]["objective_outcome"] > 0.0
    assert result["fact_causal_positive_inverted_graph_gate"]["modulation_mean"] < 0.0
