from studies.knowledge_compositional_donor_formal_d_contract_review_v1.review import build_review

V = build_review()
C = V['selected_contract']

def test_facts(): assert V['source_fact_passed'] == V['source_fact_total'] == 26

def test_full_paired_denominator(): assert C['source_count'] == 136 and C['task_design']['E_task_units'] == 136 and C['task_design']['F_task_units'] == 136

def test_h128(): assert C['training']['H_ticks'] == 128 and C['training']['no_horizon_extension']

def test_balanced_hidden_roles(): assert set(C['hidden_assignment']['E_hidden_X_counts'].values()) == {34} and set(C['hidden_assignment']['F_hidden_Y_counts'].values()) == {34} and set(C['hidden_assignment']['F_fixed_raw_coordinate_counts'].values()) == {34}

def test_no_D0R_drop(): assert C['typing']['D0R_source_retained'] and C['typing']['no_numeric_source_inclusion_support_floor']

def test_independent_tasks_same_baseline(): assert C['task_design']['E_F_dynamic_and_learned_state_independent'] and C['task_design']['body_genotype_and_initial_physiology_paired_across_E_F']

def test_fixed_budget(): assert C['formal_execution_budget']['authoritative_training_step_calls'] == 34816 and C['formal_execution_budget']['readout_clone_step_calls'] == 2856 and C['formal_execution_budget']['total_step_calls'] == 37672

def test_no_fresh_yet(): assert V['fresh_scientific_runs'] == 0 and not V['formal_target_frozen']
