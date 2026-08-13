from se.experiments.subject_vm_fact_causal_descendant_ownership_g12b import run


def test_g12b_output_disconnected_descendant_changes_current_fact_causal_mean() -> None:
    result = run()
    assert result["same_initial_policy_decision"] is True
    assert result["objective_fact_identical"] is True
    assert result["policy_output_path_identical"] is True
    assert result["control"]["modulation_mean"] > 0.0
    assert abs(result["output_disconnected_mirror"]["modulation_mean"]) < abs(result["control"]["modulation_mean"])
