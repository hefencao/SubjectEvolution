from studies.cognition_subject_vm_post86d_parameterized_operation_cohistory_result_review_v1.review import build_review, validate_review


def test_v0839_review_contract() -> None:
    value = build_review()
    validate_review(value)
    assert value["source_fact_passed"] == value["source_fact_total"]
    assert value["witness_static_drive"]["hosts"]["19"]["fresh_zero_static_drive_absent"] is True
    assert value["options"]["all1024_fresh_zero_token_coactivation_replay"]["decision"] == "SELECT"
    assert value["decision"]["primary_denominator"] == 1024
    assert value["decision"]["formal_D_reentry"] is False
