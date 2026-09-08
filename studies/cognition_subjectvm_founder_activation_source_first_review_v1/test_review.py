from studies.cognition_subjectvm_founder_activation_source_first_review_v1.review import build_review, validate_review


def test_review_contract() -> None:
    value = build_review()
    validate_review(value)
