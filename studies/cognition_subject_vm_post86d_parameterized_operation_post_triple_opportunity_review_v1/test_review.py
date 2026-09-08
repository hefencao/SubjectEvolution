from studies.cognition_subject_vm_post86d_parameterized_operation_post_triple_opportunity_review_v1.review import build_review, validate_review


def test_v0843_post_triple_opportunity_review() -> None:
    value = build_review()
    validate_review(value)
    assert value["source_fact_passed"] == value["source_fact_total"]
    assert value["review_contract_passed"] == value["review_contract_total"]
    assert value["decision"]["new_grid_authorized"] is True
    assert value["decision"]["old_grid_extension_authorized"] is False
    assert value["identity_contract"]["entity_base"] == 8_440_000_000
    assert value["planning"]["new_births"] == 262_144
