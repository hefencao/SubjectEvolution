from studies.knowledge_compositional_donor_direct_autonomous_operation_learning_colocation_review_v1.review import build_review, validate_review

def test_review_contract() -> None:
    value = build_review(); validate_review(value)
    assert value['selected_source']['entity_id'] == 8882001771
    assert value['selected_source']['ordinary_no_item_positive']
    assert value['selected_source']['direct_full_functional']
    assert value['full_functional_supply']['ordinary_no_item_count'] == 1
