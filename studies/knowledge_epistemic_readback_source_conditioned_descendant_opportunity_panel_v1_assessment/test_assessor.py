from studies.knowledge_epistemic_readback_source_conditioned_descendant_opportunity_panel_v1_assessment.assessor import build_assessment

def test_contracts_all_pass():
 r=build_assessment();assert r['assessment_contract_passed']==r['assessment_contract_total']==16
def test_primary_is_zero_with_tight_upper_bound():
 r=build_assessment();a=r['aggregate'];assert a['source_available_count']==64 and a['direct_descendant_any_count']==0;assert 0.05<a['conditional_direct_descendant_wilson95'][1]<0.06
def test_both_panels_are_zero():
 r=build_assessment();assert all(v['direct_descendant_any_count']==0 and v['source_available_count']==32 for v in r['panel_assessment'].values())
def test_generic_generation_depth_is_sparse():
 r=build_assessment();assert r['aggregate']['birth_generation_counts']=={'1':931,'2':3};assert r['aggregate']['post_source_ordinary_birth_count']==870
def test_secondary_omission_is_explicit_and_no_readback_claim():
 r=build_assessment();assert r['apparatus_limitation']['target_secondary_source_endpoint_survival_was_not_serialized'];assert not r['runtime_request_qualification'] and not r['knowledge_utility_qualification']
