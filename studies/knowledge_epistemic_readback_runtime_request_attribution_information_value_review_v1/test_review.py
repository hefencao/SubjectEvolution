from studies.knowledge_epistemic_readback_runtime_request_attribution_information_value_review_v1.review import build_review, delayed_depth_schedule

def test_facts():
    r=build_review();assert r['source_fact_passed']==r['source_fact_total']==17

def test_contracts():
    r=build_review();assert r['review_contract_passed']==r['review_contract_total']==27

def test_three_step_bound_is_mechanical():
    r=build_review();assert r['three_step_observed_activation_depths']==[1,2,4,5,7,8];assert r['max_simple_delayed_edges']==7

def test_source_search_is_not_extended():
    r=build_review();assert r['source_search_phase_steps']==191;assert r['followup_world_steps']==3

def test_panel_is_attribution_not_rescue():
    r=build_review();assert r['review_contracts']['panel_is_attribution_not_v0663_qualification_rerun'];assert r['fresh_scientific_runs']==0
