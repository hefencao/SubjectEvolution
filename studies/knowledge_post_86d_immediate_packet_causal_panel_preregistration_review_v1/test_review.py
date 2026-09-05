from studies.knowledge_post_86d_immediate_packet_causal_panel_preregistration_review_v1.review import CLASSIFICATION,NEXT,build_review

def test_review_freezes_sufficient_fresh_pool_without_execution():
 r=build_review();assert r['simulation_runs']==r['simulation_step_calls']==r['fresh_scientific_runs']==0;assert r['classification']==CLASSIFICATION;assert r['next_p0']==NEXT;assert r['contract_passed']==r['contract_total']==15;assert all(r['contracts'].values())

def test_panel_is_32_unique_structure_only_receivers():
 r=build_review();s=r['supply'];sel=s['selected_presence']+s['selected_token'];assert len(s['selected_presence'])==len(s['selected_token'])==16;assert len({(x['seed'],x['source_index']) for x in sel})==32;assert all(x['port']==86 for x in s['selected_presence']);assert all(87<=x['port']<=110 for x in s['selected_token'])

def test_no_rescue_and_diagnostic_classification_are_frozen():
 p=build_review()['panel_contract'];assert p['classification']['ROBUST'].startswith('presence support >=12/16');assert 'no seed replacement' in p['no_rescue'];assert 'no source-pool extension' in p['no_rescue'];assert 'no threshold change after outcome' in p['no_rescue'];assert p['action_support'].startswith('report')
