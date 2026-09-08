from studies.cognition_subject_vm_post86d_parameterized_operation_token_coactivation_result_review_v1.review import build_review, validate_review


def test_v0841_result_review() -> None:
    value = build_review()
    validate_review(value)
    assert value["source_fact_passed"] == value["source_fact_total"]
    assert value["static_history"]["first_nonzero_generation"] == {
        "action_target": 17,
        "action_argument": 34,
        "target_argument": 55,
        "triple": 108,
    }
    assert value["options"]["exact128_generation_role_drive_cohistory_attribution"]["decision"] == "SELECT"
    assert value["decision"]["new_grid_authorized"] is False
