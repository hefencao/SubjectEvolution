from studies.knowledge_epistemic_readback_runtime_request_zero_attribution_review_v1.review import build_review

def test_source_facts():
    r=build_review(); assert r['source_fact_passed']==r['source_fact_total']==18

def test_contracts():
    r=build_review(); assert r['review_contract_passed']==r['review_contract_total']==22

def test_exposure_regimes_are_not_equated():
    r=build_review(); assert r['neutral_fixed_births_per_seed']==288; assert r['tick120_source_absent_births_median']==13

def test_next_step_is_observer_not_parameter_change():
    r=build_review(); assert r['next_component'].startswith('PREFLIGHT_'); assert r['review_contracts']['do_not_lower_request_threshold']; assert r['fresh_scientific_runs']==0
