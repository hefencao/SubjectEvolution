from studies.knowledge_integrated_sender_content_learned_causality_source_first_review_v1.review import build_review,validate_review

def test_review_contract():
    v=build_review();validate_review(v)
