from studies.knowledge_compositional_donor_argument_role_drive_coactivation_review_v1.review import build_review, validate_review


def test_review_contract() -> None:
    value = build_review()
    validate_review(value)
    assert value["aggregate"]["historical_functional_argument_witnesses"] == 5
    assert value["aggregate"]["historical_direct_input_driven_hosts"] == 5
    assert value["aggregate"]["rare_records"] == 4
    assert value["aggregate"]["rare_target_functional_records"] == 3
    assert value["aggregate"]["rare_share_argument_functional_records"] == 0
    assert value["aggregate"]["rare_any_structural_drive_hosts"] == 0
