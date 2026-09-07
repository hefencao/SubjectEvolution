from studies.knowledge_compositional_donor_source_timing_review_v1.review import build_review
V=build_review()
def test_facts(): assert V['source_fact_passed']==V['source_fact_total']==19
def test_select_multi_hit(): assert V['selected_route']=='FROZEN_GENERIC_MULTI_HIT_U0_EXPOSURE_STRATUM'
def test_136_all_retained(): assert V['selected_contract']['eligible_lineages']==136 and V['selected_contract']['all_eligible_lineages_retained']
def test_no_task_screen(): assert V['selected_contract']['no_candidate_action_target_argument_or_D_outcome_screen']
def test_first_birth_not_claimed(): assert V['selected_contract']['does_not_claim_first_birth_or_natural_prevalence']
def test_assisted_rejected(): assert V['route_review']['ASSISTED_FIXED_OR_RANDOM_GRAPH_DONORS']['decision']=='REJECT'
def test_no_formal_size_yet(): assert V['selected_contract']['formal_panel_size_not_selected'] and V['selected_contract']['H_not_selected']
def test_no_fresh(): assert V['fresh_scientific_runs']==0 and not V['formal_target_frozen']
