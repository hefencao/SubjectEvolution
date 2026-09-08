from studies.cognition_integrated_natural_protocol_founder_learning_attribution_source_first_review_v1.review import build_review, validate


def test_fixed_source_review_contract() -> None:
    value = build_review()
    validate(value)
    assert value["simulation_runs"] == 0
    assert value["simulation_step_calls"] == 0
    assert value["source_profile"]["protocol_coordinates"] == [10]
    assert value["source_profile"]["protocol_local_eligibility"] is True
    assert value["source_profile"]["fact_feedback"] is False
    assert value["source_profile"]["fact_learning_ready"] is False
    assert value["decision"]["hard_learning_writer_gap"] == "NOT_SUPPORTED"
