from studies.knowledge_compositional_donor_source_health_end_to_end_training_smoke_v1.smoke import build_smoke
V=build_smoke()

def test_smoke_completes_or_typed_halts(): assert V['status'].startswith('END_TO_END_') or V['status'].startswith('HALT_')
def test_development_identity_is_fixed(): assert V['development_seed']==830001 and V['birth_search_ticks']==128
def test_no_assistance_if_complete():
    if V['status'].startswith('END_TO_END_'):
        assert V['donor_selected_by_candidate_or_result'] is False
        assert V['forced_action_candidate_reference'] is False
        assert V['randomized_or_fixed_graph_scaffold'] is False
def test_two_birth_order_donors_if_complete():
    if V['status'].startswith('END_TO_END_'):
        assert V['assignment']['E_donor']==V['births'][0]['entity_id']
        assert V['assignment']['F_donor']==V['births'][1]['entity_id']
def test_both_tasks_are_typed_if_complete():
    if V['status'].startswith('END_TO_END_'): assert set(V['classifications'])=={'E','F'}
def test_preworld_token_capture_if_complete():
    if V['status'].startswith('END_TO_END_'):
        assert all(a['token_capture']['captured_before_world_settlement'] for x in ('E','F') for a in V['posttraining_readout'][x])
def test_no_fresh_or_shared_runtime(): assert V['fresh_scientific_runs']==0 and V['formal_target_frozen'] is False and V['shared_runtime_change'] is False
