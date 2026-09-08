from studies.knowledge_compositional_donor_learning_substrate_profile_review_v1.review import build_review, validate_review


def test_review_contract() -> None:
    value = build_review()
    validate_review(value)
    assert value['decision']['classification'] == 'SOURCE_PROFILE_COMPOSITION_DRIFT_NOT_NEW_LEARNING_MECHANISM_GAP'
    assert value['decision']['new_learning_science_authorized'] is False
