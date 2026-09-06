from studies.knowledge_epistemic_readback_runtime_request_panel_preregistration_review_v1.review import build_review, CLASSIFICATION, NEXT_COMPONENT

def test_all_source_facts_pass():
    r=build_review(); assert r['source_fact_passed']==r['source_fact_total']

def test_all_review_contracts_pass():
    r=build_review(); assert r['review_contract_passed']==r['review_contract_total']

def test_prospective_birth_source_precedes_request_outcome():
    c=build_review()['contracts']; assert c['source_search_phase_steps']==191 and c['followup_phase_steps']==1
    assert c['source_selection_uses_future_request'] is False and c['source_selection_uses_future_hit'] is False
    assert c['focus_observation']=='exact_next_f1_phase_activation_only'

def test_review_selects_pipeline_preflight_not_fresh_execution():
    r=build_review(); assert r['classification']==CLASSIFICATION and r['next_component']==NEXT_COMPONENT
    assert r['fresh_scientific_runs']==0 and r['runtime_request_qualification'] is False
