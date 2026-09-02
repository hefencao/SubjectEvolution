from __future__ import annotations

import hashlib
import json
from math import ceil
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent

PARENT_ENGINEERING_COMMIT = "83c5fcac80069a5b2181db7131630ba96b20f2b8"
PARENT_ENGINEERING_FULL_FINGERPRINT = "7c8c1da8a37d70c4d2c168d991e3c5cd688103a7f289a13f2b39d7aa30782367"
OPPORTUNITY_RESULT = ROOT / "studies/heredity_local_reciprocal_reproduction_opportunity_v1/result_summary.json"
EXPECTED_OPPORTUNITY_FILE_SHA256 = "f5c14cb30692dcbfc64498fc8b2a2fb58b82beb19505303026fa2ac1a1e87b3e"
EXPECTED_OPPORTUNITY_CANONICAL_SHA256 = "4b3c9a96cfe272e4176c4ef926919ef32b00bba9724dec105b4ef80f8422e8b5"

SOURCE_SHA256 = {
    "configs/mvp_small.json": "89bba7e45ab9d33390aa5e38f795282b2fcce60ec06c7d3b157b10b606e236a0",
    "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py": "ee9843e8b19ab3e0a28a9e82edc5cb68b8e5a409f0d0310496b0ce3c39fe4b20",
    "src/se/cfg.py": "0b05161cf177033bc3da2a37892d593df3a09542148ba042fa39433c9ff472c1",
    "src/se/config_identity.py": "9bec4392f4c1241dbd268845accbcf48552bf51f5b09825a334e6d973c083906",
    "src/se/runtime/reproduction_pairing.py": "39cba65a0be1998979b74062b765be8f89ee52695d77363c365e73f255f538b0",
    "src/se/runtime/birth_runtime.py": "759f9a4db252745dcbd7a7ee029ca6aaaf25ed6d935a55bfd1bfc978cad01954",
    "src/se/runtime/birth_ancestry.py": "1eba5ed8c287f292c23cb2184247176da4c791bfc4624063cdcb51f644ef9103",
    "src/se/runtime/sim.py": "acf3247a23cbf5eb3527de2e50174eaa5c5313ebb16f18cf15c848c0c66da5a7",
    "src/se/evolution/progress.py": "4ffb8525bd31b937a6e7d564aaea4057eddb92bba1e6e79370d3fff0dbd734e9",
    "studies/heredity_local_reciprocal_reproduction_opportunity_v1/contract.py": "8326f9ab9930053acd9e59ae9c4c9717da59d9e6043b99b2b67f53128dc166d7",
    "src/se/experiments/catalytic_feedback_network_incubation_f1_selection_replication.py": "abd9166045810aac00f817d35d0a113d39ee04a7839bfe054ddc84a84e5cc1ef",
    "src/se/experiments/subject_vm_f1_local_capacity_lineage_sorting_formal_sg49.py": "e800c432203a39cc360ccbda36e4861168722a3c0720a0cf8b12191d9129bad7",
}

SOURCE_TOKENS = {
    "src/se/runtime/reproduction_pairing.py": (
        "if schema == REPRODUCTION_GENETIC_EXCHANGE_DISABLED_SCHEMA:",
        "return requests",
        "if not pairs:",
        "canonical_genetic_parentage_plan(",
    ),
    "src/se/runtime/birth_ancestry.py": (
        "def materialize_birth_ancestry_events(",
        "parent_count = np.ones(count, dtype=np.uint8)",
        "parent_count[recombinant_rows] = np.uint8(2)",
    ),
    "src/se/evolution/progress.py": (
        '"cumulative_births_per_initial"',
        '"alive"',
        "lineage_ids: np.ndarray",
    ),
    "src/se/config_identity.py": (
        'reproduction_genetic_exchange_schema',
        'entities.get("reproduction_genetic_exchange_schema", "disabled") == "disabled"',
    ),
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()


def source_audit() -> dict[str, Any]:
    rows: dict[str, Any] = {}
    for relative, expected in SOURCE_SHA256.items():
        path = ROOT / relative
        actual = sha256_file(path)
        if actual != expected:
            raise AssertionError(f"source identity drifted: {relative}: {actual} != {expected}")
        tokens = SOURCE_TOKENS.get(relative, ())
        text = path.read_text(encoding="utf-8") if tokens else ""
        missing = [token for token in tokens if token not in text]
        if missing:
            raise AssertionError(f"source tokens drifted: {relative}: {missing}")
        rows[relative] = {
            "sha256": actual,
            "required_token_count": len(tokens),
            "missing_tokens": missing,
        }
    return rows


def opportunity_facts() -> dict[str, Any]:
    if sha256_file(OPPORTUNITY_RESULT) != EXPECTED_OPPORTUNITY_FILE_SHA256:
        raise AssertionError("frozen opportunity result file drifted")
    payload = json.loads(OPPORTUNITY_RESULT.read_text(encoding="utf-8"))
    stored = payload.pop("summary_sha256")
    if stored != EXPECTED_OPPORTUNITY_CANONICAL_SHA256 or canonical_sha256(payload) != stored:
        raise AssertionError("frozen opportunity result canonical identity drifted")
    primary = payload["contexts"]["natural-subjectvm-inheritance-baseline"]
    return {
        "classification": payload["primary_classification"],
        "accepted_actor_ticks": int(primary["accepted_reproduction_actor_ticks"]),
        "pairable_actor_ticks": int(primary["pairable_accepted_actor_ticks"]),
        "canonical_pairs": int(primary["canonical_one_to_one_pair_count"]),
        "positive_seed_count": int(primary["seeds_with_at_least_one_pair"]),
        "seed_count": 8,
        "pair_ticks": int(primary["ticks_with_at_least_one_canonical_pair"]),
        "total_ticks": 2048,
        "file_sha256": EXPECTED_OPPORTUNITY_FILE_SHA256,
        "canonical_sha256": EXPECTED_OPPORTUNITY_CANONICAL_SHA256,
        "adequacy_threshold_defined": False,
    }


def build_blueprint() -> dict[str, Any]:
    blueprint: dict[str, Any] = {
        "schema": "subjectevolution-local-reciprocal-pairing-activation-prereg-blueprint-v1",
        "evidence_class": "PREREGISTRATION_BLUEPRINT_NOT_EXECUTABLE_TARGET",
        "parent_engineering_commit": PARENT_ENGINEERING_COMMIT,
        "runtime_version": "0.276.0",
        "baseline_context": {
            "config": "configs/mvp_small.json",
            "world_override": {"initial_entities": 24, "max_entities": 64},
            "grid": [64, 64],
            "periodic": True,
            "subject_vm_source": "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py",
            "thought_event_capacity_per_subject": 64,
            "thought_event_retention_ticks": 48,
            "environment_or_density_retuning": False,
        },
        "source_panel": {
            "fresh_seed_pair_count": 32,
            "exact_seed_values_frozen_in_next_preregistration": True,
            "seed_derivation_must_be_outcome_independent": True,
            "seed_freshness_audit_required": True,
            "development_or_prior_formal_seed_overlap_allowed": False,
            "replacement_after_no_exposure": False,
            "adaptive_extension": False,
            "run_until_k_exposures": False,
        },
        "common_prehistory_contract": {
            "canonical_schema": "disabled",
            "observer_only_pairing_schema": "local-reciprocal-accepted-reproduce-hash-greedy-v1",
            "exposure_window_steps": 1024,
            "one_shared_disabled_prehistory_per_seed": True,
            "observer_returns_original_birth_request_plan": True,
            "prospective_opportunity_uses_exact_production_pairing_transform": True,
            "tick_start_checkpoint_saved_before_scout_step": True,
            "no_pair_scout_step_becomes_next_common_state": True,
            "first_pair_scout_step_discarded_before_branching": True,
            "first_pair_branch_source_is_exact_tick_start_checkpoint": True,
            "no_exposure_by_window_is_structural_zero_treatment": True,
        },
        "branch_contract": {
            "arms": ["pairing-disabled", "local-reciprocal-pairing-enabled"],
            "only_config_difference": "entities.reproduction_genetic_exchange_schema",
            "enabled_schema": "local-reciprocal-accepted-reproduce-hash-greedy-v1",
            "landmark_step_reexecuted_in_both_arms": True,
            "post_landmark_followup_steps_excluding_landmark": 1024,
            "physical_birth_allocation_exact_after_stripping_genetic_parentage": True,
            "same_source_rows_parents_slots_offspring_ids_capacity_provenance": True,
            "observer_only_instrumentation_may_not_write_runtime": True,
            "worker_count_scientific_identity": False,
        },
        "landmark_cohort_contract": {
            "cohort_members": "all newborn request rows receiving two-parent override on the first prospective exposure tick",
            "disabled_arm_members": "newborns at the same request rows / offspring entity identities",
            "minimum_founder_count": 2,
            "all_landmark_founders_credit": 1.0,
            "all_other_entities_credit_at_landmark": 0.0,
            "normalize_by_landmark_founder_count": True,
            "do_not_select_one_pair_if_multiple_pairs_occur_same_tick": True,
        },
        "ancestry_observer_contract": {
            "runtime_history_owner_added": False,
            "materializer": "se.runtime.birth_ancestry.materialize_birth_ancestry_events",
            "same_materializer_used_both_arms": True,
            "legacy_lineage_id_used": False,
            "single_parent_rule": "child_credit = parent_credit",
            "two_parent_rule": "child_credit = 0.5 * parent_a_credit + 0.5 * parent_b_credit",
            "credit_range": [0.0, 1.0],
            "credit_map_is_study_local": True,
            "parent_credit_retained_after_parent_death_for_audit_only": True,
        },
        "estimands": {
            "primary_conditional_causal": {
                "name": "final_living_genetic_ancestry_mass_per_landmark_founder",
                "delta": "enabled - disabled",
                "endpoint": "after 1024 additional post-landmark steps",
                "definition": "sum study-local landmark ancestry credit over alive entities, divided by landmark founder count",
                "designer_reward": False,
                "semantic_success_label": False,
            },
            "secondary_mediation": {
                "name": "post_landmark_cumulative_ancestry_weighted_birth_mass_per_founder",
                "delta": "enabled - disabled",
                "landmark_births_included": False,
            },
            "secondary_all_seed_itt": {
                "fields": ["cumulative_births_per_initial", "final_alive"],
                "unexposed_source_delta": 0.0,
                "qualification_gate": False,
            },
            "descriptive": [
                "first_opportunity_tick",
                "landmark_founder_count",
                "subsequent_two_parent_birth_count",
                "ancestry_mass_at_post_landmark_steps_256_512_1024",
                "ordinary_births_and_deaths",
            ],
        },
        "support_and_direction_contract": {
            "minimum_common_exposure_sources": 8,
            "insufficient_support_status": "INSUFFICIENT_COMMON_EXPOSURE_SUPPORT_NO_EFFECT_SIGN_CLAIM",
            "direction_evaluated_only_if_support_floor_met": True,
            "positive_source_fraction_required": 0.75,
            "required_positive_source_count_formula": "ceil(0.75 * common_exposure_source_count)",
            "positive_median_primary_delta_required": True,
            "effect_size_floor": None,
            "precedent": "project replicated selection-direction contracts use 6/8 positive sources and positive-median/no tuned effect-size floor",
            "positive_status": "DEVELOPMENT_GRADE_POSITIVE_DESCENDANT_ANCESTRY_EFFECT",
            "nonpositive_status": "COMMON_EXPOSURE_SUPPORTED_POSITIVE_DESCENDANT_ANCESTRY_EFFECT_NOT_QUALIFIED",
            "selection_qualification": False,
            "V7_authorized": False,
        },
        "validity_and_stop_contract": {
            "prehistory_config_normalized_exact": True,
            "common_source_checkpoint_exact": True,
            "landmark_disabled_branch_replay_exact_to_discarded_scout_step": True,
            "landmark_physical_birth_allocation_exact_between_arms": True,
            "malformed_ancestry_or_missing_parent_identity": "FAIL_CLOSED",
            "runtime_exception_or_partial_source": "HALT_PANEL_NO_AUTOMATIC_RERUN",
            "no_seed_replacement": True,
            "no_window_extension": True,
            "no_radius_density_world_retuning": True,
            "no_passive_global_semantic_mate_rescue": True,
            "auxiliary_dense_context_can_rescue": False,
            "scientific_assessment_is_independent_raw_only": True,
        },
        "maximum_execution_budget": {
            "common_prehistory_steps": 32 * 1024,
            "branch_steps_if_all_sources_exposed": 32 * 2 * (1 + 1024),
            "maximum_total_world_steps": 32 * 1024 + 32 * 2 * (1 + 1024),
            "simulation_runs_in_this_review": 0,
        },
        "claim_boundary": (
            "A future preregistered panel may qualify only a development-grade causal effect of enabling the frozen local reciprocal producer on the realized living genetic ancestry of a prospectively defined first-opportunity newborn cohort. "
            "It does not establish global ecological adequacy, generic recombination superiority, mate preference/search, environment retuning, knowledge propagation, automatic Selection qualification, or V7."
        ),
    }
    blueprint["example_required_positive_counts"] = {
        str(n): ceil(0.75 * n) for n in (8, 12, 16, 24, 32)
    }
    blueprint["canonical_sha256"] = canonical_sha256(blueprint)
    return blueprint


def build_review() -> dict[str, Any]:
    review: dict[str, Any] = {
        "schema": "subjectevolution-local-reciprocal-pairing-scientific-activation-estimand-review-v1",
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_supply_runs": 0,
        "runtime_changes": 0,
        "parent_engineering_commit": PARENT_ENGINEERING_COMMIT,
        "parent_engineering_full_fingerprint": PARENT_ENGINEERING_FULL_FINGERPRINT,
        "source_audit": source_audit(),
        "frozen_opportunity_facts": opportunity_facts(),
        "candidate_designs": [
            {
                "id": "all-seed-endpoint-itt-only",
                "decision": "ADMIT_SECONDARY_NOT_PRIMARY",
                "reason": "Policy-level ITT is unbiased, but sparse opportunity can make a true local genetic effect look like zero when no treatment occurs in most sources.",
            },
            {
                "id": "posthoc-enabled-exposed-seeds-only",
                "decision": "REJECT",
                "reason": "Selecting sources after observing treatment-arm exposure is post-treatment conditioning and can bias the effect estimate.",
            },
            {
                "id": "adaptive-run-until-k-exposures-or-replace-unexposed-seeds",
                "decision": "REJECT",
                "reason": "Outcome/exposure-adaptive budget changes consume an undefined stopping rule and convert sparse supply into result rescue.",
            },
            {
                "id": "common-disabled-prehistory-first-prospective-pair-checkpoint-branch",
                "decision": "ADMIT_PREREGISTRATION",
                "reason": "Exposure is detected prospectively on one untreated common trajectory with the exact production pairing transform, then both arms branch from the same tick-start checkpoint; this separates supply from treatment and avoids pre-exposure arm drift.",
            },
        ],
        "measurement_decisions": {
            "legacy_lineage_as_recombinant_ancestry": "REJECT",
            "physical_parent_success_as_recombinant_fitness": "REJECT",
            "bounded_birth_event_recursive_ancestry": "ADMIT_STUDY_OBSERVER",
            "final_living_ancestry_mass_per_landmark_founder": "ADMIT_PRIMARY",
            "ancestry_weighted_post_landmark_birth_mass": "ADMIT_SECONDARY_MEDIATION",
            "ordinary_final_alive_and_cumulative_births": "ADMIT_SECONDARY_ITT",
            "designer_reward_or_semantic_correctness": "REJECT",
        },
        "preregistration_blueprint": build_blueprint(),
        "next_component": "PREREGISTER_FRESH_LOCAL_RECIPROCAL_PAIRING_ANCESTRY_FITNESS_PANEL",
        "scientific_runtime_activation_authorized_in_review": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    review["canonical_sha256"] = canonical_sha256(review)
    return review


def main() -> None:
    blueprint = build_blueprint()
    review = build_review()
    (STUDY / "preregistration_blueprint.json").write_text(
        json.dumps(blueprint, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (STUDY / "review.json").write_text(
        json.dumps(review, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "review_canonical_sha256": review["canonical_sha256"],
        "blueprint_canonical_sha256": blueprint["canonical_sha256"],
        "next_component": review["next_component"],
        "simulation_runs": review["simulation_runs"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
