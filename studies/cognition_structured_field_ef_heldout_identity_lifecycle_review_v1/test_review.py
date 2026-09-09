from studies.cognition_structured_field_ef_heldout_identity_lifecycle_review_v1.review import build, validate


def test_v0978_heldout_lifecycle_review() -> None:
    value = build()
    validate(value)
    assert value['fact_passed'] == value['fact_total'] == 15
    assert value['contract_passed'] == value['contract_total'] == 12
    assert value['development_simulation_step_calls'] == 2048
    assert value['heldout_identity_checks'] == 10240
