from studies.knowledge_epistemic_readback_source_conditioned_descendant_opportunity_prereg_review_v1.review import build_review

def test_contracts_all_pass():
 r=build_review();assert r['review_contract_passed']==r['review_contract_total']==20

def test_candidate_family_is_two_clean_panels():
 r=build_review();assert r['candidate_panels']['P1']==list(range(654101,654133));assert r['candidate_panels']['P2']==list(range(654133,654165));assert all(v==0 for v in r['freshness_audit'].values())

def test_zero_positive_is_valid_and_source_absence_separate():
 r=build_review();assert r['review_contracts']['zero_positive_execution_valid'];assert r['estimands']['source_absent_is_not_descendant_negative']

def test_sample_size_has_decision_value():
 r=build_review();hi=r['sample_size_review']['zero_of_64_wilson95'][1];assert 0.05<hi<0.06;assert r['sample_size_review']['if_zero_of_64_and_all_sources_available_optimistic_expected_readback_source_descendants_per_64_upper95']<0.3

def test_no_fresh_execution():
 r=build_review();assert r['fresh_scientific_runs']==0 and not r['fresh_identity_consumed'] and not r['shared_runtime_change']
