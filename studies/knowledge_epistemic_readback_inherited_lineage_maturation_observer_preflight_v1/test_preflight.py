from studies.knowledge_epistemic_readback_inherited_lineage_maturation_observer_preflight_v1.preflight import build_preflight
def test_contracts():
 r=build_preflight();assert r['mechanical_contract_passed']==r['mechanical_contract_total']==16
def test_ordinary_ancestry():
 r=build_preflight();a=r['ordinary_ancestry_control'];assert a['birth_count']>0 and a['all_single_parent'] and a['all_parent_ids_positive']
def test_readback_inherits_exact():
 r=build_preflight();assert r['controlled_inheritance_control']['readback_allele_exact_all_generations']
def test_generic_mutation_can_be_observed_on_same_inherited_host_without_readback_mutation():
 r=build_preflight();c=r['controlled_inheritance_control'];assert c['generic_input_mutation_on_readback_host_each_generation'];assert c['specialized_readback_mutation_disabled_and_zero']
def test_next_is_information_value_not_fresh():
 r=build_preflight();assert r['next_component'].startswith('REVIEW_');assert r['fresh_scientific_runs']==0
