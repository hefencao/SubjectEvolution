from studies.knowledge_compositional_donor_target_bootstrap_source_review_v1 import review


def test_review_contract() -> None:
    value = review.build_review()
    review.validate_review(value)
    assert value["canonical_sha256"] == review.canonical_sha256({k: v for k, v in value.items() if k != "canonical_sha256"})
