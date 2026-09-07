from __future__ import annotations

import hashlib
import inspect
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.env.spatial import SpatialIndex
from se.intents import merge_parameterized_candidates
from se.subject_vm import SubjectVMRuntime
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1.preflight import (
    subject_vm_config,
)
from studies.knowledge_compositional_donor_source_health_apparatus_preflight_v1.preflight import (
    build_preflight as build_v0824,
)
from studies.knowledge_compositional_donor_source_health_design_v1.design import (
    build_design as build_v0823,
)

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "review.json"
SCHEMA = "se-knowledge-compositional-donor-source-health-runner-readiness-review-v1"
NEXT = (
    "PREFLIGHT_UNIFIED_SUBJECT_GRAPH_COMPOSITIONAL_KNOWLEDGE_"
    "DONOR_SOURCE_HEALTH_WORLD_TRAINING_RUNNER_PIPELINE"
)
V0304_RUNNER = ROOT / "studies/d1z_subject_vm_general_lifetime_learning_qualification_v1/run_probe.py"
INFO_SOURCE = ROOT / "src/se/information.py"


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _working_set_remap_audit() -> dict[str, Any]:
    cfg = subject_vm_config(mutation_probability=0.01)
    old_entity_ids = np.asarray([100, 101, 102, 103, 104], dtype=np.uint64)
    old_subject_ids = np.asarray([200, 201, 202, 203, 204], dtype=np.uint64)
    alive = np.ones(5, dtype=bool)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=5,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=old_entity_ids,
        subject_ids=old_subject_ids,
    )
    first = runtime.refresh_entity_relation_working_set(
        rows=np.asarray([0], dtype=np.int32),
        owner_entity_ids=np.asarray([100], dtype=np.uint64),
        owner_subject_ids=np.asarray([200], dtype=np.uint64),
        owner_energy_ratio=np.asarray([1.0], dtype=np.float32),
        observed_entity_ids=np.asarray([[101, 102, 103, 104]], dtype=np.uint64),
        observed_energy_ratio=np.asarray([[0.2, 0.4, 0.6, 0.8]], dtype=np.float32),
        observed_mask=np.ones((1, 4), dtype=bool),
        alive=alive,
        world_entity_ids=old_entity_ids,
        world_subject_ids=old_subject_ids,
        tick=0,
    )
    new_entity_ids = np.asarray([100, 201, 202, 203, 204], dtype=np.uint64)
    new_subject_ids = np.asarray([200, 301, 302, 303, 304], dtype=np.uint64)
    second = runtime.refresh_entity_relation_working_set(
        rows=np.asarray([0], dtype=np.int32),
        owner_entity_ids=np.asarray([100], dtype=np.uint64),
        owner_subject_ids=np.asarray([200], dtype=np.uint64),
        owner_energy_ratio=np.asarray([1.0], dtype=np.float32),
        observed_entity_ids=np.asarray([[201, 202, 203, 204]], dtype=np.uint64),
        observed_energy_ratio=np.asarray([[0.8, 0.2, 0.6, 0.4]], dtype=np.float32),
        observed_mask=np.ones((1, 4), dtype=bool),
        alive=alive,
        world_entity_ids=new_entity_ids,
        world_subject_ids=new_subject_ids,
        tick=1,
    )
    first_ids = [int(v) for v in first.entity_ids[0].tolist()]
    second_ids = [int(v) for v in second.entity_ids[0].tolist()]
    return {
        "reference_retention_ticks": int(cfg.activation.reference_retention_ticks),
        "tick0_slots": first_ids,
        "tick1_slots_after_world_identity_remap": second_ids,
        "old_external_ids_absent_immediately": set(first_ids[1:]).isdisjoint(second_ids),
        "new_external_ids_all_present": set(second_ids[1:]) == {201, 202, 203, 204},
        "interpretation": (
            "reference retention is not itself a heldout blocker when old target identities really die/remap; "
            "the next refresh clears them before retention expiry"
        ),
    }


def _partner_sampling_counterexample() -> dict[str, Any]:
    spatial = SpatialIndex(1, 1, 1.0, 1.0, periodic=True, backend="cpu")
    spatial.build(
        np.zeros(5, dtype=np.float32),
        np.zeros(5, dtype=np.float32),
        np.ones(5, dtype=bool),
    )
    stable_ids = np.asarray([100, 101, 102, 103, 104], dtype=np.uint64)
    draws = np.asarray(
        spatial.sample_partners(
            np.asarray([0], dtype=np.int32), stable_ids, 1, 0, 4
        ),
        dtype=np.int32,
    )[0]
    rows = [int(v) for v in draws.tolist() if int(v) >= 0]
    entity_ids = [int(stable_ids[v]) for v in rows]
    return {
        "mechanical_run_seed": 1,
        "mechanical_tick": 0,
        "partner_samples": 4,
        "draw_rows": rows,
        "draw_entity_ids": entity_ids,
        "distinct_external_entities": len(set(entity_ids)),
        "all_four_external_entities_observed": set(entity_ids) == {101, 102, 103, 104},
        "interpretation": (
            "four ordinary partner draws do not guarantee four distinct target identities even before channel detection"
        ),
    }


def build_review() -> dict[str, Any]:
    design = build_v0823()
    apparatus = build_v0824()
    cfg = subject_vm_config(mutation_probability=0.01)
    remap = _working_set_remap_audit()
    partner = _partner_sampling_counterexample()
    v0304 = V0304_RUNNER.read_text(encoding="utf-8")
    info_source = INFO_SOURCE.read_text(encoding="utf-8")
    merge_source = inspect.getsource(merge_parameterized_candidates)

    future_outcomes = (
        "D0R_HELDOUT_READOUT_NOT_EVALUABLE",
        "D0P_PREEXISTING_HELDOUT_COMPETENCE",
        "D0A_EXPERIENCE_NOT_IDENTIFYING",
        "D0B_IDENTIFYING_EXPERIENCE_NO_LEARNING_WRITE",
        "D0C_IDENTIFYING_WRITE_NO_CAUSAL_HELDOUT_COMPETENCE",
        "D1_COMPETENCE_WITHOUT_COMPETENCE_LINKED_CARRIER",
        "D2_COMPETENCE_LINKED_CARRIER_READY_FOR_T",
    )
    prior_outcomes = tuple(apparatus["typed_outcome_fixture"].values())

    facts = {
        "v0823_requires_one_world_action_heldout_readout": design["heldout_readout"]["max_world_actions_per_readout_clone"] == 1,
        "v0823_requires_common_random_readout_control": bool(design["heldout_readout"]["common_random_key"]),
        "v0824_apparatus_all_facts_pass": apparatus["source_fact_passed"] == apparatus["source_fact_total"] == 32,
        "v0824_typed_outcomes_lack_readout_opportunity_type": all("READOUT_NOT_EVALUABLE" not in value for value in prior_outcomes),
        "u0_input_width_86": len(__import__("se.subject_vm.ports", fromlist=["subject_vm_input_port_names"]).subject_vm_input_port_names(cfg.activation)) == 86,
        "u0_entity_capacity_owner_plus_four": int(cfg.activation.entity_reference_capacity) == 5,
        "u0_reference_retention_24": int(cfg.activation.reference_retention_ticks) == 24,
        "u0_partner_samples_four": int(__import__("se.cfg", fromlist=["load_config"]).load_config("configs/mvp_small.json").policy.partner_samples) == 4,
        "retention_not_blocker_under_real_identity_remap": bool(remap["old_external_ids_absent_immediately"] and remap["new_external_ids_all_present"]),
        "ordinary_four_partner_draws_can_repeat": int(partner["distinct_external_entities"]) < 4,
        "mechanical_counterexample_is_seed1_tick0": partner["draw_entity_ids"] == [101, 101, 102, 101],
        "ordinary_partner_detection_has_loss": float(__import__("se.cfg", fromlist=["load_config"]).load_config("configs/mvp_small.json").information.channel_loss) > 0.0,
        "ordinary_partner_energy_has_noise": float(__import__("se.cfg", fromlist=["load_config"]).load_config("configs/mvp_small.json").information.receiver_noise) > 0.0,
        "information_source_applies_partner_detection": "partner_mask[:, draw] &= received" in info_source,
        "information_source_adds_partner_energy_noise": "actual_partner_energy + partner_noise" in info_source,
        "v0304_uses_real_Simulation_step": "simulation.step()" in v0304,
        "v0304_injects_randomized_graph_structure": "randomize_graph_structure" in v0304,
        "v0304_is_not_U0_runner_authority": "randomize_graph_structure" in v0304 and design["u0_starting_structure"]["fixed_or_random_founder_scaffold"] is False,
        "parameterized_candidate_does_not_override_sampled_action": "candidate_action != int(policy_intents.action[position])" in merge_source and "continue" in merge_source,
        "candidate_route_attaches_only_after_action_agreement": "candidate_route[position] = True" in merge_source,
        "training_experience_must_use_executed_world_results": ("actually executed" in design["experience_identifiability"]["rule"] and "ordinary success/failure" in design["experience_identifiability"]["rule"]),
        "heldout_readout_is_world_action_not_internal_only": "one heldout one-world-action readout" in design["heldout_readout"]["pretraining_clone"],
        "future_outcomes_extend_prior_six_without_renaming": set(prior_outcomes).issubset(set(future_outcomes)) and len(future_outcomes) == len(set(prior_outcomes)) + 1,
        "fresh_family_still_unselected": True,
        "training_horizon_still_unselected": True,
        "formal_support_floor_still_unselected": True,
    }

    route_review = {
        "DIRECT_FORMAL_D_PREREGISTRATION": {
            "decision": "REJECT_NOW",
            "reason": (
                "The zero-Simulation apparatus assumes a heldout choice surface, but production partner sampling/detection can omit "
                "heldout alternatives in the single readout activation. Without an explicit readout-opportunity type and real "
                "world-training plumbing, a formal D0C could mix Learning failure with observation absence."
            ),
        },
        "NONFRESH_WORLD_TRAINING_RUNNER_PIPELINE_PREFLIGHT": {
            "decision": "SELECT",
            "reason": (
                "This is the lowest-cost layer that can exercise U0 graph formation, ordinary observation, graph candidate emission, "
                "ordinary Action arbitration, parameterized SHARE settlement, delayed feedback plasticity, episode fixture changes, "
                "heldout clone/cut readout and raw serialization without consuming fresh science."
            ),
        },
        "REUSE_V0304_RUNNER_AS_D_AUTHORITY": {
            "decision": "REJECT_AS_PRIMARY",
            "reason": (
                "v0.304 is useful implementation precedent for Simulation.step and write-cut recording, but it explicitly randomizes "
                "founder graph structure and therefore is assisted rather than the v0.823 U0 all-donor source authority."
            ),
        },
        "FORCE_ALL_FOUR_HELDOUT_REFERENCES": {
            "decision": "REJECT",
            "reason": (
                "Direct working-set injection or a result/source-conditioned observation key would replace ordinary perception with "
                "study assistance. Missing heldout observation support must be typed, not repaired by an oracle exposure path."
            ),
        },
        "CHANGE_PARTNER_SAMPLES_OR_ENTITY_CAPACITY": {
            "decision": "REJECT",
            "reason": (
                "Increasing samples/capacity would change the ordinary86D representation/exposure contract rather than preflight the "
                "existing D design. Any such redesign requires a separate source-first representation decision."
            ),
        },
    }

    next_contract = {
        "profile": "NONFRESH_DEVELOPMENT_ONLY_WORLD_TRAINING_RUNNER_PIPELINE",
        "u0_source": {
            "empty_graph_initialization": True,
            "ordinary_birth_topology_owner_probability": 0.01,
            "legacy_flat": True,
            "NGLK": False,
            "GenomeOrganization": False,
            "fixed_or_random_founder_scaffold": False,
            "candidate_positive_screen": False,
            "all_prospective_donors_retained": True,
        },
        "training": {
            "must_call_real_Simulation_step": True,
            "no_forced_Action_or_candidate": True,
            "candidate_parameters_reach_world_only_if_sampled_Action_agrees": True,
            "experience_history_uses_only_executed_candidate_route_SHARE_settlements": True,
            "ordinary_feedback_plasticity_only": True,
            "authoritative_donor_dynamic_and_learned_state_persists_across_training_episodes": True,
        },
        "F_fixture": {
            "training_uses_four_persistent_target_identities": True,
            "episode_schedule_may_rotate_only_controlled_target_energy_cues_and_private_capacity_geometry": True,
            "heldout_replaces_all_four_target_entity_and_subject_identities": True,
            "working_set_must_be_populated_only_by_ordinary_partner_observation": True,
            "serialize_actual_visible_partner_ids_masks_and_noisy_energy_ratios": True,
            "do_not_treat_design_cue_values_as_observed_values": True,
        },
        "heldout": {
            "pretraining_readout_opportunity_must_be_observed": True,
            "posttraining_intact_and_cut_use_common_random_context": True,
            "posttraining_intact_and_cut_observation_surfaces_must_match": True,
            "full_required_role_surface_absence_is_D0R_not_D0C": True,
            "max_world_actions_per_readout_clone": 1,
            "competence_requires_correct_one_shot_ordinary_world_outcome": True,
            "correct_internal_candidate_without_world_manifestation_is_not_D_competence": True,
            "capture_pending_24D_token_before_world_settlement_on_same_activation": True,
        },
        "top_level_outcomes": list(future_outcomes),
        "D0R_definition": (
            "pretraining heldout baseline or posttraining intact/cut comparison lacks the preregistered ordinary observation/working-set "
            "support needed to evaluate the same heldout responsibility; keep source in denominator and do not call it Learning failure"
        ),
        "runner_stop_conditions": [
            "Stop if ordinary one-shot heldout observation support is too sparse to make formal D informative; return to readout/fixture design rather than seed/horizon/sample-capacity rescue.",
            "Stop if episode fixture changes alter donor SubjectVM structural/dynamic/learned state outside ordinary Simulation.step consequences.",
            "Stop if target capacity/correct X/Y/correct Action enters graph input or policy.",
            "Stop if a study-side Action/candidate/working-set injection is required for a positive D path.",
        ],
        "not_yet_freezing": [
            "fresh seed/source family",
            "training horizon H",
            "formal D support floor",
            "T/P/R/C receiver arms",
            "G composition",
            "Selection/V7",
        ],
    }

    out: dict[str, Any] = {
        "schema": SCHEMA,
        "status": "RUNNER_PIPELINE_PREFLIGHT_REQUIRED_BEFORE_FORMAL_D",
        "source_facts": facts,
        "source_fact_passed": sum(bool(v) for v in facts.values()),
        "source_fact_total": len(facts),
        "working_set_remap_audit": remap,
        "partner_sampling_counterexample": partner,
        "prior_D_outcome_count": len(set(prior_outcomes)),
        "future_D_top_level_outcomes": list(future_outcomes),
        "route_review": route_review,
        "selected_route": "NONFRESH_WORLD_TRAINING_RUNNER_PIPELINE_PREFLIGHT",
        "next_contract": next_contract,
        "simulation_objects_constructed": 0,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "formal_target_frozen": False,
        "claim_boundary": (
            "Zero-Simulation source-first readiness review. It establishes that 24-tick reference retention is not the heldout blocker "
            "under real identity remap, while ordinary four-draw partner sampling/detection can make a one-action heldout readout "
            "unevaluable. It therefore adds a future D0R readout-opportunity type and selects a nonfresh real-world runner/pipeline "
            "preflight before formal D. It qualifies no U0 donor Learning, candidate prevalence, heldout competence, carrier semantics, "
            "transfer, composition, fitness, Selection/V7 or new mechanism."
        ),
        "next_component": NEXT,
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def validate_review(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        failed = [k for k, v in value["source_facts"].items() if not v]
        raise ValueError(f"runner readiness source facts failed: {failed}")
    if value["selected_route"] != "NONFRESH_WORLD_TRAINING_RUNNER_PIPELINE_PREFLIGHT":
        raise ValueError("runner readiness route drifted")
    if value["route_review"]["DIRECT_FORMAL_D_PREREGISTRATION"]["decision"] != "REJECT_NOW":
        raise ValueError("formal D must remain blocked before runner preflight")
    if value["future_D_top_level_outcomes"][0] != "D0R_HELDOUT_READOUT_NOT_EVALUABLE":
        raise ValueError("readout opportunity typing drifted")
    if value["prior_D_outcome_count"] != 6 or len(value["future_D_top_level_outcomes"]) != 7:
        raise ValueError("D outcome taxonomy drifted")
    if value["simulation_runs"] or value["simulation_step_calls"] or value["fresh_scientific_runs"]:
        raise ValueError("source-first review cannot execute science")
    if value["shared_runtime_change"] or value["formal_target_frozen"]:
        raise ValueError("source-first review cannot alter runtime or freeze formal target")


def main() -> None:
    value = build_review()
    validate_review(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "selected": value["selected_route"],
        "future_D_outcomes": len(value["future_D_top_level_outcomes"]),
        "canonical_sha256": value["canonical_sha256"],
        "next": value["next_component"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
