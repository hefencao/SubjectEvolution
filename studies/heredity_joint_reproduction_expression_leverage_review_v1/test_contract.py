from __future__ import annotations

import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("review_module", HERE / "run_review.py")
module = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(module)


def test_zero_simulation_and_frozen_formal_identity() -> None:
    review = module.build_review()
    assert review["simulation_runs"] == 0
    assert review["simulation_step_calls"] == 0
    assert review["fresh_sources_executed"] == 0
    assert review["result_root_writes"] == 0
    assert review["formal_reassessment_performed"] is False
    frozen = review["frozen_identity"]
    assert frozen["formal_classification_preserved"] == module.EXPECTED["formal_classification"]
    assert frozen["manifest_seed_result_count"] == 32


def test_participant_gain_is_not_physical_descendant_throughput() -> None:
    review = module.build_review()
    funnel = review["event_expression_funnel"]
    assert funnel["effective_exposure_source_count"] == 26
    assert funnel["participant_delta_sum"] == funnel["physical_birth_delta_sum"] + funnel["two_parent_birth_delta_sum"]
    assert funnel["participant_identity_holds_per_source"] is True
    assert funnel["participant_delta_sum"] == 68
    assert funnel["physical_birth_delta_sum"] == -2
    assert funnel["two_parent_birth_delta_sum"] == 70


def test_ancestry_weighted_birth_mass_is_closer_to_final_than_event_counts() -> None:
    review = module.build_review()
    leverage = review["ancestry_credit_leverage"]
    assert leverage["weighted_descendant_birth_mass_primary_exact_source_count"] == 21
    assert leverage["weighted_descendant_birth_mass_primary_sign_agreement_source_count"] == 23
    assert leverage["weighted_descendant_birth_mass_primary_descriptive_pearson_r"] > 0.9
    assert abs(leverage["physical_birth_primary_descriptive_pearson_r"]) < 0.2
    assert abs(leverage["participant_primary_descriptive_pearson_r"]) < 0.2
    assert abs(leverage["two_parent_birth_primary_descriptive_pearson_r"]) < 0.2


def test_no_common_late_sign_reversal_story() -> None:
    review = module.build_review()
    temporal = review["temporal_leverage"]
    assert temporal["direct_positive_to_negative_or_negative_to_positive_reversal_source_count"] == 0
    assert temporal["direct_reversal_seeds"] == []


def test_actual_landmark_parents_are_heritable_contrast_starved() -> None:
    review = module.build_review()
    contrast = review["landmark_parent_heritable_contrast"]
    assert contrast["source_count"] == 26
    assert contrast["same_legacy_lineage_descriptive_source_count"] == 26
    assert contrast["legacy_lineage_used_as_selector"] is False
    assert contrast["body_genome_width"] == [136]
    assert contrast["body_differing_locus_min"] == 0
    assert contrast["body_differing_locus_median"] == 1.0
    assert contrast["body_differing_locus_max"] == 7
    assert contrast["body_differing_locus_total_across_pairs"] == 45
    assert contrast["body_policy_strategy_difference_count"] == 44
    assert contrast["body_morphology_difference_count"] == 1
    assert contrast["body_other_difference_count"] == 0
    assert contrast["body_policy_strategy_fraction_of_differences"] > 0.97
    assert contrast["subject_vm_structural_width"] == [608]
    assert contrast["subject_vm_structural_difference_zero_all_sources"] is True


def test_review_routes_to_semantics_not_result_first_rescue() -> None:
    review = module.build_review()
    explanations = review["explanation_comparison"]
    assert explanations["actual_joint_event_heritable_contrast_access"]["status"] == "PRIMARY_SUPPORTED_BOTTLENECK"
    assert explanations["lineage_or_genotype_distance_mate_oracle"]["status"] == "REJECT_AS_RESULT_FIRST_SELECTOR"
    assert explanations["cost_fertility_capacity_population_horizon_or_effect_gate_retuning"]["status"] == "HOLD_FORBIDDEN_RESCUE"
    decision = review["decision"]
    assert decision["classification"] == module.CLASSIFICATION
    assert decision["next_component"] == module.NEXT
    assert decision["new_mechanism_admitted"] is False
    assert decision["runtime_change_authorized"] is False
    assert decision["new_scientific_execution_authorized"] is False
    assert decision["selection_qualification"] is False
    assert decision["V7_authorized"] is False
