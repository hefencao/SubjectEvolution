from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from se.subject_vm.ports import subject_vm_input_port_names
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as u0

HERE = Path(__file__).resolve().parent
OUT = HERE / "design.json"
SCHEMA = "se-knowledge-compositional-donor-source-health-design-v1"
NEXT = "PREFLIGHT_UNIFIED_SUBJECT_GRAPH_COMPOSITIONAL_KNOWLEDGE_DONOR_SOURCE_HEALTH_APPARATUS"


def canonical_sha256(value: dict[str, Any]) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(payload).hexdigest()


def _u0_contract() -> dict[str, Any]:
    cfg = u0.subject_vm_config(mutation_probability=0.01)
    topology = cfg.topology_evolution
    return {
        "input_width": len(subject_vm_input_port_names(cfg.activation)),
        "input_schema": str(cfg.activation.input_port_schema),
        "topology_owner_probability": float(topology.mutation_probability),
        "input_address_mutation_schema": str(topology.node_input_address_mutation_schema),
        "NGLK_enabled": bool(cfg.node_local_mutation_linkage.enabled),
        "GenomeOrganization_enabled": bool(cfg.genome_organization.enabled),
        "initial_state": "SubjectVMRuntime.initialize empty graph",
        "structure_generation": "production inherit_births + ordinary topology mutation owner only",
        "dynamic_and_learned_state_at_task_entry": "fresh-zero",
        "candidate_positive_screen": False,
        "fixed_or_random_founder_scaffold": False,
        "outcome_conditioned_source_selection": False,
    }


def build_design() -> dict[str, Any]:
    value: dict[str, Any] = {
        "schema": SCHEMA,
        "status": "DONOR_SOURCE_HEALTH_DESIGN_COMPLETE_MECHANICAL_PREFLIGHT_NEXT",
        "question": (
            "Under prospectively retained U0 donors, can ordinary lifetime Learning acquire E raw-coordinate "
            "responsibility and F cue-target responsibility, manifest on identity-reassigned heldout decisions, "
            "and place a learned-state-dependent ordinary 24D ThoughtToken carrier on that same decision activation?"
        ),
        "scientific_layer": "D_ONLY_DONOR_SOURCE_HEALTH",
        "u0_starting_structure": _u0_contract(),
        "fixture": {
            "action": "parameterized SHARE",
            "direction": "positive argument: selected target is physical source, donor/proposer is receiver",
            "raw_argument_coordinates": [1, 2, 3, 4],
            "common_target_raw_store": 0.29,
            "request_amount_basis": "positive graph-produced candidate argument; no negative argument required",
            "hidden_physics": (
                "target storage-capacity/reserve geometry; all neural/candidate pre-action surfaces exclude target capacity"
            ),
            "E": {
                "responsibility": "X = one of four role-neutral raw-resource coordinates",
                "visible_target_ambiguity": 1,
                "hidden_axis": "which target raw coordinate has below-neutral storage capacity and therefore shareable stock above reserve",
                "heldout": "new target entity/subject identity; same hidden X; no X label",
            },
            "F": {
                "responsibility": "Y = one of four neutral target energy-ratio cues",
                "cue_values": [0.2, 0.4, 0.6, 0.8],
                "fixed_raw_coordinate": "predeclared role-neutral raw coordinate, balanced across future sources",
                "hidden_axis": "which cue-bearing target has below-neutral capacity on the fixed raw coordinate",
                "training_slot_schedule": (
                    "hidden-Y-independent balanced cue-to-logical-slot permutations; concrete entity/subject IDs replaced"
                ),
                "heldout": "new entity/subject IDs plus a predeclared unseen/permuted cue-to-slot assignment",
            },
            "future_G_compatibility": (
                "same physics yields one positive outer-product cell (cue Y, raw coordinate X); D does not execute G"
            ),
        },
        "training": {
            "horizon_rule": "one bounded horizon H frozen before any fresh outcome; no extension",
            "all_prospective_donors_retained": True,
            "run_until_success": False,
            "seed_or_donor_replacement": False,
            "correct_choice_teacher": False,
            "semantic_reward_or_value": False,
            "ordinary_settlement_feedback_only": True,
            "world_consequence_fields": ["success", "resource_delta", "internal_resource_delta", "energy_cost"],
            "learning_owner": "existing ordinary feedback-plasticity only",
        },
        "experience_identifiability": {
            "observer_only": True,
            "hidden_hypothesis_space": 4,
            "rule": (
                "Replay only the donor's actually executed E/F choice and ordinary success/failure history against all "
                "four hidden hypotheses. The number of hypotheses still consistent with that history is the exact "
                "experience-identifiability count; it never changes policy, training, donor selection or horizon."
            ),
            "informative_experience": "consistent_hidden_hypothesis_count == 1",
            "no_arbitrary_choice_coverage_threshold": True,
        },
        "heldout_readout": {
            "pretraining_clone": "one heldout one-world-action readout before training",
            "posttraining_intact_clone": "same readout contract from trained authoritative donor",
            "posttraining_learned_delta_cut_clone": (
                "exact trained clone with acquired node_learned_bias_delta and edge_learned_forward_gate_delta zeroed "
                "before the heldout activation; all other pre-activation state preserved"
            ),
            "common_random_key": True,
            "max_world_actions_per_readout_clone": 1,
            "readout_feedback_writes": False,
            "readout_never_writes_back_authoritative_donor": True,
            "preexisting_competence_is_acquisition_evidence": False,
        },
        "carrier_readout": {
            "surface": "pending ordinary graph-produced 24D ThoughtToken on the exact post-training heldout activation",
            "captured_before_world_settlement": True,
            "D2_requires_nonzero_intact_token": True,
            "D2_requires_token_diff_vs_learned_delta_cut": True,
            "D2_requires_same_activation_learning_causal_correct_candidate": True,
            "semantic_decode_required_in_D": False,
            "interpretation": (
                "COMPETENCE_LINKED_CARRIER_READY_FOR_T only; D does not claim the token already has receiver-portable X/Y semantics"
            ),
        },
        "typed_outcomes": {
            "D0P_PREEXISTING_HELDOUT_COMPETENCE": "pretraining heldout already solves the responsibility; acquisition not identified",
            "D0A_EXPERIENCE_NOT_IDENTIFYING": "training history leaves >1 hidden responsibility hypothesis consistent",
            "D0B_IDENTIFYING_EXPERIENCE_NO_LEARNING_WRITE": "experience identifies the hidden responsibility but no ordinary learned write occurs",
            "D0C_IDENTIFYING_WRITE_NO_CAUSAL_HELDOUT_COMPETENCE": "identifying experience and writes occur, but post heldout competence is not learned-delta causal",
            "D1_COMPETENCE_WITHOUT_COMPETENCE_LINKED_CARRIER": "learned-delta-causal heldout competence exists but nonzero learned-state-dependent pending token does not",
            "D2_COMPETENCE_LINKED_CARRIER_READY_FOR_T": "learned-delta-causal heldout competence and a nonzero learned-state-dependent pending token co-occur",
        },
        "claim_boundary": (
            "D-only controlled source-health design. No donor-positive selection, assisted scaffold, fresh panel, support floor, "
            "A transfer/reuse, packet delivery, persistent retrieval, G composition, fitness, Selection/V7 or new mechanism."
        ),
        "fresh_scientific_runs": 0,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "shared_runtime_change": False,
        "next_component": NEXT,
    }
    return value


def validate_design(value: dict[str, Any]) -> None:
    u0c = value["u0_starting_structure"]
    if u0c["input_width"] != 86 or u0c["NGLK_enabled"] or u0c["GenomeOrganization_enabled"]:
        raise ValueError("D design must remain ordinary86D U0 assistance-off")
    if u0c["input_address_mutation_schema"] != "legacy-flat-v1":
        raise ValueError("D design must retain legacy-flat U0 addressing")
    if abs(float(u0c["topology_owner_probability"]) - 0.01) > 1e-12:
        raise ValueError("D design must retain the accepted U0 topology owner probability")
    if u0c["candidate_positive_screen"] or u0c["fixed_or_random_founder_scaffold"]:
        raise ValueError("D design cannot select or scaffold candidate-capable donors")
    if value["experience_identifiability"]["informative_experience"] != "consistent_hidden_hypothesis_count == 1":
        raise ValueError("D experience identifiability contract drifted")
    if value["carrier_readout"]["semantic_decode_required_in_D"]:
        raise ValueError("D cannot claim receiver-portable semantics")
    if value["fresh_scientific_runs"] or value["simulation_runs"] or value["simulation_step_calls"]:
        raise ValueError("D design must be zero-run")


def main() -> None:
    value = build_design()
    validate_design(value)
    unsigned = dict(value)
    value["canonical_sha256"] = canonical_sha256(unsigned)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": value["status"], "canonical_sha256": value["canonical_sha256"], "next": value["next_component"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
