from review import build_review
R=build_review()
def test_zero_science(): assert R['simulation_runs']==R['simulation_step_calls']==R['fresh_scientific_runs']==0
def test_budget(): assert R['panel_geometry']['standing_births_total']==2304 and R['panel_geometry']['ecological_births_total']==1676 and R['panel_geometry']['total_mutation_births']==3980 and R['panel_geometry']['endpoint_count']==768
def test_roles(): assert R['profile']['standing_role']=='outcome-free source-health/entry only' and R['profile']['ecological_role']=='ordinary continuation only'
def test_primary_no_positive_floor(): assert R['assessment_contract']['minimum_positive_required']==0 and R['assessment_contract']['primary_estimand'].startswith('source support')
def test_raw_assessment_separate(): assert not R['raw_contract']['functional_matrix_computed_in_raw'] and R['assessment_contract']['single_use_independent']
def test_no_cross_family_causal_claim(): assert not R['interpretation']['fresh424_ecological_only_used_as_causal_control'] and R['interpretation']['positive_result_does_not_identify_standing_causal_effect']
def test_next(): assert R['decision']['next_p0']=='PREREGISTER_GENERIC_SUBJECT_VM_STANDING_ECOLOGICAL_INPUT_TO_TRACE_CAUSAL_TRANSFER_AUDIT'
