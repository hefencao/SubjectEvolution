from studies.knowledge_compositional_donor_source_health_f_paired_swap_result_review_v1.review import build_review
V=build_review()

def test_facts(): assert V['source_fact_passed']==V['source_fact_total']==18
def test_route(): assert V['selected_route']=='BOUNDED_NONFRESH_END_TO_END_TRAINING_SMOKE'
def test_direct_formal_rejected(): assert V['route_review']['DIRECT_FORMAL_D_PREREGISTRATION']['decision']=='REJECT_NOW'
def test_v0304_not_u0_authority(): assert V['source_facts']['v0304_cannot_be_U0_source_authority']
def test_readout_tuning_stops(): assert V['route_review']['MORE_READOUT_CARDINALITY_TUNING']['decision']=='REJECT'
def test_smoke_keeps_u0(): assert V['next_contract']['unassisted_U0_empty_graph_birth_topology_p_0_01']
def test_smoke_cannot_force_answers(): assert V['next_contract']['no_forced_Action_candidate_reference_or_correct_answer']
def test_no_fresh(): assert V['fresh_scientific_runs']==0 and not V['formal_target_frozen']
