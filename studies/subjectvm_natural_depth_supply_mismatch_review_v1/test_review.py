from studies.subjectvm_natural_depth_supply_mismatch_review_v1.review import build_review, validate_review


def test_review():
    validate_review(build_review())
