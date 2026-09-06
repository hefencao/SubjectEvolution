from studies.knowledge_epistemic_readback_natural_runtime_request_attribution_panel_v1_raw_closeout.closeout import build_closeout
def test_integrity():
 r=build_closeout();assert r['source_fact_passed']==r['source_fact_total']==16
def test_contracts():
 r=build_closeout();assert r['closeout_contract_passed']==r['closeout_contract_total']==8
def test_panel_raw_counts():
 r=build_closeout();assert r['panel_raw']['P1']['source_available_count_raw']==2 and r['panel_raw']['P2']['source_available_count_raw']==3;assert r['panel_raw']['P1']['ordinary_births_at_risk_raw']==434 and r['panel_raw']['P2']['ordinary_births_at_risk_raw']==449;assert r['aggregate_runtime_request_any_count_raw']==0
def test_complete_functional_cohort_and_no_censor_in_observed_raw():
 r=build_closeout();assert r['aggregate_functional_complete_count_raw']==5;assert r['aggregate_functional_right_censored_count_raw']==0
def test_raw_is_not_assessment():
 r=build_closeout();assert r['scientific_assessment_performed'] is False;assert r['runtime_request_qualification'] is False;assert r['fresh_identity_consumed'] is True;assert r['next_component'].startswith('ASSESS_')
