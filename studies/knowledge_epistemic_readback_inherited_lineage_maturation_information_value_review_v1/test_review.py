from studies.knowledge_epistemic_readback_inherited_lineage_maturation_information_value_review_v1.review import build_review
def test_facts():
 r=build_review();assert r['source_fact_passed']==r['source_fact_total']==13
def test_contracts():
 r=build_review();assert r['review_contract_passed']==r['review_contract_total']==14
def test_multigeneration_supply_is_sparse():
 r=build_review();s=r['tick120_summary'];assert s['world_count']==60 and s['max_generation_ge_2_worlds']==1 and s['max_generation_1_worlds']==59
def test_first_development_newborn_does_not_reproduce():
 r=build_review();assert r['development5205_summary']['first_newborn_direct_descendant_births']==0
def test_next_is_conditioned_opportunity_control_not_fresh_maturation():
 r=build_review();assert r['information_value']['natural_readback_maturation_panel_now'].startswith('LOW');assert r['next_component'].startswith('PREFLIGHT_');assert r['fresh_scientific_runs']==0
