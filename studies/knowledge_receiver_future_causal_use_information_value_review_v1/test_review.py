from studies.knowledge_receiver_future_causal_use_information_value_review_v1.review import build_review, validate


def test_review_contract() -> None:
    value = build_review()
    validate(value)
    assert value["simulation_runs"] == 0
    assert value["decision"]["disposition"] == "SUPERSEDE_WITHOUT_EXECUTION"
