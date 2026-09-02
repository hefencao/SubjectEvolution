from __future__ import annotations

import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("activation_review", HERE / "run_review.py")
assert SPEC is not None and SPEC.loader is not None
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def test_review_is_zero_simulation_and_source_bound() -> None:
    review = MODULE.build_review()
    assert review["simulation_runs"] == 0
    assert review["simulation_step_calls"] == 0
    assert review["fresh_supply_runs"] == 0
    assert review["runtime_changes"] == 0
    assert review["parent_engineering_full_fingerprint"].startswith("7c8c1da8")
    assert review["frozen_opportunity_facts"]["classification"] == "PRIMARY_NONZERO_LOCAL_RECIPROCAL_OPPORTUNITY"
    assert review["frozen_opportunity_facts"]["adequacy_threshold_defined"] is False


def test_common_prehistory_landmark_is_primary_and_posthoc_exposure_selection_is_rejected() -> None:
    review = MODULE.build_review()
    decisions = {row["id"]: row["decision"] for row in review["candidate_designs"]}
    assert decisions["common-disabled-prehistory-first-prospective-pair-checkpoint-branch"] == "ADMIT_PREREGISTRATION"
    assert decisions["posthoc-enabled-exposed-seeds-only"] == "REJECT"
    assert decisions["adaptive-run-until-k-exposures-or-replace-unexposed-seeds"] == "REJECT"
    assert decisions["all-seed-endpoint-itt-only"] == "ADMIT_SECONDARY_NOT_PRIMARY"


def test_blueprint_freezes_budget_without_run_until_positive_rescue() -> None:
    b = MODULE.build_blueprint()
    assert b["source_panel"]["fresh_seed_pair_count"] == 32
    assert b["common_prehistory_contract"]["exposure_window_steps"] == 1024
    assert b["branch_contract"]["post_landmark_followup_steps_excluding_landmark"] == 1024
    assert b["source_panel"]["replacement_after_no_exposure"] is False
    assert b["source_panel"]["adaptive_extension"] is False
    assert b["source_panel"]["run_until_k_exposures"] is False
    assert b["maximum_execution_budget"]["maximum_total_world_steps"] == 98368


def test_primary_fitness_is_living_genetic_ancestry_not_legacy_lineage_or_raw_births() -> None:
    b = MODULE.build_blueprint()
    p = b["estimands"]["primary_conditional_causal"]
    assert p["name"] == "final_living_genetic_ancestry_mass_per_landmark_founder"
    assert p["delta"] == "enabled - disabled"
    assert p["designer_reward"] is False
    assert p["semantic_success_label"] is False
    a = b["ancestry_observer_contract"]
    assert a["legacy_lineage_id_used"] is False
    assert a["same_materializer_used_both_arms"] is True
    assert a["single_parent_rule"] == "child_credit = parent_credit"
    assert a["two_parent_rule"] == "child_credit = 0.5 * parent_a_credit + 0.5 * parent_b_credit"


def test_support_shortage_is_distinct_from_nonpositive_effect_direction() -> None:
    b = MODULE.build_blueprint()
    c = b["support_and_direction_contract"]
    assert c["minimum_common_exposure_sources"] == 8
    assert c["direction_evaluated_only_if_support_floor_met"] is True
    assert c["positive_source_fraction_required"] == 0.75
    assert c["positive_median_primary_delta_required"] is True
    assert c["effect_size_floor"] is None
    assert b["example_required_positive_counts"] == {"8": 6, "12": 9, "16": 12, "24": 18, "32": 24}


def test_scientific_activation_and_selection_remain_unqualified_in_review() -> None:
    review = MODULE.build_review()
    b = review["preregistration_blueprint"]
    assert review["scientific_runtime_activation_authorized_in_review"] is False
    assert review["selection_qualification"] is False
    assert review["V7_authorized"] is False
    assert b["validity_and_stop_contract"]["no_radius_density_world_retuning"] is True
    assert b["validity_and_stop_contract"]["no_passive_global_semantic_mate_rescue"] is True
    assert b["validity_and_stop_contract"]["auxiliary_dense_context_can_rescue"] is False
