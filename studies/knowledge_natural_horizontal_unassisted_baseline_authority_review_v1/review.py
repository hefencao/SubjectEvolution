from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from studies.knowledge_epistemic_address_profile_composition_preflight_v1.preflight import (
    knowledge_on_f1_cfg,
)
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import (
    canonical_sha256,
)

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
OUT = HERE / "review.json"

V0779 = PROJECT / "studies/knowledge_natural_horizontal_token_payload_address_overlap_panel_v1/assessment.json"
V0780 = PROJECT / "studies/knowledge_natural_horizontal_token_payload_address_local_support_disjoint_attribution_review_v1/review.json"
V0781 = PROJECT / "studies/knowledge_natural_horizontal_token_payload_address_alignment_enrichment_information_value_review_v1/review.json"
TARGET = PROJECT / "studies/knowledge_natural_horizontal_token_payload_address_overlap_panel_v1/target.json"
RAW_CLOSEOUT = PROJECT / "studies/knowledge_natural_horizontal_token_payload_address_overlap_panel_v1/raw_closeout.json"

V0455 = PROJECT / "docs/迭代/v0.455_generic_structural_gene_linkage_recombination_evolvability设计审查.md"
V0465 = PROJECT / "docs/迭代/v0.465_production_f1_intervention_debt_substrate_gradient_scale_source-first审查.md"
V0466 = PROJECT / "docs/迭代/v0.466_horizontal_exchange_emergence_single_parent_knowledge_priority_source-first审查.md"
V0551 = PROJECT / "docs/迭代/v0.551_current-observed_entity_targeted_move_social_unassisted_unified_topology_genesis机械预检.md"
V0603 = PROJECT / "docs/迭代/v0.603_generic_subject_vm_unassisted_architecture_authority_source-first审查.md"
OWNERSHIP_AUTHORITY = PROJECT / "docs/alignment/SUBJECT_GRAPH_OWNERSHIP_ARCHITECTURE_AUTHORITY.md"
GENOME_AUTHORITY = PROJECT / "docs/alignment/SUBJECT_GENOME_DEVELOPMENT_AUTHORITY.md"
F1_SOURCE = PROJECT / "src/se/experiments/catalytic_feedback_network_incubation_f1.py"

EXPECTED_V0779 = "3991adfc1b51fb96134b70b3619d59732db2c24852a123f85539695d0f9ceddd"
EXPECTED_V0780 = "db201d112920129989079d5ec65eae6247a93d6ee544614978fe2237f2df6bf8"
EXPECTED_V0781 = "e0f639f03aacab7c1f10ee36776f22df5c77538d1926fe810d38f6fbe8024414"
EXPECTED_TARGET = "9a863d0158e71c6ba1efe050c8b2d0ad1e292e4e4b156596ac69e11ab000f7f4"
EXPECTED_RAW_CLOSEOUT = "34bfb501fd2fe96cd431707f4436b8c4ed6f216a3d0447d74efd21785227e2c6"

NEXT = "REVIEW_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_KNOWLEDGE_UNASSISTED_BASELINE_COMPOSITION_SOURCE_FIRST"
CLASSIFICATION = (
    "FRESH77000_FORMAL_ZERO_RETAINED_AS_A1_ASSISTED_CONDITIONAL_"
    "NGLK_AND_F1_ASSISTANCE_NOT_U0_AUTHORITY_"
    "UNASSISTED_KNOWLEDGE_BASELINE_COMPOSITION_REVIEW_NEXT"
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


def build_review() -> dict[str, Any]:
    v779 = json.loads(V0779.read_text())
    v780 = json.loads(V0780.read_text())
    v781 = json.loads(V0781.read_text())
    target = json.loads(TARGET.read_text())
    closeout = json.loads(RAW_CLOSEOUT.read_text())
    _verify(v779, EXPECTED_V0779, "v0.779 assessment")
    _verify(v780, EXPECTED_V0780, "v0.780 source review")
    _verify(v781, EXPECTED_V0781, "v0.781 information-value review")
    _verify(target, EXPECTED_TARGET, "fresh77000 target")
    _verify(closeout, EXPECTED_RAW_CLOSEOUT, "fresh77000 raw closeout")

    p = f1.Parameters()
    _, cfg = knowledge_on_f1_cfg(seed=77000101)
    svm = cfg.subject_vm
    topology = svm.topology_evolution
    f1_source = F1_SOURCE.read_text()

    historical_authority = {
        "nglk_admission_trigger_was_specific_f1_colocation_bottleneck": _contains(
            V0455,
            "8个expressed nodes下，两类独立uniform node-local mutation恰好落同一host概率只有 `1/8`",
            "准入的最小机制：node-local birth mutation host linkage",
        ),
        "nglk_role_neutral_default_off_contract_was_real": _contains(
            V0455,
            "default-off",
            "单字段host marginal仍uniform",
            "改变的只有跨字段host covariance",
        ),
        "v0465_demoted_nglk_from_unassisted_baseline": _contains(
            V0465,
            "EXPERIMENTAL_GENERIC_LINKAGE_CONTROL_NOT_UNASSISTED_BASELINE",
            "NGLK OFF 作为无辅助 baseline",
        ),
        "v0465_demoted_fixed_scaffold_and_standing_bootstrap": _contains(
            V0465,
            "STUDY_ONLY_INITIALIZATION_DO_NOT_PROMOTE_TO_NATURAL_EVOLUTION",
            "SUPPLY_PROBE_ONLY_NOT_ECOLOGICAL_INHERITANCE",
        ),
        "v0466_records_nglk_as_experimental_linkage_scaffold": _contains(
            V0466,
            "NGLK：保留为 experimental linkage scaffold",
            "不再属于 unassisted evolutionary baseline",
        ),
        "v0551_mechanically_qualifies_empty_founder_nglk_off_genesis": _contains(
            V0551,
            "NGLK=`OFF`",
            "3/3从empty长出current unified graph",
        ),
        "v0603_defines_u0_nglk_off_and_a1_nglk_on": _contains(
            V0603,
            "U0：unassisted architecture baseline",
            "NGLK OFF",
            "A1：assisted source-health / causal control",
            "NGLK ON",
        ),
        "v0603_names_later_fixed8_nglk_reentry_authority_failure": _contains(
            V0603,
            "fixed8/NGLK 后续重新进入主线构成 authority propagation failure",
        ),
        "long_term_ownership_authority_u0_nonregression_exact": _contains(
            OWNERSHIP_AUTHORITY,
            "Unassisted baseline non-regression authority",
            "`NGLK OFF`",
            "`0.75 × 3 generations` standing bootstrap",
            "NGLK ON",
            "A1 结果本身可以完全有效，但 claim 只能是 **conditional on assisted substrate**",
        ),
        "genome_authority_limits_nglk_to_local_bridge": _contains(
            GENOME_AUTHORITY,
            "NGLK 只是同一 node 上 mutation host covariance 的局部 bridge",
            "不能替代 chromosome-level organization",
        ),
    }

    current_f1_assistance = {
        "nglk_enabled": bool(svm.node_local_mutation_linkage.enabled),
        "nglk_schema": str(svm.node_local_mutation_linkage.schema),
        "standing_variation_generations": int(p.standing_variation_generations),
        "standing_topology_owner_probability": float(p.standing_topology_mutation_probability),
        "standing_topology_field_probability": float(p.standing_topology_field_mutation_probability),
        "ecological_topology_owner_probability": float(p.ecological_topology_mutation_probability),
        "ecological_topology_field_probability": float(p.ecological_topology_field_mutation_probability),
        "node_expression_probability": float(topology.node_expression_probability),
        "node_output_probability": float(topology.node_output_probability),
        "edge_expression_probability": float(topology.edge_expression_probability),
        "max_expressed_nodes": int(topology.max_expressed_nodes),
        "max_expressed_edges": int(topology.max_expressed_edges),
        "policy_mutation_probability": float(cfg.policy.mutation_probability),
        "policy_mutation_std": float(cfg.policy.mutation_std),
        "fixed_scaffold_called_before_standing_generations": (
            "bootstrap = prime_role_free_mixing_standing_variation(runtime, parent, seed=seed)"
            in f1_source
        ),
        "standing_structural_copy_into_real_founders": (
            "for name in destination.structural_array_names():" in f1_source
            and "getattr(destination, name)[rows] = getattr(source, name)[parent]" in f1_source
        ),
        "inherited_strategy_shortcut_neutralized_before_world": (
            "initial_strategy_shortcut_audit = _neutralize_inherited_strategy_shortcut(sim, initial)"
            in f1_source
        ),
        "strategy_slice_zeroed": (
            "sim.entities.genotype[" in f1_source
            and "sim.policy.STRATEGY_START : sim.policy.STRATEGY_STOP" in f1_source
            and "] = np.float32(0.0)" in f1_source
        ),
        "f1_source_labels_standing_as_outcome_free_bootstrap": (
            "Fast, outcome-free bootstrap used only to create broad initial standing variation."
            in f1_source
        ),
    }

    fresh77000_identity = {
        "target_canonical_sha256": target["canonical_sha256"],
        "fixture_kind": target["fixture_kind"],
        "source_count": int(target["source_count"]),
        "raw_formal_invocation_count": int(closeout["formal_invocation_count"]),
        "formal_s0_support": int(v779["source_gate"]["support"]),
        "formal_s0_passed": bool(v779["source_gate"]["passed"]),
        "formal_s3_support": int(v779["primary_breadth"]["support"]),
        "formal_s3_classification": str(v779["primary_breadth"]["classification"]),
        "v0780_sparse_geometry_conditional_diagnostic": (
            float(v780["basis_permutation_diagnostic"]["monte_carlo"]["sender_event"]["zero_fraction"])
        ),
        "v0781_structural_sender_mask_missing": not bool(
            v781["structural_mask_source_audit"]["frozen_raw_has_sender_structural_trace_mask"]
        ),
    }

    source_facts = {
        "all_historical_authority_checks_pass": all(historical_authority.values()),
        "fresh77000_formal_zero_exact": (
            fresh77000_identity["formal_s0_support"] == 23
            and fresh77000_identity["formal_s0_passed"] is True
            and fresh77000_identity["formal_s3_support"] == 0
            and fresh77000_identity["formal_s3_classification"] == "ZERO"
        ),
        "fresh77000_single_use_preserved": fresh77000_identity["raw_formal_invocation_count"] == 1,
        "current_knowledge_f1_nglk_on": current_f1_assistance["nglk_enabled"] is True,
        "current_knowledge_f1_standing075x3": (
            current_f1_assistance["standing_variation_generations"] == 3
            and current_f1_assistance["standing_topology_owner_probability"] == 0.75
        ),
        "current_knowledge_f1_fixed_morphology_surface": (
            current_f1_assistance["node_expression_probability"] == 0.0
            and current_f1_assistance["node_output_probability"] == 0.0
            and current_f1_assistance["edge_expression_probability"] == 0.0
            and current_f1_assistance["max_expressed_nodes"] == 8
            and current_f1_assistance["max_expressed_edges"] == 8
        ),
        "current_knowledge_f1_calls_fixed_scaffold": current_f1_assistance[
            "fixed_scaffold_called_before_standing_generations"
        ],
        "current_knowledge_f1_structural_copies_bootstrap_into_founders": current_f1_assistance[
            "standing_structural_copy_into_real_founders"
        ],
        "current_knowledge_f1_strategy_surgery": (
            current_f1_assistance["inherited_strategy_shortcut_neutralized_before_world"]
            and current_f1_assistance["strategy_slice_zeroed"]
            and current_f1_assistance["policy_mutation_probability"] == 0.0
        ),
        "fresh77000_is_a1_assisted_by_current_authority": True,
        "v0780_sparse_geometry_diagnostic_still_valid_conditionally": (
            0.05 <= fresh77000_identity["v0780_sparse_geometry_conditional_diagnostic"] <= 0.25
        ),
        "v0781_measurement_gap_still_valid_conditionally": fresh77000_identity[
            "v0781_structural_sender_mask_missing"
        ],
    }

    interpretation_overlay = {
        "v0779_formal_raw_and_classification": "RETAIN_EXACT",
        "v0779_external_validity": "A1_ASSISTED_F1_CONDITIONAL_NOT_U0_UNASSISTED_NATURAL",
        "v0780_sparse_geometry_plausibility": "RETAIN_AS_A1_CONDITIONAL_DIAGNOSTIC",
        "v0780_structural_anticorrelation_not_identified": "RETAIN_AS_A1_CONDITIONAL",
        "v0780_hard_missing_alignment_owner_not_supported": "WITHHOLD_FOR_U0; NGLK_ASSISTANCE_CANNOT_BE_POSITIVE_U0_EVIDENCE",
        "v0781_structural_mask_identifiability_gap": "RETAIN_MECHANICALLY",
        "v0781_assisted_f1_structural_observer_next": "PAUSE_BEFORE_EXECUTION",
        "fresh77000_rerun": "FORBIDDEN_CONSUMED",
    }

    architecture_options = {
        "A_continue_assisted_F1_structural_observer_as_natural": "REJECT_AUTHORITY_REGRESSION",
        "B_turn_off_NGLK_only_keep_fixed8_standing_strategy_surgery": "REJECT_STILL_A1_ASSISTED",
        "C_keep_NGLK_because_role_neutral": "REJECT_ROLE_NEUTRALITY_DOES_NOT_ERASE_FIXED_COVARIANCE_INTERVENTION_DEBT",
        "D_delete_NGLK_shared_runtime": "REJECT_UNNECESSARY; KEEP_DEFAULT_OFF_LABELED_EVOLVABILITY_TREATMENT_CONTROL",
        "E_add_stronger_alignment_owner_or_lifetime_port_retarget": "REJECT_NO_U0_GAP_IDENTIFIED",
        "F_restore_U0_knowledge_baseline_composition": (
            "SELECT: preserve ordinary Knowledge physical packet/ingress questions while replacing assisted SubjectVM genesis/search assumptions with empty-founder generic topology/trace, NGLK OFF, no fixed standing bootstrap or strategy surgery"
        ),
    }

    u0_next_contract = {
        "review_only_first": True,
        "start_from_true_empty_subject_vm": True,
        "generic_de_novo_topology_and_trace_owner_only": True,
        "NGLK_enabled": False,
        "fixed8_scaffold": False,
        "standing_high_rate_bootstrap": False,
        "structural_copy_from_bootstrap_runtime": False,
        "inherited_strategy_neutralization": False,
        "task_or_joint_classifier_in_fitness_or_mutation": False,
        "knowledge_transport_and_ingress_may_be_reused_only_if_ordinary_and_role_neutral": True,
        "f1_world_orchestration_reuse_requires_separate_source_ownership_audit": True,
        "fresh_source_count_selected": False,
        "fresh_identity_selected": False,
        "mechanism_admitted": False,
    }

    contracts = {
        "zero_simulation_authority_review": True,
        "no_fresh_execution": True,
        "fresh77000_never_rerun": True,
        "historical_raw_not_rewritten": True,
        "v0779_numeric_zero_not_retracted": True,
        "v0779_natural_scope_demoted_to_a1_conditional": True,
        "v0780_nglk_positive_u0_evidence_retracted": True,
        "v0780_sparse_geometry_diagnostic_preserved_conditionally": True,
        "v0781_measurement_gap_preserved": True,
        "assisted_observer_execution_paused": True,
        "role_neutral_nglk_not_equated_with_unassisted": True,
        "nglk_code_deletion_not_required": True,
        "u0_requires_nglk_off": True,
        "u0_requires_no_fixed_scaffold_or_standing_bootstrap": True,
        "u0_requires_no_strategy_surgery": True,
        "no_new_alignment_mechanism": True,
        "no_rate_horizon_seed_rescue": True,
        "shared_runtime_change_false": True,
        "utility_semantics_fitness_selection_v7_hold": True,
    }

    conclusion = (
        "NGLK is role-neutral in implementation but was admitted specifically to remove an F1 same-node co-location combinatorial penalty, and same-identity evidence later showed it causally created the targeted downstream structural supply. "
        "The project subsequently demoted NGLK to an assisted evolvability treatment/control and established an unassisted U0 authority requiring empty founders, generic de-novo morphology, NGLK off, no fixed8 scaffold, no 0.75x3 standing bootstrap, and no inherited-strategy surgery. "
        "Fresh77000 nevertheless executes the F1 path with fixed scaffold, standing bootstrap, NGLK on, frozen expression/output morphology and strategy neutralization. Therefore its formal S3 ZERO remains valid only conditional on that A1 substrate; it is not unassisted natural authority. "
        "The v0.780 sparse-geometry diagnostic remains useful conditionally, but NGLK cannot be cited as positive evidence against a U0 organization/search-geometry gap. The next action is to restore U0 baseline composition for natural horizontal Knowledge before any structural observer, new fresh panel, parameter rescue or alignment mechanism."
    )

    out: dict[str, Any] = {
        "schema": "se-knowledge-natural-horizontal-unassisted-baseline-authority-review-v1",
        "historical_authority": historical_authority,
        "current_f1_assistance": current_f1_assistance,
        "fresh77000_identity": fresh77000_identity,
        "source_facts": source_facts,
        "source_fact_passed": sum(map(bool, source_facts.values())),
        "source_fact_total": len(source_facts),
        "interpretation_overlay": interpretation_overlay,
        "architecture_options": architecture_options,
        "u0_next_contract": u0_next_contract,
        "review_contracts": contracts,
        "review_contract_passed": sum(map(bool, contracts.values())),
        "review_contract_total": len(contracts),
        "classification": CLASSIFICATION,
        "scientific_conclusion": conclusion,
        "next_component": NEXT,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "fresh77000_reruns": 0,
        "shared_runtime_change": False,
        "new_mechanism_admitted": False,
        "fresh_identity_selected": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def main() -> None:
    out = build_review()
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "source_facts": f"{out['source_fact_passed']}/{out['source_fact_total']}",
        "contracts": f"{out['review_contract_passed']}/{out['review_contract_total']}",
        "fresh77000_scope": out["interpretation_overlay"]["v0779_external_validity"],
        "nglk_disposition": out["architecture_options"]["D_delete_NGLK_shared_runtime"],
        "selected": out["architecture_options"]["F_restore_U0_knowledge_baseline_composition"],
        "next_component": out["next_component"],
        "canonical_sha256": out["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
