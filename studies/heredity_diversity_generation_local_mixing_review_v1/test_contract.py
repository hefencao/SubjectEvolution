from __future__ import annotations

import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location('diversity_mixing_review', HERE / 'run_review.py')
assert SPEC and SPEC.loader
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


def test_zero_simulation_and_frozen_identity():
    r = M.build_review()
    assert r['simulation_runs'] == r['simulation_step_calls'] == r['fresh_sources_executed'] == r['result_root_writes'] == 0
    assert r['frozen_identity']['v0481_review_canonical_sha256'] == M.V0481_REVIEW_CANONICAL
    assert r['legacy_lineage_role'] == 'DESCRIPTIVE_ONLY_NOT_GENETIC_ANCESTRY_OR_MATING_ELIGIBILITY'


def test_global_standing_variation_is_present_but_owner_is_study_bootstrap():
    r = M.build_review()
    a = r['aggregate_diversity_and_mixing']
    v = r['variation_ownership']
    assert a['cross_lineage_body_diff_distribution_descriptive']['count'] == 9247
    assert a['cross_lineage_body_diff_distribution_descriptive']['median'] == 136.0
    assert a['cross_lineage_subject_vm_structural_diff_distribution_descriptive']['median'] == 172.0
    assert a['observed_subject_vm_structural_width'] == 608
    assert v['standing_variation_installed_after_simulation_initialization'] is True
    assert v['production_subject_vm_initialize_randomizes_topology'] is False
    assert all(not row['enabled'] for row in v['frozen_birth_evolution_config']['subject_vm'].values())


def test_observed_reciprocal_neighborhoods_are_contrast_starved_and_locally_assorted():
    r = M.build_review()
    a = r['aggregate_diversity_and_mixing']
    assert a['observed_body_diff_loci'] == [2, 2, 3, 3, 2, 2, 1, 3]
    assert a['observed_subject_vm_structural_diff'] == [0] * 8
    assert a['observed_parent_endpoint_cross_lineage_radius1_neighbors_total_descriptive'] == 0
    assert a['local_cross_lineage_living_pair_count_across_tick_start_checkpoints_descriptive'] == 12
    assert a['nearest_cross_lineage_cell_distance_min_by_observed_pair_descriptive'] == [2, 2, 4, 5, 6, 9, 5, 5]
    assert a['same_lineage_subject_vm_structural_diff_distribution_descriptive']['max'] == 0


def test_historical_dense_context_does_not_authorize_ecology_rescue():
    r = M.build_review()
    h = r['historical_opportunity_context']
    assert h['v0471_natural_canonical_pair_count'] == 2
    assert h['v0471_natural_same_lineage_edges_descriptive'] == 2
    assert h['v0471_dense_aux_canonical_pair_count'] == 16
    assert h['v0471_dense_aux_different_lineage_edges_descriptive'] == 13
    assert h['dense_auxiliary_is_qualification_owner'] is False


def test_next_action_is_fresh_unchanged_baseline_contrast_supply_preregistration_only():
    r = M.build_review()
    d = r['decision']
    assert d['classification'] == 'GLOBAL_STANDING_HERITABLE_DIVERSITY_PRESENT_OBSERVED_RECIPROCAL_NEIGHBORHOODS_CONTRAST_STARVED_ACCEPTED_MIXING_SUPPLY_UNRESOLVED'
    assert d['next_component'] == 'PREREGISTER_FRESH_LOCAL_RECIPROCAL_HERITABLE_CONTRAST_SUPPLY_AUDIT'
    assert d['next_protocol_must_preserve_runtime_and_ecology'] is True
    assert d['legacy_lineage_next_role'] == 'DESCRIPTIVE_SIDECAR_ONLY'
    assert d['posthoc_adequacy_threshold'] is False
    assert d['fitness_effect_test_next'] is False
    for key in (
        'increase_mutation_now', 'increase_pairing_radius_now', 'increase_population_density_now',
        'global_or_passive_donor_now', 'mate_preference_now', 'active_mate_search_now',
        'dispersal_change_now', 'latent_ownership_now', 'rerun_406_panel',
        'selection_qualification', 'V7_authorized',
    ):
        assert d[key] is False
