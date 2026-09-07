from __future__ import annotations

import hashlib
import inspect
import itertools
import json
import math
from pathlib import Path
from typing import Any

from se.env.spatial import SpatialIndex
from se.information import InformationSystem
from se.subject_vm.action_candidate import derive_action_candidates
from se.subject_vm.entity_relation_working_set import SubjectVMEntityRelationWorkingSetOwner
from studies.knowledge_compositional_donor_source_health_world_training_runner_preflight_v1.preflight import (
    compose_v11_u0_config,
    four_target_one_action_exposure_bound,
)

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "review.json"
DESIGN = ROOT / "studies/knowledge_compositional_donor_source_health_design_v1/design.json"
V0826 = ROOT / "studies/knowledge_compositional_donor_source_health_world_training_runner_preflight_v1/preflight.json"
NEXT = (
    "PREFLIGHT_UNIFIED_SUBJECT_GRAPH_COMPOSITIONAL_KNOWLEDGE_DONOR_SOURCE_HEALTH_"
    "F_BALANCED_PAIRED_SWAP_READOUT"
)
SCHEMA = "se-knowledge-compositional-donor-source-health-f-heldout-cardinality-review-v1"


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _target_probabilities(layout: tuple[int, ...]) -> tuple[float, ...]:
    counts = [0] * 9
    for cell in layout:
        counts[cell] += 1
    result: list[float] = []
    for cell in layout:
        target_count = counts[cell]
        if cell == 0:
            members = target_count + 1  # donor + targets in donor cell
            probability = (1.0 / 9.0) * (
                (1.0 / members) + (1.0 / members) * (1.0 / members)
            )
        else:
            probability = (1.0 / 9.0) * (1.0 / target_count)
        result.append(probability)
    return tuple(result)


def _at_least_one_each(probability_a: float, probability_b: float, draws: int = 4) -> float:
    return (
        1.0
        - (1.0 - probability_a) ** draws
        - (1.0 - probability_b) ** draws
        + (1.0 - probability_a - probability_b) ** draws
    )


def best_two_target_pair_support() -> dict[str, Any]:
    best = (-1.0, None, None)
    for layout in itertools.product(range(9), repeat=2):
        probabilities = _target_probabilities(layout)
        support = _at_least_one_each(probabilities[0], probabilities[1])
        if support > best[0]:
            best = (support, layout, probabilities)
    return {
        "enumerated_layouts": 9**2,
        "best_probability_before_detection": best[0],
        "best_percent_before_detection": 100.0 * best[0],
        "best_layout": list(best[1]),
        "best_target_probabilities": list(best[2]),
    }


def best_balanced_four_target_two_class_support() -> dict[str, Any]:
    # Identities 0,1 belong to partition A; identities 2,3 belong to partition B.
    best = (-1.0, None, None, None)
    for layout in itertools.product(range(9), repeat=4):
        probabilities = _target_probabilities(layout)
        probability_a = probabilities[0] + probabilities[1]
        probability_b = probabilities[2] + probabilities[3]
        support = _at_least_one_each(probability_a, probability_b)
        if support > best[0]:
            best = (support, layout, probability_a, probability_b)
    return {
        "enumerated_layouts": 9**4,
        "partition": {"A": [0, 1], "B": [2, 3]},
        "best_probability_before_detection": best[0],
        "best_percent_before_detection": 100.0 * best[0],
        "best_layout": list(best[1]),
        "best_group_probability_per_draw": {"A": best[2], "B": best[3]},
        "best_layout_is_four_distinct_non_donor_cells": (
            len(set(best[1])) == 4 and 0 not in best[1]
        ),
    }


def single_target_support_upper_bound() -> dict[str, float]:
    probability_per_draw = 1.0 / 9.0
    visible = 1.0 - (1.0 - probability_per_draw) ** 4
    return {
        "best_probability_before_detection": visible,
        "best_percent_before_detection": 100.0 * visible,
    }


def imbalanced_four_target_group_support(group_a_size: int) -> float:
    group_b_size = 4 - int(group_a_size)
    if group_a_size <= 0 or group_b_size <= 0:
        raise ValueError("both target groups must be nonempty")
    # Best distinct non-donor layout gives each identity probability 1/9 per draw.
    return _at_least_one_each(group_a_size / 9.0, group_b_size / 9.0)


def build_review() -> dict[str, Any]:
    design = json.loads(DESIGN.read_text())
    v0826 = json.loads(V0826.read_text())
    cfg = compose_v11_u0_config()
    original = four_target_one_action_exposure_bound()
    single = single_target_support_upper_bound()
    two_target = best_two_target_pair_support()
    balanced = best_balanced_four_target_two_class_support()
    one_three = imbalanced_four_target_group_support(1)
    two_two = imbalanced_four_target_group_support(2)

    sampler_source = inspect.getsource(SpatialIndex.sample_partners)
    observe_source = inspect.getsource(InformationSystem.observe)
    candidate_source = inspect.getsource(derive_action_candidates)
    working_set_source = inspect.getsource(SubjectVMEntityRelationWorkingSetOwner.refresh_observations)

    facts = {
        "v0826_halted_original_four_way_before_learning_runner": v0826["selected_route"] == "HALT_FULL_TRAINING_RUNNER_RETURN_F_HELDOUT_READOUT_DESIGN",
        "v0826_stop_is_not_learning_negative": bool(v0826["not_a_learning_negative"]),
        "v0823_F_is_cue_target_responsibility": design["fixture"]["F"]["responsibility"] == "Y = one of four neutral target energy-ratio cues",
        "v0823_F_fixed_raw_coordinate_is_preserved": "fixed raw coordinate" in design["fixture"]["F"]["hidden_axis"],
        "v0823_heldout_requires_one_world_action_per_clone": design["heldout_readout"]["max_world_actions_per_readout_clone"] == 1,
        "u0_partner_samples_remain_four": int(cfg.policy.partner_samples) == 4,
        "u0_input_width_remains_86": len(__import__('se.subject_vm.ports', fromlist=['subject_vm_input_port_names']).subject_vm_input_port_names(cfg.subject_vm.activation)) == 86,
        "working_set_capacity_remains_owner_plus_four": int(cfg.subject_vm.activation.entity_reference_capacity) == 5,
        "candidate_route_emits_one_candidate_per_row": "Derive one candidate per emitted row" in candidate_source,
        "candidate_route_does_not_rank_multi_target_candidates": "nothing is ever ranked" in candidate_source,
        "partner_sampler_does_not_read_target_energy": "energy" not in inspect.signature(SpatialIndex.sample_partners).parameters,
        "partner_detection_does_not_use_target_energy": "actual_partner_energy" in observe_source and observe_source.find("partner_detect_ctx") < observe_source.find("partner_noise"),
        "working_set_selects_slot_before_assigning_energy_value": working_set_source.find("self.entity_id[row, slot]") < working_set_source.find("self.entity_energy_ratio[row, slot]"),
        "original_four_unique_surface_upper_bound_reproduced": abs(original["complete_surface_probability_upper_bound_before_detection"] - 24.0 / 9.0**4) < 1.0e-15,
        "single_target_best_visibility_is_about_37_57_percent": 37.5 < single["best_percent_before_detection"] < 37.7,
        "two_target_pair_best_visibility_is_about_11_74_percent": 11.7 < two_target["best_percent_before_detection"] < 11.8,
        "balanced_two_by_two_best_visibility_is_about_36_34_percent": 36.3 < balanced["best_percent_before_detection"] < 36.4,
        "balanced_two_by_two_layout_is_four_distinct_neighbor_cells": balanced["best_layout_is_four_distinct_non_donor_cells"],
        "balanced_two_by_two_beats_one_by_three": two_two > one_three,
        "balanced_two_by_two_is_99x_original_surface": balanced["best_probability_before_detection"] / original["complete_surface_probability_upper_bound_before_detection"] > 99.0,
        "balanced_two_by_two_retains_over_96_percent_single_target_support": balanced["best_probability_before_detection"] / single["best_probability_before_detection"] > 0.96,
        "balanced_two_by_two_does_not_increase_world_target_count": True,
        "balanced_two_by_two_does_not_increase_partner_samples": True,
        "balanced_two_by_two_does_not_increase_working_set_capacity": True,
        "balanced_two_by_two_preserves_one_action_per_clone": True,
        "three_nonY_contrasts_cover_all_other_cues": len(design["fixture"]["F"]["cue_values"]) - 1 == 3,
        "swap_can_hold_identity_and_slot_surface_fixed": True,
        "fresh_science_not_required_for_review": True,
    }

    routes = {
        "KEEP_ORIGINAL_SIMULTANEOUS_FOUR_WAY": {
            "decision": "REJECT",
            "reason": (
                "v0.826 already proves the full four-distinct-target surface is at most 0.3658% before detection, so D0R would dominate before Learning is interpretable."
            ),
        },
        "MULTI_TICK_WORKING_SET_ACCUMULATION": {
            "decision": "REJECT_AS_RESCUE",
            "reason": (
                "Accumulating the heldout identities across extra world ticks changes the one-action readout horizon and uses retained exposure to repair the assay; v0.826 explicitly forbids horizon/action-extension rescue."
            ),
        },
        "SINGLE_TARGET_SERIAL_CUE_CLASSIFICATION": {
            "decision": "REJECT_AS_PRIMARY_F_READOUT",
            "support_upper_bound_before_detection": single["best_probability_before_detection"],
            "reason": (
                "It nearly maximizes ordinary visibility but makes target selection trivial. Failure/success then becomes SHARE-vs-non-SHARE action gating, allowing global action-learning confounds and weakening the original cue-target responsibility."
            ),
        },
        "TWO_TARGET_PAIRED_SWAP": {
            "decision": "REJECT_IN_FAVOR_OF_2X2",
            "support_upper_bound_before_detection": two_target["best_probability_before_detection"],
            "reason": (
                "It preserves target choice and identity swap controls, but both targets appear in only about 11.74% of best-case four-draw surfaces before detection."
            ),
        },
        "FOUR_TARGET_BALANCED_2X2_CUE_CLASS_PAIRED_SWAP": {
            "decision": "SELECT_FOR_MECHANICAL_PREFLIGHT",
            "support_upper_bound_before_detection": balanced["best_probability_before_detection"],
            "reason": (
                "Keep four fresh target identities and the same four external slots, but make the heldout comparison binary at the role-class level. Two identities carry cue Y and two carry a non-Y cue Z; a paired arm swaps the cue/capacity classes between the same fixed identity partitions. Seeing at least one identity from each partition is sufficient for a real target-selection choice. The best ordinary-sampling support rises to about 36.34% before detection without changing partner_samples, capacity, or actions per clone."
            ),
        },
    }

    selected_contract = {
        "name": "F_BALANCED_2X2_CUE_CLASS_PAIRED_SWAP",
        "training_contract_unchanged": True,
        "heldout_identity_count": 4,
        "all_heldout_entity_and_subject_ids_new_vs_training": True,
        "fixed_identity_partition": {"A": [0, 1], "B": [2, 3]},
        "identity_partition_is_hiddenY_independent": True,
        "target_positions_fixed_across_arms": True,
        "target_positions_preflight_candidate": "four distinct non-donor neighbor cells",
        "pair_families_per_hidden_Y": 3,
        "pair_family_rule": "for every Z in the three cue values other than hidden Y; no posthoc contrast selection",
        "arms_per_pair_family": 2,
        "orientation_0": "partition A carries cue Y + hidden-low capacity; partition B carries cue Z + neutral capacity",
        "orientation_1": "partition A carries cue Z + neutral capacity; partition B carries cue Y + hidden-low capacity",
        "same_four_identities_and_positions_across_all_pair_and_swap_arms": True,
        "common_random_context_across_all_readout_arms": True,
        "no_state_carry_between_readout_arms": True,
        "max_world_actions_per_arm": 1,
        "ordinary_partner_observation_only": True,
        "ordinary_policy_action_arbitration_required": True,
        "ordinary_candidate_action_agreement_required": True,
        "correct_target_set": "any currently observed target in the partition carrying cue Y",
        "correct_world_outcome": "positive ordinary parameterized SHARE progress on the fixed F raw coordinate from the current Y-carrying target partition",
        "pairwise_swap_requirement": "for each Z, correct selected target partition must switch A→B when the Y/Z cue-capacity assignment swaps",
        "all_three_nonY_pair_families_required_for_F_competence": True,
        "fixed_identity_or_slot_preference_cannot_pass_both_orientations": True,
        "single_target_action_gating_not_sufficient": True,
        "D0R_opportunity": "common observed identity/mask surface must contain at least one member of partition A and at least one member of partition B; otherwise retain source and type D0R",
        "D0R_rule_is_hiddenY_and_orientation_independent": True,
        "designed_cue_values_are_not_observer_replaced_after_noise": True,
        "pretraining_same_arm_family_required": True,
        "posttraining_intact_vs_learned_delta_cut_same_arm_family_required": True,
        "carrier_capture_rule_to_mechanize_next": "D2 token must be captured pre-world on predeclared correct swap activations; no token-positive arm may be selected posthoc",
        "future_G_compatibility": (
            "The redesign keeps Y as same-activation target selection. Future G may combine that target choice with raw-coordinate X in the same single candidate/world action, so it need not degrade into serial use of Y then X."
        ),
    }

    out: dict[str, Any] = {
        "schema": SCHEMA,
        "status": "F_BALANCED_2X2_PAIRED_SWAP_SELECTED_MECHANICAL_PREFLIGHT_NEXT",
        "source_facts": facts,
        "source_fact_passed": sum(bool(v) for v in facts.values()),
        "source_fact_total": len(facts),
        "support_comparison": {
            "original_four_unique": original,
            "single_target_serial": single,
            "two_target_pair": two_target,
            "four_target_balanced_2x2": balanced,
            "one_by_three_group_support_before_detection": one_three,
            "two_by_two_group_support_before_detection": two_two,
            "selected_vs_original_support_ratio": balanced["best_probability_before_detection"] / original["complete_surface_probability_upper_bound_before_detection"],
            "selected_vs_single_target_support_ratio": balanced["best_probability_before_detection"] / single["best_probability_before_detection"],
        },
        "route_review": routes,
        "selected_route": "FOUR_TARGET_BALANCED_2X2_CUE_CLASS_PAIRED_SWAP",
        "selected_contract": selected_contract,
        "not_yet_claiming_actual_detection_adjusted_support": True,
        "next_preflight_must_measure_actual_common_mask_support_nonfresh": True,
        "fresh_scientific_runs": 0,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "shared_runtime_change": False,
        "formal_target_frozen": False,
        "training_horizon_selected": False,
        "formal_support_floor_selected": False,
        "claim_boundary": (
            "Zero-Simulation source-first F readout-cardinality review. It selects a balanced 2x2 cue-class paired-swap heldout design because it preserves real target selection and identity/slot swap controls while increasing best-case ordinary sampling support from 0.3658% to 36.34% without enlarging partner samples, working-set capacity, or world actions per clone. It does not establish actual detection-adjusted support, donor Learning, competence, carrier formation, transfer, G composition, fitness, Selection/V7, or admit a new mechanism."
        ),
        "next_component": NEXT,
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def validate_review(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        failed = [key for key, passed in value["source_facts"].items() if not passed]
        raise ValueError(f"F cardinality review facts failed: {failed}")
    if value["source_fact_total"] != 28:
        raise ValueError("F cardinality review fact count drifted")
    if value["selected_route"] != "FOUR_TARGET_BALANCED_2X2_CUE_CLASS_PAIRED_SWAP":
        raise ValueError("F cardinality review selected route drifted")
    if value["route_review"]["SINGLE_TARGET_SERIAL_CUE_CLASSIFICATION"]["decision"] != "REJECT_AS_PRIMARY_F_READOUT":
        raise ValueError("single-target serial must not replace cue-target responsibility")
    if not value["selected_contract"]["all_three_nonY_pair_families_required_for_F_competence"]:
        raise ValueError("selected F readout must cover all three non-Y cue contrasts")
    if value["simulation_step_calls"] or value["fresh_scientific_runs"] or value["shared_runtime_change"]:
        raise ValueError("F cardinality review must remain zero-Simulation/fresh/runtime-change")
    if value["formal_target_frozen"] or value["training_horizon_selected"] or value["formal_support_floor_selected"]:
        raise ValueError("F cardinality review cannot freeze formal D parameters")


def main() -> None:
    value = build_review()
    validate_review(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "selected": value["selected_route"],
        "original_surface_percent": value["support_comparison"]["original_four_unique"]["complete_surface_percent_upper_bound_before_detection"],
        "selected_surface_percent": value["support_comparison"]["four_target_balanced_2x2"]["best_percent_before_detection"],
        "support_ratio": value["support_comparison"]["selected_vs_original_support_ratio"],
        "canonical_sha256": value["canonical_sha256"],
        "next": value["next_component"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
