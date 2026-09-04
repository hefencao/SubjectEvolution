from review import build_review
V=build_review();D=V['decision_analysis']
def test_corrected_audit_is_not_authorized():assert D['dedicated_fresh_audit_authorized'] is False
def test_decision_is_same_for_positive_or_zero():assert D['next_action_same_across_dedicated_outcomes'] is True and D['dedicated_fresh_audit_changes_architecture_decision'] is False
def test_world_diagnostic_subsumes_relevant_transfer_observation():assert V['next_world_diagnostic']['can_include_full_token_transfer_sidecar'] is True and D['fold_basis_invariant_transfer_sidecar_into_next_world_diagnostic'] is True
def test_posthoc_not_promoted_to_formal():assert V['current_evidence']['formal_literal_diagonal_negative_preserved'] is True and V['current_evidence']['fresh425_full24_posthoc_source_support']==19
def test_world_execution_not_yet_authorized():assert D['world_diagnostic_design_authorized'] is True and D['world_execution_authorized'] is False
def test_selection_holds():assert D['selection_qualification'] is False and D['V7_authorized'] is False
