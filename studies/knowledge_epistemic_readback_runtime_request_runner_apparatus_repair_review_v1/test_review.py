from studies.knowledge_epistemic_readback_runtime_request_runner_apparatus_repair_review_v1.review import build_review

def test_facts():
 r=build_review(); assert r['source_fact_passed']==r['source_fact_total']==11

def test_contracts():
 r=build_review(); assert r['review_contract_passed']==r['review_contract_total']==20

def test_no_scientific_change():
 r=build_review(); c=r['review_contracts']; assert c['request_threshold_unchanged_0_5'] and c['similarity_threshold_unchanged_0_8'] and c['ordinary_mutation_unchanged_0_01']

def test_fresh_stays_blocked():
 r=build_review(); assert r['fresh_scientific_runs']==0 and r['runtime_request_qualification'] is False
