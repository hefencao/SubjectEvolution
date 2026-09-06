from studies.knowledge_epistemic_readback_host_drive_coexpression_architecture_review_v1.review import build_review
def test_facts():
 r=build_review();assert r['source_fact_passed']==r['source_fact_total']==17
def test_contracts():
 r=build_review();assert r['review_contract_passed']==r['review_contract_total']==18
def test_all_fresh_sources_are_de_novo_readback_mutants():
 r=build_review();assert len(r['fresh653_source_birth_summary'])==5;assert all(x['cumulative_readback_accounting']['mutated_births']==1 and x['source_birth_readback_delta']['mutated_births']==1 for x in r['fresh653_source_birth_summary'])
def test_nglk_and_semantic_shortcuts_rejected():
 r=build_review();assert r['architecture_options']['A_direct_nglk_coupling'].startswith('REJECT');assert r['architecture_options']['B_driven_source_filter'].startswith('REJECT')
def test_inherited_maturation_selected():
 r=build_review();assert r['architecture_options']['E_inherited_lineage_maturation_assay'].startswith('SELECT');assert r['next_component'].startswith('PREFLIGHT_');assert r['fresh_scientific_runs']==0
