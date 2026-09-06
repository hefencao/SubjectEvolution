from studies.knowledge_epistemic_readback_natural_runtime_request_attribution_panel_v1_assessment.assessor import build_assessment
def test_validity():
 r=build_assessment();assert r['validity_passed']==r['validity_total']==12
def test_contracts():
 r=build_assessment();assert r['assessment_contract_passed']==r['assessment_contract_total']==13
def test_birth_normalized_source_exposure():
 r=build_assessment();assert r['panel_source_exposure']['P1']['first_source_events']==2 and r['panel_source_exposure']['P1']['ordinary_births_at_risk']==434;assert r['panel_source_exposure']['P2']['first_source_events']==3 and r['panel_source_exposure']['P2']['ordinary_births_at_risk']==449
def test_functional_zero_is_upstream_of_threshold():
 r=build_assessment();assert r['complete_source_count']==5;assert r['host_nonzero_state_count']==0;assert r['quantized_query_nonzero_count']==0;assert r['threshold_requested_count']==0;assert r['functional_category_counts']['NO_ACTUAL_GRAPH_DRIVE_IN_FIXED_FUNCTIONAL_WINDOW']==4;assert r['functional_category_counts']['ACTUAL_GRAPH_ACTIVITY_PRESENT_BUT_READBACK_HOST_UNENGAGED']==1
def test_nglk_boundary_and_next_review():
 r=build_assessment();assert r['assessment_contracts']['do_not_automatically_attach_readback_owner_to_nglk'];assert r['next_component'].startswith('REVIEW_');assert r['fresh_scientific_runs']==0
