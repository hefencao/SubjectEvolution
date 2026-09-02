from __future__ import annotations
import importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
SPEC=importlib.util.spec_from_file_location('review',HERE/'run_review.py'); assert SPEC and SPEC.loader
M=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(M)

def test_zero_simulation_and_frozen_result_identity():
    r=M.build_review()
    assert r['simulation_runs']==r['simulation_step_calls']==r['fresh_sources_executed']==r['result_root_writes']==0
    assert r['frozen_result_facts']['common_exposure_source_count']==8
    assert r['frozen_result_facts']['positive_primary_delta_source_count']==0

def test_treatment_expression_is_directly_contrast_starved():
    r=M.build_review(); a=r['aggregate_treatment_expression']
    assert a['body_parent_diff_loci_total']==18
    assert a['body_parent_diff_loci_per_pair_min']==1 and a['body_parent_diff_loci_per_pair_max']==3
    assert a['all_body_parent_differences_strategy_only'] is True
    assert a['reproduction_capacity_functional_physiology_parent_diff_count']==0
    assert a['body_recombinant_changed_loci_across_16_children_min']==15
    assert a['body_recombinant_changed_loci_across_16_children_max']==21
    assert a['subject_vm_parent_structural_diff_total']==0
    assert a['subject_vm_child_structural_diff_nonzero_assignment_count']==0

def test_legacy_lineage_is_descriptive_not_ancestry_substitute():
    r=M.build_review(); a=r['aggregate_treatment_expression']
    assert a['same_legacy_lineage_descriptive_count']==8
    assert 'genetic ancestry' not in r['explanation_comparison'][-1]['reason'].lower()

def test_descendant_leverage_is_not_mistaken_for_zero_opportunity():
    r=M.build_review(); d=r['aggregate_descendant_leverage']
    assert d['sources_with_founder_attributed_post_landmark_birth_mass']==3
    assert d['sources_with_nonzero_secondary_mediation_delta']==0
    assert d['positive_primary_delta_sources']==0 and d['zero_primary_delta_sources']==7 and d['negative_primary_delta_sources']==1
    assert d['exposure_tick_median']==81.0

def test_next_action_reviews_diversity_and_mixing_without_result_first_rescue():
    r=M.build_review(); d=r['decision']
    assert d['classification']=='LOCAL_RECIPROCAL_HERITABLE_TREATMENT_CONTRAST_STARVED_DESCENDANT_LEVERAGE_UNRESOLVED'
    assert d['next_component']=='REVIEW_HERITABLE_DIVERSITY_GENERATION_AND_LOCAL_MIXING_SOURCE_FIRST'
    assert d['rerun_406_panel'] is False
    assert d['increase_pairing_radius_now'] is d['increase_population_density_now'] is d['global_or_passive_donor_now'] is False
    assert d['increase_mutation_rate_now'] is d['mate_preference_now'] is False
    assert d['selection_qualification'] is d['V7_authorized'] is False
