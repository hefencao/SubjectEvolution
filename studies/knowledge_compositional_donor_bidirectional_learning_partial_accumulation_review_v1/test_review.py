from studies.knowledge_compositional_donor_bidirectional_learning_partial_accumulation_review_v1.review import build_review, validate_review

def test_review_contract():
 v=build_review(); validate_review(v)
 assert [x['entity_id'] for x in v['sources']]==[8884000844,8884000058]
 assert all(x['ordinary_no_item_positive'] for x in v['sources'])
