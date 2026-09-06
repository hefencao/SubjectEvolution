from studies.knowledge_epistemic_readback_runtime_request_replacement_fresh_review_v1.review import build_review
def test_facts():
 r=build_review();assert r['source_fact_passed']==r['source_fact_total']==14
def test_contracts():
 r=build_review();assert r['review_contract_passed']==r['review_contract_total']==36
def test_replacement_identity():
 r=build_review();assert r['contracts']['panel_1_seeds'][0]==652101 and r['contracts']['panel_2_seeds'][-1]==652164 and r['contracts']['651xxx_rerun_forbidden']
def test_zero_fresh():
 r=build_review();assert r['fresh_scientific_runs']==0 and r['runtime_request_qualification'] is False
