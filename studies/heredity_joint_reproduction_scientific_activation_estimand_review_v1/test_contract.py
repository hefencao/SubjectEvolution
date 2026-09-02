from __future__ import annotations
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('joint_activation_review', HERE / 'run_review.py')
M = importlib.util.module_from_spec(spec); assert spec and spec.loader; spec.loader.exec_module(M)

def test_review_is_zero_sim_and_parent_engineering_is_full_validated():
    r=M.build_review(); assert r['simulation_runs']==r['simulation_step_calls']==r['fresh_supply_runs']==r['runtime_changes']==0
    assert r['parent_engineering']['commit']==M.PARENT_ENGINEERING_COMMIT
    assert r['parent_engineering']['full_source_fingerprint']==M.PARENT_FULL_FINGERPRINT
    assert r['parent_engineering']['scientific_activation_in_parent'] is False

def test_frozen_409_prior_reconstructs_effective_joint_exposure_without_new_worlds():
    p=M.reconstruct_409_joint_effective_exposure_prior()
    assert p['source_count']==32 and p['effective_exposure_source_count']==30
    assert p['accepted_joint_event_count']==71
    assert p['first_effective_exposure_tick']=={'min':33,'median':144.5,'max':989}
    assert p['accepted_event_parent_contrast']['body_nonzero_events']==61
    assert p['accepted_event_parent_contrast']['subject_vm_structural_nonzero_events']==3

def test_first_effective_joint_event_is_pre_capacity_parent_cohort_landmark():
    b=M.build_blueprint(); c=b['common_prehistory_contract']; l=b['landmark_parent_cohort_contract']
    assert c['effective_exposure_definition'].startswith('prospective joint plan contains at least one accepted')
    assert c['pair_formed_but_no_joint_event_accepted_is_not_effective_exposure'] is True
    assert l['cohort_is_defined_at_tick_start_before_treatment'] is True
    assert l['do_not_filter_by_lineage_body_or_subject_vm_contrast'] is True

def test_branch_exactness_stops_at_transaction_boundary_not_physical_birth_parity():
    b=M.build_blueprint()['branch_contract']
    assert b['only_scientific_config_difference']=='entities.reproduction_transaction_schema'
    assert b['pre_resolver_snapshot_and_policy_intents_exact'] is True
    assert b['valid_reproduce_candidate_set_and_order_exact_before_transaction'] is True
    assert b['physical_birth_allocation_exact_between_arms_required'] is False
    assert b['acting_success_and_energy_cost_exact_between_arms_required'] is False

def test_primary_is_living_descendant_genetic_contribution_of_same_pre_treatment_parents():
    b=M.build_blueprint(); p=b['estimands']['primary_conditional_causal']; l=b['landmark_parent_cohort_contract']
    assert p['name']=='final_living_descendant_ancestry_mass_per_landmark_acting_parent'
    assert l['exclude_original_landmark_parent_entity_ids_from_final_descendant_mass'] is True
    assert p['does_not_isolate_recombination_from_capacity_cost_or_carrier'] is True
    assert b['ancestry_observer_contract']['legacy_lineage_id_used_for_primary'] is False

def test_budget_support_and_stop_rules_are_frozen_without_rescue():
    b=M.build_blueprint(); s=b['support_and_direction_contract']; v=b['validity_and_stop_contract']; budget=b['maximum_execution_budget']
    assert s['minimum_effective_exposure_sources']==8 and s['positive_source_fraction_required']==0.75
    assert s['positive_median_primary_delta_required'] is True and s['effect_size_floor'] is None
    assert budget['maximum_total_world_steps']==98368
    assert v['no_seed_replacement'] and v['no_window_extension'] and v['no_run_until_k']
    assert v['no_population_proposal_movement_mutation_radius_density_retuning'] is True

def test_review_only_admits_future_preregistration_and_keeps_selection_hold():
    r=M.build_review(); d=r['decision']
    assert d['classification']==M.CLASSIFICATION and d['preregistration_admitted'] is True
    assert d['scientific_activation_executed'] is False and d['selection_qualification'] is False and d['V7_authorized'] is False
    assert d['next_component']==M.NEXT
