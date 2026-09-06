from studies.knowledge_epistemic_readback_runtime_request_attribution_panel_preregistration_review_v1.review import build_review

def test_facts():
 r=build_review();assert r['source_fact_passed']==r['source_fact_total']==14

def test_contracts():
 r=build_review();assert r['review_contract_passed']==r['review_contract_total']==32

def test_clean_653_panels():
 r=build_review();assert r['panels']['P1']==list(range(653101,653133));assert r['panels']['P2']==list(range(653133,653165))

def test_late_source_censoring_preserves_source_estimand():
 r=build_review();assert r['source_search_phase_steps']==191;assert r['latest_full_followup_source_phase']==189;assert r['late_source_right_censor_phases']==[190,191];assert r['review_contracts']['late_sources_remain_in_source_incidence_numerator']

def test_no_fresh_or_rescue_tuning():
 r=build_review();assert r['fresh_scientific_runs']==0;assert r['review_contracts']['attribution_validity_minimum_positive_zero'];assert r['next_component'].startswith('PREFLIGHT_')
