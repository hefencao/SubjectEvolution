from studies.knowledge_learned_content_causal_dose_selection_pressure_review_v1.review import build_review, validate


def test_review_contract() -> None:
    value = build_review()
    validate(value)
    assert value["simulation_runs"] == 0
    assert value["route_comparison"]["POST_AUTONOMOUS_EF_DONOR_REENTRY"]["decision"] == "SELECT"
    assert value["route_comparison"]["ACTIVATE_SELECTION_NOW"]["decision"] == "REJECT"
