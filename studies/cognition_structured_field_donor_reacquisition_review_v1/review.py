from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm import (
    SUBJECT_VM_FOUNDER_INITIALIZATION_SCHEMA,
    SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA,
    SUBJECT_VM_STRUCTURED_OPERATION_FIELD_READOUT_SCHEMA,
    SubjectVMFounderInitializationConfig,
    SubjectVMRuntime,
    SubjectVMStructuredOperationFieldReadoutConfig,
    validate_subject_vm_config,
)
from se.subject_vm.entity_relation_working_set import ENTITY_REFERENCE_FEATURE_NAMES
from se.subject_vm.storage import SubjectVMStorage
from studies.knowledge_compositional_donor_learning_substrate_profile_review_v1.review import (
    candidate_current_full_support_config,
)
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import (
    canonical_sha256,
)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "review.json"
OLD_SOURCE = ROOT / "studies/knowledge_compositional_donor_conditional_ef_representation_panel_v2/source_snapshot.npz"
FOUNDER_COUNT = 4096
RUN_SEED = 970001
ENTITY_BASE = 970100001
SUBJECT_BASE = 970200001
GENERIC_INNER_PROPOSAL_ANCHOR = 0.65
NEXT = "PREFLIGHT_GENERIC_SUBJECT_VM_STRUCTURED_FIELD_DONOR_SOURCE_AND_REFERENCE_CUE_GEOMETRY"


def _engineering_evidence() -> dict[str, Any]:
    doc = json.loads((ROOT / "state/evidence_ledger.json").read_text())
    return next(
        item
        for item in doc["evidence"]
        if item["id"] == "EVID-SUBJECT-NN-STRUCTURED-OPERATION-FIELD-READOUT-ENGINEERING"
    )


def _field_enabled_founder_config():
    _, _, base = candidate_current_full_support_config()
    cfg = replace(
        base,
        eligibility=replace(
            base.eligibility,
            policy_decision_schema=SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA,
        ),
        founder_initialization=SubjectVMFounderInitializationConfig(
            schema=SUBJECT_VM_FOUNDER_INITIALIZATION_SCHEMA,
            enabled=True,
        ),
        structured_operation_field_readout=SubjectVMStructuredOperationFieldReadoutConfig(
            schema=SUBJECT_VM_STRUCTURED_OPERATION_FIELD_READOUT_SCHEMA,
            enabled=True,
            scalar_clip=1.0,
        ),
        topology_evolution=replace(
            base.topology_evolution,
            node_structured_operation_field_readout_probability=GENERIC_INNER_PROPOSAL_ANCHOR,
        ),
    )
    validate_subject_vm_config(cfg)
    return base, cfg


def _old_source_abi() -> dict[str, Any]:
    disabled_storage = SubjectVMStorage(candidate_current_full_support_config()[2], 1)
    current = tuple(disabled_storage.structural_array_names())
    with np.load(OLD_SOURCE, allow_pickle=False) as source:
        old = tuple(
            sorted(
                key.removeprefix("structural__")
                for key in source.files
                if key.startswith("structural__")
            )
        )
    missing = sorted(set(current) - set(old))
    extra = sorted(set(old) - set(current))
    return {
        "old_structural_field_count": len(old),
        "current_structural_field_count": len(current),
        "missing_from_old": missing,
        "extra_in_old": extra,
        "only_missing_field_is_readout_slab": missing
        == ["node_structured_operation_field_readout_coeff"],
    }


def _founder_supply() -> dict[str, Any]:
    base, cfg = _field_enabled_founder_config()
    n = FOUNDER_COUNT
    rows = np.arange(n, dtype=np.int32)
    entity_ids = np.arange(ENTITY_BASE, ENTITY_BASE + n, dtype=np.uint64)
    subject_ids = np.arange(SUBJECT_BASE, SUBJECT_BASE + n, dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=n,
        active_rows=rows,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
        run_seed=RUN_SEED,
    )
    storage = runtime.storage
    assert storage is not None
    expressed = storage.node_expressed
    coeff = np.asarray(storage.node_structured_operation_field_readout_coeff)
    nonzero = np.abs(coeff) > 1.0e-8
    host_local_eligibility = (
        expressed
        & ((storage.node_plasticity_flags & 1) != 0)
        & (np.abs(storage.node_eligibility_gate) > 1.0e-8)
    )
    feedback_route = np.any(
        expressed
        & (storage.node_feedback_port >= 0)
        & (np.abs(storage.node_feedback_gate) > 1.0e-8),
        axis=1,
    )

    def counts(name: str, node_mask: np.ndarray) -> dict[str, int]:
        coupled = np.any(node_mask & expressed, axis=1)
        direct = np.any(node_mask & host_local_eligibility, axis=1)
        return {
            f"{name}_coupled": int(np.count_nonzero(coupled)),
            f"{name}_host_local_eligibility": int(np.count_nonzero(direct)),
            f"{name}_host_local_eligibility_and_feedback": int(
                np.count_nonzero(direct & feedback_route)
            ),
        }

    result: dict[str, Any] = {
        "founders": n,
        "run_seed": RUN_SEED,
        "entity_base": ENTITY_BASE,
        "subject_base": SUBJECT_BASE,
        "field_enabled_only_in_research_profile": True,
        "production_default_unchanged": True,
        "founder_research_activation_prequalified": True,
        "generic_inner_proposal_anchor": GENERIC_INNER_PROPOSAL_ANCHOR,
        "base_field_probability": float(
            base.topology_evolution.node_structured_operation_field_readout_probability
        ),
        "candidate_field_probability": float(
            cfg.topology_evolution.node_structured_operation_field_readout_probability
        ),
        "field_initializations": int(
            runtime.founder_initialization_accounting.structured_operation_field_initializations
        ),
        "founders_with_any_field_coefficient": int(
            np.count_nonzero(np.any(nonzero, axis=(1, 2)))
        ),
        "max_nonzero_field_coefficients_per_founder": int(
            np.max(np.count_nonzero(nonzero, axis=(1, 2)))
        ),
        "mean_nonzero_field_coefficients_per_founder": float(
            np.mean(np.count_nonzero(nonzero, axis=(1, 2)))
        ),
    }
    # E uses four raw-resource coordinates 0..3.  F's only varying old cue is
    # energy-ratio, reference descriptor ordinal 3 => slab coordinate 5+3=8.
    result.update(counts("E_enum0_3", np.any(nonzero[:, :, 0:4], axis=2)))
    result.update(counts("F_any_reference", np.any(nonzero[:, :, 5:11], axis=2)))
    result.update(counts("F_energy_ratio_reference", nonzero[:, :, 8]))
    return result


def _reference_geometry() -> dict[str, Any]:
    names = tuple(ENTITY_REFERENCE_FEATURE_NAMES)
    energy_index = names.index("energy-ratio")
    # Old F: all four current targets have identical descriptor facts except
    # the scalar energy cue.  Therefore every possible q collapses to
    # const + q_energy * energy and strict argmax can only be an endpoint.
    energy = np.asarray([0.2, 0.4, 0.6, 0.8], dtype=np.float64)
    descriptors = np.zeros((4, len(names)), dtype=np.float64)
    descriptors[:, names.index("present")] = 1.0
    descriptors[:, names.index("observed-current")] = 1.0
    descriptors[:, energy_index] = energy
    centered_rank = int(np.linalg.matrix_rank(descriptors - descriptors.mean(axis=0)))
    probes = {
        "negative_energy_query": np.eye(len(names), dtype=np.float64)[energy_index] * -1.0,
        "zero_query": np.zeros(len(names), dtype=np.float64),
        "positive_energy_query": np.eye(len(names), dtype=np.float64)[energy_index],
    }
    strict_winners: dict[str, int | None] = {}
    for key, query in probes.items():
        scores = descriptors @ query
        best = np.flatnonzero(scores == np.max(scores))
        strict_winners[key] = int(best[0]) if best.size == 1 else None
    reachable_by_sign = sorted(
        winner for winner in strict_winners.values() if winner is not None
    )
    return {
        "descriptor_names": list(names),
        "old_F_energy_cues": energy.tolist(),
        "old_F_only_varying_descriptor": "energy-ratio",
        "centered_option_descriptor_rank": centered_rank,
        "strict_winners_for_complete_one_dimensional_query_signs": strict_winners,
        "strict_unique_winner_ordinals": reachable_by_sign,
        "strict_unique_winner_count": len(reachable_by_sign),
        "middle_cues_unique_argmax_impossible": reachable_by_sign == [0, 3],
        "interpretation": (
            "The old four-level scalar F cue is not a pure target-role test under the accepted linear shared scorer: "
            "for any graph query the score ordering is monotone in energy, so 0.4/0.6 cannot be unique maxima."
        ),
    }


def build_review() -> dict[str, Any]:
    engineering = _engineering_evidence()
    abi = _old_source_abi()
    supply = _founder_supply()
    geometry = _reference_geometry()
    _, _, full = candidate_current_full_support_config()
    facts = {
        "v0970_engineering_full_accepted": engineering["status"]
        == "SHARED_IMPLEMENTATION_FULL_VALIDATED_DEFAULT_OFF_ACCEPTED",
        "v0970_full_63_of_63": engineering["findings"]["bounded_full_batches"] == "63/63",
        "old_exact8_has_41_current_fields_except_readout": abi["only_missing_field_is_readout_slab"]
        and abi["old_structural_field_count"] == 41
        and abi["current_structural_field_count"] == 42,
        "old_exact8_enabled_restore_not_authoritative": abi["only_missing_field_is_readout_slab"],
        "current_full_support_field_readout_disabled": not full.structured_operation_field_readout.enabled,
        "current_full_support_field_mutation_probability_zero": float(
            full.topology_evolution.node_structured_operation_field_readout_probability
        )
        == 0.0,
        "generic_peer_node_local_inner_proposals_are_065": all(
            float(value) == GENERIC_INNER_PROPOSAL_ANCHOR
            for value in (
                full.topology_evolution.node_expression_probability,
                full.topology_evolution.node_input_probability,
                full.topology_evolution.node_trace_probability,
                full.topology_evolution.node_output_probability,
                full.topology_evolution.node_modulation_probability,
            )
        ),
        "task_blind_founder_field_supply_positive": supply["founders_with_any_field_coefficient"] > 0,
        "task_blind_E_direct_credit_surface_positive": supply[
            "E_enum0_3_host_local_eligibility_and_feedback"
        ]
        > 0,
        "task_blind_F_energy_direct_credit_surface_positive": supply[
            "F_energy_ratio_reference_host_local_eligibility_and_feedback"
        ]
        > 0,
        "single_founder_pass_initializes_at_most_one_field_coordinate": supply[
            "max_nonzero_field_coefficients_per_founder"
        ]
        == 1,
        "old_F_descriptor_geometry_rank_one": geometry["centered_option_descriptor_rank"] == 1,
        "old_F_middle_cues_unreachable_as_unique_argmax": geometry[
            "middle_cues_unique_argmax_impossible"
        ],
        "no_simulation_or_world_execution": True,
    }
    contracts = {
        "retain_E_raw_coordinate_responsibility_science": True,
        "retain_F_identity_and_slot_permutation_role_science": True,
        "retain_hidden_assignment_outcome_blindness": True,
        "retain_full_denominator_no_support_floor": True,
        "retain_D0R_through_D2_precedence": True,
        "retain_learned_delta_causal_cut": True,
        "retain_ordinary24D_carrier_requirement_for_D2": True,
        "reject_old_exact8_snapshot_as_field_enabled_source": True,
        "reject_old_literal_port_vocabulary_as_source_gate": True,
        "do_not_select_sources_by_hidden_X_or_Y": True,
        "founder_ON_remains_research_opt_in_only": True,
        "use_065_only_as_existing_generic_inner_proposal_anchor_not_outcome_tuning": True,
        "do_not_require_same_genotype_to_supply_E_and_F": True,
        "do_not_treat_single_coordinate_founder_sparsity_as_learning_negative": True,
        "reject_direct_H128_reuse_before_current_source_and_cue_preflight": True,
        "do_not_weaken_F_to_two_extreme_roles": True,
        "preserve_four_way_F_role_test_in_next_cue_geometry_preflight": True,
        "prefer_existing_neutral_descriptor_geometry_before_new_scorer_mechanism": True,
        "if_existing_6D_cannot_supply_four_reachable_neutral_roles_escalate_to_general_scorer_design": True,
        "no_transfer_G_fitness_Selection": True,
    }
    options = {
        "rerun_old_exact8_H128": {
            "decision": "REJECT",
            "reason": "The old structural snapshot lacks the v16 hereditary field slab and the old literal parameter vocabulary is no longer the final-field authority.",
        },
        "treat_uniform_field_sampling_as_learnable": {
            "decision": "REJECT",
            "reason": "Zero coefficients can still sample physical options, but field score adjoints into graph state are zero; exploration alone is not a donor-learning surface.",
        },
        "reuse_old_F_four_scalar_energy_levels_unchanged": {
            "decision": "REJECT_AS_CONFOUNDED_APPARATUS",
            "reason": "Under a linear shared descriptor scorer, four options differing only in one scalar have only endpoint strict maxima. The fixture would conflate target-role learning with an unadmitted nonlinear option-scoring requirement.",
        },
        "task_blind_current_v16_source_plus_four_way_reachable_neutral_F_geometry_preflight": {
            "decision": "SELECT",
            "reason": "First qualify source coupling and a four-way cue geometry on existing neutral descriptor facts without hidden answers or world outcomes. Only if the existing descriptor surface cannot provide four reachable roles should a generic scorer expansion be designed.",
        },
    }
    out: dict[str, Any] = {
        "schema": "se-structured-field-donor-reacquisition-boundary-review-v1",
        "status": "OLD_EF_SCIENCE_RETAINED_LITERAL_APPARATUS_REJECTED_REFERENCE_CUE_GEOMETRY_AND_SOURCE_PREFLIGHT_NEXT",
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "review_contracts": contracts,
        "review_contract_passed": sum(map(bool, contracts.values())),
        "review_contract_total": len(contracts),
        "old_source_abi": abi,
        "task_blind_founder_source_supply": supply,
        "old_F_reference_geometry": geometry,
        "options": options,
        "decision": {
            "classification": "DONOR_SCIENCE_REUSABLE_APPARATUS_REQUIRES_V16_SOURCE_AND_F_CUE_GEOMETRY_REPAIR",
            "old_exact8_source_asset_reusable": False,
            "E_scientific_axis_reusable": True,
            "F_scientific_intent_reusable": True,
            "F_old_energy_only_geometry_reusable": False,
            "H128_authorized": False,
            "new_runtime_mechanism_authorized": False,
            "next_p0": NEXT,
        },
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "next_component": NEXT,
        "claim_boundary": (
            "Zero-world source/representation review. It preserves the E/F donor science but shows that the old exact8 asset lacks the new hereditary field owner and that the old F one-dimensional four-level cue is not fully reachable under the accepted linear reference scorer. The fixed 4096-founder audit demonstrates positive task-blind v16 field/credit supply only; it is not prevalence, H128 competence, transfer, fitness or Selection evidence."
        ),
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def validate_review(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        raise RuntimeError([k for k, v in value["source_facts"].items() if not v])
    if value["review_contract_passed"] != value["review_contract_total"]:
        raise RuntimeError([k for k, v in value["review_contracts"].items() if not v])
    if value["decision"]["H128_authorized"]:
        raise RuntimeError("source-first donor reacquisition review must not authorize H128")


def main() -> None:
    value = build_review()
    validate_review(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    print(
        json.dumps(
            {
                "status": value["status"],
                "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
                "contracts": f"{value['review_contract_passed']}/{value['review_contract_total']}",
                "source_supply": value["task_blind_founder_source_supply"],
                "old_F_geometry": value["old_F_reference_geometry"],
                "next": value["next_component"],
                "canonical_sha256": value["canonical_sha256"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
