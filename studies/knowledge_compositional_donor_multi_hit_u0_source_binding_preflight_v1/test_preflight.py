from studies.knowledge_compositional_donor_multi_hit_u0_source_binding_preflight_v1.preflight import build_preflight

V = build_preflight()

def test_all_facts(): assert V['source_fact_passed'] == V['source_fact_total'] == 21

def test_exact_136(): assert V['source_authority']['eligible_lineages'] == 136 and len(V['binding']['bindings']) == 136

def test_source_binding_exact(): assert V['binding']['structural_arrays_exact'] and V['binding']['source_structural_sha256'] == V['binding']['bound_structural_sha256']

def test_fresh_state_untouched(): assert V['binding']['nonstructural_snapshot_unchanged_from_fresh_runtime'] and V['binding']['learned_delta_arrays_zero'] and V['binding']['node_state_zero']

def test_identity_rebound_and_owner_valid(): assert V['binding']['current_world_identity_rebound'] and V['binding']['owner_validation_passed']

def test_unassisted_u0(): assert V['binding']['input_width'] == 86 and V['binding']['input_address_schema'] == 'legacy-flat-v1' and not V['binding']['NGLK_enabled'] and not V['binding']['GenomeOrganization_enabled']

def test_zero_task_run(): assert V['simulation_step_calls'] == 0 and V['fresh_scientific_runs'] == 0

def test_no_formal_freeze(): assert not V['formal_target_frozen'] and not V['formal_panel_size_selected'] and not V['training_horizon_selected'] and not V['formal_support_floor_selected']
