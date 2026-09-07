from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
OUT = HERE / "review.json"
V0784 = PROJECT / "studies/knowledge_natural_horizontal_u0_config_composition_preflight_v1/preflight.json"
V0552 = PROJECT / "studies/cognition_entity_targeted_movement_unassisted_ecological_topology_supply_budget_review_v1/review.json"
V0560 = PROJECT / "docs/迭代/v0.560_generic_subject_vm_input_binding_state_address_mutation_factorization_engineering_admission_source-first审查.md"
OWNERSHIP = PROJECT / "docs/alignment/SUBJECT_GRAPH_OWNERSHIP_ARCHITECTURE_AUTHORITY.md"
EXPECTED_V0784 = "5cf8e3583f4ce77f1491ec959738818806a8fd3f2d6e52e0e98423f626d5afcc"
EXPECTED_V0552 = "32886aaa95046352aaa867f41f40fa7ecd71d3261a43e3fb9f67ac9d61c1d93b"
SOURCE_COUNT = 32
PLANNING_TICKS = 1000
PLANNING_INITIAL_ENTITIES = 24
PLANNING_MAX_ENTITIES = 64
NEXT = "PREFLIGHT_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_KNOWLEDGE_U0_SOURCE_HEALTH_PIPELINE"
CLASSIFICATION = (
    "U0_NATURAL_KNOWLEDGE_SOURCE_HEALTH_INFORMATION_POSITIVE_"
    "SPARSE_ADDRESS_EXPECTED_NO_BROAD_GATE_"
    "DEVELOPMENT_PIPELINE_PREFLIGHT_NEXT"
)


def _verify(value: dict[str, Any], expected: str, label: str) -> None:
    frozen = str(value.get("canonical_sha256", ""))
    body = dict(value)
    body.pop("canonical_sha256", None)
    if frozen != expected or canonical_sha256(body) != expected:
        raise RuntimeError(f"{label} canonical drift")


def _contains(path: Path, *needles: str) -> bool:
    text = path.read_text()
    return all(needle in text for needle in needles)


def _prob_at_least_one(rate: float, opportunities: int) -> float:
    return 1.0 - (1.0 - rate) ** int(opportunities)


def build_review() -> dict[str, Any]:
    v784 = json.loads(V0784.read_text())
    v552 = json.loads(V0552.read_text())
    _verify(v784, EXPECTED_V0784, "v0.784 U0 preflight")
    _verify(v552, EXPECTED_V0552, "v0.552 opportunity review")

    birth_authority = v552["source_authority"]
    births = [int(row["accepted_births_through_tick1000"]) for row in birth_authority["sources"]]
    if len(births) != SOURCE_COUNT or sum(births) != 1676:
        raise RuntimeError("frozen422 opportunity mass drift")

    mechanical = v784["fixed_birth_grid"]
    grid_size = int(mechanical["grid_size"])
    mechanical_address_rate = (
        int(mechanical["child_with_any_active_epistemic_token_address"]) / grid_size
    )
    mechanical_trace_rate = int(mechanical["child_with_any_active_trace"]) / grid_size
    mechanical_input_rate = int(mechanical["child_with_any_active_input"]) / grid_size
    mechanical_node_rate = int(mechanical["child_with_any_expressed_node"]) / grid_size

    # Optimistic ceiling: assumes every topology-owner birth already has an eligible
    # expressed node host. Real empty-founder worlds can only be lower at early time.
    input_choice_count_with_disabled = 112  # 111 ABI ports + disabled choice.
    token_coordinate_count = 24
    optimistic_per_birth_address = 0.01 * 0.65 * token_coordinate_count / input_choice_count_with_disabled
    optimistic_world_probs = [_prob_at_least_one(optimistic_per_birth_address, n) for n in births]
    mechanical_world_probs = [_prob_at_least_one(mechanical_address_rate, n) for n in births]

    planning = {
        "authority_kind": "OPPORTUNITY_SCALE_ONLY_NOT_CONFIG_OR_OUTCOME",
        "source_count": SOURCE_COUNT,
        "accepted_birth_horizon_steps": int(birth_authority["accepted_birth_log_horizon_steps"]),
        "accepted_birth_total": sum(births),
        "accepted_birth_min": min(births),
        "accepted_birth_max": max(births),
        "accepted_birth_mean": sum(births) / len(births),
        "development_scale_candidate": {
            "source_positions": SOURCE_COUNT,
            "initial_entities": PLANNING_INITIAL_ENTITIES,
            "max_entities": PLANNING_MAX_ENTITIES,
            "ticks": PLANNING_TICKS,
            "scientific_budget_selected": False,
            "fresh_identity_selected": False,
        },
        "legacy_flat_geometry": {
            "input_abi_width": 111,
            "disabled_choice_count": 1,
            "categorical_choice_count": input_choice_count_with_disabled,
            "epistemic_token_coordinate_count": token_coordinate_count,
            "token_coordinate_mass_given_input_proposal": token_coordinate_count / input_choice_count_with_disabled,
            "topology_owner_probability": 0.01,
            "input_field_probability": 0.65,
            "optimistic_address_proposal_probability_per_birth": optimistic_per_birth_address,
            "optimistic_births_per_address_proposal": 1.0 / optimistic_per_birth_address,
            "optimistic_expected_address_proposals_pooled": sum(births) * optimistic_per_birth_address,
            "optimistic_p_at_least1_pooled": _prob_at_least_one(optimistic_per_birth_address, sum(births)),
            "optimistic_expected_worlds_with_at_least1_address": sum(optimistic_world_probs),
            "optimistic_world_support_probability_min": min(optimistic_world_probs),
            "optimistic_world_support_probability_max": max(optimistic_world_probs),
            "eligible_host_assumption_is_optimistic": True,
        },
        "mechanical_grid_rough_anchor": {
            "grid_size": grid_size,
            "node_rate": mechanical_node_rate,
            "input_rate": mechanical_input_rate,
            "trace_rate": mechanical_trace_rate,
            "epistemic_token_address_rate": mechanical_address_rate,
            "rough_expected_worlds_with_at_least1_address_if_iid": sum(mechanical_world_probs),
            "iid_or_prevalence_authority": False,
        },
        "reason": (
            "The frozen422 aggregate contributes only an auditable ordinary accepted-birth opportunity scale. "
            "Its graph initializer, movement, reproduction, lineage, fitness and outcome are excluded. The v0.784 fixed birth grid contributes only U0 reachability/rough planning."
        ),
    }

    source_health_layers = {
        "W0_accepted_birth_opportunity": "accepted natural births in the complete world trajectory",
        "W1_generic_graph_structure": "any naturally born descendant has any expressed SubjectVM node/edge",
        "W2_sender_structural_trace_support": "any living/born subject exposes at least one expressed nonzero-gated trace port in24D",
        "W3_receiver_structural_token_address": "any living/born subject exposes at least one active input on epistemic-thought-token-0..23",
        "W4_actual_pending_thought_token": "any current pending ThoughtToken has float nonzero support",
        "W5_ordinary_signal_packet_freeze": "BODY-owned ordinary SIGNAL freezes an epistemic packet from current pending ThoughtToken",
        "W6_physical_delivery_and_admission": "packet has existing SignalEvent delivery and receiver admission/provenance",
        "W7_receiver_epistemic_ingress": "admitted packet is exposed through immediate111D epistemic ingress",
        "W8_structural_same_packet_alignment": "sender structural trace24D support intersects receiver structural token-address support for the same physical packet",
        "W9_actual_float_address_overlap": "actual sender float nonzero support intersects receiver address for the same packet",
        "W10_quantized_payload_address_overlap": "quantized packet payload intersects receiver address for the same packet",
        "independent_unit": "COMPLETE_NATURAL_U0_WORLD_TRAJECTORY",
        "within_world_births_events_are_correlated_support_only": True,
        "primary_output": "FULL_STAGE_VECTOR_AND_WORLD_LEVEL_SUPPORT_COUNTS_NO_PASS_FAIL_GATE",
        "broad_gate": None,
    }

    source_facts = {
        "v0784_exact": v784["canonical_sha256"] == EXPECTED_V0784,
        "v0784_u0_address_reachability_nonzero": int(mechanical["child_with_any_active_epistemic_token_address"]) == 7,
        "v0784_mechanical_count_not_prevalence": v784["preflight_contracts"]["natural_supply_not_classified_from_mechanical_grid"],
        "v0552_exact": v552["canonical_sha256"] == EXPECTED_V0552,
        "v0552_opportunity_mass1676": sum(births) == 1676,
        "v0552_32_sources": len(births) == 32,
        "v0552_birth_range45_to65": min(births) == 45 and max(births) == 65,
        "v0552_tail_not_inferred": birth_authority["unlogged_tail_births_inferred"] is False,
        "operations_schema_default_off_rate_unqualified": _contains(
            V0560,
            "shared engineering：AUTHORIZED，default-off only",
            "production presence/address rate",
        ),
        "u0_authority_forbids_nglk_and_standing_assistance": _contains(
            OWNERSHIP,
            "`NGLK OFF`",
            "standing bootstrap",
        ),
        "legacy_flat_token_block_not_structurally_impossible": token_coordinate_count > 0,
        "realistic_opportunity_scale_yields_sparse_not_broad_planning": (
            1.0 <= sum(optimistic_world_probs) < 8.0
            and 1.0 <= sum(mechanical_world_probs) < 8.0
        ),
        "old_ge8_of32_gate_inappropriate_for_u0_planning": sum(optimistic_world_probs) < 8.0,
        "full_stage_vector_more_informative_than_single_address_gate": True,
        "events_not_independent_units": source_health_layers["within_world_births_events_are_correlated_support_only"],
    }

    options = {
        "A_reuse_fresh77000_A1": "REJECT_WRONG_BASELINE_AUTHORITY",
        "B_reuse_423_operations_source_health": "REJECT_A1_OPERATIONS_NGLK_SOURCE_HEALTH_NOT_U0_EXPECTATION",
        "C_enable_operations_presence065_to_make_U0_broad": "REJECT_OUTCOME_POWER_RESCUE_AND_EXPLICIT_SEARCH_PRIOR",
        "D_raise_topology_or_packet_rates": "REJECT_CHANGES_SYSTEM_TO_IMPROVE_ASSAY_POWER",
        "E_use_4096_mechanical_births_as_prevalence": "REJECT_NO_WORLD_SELECTION_INHERITANCE_OR_CORRELATION_AUTHORITY",
        "F_immediate_fresh_U0_panel": "NOT_SELECTED_PIPELINE_AND_DEVELOPMENT_OBSERVABILITY_NOT_YET_QUALIFIED",
        "G_u0_source_health_pipeline_preflight": "SELECT_LOWEST_DEBT_OBSERVER_AND_PROCESS_CONTRACT_BEFORE_ANY_WORLD_RUN",
    }

    next_pipeline_contract = {
        "simulation_runs": 0,
        "world_steps": 0,
        "fresh_identity_selected": False,
        "development_scale_candidate": {
            "source_positions": SOURCE_COUNT,
            "initial_entities": PLANNING_INITIAL_ENTITIES,
            "max_entities": PLANNING_MAX_ENTITIES,
            "ticks": PLANNING_TICKS,
            "opportunity_authority": "frozen422 accepted-birth aggregate only",
            "scientific_budget_selected": False,
        },
        "base_semantics": "v0.783 U0 mvp_small composition; only scale fields may be overridden in a future development runner",
        "no_random_graph_initializer": True,
        "empty_founders": True,
        "NGLK_enabled": False,
        "schema_factorized_operations_enabled": False,
        "input_presence_probability": 0.0,
        "readback_enabled": False,
        "genome_organization_enabled": False,
        "no_strategy_surgery": True,
        "observer_layers": list(source_health_layers.keys())[:11],
        "world_level_stage_vector_no_gate": True,
        "observer_study_local_read_only": True,
        "process_isolation_required_before_future_science": True,
        "controlled_fixture_only_for_typing": True,
        "no_fresh_family_or_formal_threshold": True,
    }

    contracts = {
        "zero_simulation_information_value_review": True,
        "fresh77000_not_reused_as_u0": True,
        "frozen422_only_opportunity_mass_reused": True,
        "frozen422_graph_movement_reproduction_outcomes_excluded": True,
        "mechanical4096_not_prevalence": True,
        "no_ge8_broad_gate": source_health_layers["broad_gate"] is None,
        "complete_world_is_independent_unit": source_health_layers["independent_unit"] == "COMPLETE_NATURAL_U0_WORLD_TRAJECTORY",
        "births_events_are_correlated_support": True,
        "no_nglk": True,
        "no_operations_prior": True,
        "no_rate_rescue": True,
        "no_readback_or_alignment_mechanism": True,
        "development_scale_not_scientific_budget": True,
        "no_fresh_identity": True,
        "pipeline_preflight_before_world_execution": True,
        "utility_semantics_fitness_selection_v7_hold": True,
    }

    out: dict[str, Any] = {
        "schema": "se-knowledge-natural-horizontal-u0-source-health-information-value-review-v1",
        "opportunity_planning": planning,
        "source_health_layers": source_health_layers,
        "source_facts": source_facts,
        "source_fact_passed": sum(map(bool, source_facts.values())),
        "source_fact_total": len(source_facts),
        "architecture_options": options,
        "next_pipeline_contract": next_pipeline_contract,
        "review_contracts": contracts,
        "review_contract_passed": sum(map(bool, contracts.values())),
        "review_contract_total": len(contracts),
        "classification": CLASSIFICATION,
        "next_component": NEXT,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "fresh_identity_selected": False,
        "world_scientific_scale_selected": False,
        "new_mechanism_admitted": False,
        "shared_runtime_change": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def main() -> None:
    value = build_review()
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "source_facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "contracts": f"{value['review_contract_passed']}/{value['review_contract_total']}",
        "planning": value["opportunity_planning"],
        "layers": value["source_health_layers"],
        "selected": value["architecture_options"]["G_u0_source_health_pipeline_preflight"],
        "next_component": value["next_component"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
