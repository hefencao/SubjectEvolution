from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
OUTPUT = STUDY / "review.json"

CLASSIFICATION = (
    "NATURAL_STEERING_SUPPLY_OBSERVABLE_SAME_ENABLED_BEARING_EXPRESSION_CUT_"
    "PREFLIGHT_ADMITTED_NO_SHARED_OBSERVER_ENGINEERING_NO_SCIENCE_EXECUTION"
)
NEXT = (
    "PREFLIGHT_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_"
    "BEARING_EXPRESSION_CUT_COMMON_PREHISTORY"
)

SOURCE_PATHS = [
    "src/se/intents.py",
    "src/se/policy.py",
    "src/se/runtime/entity_targeted_movement.py",
    "src/se/runtime/sim.py",
    "src/se/runtime/state.py",
    "src/se/runtime/reproduction.py",
    "src/se/runtime/reproduction_transaction.py",
    "src/se/runtime/birth_runtime.py",
    "src/se/evolution/lifecycle.py",
    "src/se/runtime/checkpointing.py",
    "docs/迭代/v0.525_current-observed_entity_targeted_move_social_activation_estimand_source-first审查.md",
    "docs/迭代/v0.526_current-observed_entity_targeted_move_social_intent-propagation工程修复.md",
    "studies/heredity_natal_dispersal_expression_cut_common_prehistory_preflight_v1/cut.py",
    "studies/heredity_natal_dispersal_common_prehistory_causal_panel_v1/observer.py",
    "studies/heredity_natal_dispersal_common_prehistory_causal_panel_v1/preexec_integration.py",
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(payload: dict[str, Any]) -> str:
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    ).hexdigest()


def _source_contract() -> dict[str, str]:
    return {path: sha256(PROJECT / path) for path in SOURCE_PATHS}


def build_review() -> dict[str, Any]:
    intents = (PROJECT / "src/se/intents.py").read_text()
    mediator = (PROJECT / "src/se/runtime/entity_targeted_movement.py").read_text()
    sim = (PROJECT / "src/se/runtime/sim.py").read_text()
    transaction = (PROJECT / "src/se/runtime/reproduction_transaction.py").read_text()
    birth_runtime = (PROJECT / "src/se/runtime/birth_runtime.py").read_text()
    natal_cut = (PROJECT / "studies/heredity_natal_dispersal_expression_cut_common_prehistory_preflight_v1/cut.py").read_text()
    natal_preexec = (PROJECT / "studies/heredity_natal_dispersal_common_prehistory_causal_panel_v1/preexec_integration.py").read_text()

    # Static/source-first gates only.  No Simulation is imported or instantiated.
    required_intents = ["candidate_route[position] = True", "candidate_targets", "target_entity_id"]
    required_mediator = [
        "route",
        "Action.MOVE_SOCIAL",
        "current_observed",
        "valid_target",
        "replace(intents, direction_x=out_x, direction_y=out_y)",
        "FailureReason.INVALID_TARGET",
    ]
    required_sim = [
        "self.last_information = info",
        "self.last_policy_decision = decision",
        "intents, resolutions = mediate_simulation_current_observed_entity_targeted_move_social(",
        "self.last_intents, self.last_resolutions",
        "reproduction_eligible_indices",
    ]
    required_birth_runtime = ["simulation.last_birth_allocation = allocation"]
    required_transaction = [
        "participant_a_entity_ids",
        "participant_b_entity_ids",
        "joint_participation",
    ]
    for token in required_intents:
        assert token in intents, token
    for token in required_mediator:
        assert token in mediator, token
    for token in required_sim:
        assert token in sim, token
    for token in required_birth_runtime:
        assert token in birth_runtime, token
    for token in required_transaction:
        assert token in transaction, token
    assert "@contextmanager" in natal_cut and "settle_natal_dispersal" in natal_cut
    assert "same_enabled_config_both_branches" in natal_preexec
    assert "branch_prestate_semantic_exact" in natal_preexec

    report: dict[str, Any] = {
        "schema": "subjectevolution-current-observed-entity-targeted-movement-activation-estimand-review-v2",
        "classification": CLASSIFICATION,
        "execution_boundary": {
            "simulation_runs": 0,
            "simulation_step_calls": 0,
            "fresh_scientific_runs": 0,
            "fresh_seed_reads": 0,
            "shared_runtime_changes": 0,
            "parameter_changes": 0,
            "selection_qualification": False,
            "V7_authorized": False,
        },
        "repair_identity": {
            "accepted_commit": "a90d375db9513e1cb4469f93ac31e809f1e5c951",
            "engineering_version": "0.280.0",
            "full_source_test_fingerprint": "ce300314cd6e8590417bd235e3383fe4a38818849391c069055a6b87963eb99d",
            "full_report_sha256": "4f6336b20ad8b41eddb6ae2734bf635fcf7f2201cd467b0d8cce3e784f8dc7d9",
            "world_displacement_integration_repaired": True,
        },
        "natural_activation_supply": {
            "candidate_source": "ordinary Subject Graph emitted action candidate with stable entity reference",
            "request_definition": "candidate_route && sampled_action==MOVE_SOCIAL && target_entity_id!=0",
            "candidate_action_must_equal_ordinary_sampled_action": True,
            "same_tick_current_detection": "exact target_entity_id membership in last_information.partner_entity_id under partner_mask",
            "live_identity_gate": "materialized target row identity/alive/self checks from production mediator",
            "hidden_structure_genotype_lineage_fitness_used": False,
            "known_correct_mate_or_heterotypic_target_used": False,
            "supply_frequency_known": False,
            "supply_frequency_requires_future_prospective_fixed_window": True,
        },
        "observer_surface": {
            "shared_runtime_observer_change_required": False,
            "candidate_and_target": "last_intents.candidate_route/action/target_entity_id plus pre-mediation study-local copy",
            "ordinary_sampled_action": "last_policy_decision.action and pre-mediation intent action",
            "current_detection": "last_information.partner_entity_id + partner_mask",
            "steering_resolution": "last_resolutions plus production mediator plan recorded by study-local cut/observer",
            "physical_steering": "mediated last_intents.direction_x/y and entity pre/post positions",
            "contact_persistence": "stable owner-target pair tracked across ticks using detected identity and periodic one-cell physical locality",
            "heterotypic_contact": "observer-only SubjectVM structural signature; never supplied to target selection or anchor",
            "reproduction_eligibility": "pre-step energy/fertility/genotype evaluated with production reproduction_energy_requirement",
            "reproduction_proposal_and_acceptance": "last_intents REPRODUCE + last_resolutions.success",
            "joint_realization": "last_birth_allocation.requests.joint_participation exact stable parent entity IDs",
            "cross_structural_joint_realization": "observer-only structural signature join on exact joint parent IDs",
        },
        "design_matrix": [
            {
                "id": "A_TICK0_ENABLED_VS_DISABLED_MEDIATOR",
                "decision": "REJECT",
                "reason": "Branches can diverge before a natural target-bearing request and disabled mode also changes invalid-target/no-fallback semantics; no exact common prehistory.",
            },
            {
                "id": "B_SAME_ENABLED_CONFIG_DISABLE_ENTIRE_MEDIATOR_IN_CONTROL",
                "decision": "REJECT",
                "reason": "Removing the whole mediator changes current-observation validation, INVALID_TARGET resolution and accounting rather than isolating physical target-bearing steering.",
            },
            {
                "id": "C_SAME_ENABLED_CONFIG_BEARING_EXPRESSION_CUT",
                "decision": "ADMIT_MECHANICAL_PREFLIGHT_ONLY",
                "reason": "Both arms retain the same enabled config and production candidate/action/current-detection/live-target validation. Control preserves production resolutions and would-be plan but restores only valid/applied movement direction to the ordinary pre-mediation MOVE_SOCIAL direction.",
            },
            {
                "id": "D_STRUCTURAL_CLASS_OR_MATE_DIRECTED_TARGET_FIXTURE_AS_SCIENCE",
                "decision": "REJECT_ORACLE",
                "reason": "Would inject the observer answer into the subject target and invalidate the emergence/contact question.",
            },
            {
                "id": "E_DISTANCE_COST_RADIUS_DENSITY_OR_REPRODUCTION_RESCUE",
                "decision": "REJECT_PARAMETER_RESCUE",
                "reason": "No current evidence identifies a better parameter value; the review isolates activation and contact conversion only.",
            },
        ],
        "selected_common_prehistory_contract": {
            "config": "same enabled current-observed-entity-targeted-move-social-v1 config in source, treatment and control",
            "common_prehistory": "run with study-local bearing-expression cut active",
            "rolling_checkpoint": "save tick-start full checkpoint before each prospective scout step",
            "anchor": "first tick with at least one natural would-be applied valid target whose production target-bearing direction differs from ordinary pre-mediation direction",
            "anchor_uses_structural_class_or_future_outcome": False,
            "treatment": "restore same tick-start checkpoint and run production mediator with target-bearing direction",
            "control": "restore same tick-start checkpoint and run bearing-expression cut",
            "same_enabled_config": True,
            "branch_prestate_semantic_exact_required": True,
            "no_seed_replacement_or_window_extension_after_result": True,
        },
        "bearing_expression_cut_contract": {
            "location": "study-local context manager intercepting the production pure mediator used by the Simulation wrapper",
            "delegate_to_production_mediator_first": True,
            "preserve_requested_current_observed_valid_applied_plan": True,
            "preserve_invalid_target_resolution": True,
            "preserve_alternate_or_group_fallback": False,
            "cut_only": "for valid/applied rows restore direction_x/y to the exact pre-mediation ordinary MOVE_SOCIAL direction",
            "rng_calls_added": 0,
            "target_selection_changed": False,
            "action_sampling_changed": False,
            "current_detection_changed": False,
            "movement_cost_owner_changed": False,
            "control_stats_applied_semantics": "production would-be-applied accounting only; physical steering expression must be reported separately by cut audit",
        },
        "prospective_estimand_layers": {
            "support": [
                "sources with at least one steering-effective natural anchor in the frozen search window",
                "requested/current-observed/valid/would-be-applied/steering-changed counts",
            ],
            "proximal_mechanism": [
                "same stable targeted-pair detected-contact persistence at fixed follow-up lags",
                "same stable targeted-pair periodic one-cell physical-contact persistence",
            ],
            "heterotypic_mechanism_secondary": [
                "population different-structural-class one-cell neighbor fraction",
                "targeted-pair observer-only different-structural-class strata",
                "heterotypic local edge count/fraction without using class for treatment or anchor",
            ],
            "reproduction_downstream_secondary": [
                "reproduction eligibility/proposal/accepted-intent by stable entity",
                "target-pair co-candidacy where observable",
                "two-parent joint realization and cross-structural joint realization by exact allocation parent IDs",
            ],
            "rule": "A proximal contact-persistence effect cannot be substituted for heterotypic/reproduction benefit; all layers remain separate.",
        },
        "mechanical_preflight_requirements": [
            "study-local cut is default external to production and makes zero shared-runtime/config changes",
            "cut delegates to production mediator and preserves plan/resolution arrays exactly while restoring only valid/applied directions",
            "invalid/dead/remapped/self/not-current targets remain INVALID_TARGET in treatment and control",
            "cut adds no random draw and does not change candidate/action/target/current-detection facts",
            "same-enabled duplicate checkpoint restore and branch prestate are semantically exact",
            "mechanical fixture proves ordinary direction and target bearing differ; treatment follows target bearing and control follows ordinary direction",
            "movement energy/cost accounting remains exact across branches at landmark",
            "landmark pre-movement intents/resolutions and reproduction allocation remain exact except admitted direction expression",
            "study-local observer reconstructs targeted-pair contact and exact joint parent IDs without target correctness input",
            "CPU common-host seam is tested; no separate GPU algorithm or global target search is introduced",
        ],
        "unresolved_after_review": [
            "Natural steering-effective supply frequency is not measured in this zero-Simulation review.",
            "No search-window length, seed family, follow-up horizon, primary threshold or effect gate is chosen here.",
            "Whether generic contact persistence increases heterotypic contact or reproduction remains a future causal question.",
        ],
        "next_p0": NEXT,
        "claim_boundary": "Zero-Simulation source-first design review only. It identifies existing observer sufficiency and admits only a study-local bearing-expression-cut/common-prehistory mechanical preflight; it does not execute science, quantify natural supply, freeze seeds/horizon/gates, prove contact/reproduction/fitness effects, or qualify Selection/V7.",
        "source_contract": _source_contract(),
    }
    report["review_canonical_sha256"] = canonical(report)
    return report


def main() -> None:
    report = build_review()
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "classification": report["classification"],
        "canonical_sha256": report["review_canonical_sha256"],
        "simulation_runs": report["execution_boundary"]["simulation_runs"],
        "next_p0": report["next_p0"],
    }, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
