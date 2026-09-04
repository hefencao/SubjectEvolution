from review import build_review
R=build_review()
def test_budget_is_inherited_not_tuned():
 assert R['budget_authority']['source_count']==32 and R['budget_authority']['world_steps_per_source']==1024 and R['budget_authority']['maximum_total_world_steps']==32768
 assert R['budget_authority']['selected_from_v586_mechanical_rank'] is False and R['budget_authority']['window_extension_authorized'] is False
def test_primary_reuses_fresh422_rule_without_threshold():
 p=R['primary'];assert p['pass_fail_threshold'] is None and p['historical422_not_causal_control'];assert 'Lower support is the scarcer breadth dimension' in p['rule']
def test_world_profile_keeps_standing_and_ecological_roles_separate():
 w=R['world_profile'];assert w['standing_owner_probability']==0.75 and w['ecological_owner_probability']==0.01 and w['standing_role']=='outcome-free entry only';assert w['topology_physical_cost_enabled']
def test_basis_invariant_sidecar_is_prospective_and_nongating():
 s=R['basis_invariant_sidecar'];assert s['carrier_shape']==[4,192] and s['maximum_panel_endpoints']==768 and s['pass_fail_threshold'] is None and s['cannot_redefine_primary'];assert s['mechanical_v586_rank_counts_ignored_for_budget']
def test_raw_assessment_separation_and_single_use():
 e=R['execution_governance'];assert e['raw_assessment_separate'] and e['raw_must_not_compute_basis_rank'] and e['independent_assessor_single_use'] and e['runner_single_use'];assert not e['run_until_positive']
def test_no_fresh_identity_selected_yet():
 assert R['fresh_scientific_runs']==0 and R['future_fresh_family_selected'] is False and R['decision']['fresh_preregistration_authorized_after_review_canonical']
