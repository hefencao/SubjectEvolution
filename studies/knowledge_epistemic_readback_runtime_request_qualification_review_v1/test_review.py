from studies.knowledge_epistemic_readback_runtime_request_qualification_review_v1.review import build_review, CLASSIFICATION, NEXT_COMPONENT

def test_source_facts_all_pass():
    r=build_review(); assert r['source_fact_passed']==r['source_fact_total']

def test_review_contracts_all_pass():
    r=build_review(); assert r['review_contract_passed']==r['review_contract_total']

def test_classification_selects_study_local_observer_preflight():
    r=build_review(); assert r['classification']==CLASSIFICATION; assert r['next_component']==NEXT_COMPONENT
    assert r['shared_runtime_change'] is False and r['runtime_request_qualification'] is False

def test_request_layers_remain_separate():
    c=build_review()['contracts']
    assert c['primary_runtime_request_event']=='projection_paid_and_threshold_requested_and_quantized_query_nonzero'
    assert c['older_content_opportunity_not_required_for_request_qualification']
    assert c['content_hit_not_required_for_request_qualification']
