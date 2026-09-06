from studies.knowledge_epistemic_readback_source_conditioned_descendant_opportunity_panel_v1_raw_closeout.closeout import build_closeout

def test_raw_integrity_facts_all_pass():
 r=build_closeout();assert r['source_fact_passed']==r['source_fact_total']==16
def test_closeout_contracts_all_pass():
 r=build_closeout();assert r['closeout_contract_passed']==r['closeout_contract_total']==8
def test_all_frozen_worlds_have_sources():
 r=build_closeout();assert r['aggregate_source_available_count_raw']==64
def test_raw_descendant_counts_recorded_without_assessment():
 r=build_closeout();assert r['panel_raw']['P1']['direct_descendant_any_count_raw']==0;assert r['panel_raw']['P2']['direct_descendant_any_count_raw']==0;assert not r['scientific_assessment_performed']
def test_654_consumed_and_assessment_next():
 r=build_closeout();assert r['fresh_identity_consumed'];assert r['next_component'].startswith('ASSESS_')
