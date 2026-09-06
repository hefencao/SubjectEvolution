from studies.knowledge_epistemic_readback_runtime_request_fresh_preregistration_review_v1.review import build_review

def test_review_all_pass():
    r=build_review(); assert r['source_fact_passed']==r['source_fact_total']==15; assert r['review_contract_passed']==r['review_contract_total']==36

def test_fresh_family_and_panel_exact():
    r=build_review(); c=r['contracts']; assert c['panel_1_seeds']==list(range(651101,651133)); assert c['panel_2_seeds']==list(range(651133,651165)); assert c['source_search_phase_steps']==191 and c['followup_phase_steps']==1

def test_selection_is_prospective_and_rates_frozen():
    c=build_review()['contracts']; assert not c['source_selection_uses_future_request'] and not c['source_selection_uses_future_hit'] and not c['source_selection_uses_fitness_or_action_success']; assert c['request_threshold']==0.5 and c['similarity_threshold']==0.8 and c['readback_ordinary_ecological_mutation_probability']==0.01

def test_review_does_not_execute_or_qualify():
    r=build_review(); assert r['fresh_scientific_runs']==0 and not r['runtime_request_qualification'] and not r['selection_qualification'] and not r['V7_authorized']
