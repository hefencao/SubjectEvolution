from studies.knowledge_first_newborn_descendant_zero_lifecycle_attribution_review_v1.review import build_review

def test_source_facts_all_pass():
 r=build_review();assert r['source_fact_passed']==r['source_fact_total']==20
def test_review_contracts_all_pass():
 r=build_review();assert r['review_contract_passed']==r['review_contract_total']==18
def test_existing_study_local_funnel_selected():
 r=build_review();assert r['architecture_options']['E_study_local_stable_id_lifecycle_funnel']=='SELECT_LOWEST_DEBT'
def test_partner_is_not_current_gate():
 r=build_review();assert r['funnel']['partner_stage'].startswith('NOT_APPLICABLE')
def test_no_fresh_or_shared_change():
 r=build_review();assert r['fresh_scientific_runs']==0 and not r['shared_runtime_change']
