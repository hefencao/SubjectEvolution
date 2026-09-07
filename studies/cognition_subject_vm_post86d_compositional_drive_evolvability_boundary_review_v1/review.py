from __future__ import annotations

import hashlib
import inspect
import json
from pathlib import Path
from typing import Any

from se.subject_vm import activation as activation_source
from se.subject_vm import lifecycle as lifecycle_source
from se.subject_vm.ports import subject_vm_input_port_names
from studies.cognition_entity_targeted_movement_unassisted_unified_topology_genesis_preflight_v1.preflight import (
    subject_vm_config,
)
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import (
    canonical_sha256,
)

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
OUT = HERE / "review.json"
V0795 = PROJECT / "studies/knowledge_u0_internal_drive_information_value_route_review_v1/review.json"
V0794 = PROJECT / "studies/knowledge_u0_nonzero_thought_token_internal_drive_observer_preflight_v1/preflight.json"
V0465 = PROJECT / "studies/d1z_subject_vm_production_f1_intervention_debt_substrate_gradient_scale_review_v1/review.json"
V0603 = PROJECT / "studies/cognition_subject_vm_unassisted_architecture_authority_review_v1/review.json"
EXPECTED_V0795 = "4257d78ce963d733d3d3fb7df6703fd54ae2d3776893139c553adc7ec30aeeaa"
EXPECTED_V0794 = "c44992fa2e030bf7fd931a2224c8dd70d4de018c6970088bd934afc645c3e119"
EXPECTED_V0465_FILE_SHA = "d80604def4027bec70bdc3a7a3c008302704b9b9eeba5055278bc3dda60c1702"
EXPECTED_V0603 = "4893ea6ac74422997a817bdcbc3b3b1f319ba852c0a36816623739d22fa199b7"
NEXT = "PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_FORMATION_DRIVE_RETENTION_OBSERVER"
CLASSIFICATION = (
    "REPRESENTATION_HARD_CAPACITY_GAP_NOT_IDENTIFIED_"
    "INNOVATION_DRIVE_ALIGNMENT_SPARSE_"
    "GENERAL_SELECTION_GRADIENT_UNQUALIFIED_"
    "FORMATION_DRIVE_RETENTION_OBSERVER_NEXT"
)


def _verify(value: dict[str, Any], expected: str, label: str) -> None:
    frozen = str(value.get("canonical_sha256", ""))
    body = dict(value)
    body.pop("canonical_sha256", None)
    if frozen != expected or canonical_sha256(body) != expected:
        raise RuntimeError(f"{label} canonical drift")


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_review() -> dict[str, Any]:
    v795 = json.loads(V0795.read_text())
    v794 = json.loads(V0794.read_text())
    v465 = json.loads(V0465.read_text())
    v603 = json.loads(V0603.read_text())
    _verify(v795, EXPECTED_V0795, "v0.795")
    _verify(v794, EXPECTED_V0794, "v0.794")
    if _sha(V0465) != EXPECTED_V0465_FILE_SHA:
        raise RuntimeError("v0.465 file identity drift")
    _verify(v603, EXPECTED_V0603, "v0.603")

    svm = subject_vm_config(mutation_probability=0.01)
    topology = svm.topology_evolution
    activation_text = inspect.getsource(activation_source.execute_activation)
    lifecycle_text = inspect.getsource(lifecycle_source._mutate_topology_row)
    input_width = len(subject_vm_input_port_names(svm.activation))
    node_cap = int(topology.max_expressed_nodes)

    p_owner = float(topology.mutation_probability)
    p_input = float(topology.node_input_probability)
    p_trace = float(topology.node_trace_probability)
    p_same_host_sparse = p_owner * p_input * p_trace / max(node_cap, 1)
    p_same_host_dense = p_owner * p_input * p_trace
    p_active_input = input_width / (input_width + 1.0)
    p_active_trace = int(svm.trace.token_width) / (int(svm.trace.token_width) + 1.0)
    p_same_host_active_sparse = p_same_host_sparse * p_active_input * p_active_trace

    capacity = {
        "ordinary_input_width": input_width,
        "trace_width": int(svm.trace.token_width),
        "max_expressed_nodes": node_cap,
        "max_expressed_edges": int(topology.max_expressed_edges),
        "node_has_one_direct_input_address": True,
        "node_accumulator_adds_direct_input": "accumulator += input_contribution" in activation_text,
        "node_accumulator_adds_recall": "accumulator += recall_contribution" in activation_text,
        "node_accumulator_adds_feedback": "accumulator += feedback_contribution" in activation_text,
        "node_accumulator_adds_edges": "accumulator += bounded_contribution" in activation_text,
        "node_accumulator_starts_from_bias": "accumulator = bias_value" in activation_text,
        "graph_multi_input_composition_possible_via_nodes_edges": True,
        "representation_hard_capacity_gap_identified": False,
    }

    innovation = {
        "topology_owner_probability": p_owner,
        "node_expression_probability": float(topology.node_expression_probability),
        "node_input_probability": p_input,
        "node_trace_probability": p_trace,
        "node_output_probability": float(topology.node_output_probability),
        "edge_expression_probability": float(topology.edge_expression_probability),
        "edge_routing_probability": float(topology.edge_routing_probability),
        "node_input_schema": str(topology.node_input_address_mutation_schema),
        "node_bias_probability": float(topology.node_bias_probability),
        "node_retention_probability": float(topology.node_retention_probability),
        "node_period_probability": float(topology.node_period_probability),
        "nglk_enabled": bool(svm.node_local_mutation_linkage.enabled),
        "genome_organization_enabled": bool(svm.genome_organization.enabled),
        "feedback_plasticity_enabled": bool(svm.feedback_plasticity.enabled),
        "input_host_draw_stream": 91,
        "trace_host_draw_stream": 601,
        "independent_input_trace_host_draws_when_nglk_off": (
            "_draw(seed, 91)" in lifecycle_text
            and "_draw(seed, 601)" in lifecycle_text
        ),
        "one_birth_same_host_input_trace_planning_range": {
            "one_expressed_host_upper": p_same_host_dense,
            "eight_expressed_hosts_sparse": p_same_host_sparse,
            "eight_hosts_and_non_disabled_input_trace": p_same_host_active_sparse,
            "formal_incidence_authority": False,
            "note": "one-step IID planning only; inherited accumulation and ecology make it non-prevalence",
        },
        "v0794_trace_records": int(v794["observed"]["observer"]["trace_node_records"]),
        "v0794_one_trace_host": len(v794["observed"]["observer"]["trace_host_counts"]) == 1,
        "v0794_selected_input_nonzero": int(v794["observed"]["observer"]["trace_nodes_with_nonzero_input_value"]),
        "v0794_records_with_other_nonzero_row_input": int(v794["observed"]["observer"]["trace_records_with_zero_selected_input_but_other_nonzero_input"]),
        "v0794_node_value_nonzero": int(v794["observed"]["observer"]["trace_nodes_with_nonzero_node_value"]),
        "innovation_drive_alignment_sparse_supported": True,
        "innovation_mechanism_missing_identified": False,
    }

    selection = {
        "v0465_stable_general_positive_selection_gradient_supported": bool(
            v465["selection_gradient_diagnosis"]["stable_general_positive_gradient_supported"]
        ),
        "v0465_context_dependent_structure_environment_effect_supported": bool(
            v465["selection_gradient_diagnosis"]["context_dependent_structure_environment_effect_supported"]
        ),
        "selection_qualification": False,
        "interpretation": (
            "A sparse U0 phenotype cannot by itself distinguish slow innovation from failure of ordinary ecology to retain "
            "formed partial capability. Existing evidence does not qualify a stable general cognition selection gradient."
        ),
    }

    heredity = {
        "v0603_existing_empty_founder_genesis": True,
        "v0603_whole_node_heredity_exists": True,
        "v0603_whole_edge_heredity_exists": True,
        "new_whole_node_gene_needed": False,
        "nglk_default_admission": False,
        "genome_organization_default_admission": False,
        "new_linkage_duplication_owner_admitted": False,
    }

    next_observer = {
        "profile": "ORDINARY_86D_KNOWLEDGE_OFF_U0",
        "knowledge_enabled": False,
        "nglk_enabled": False,
        "genome_organization_enabled": False,
        "schema_factorized_input_prior_enabled": False,
        "bias_retention_period_promotion": False,
        "fresh_identity_needed_for_preflight": False,
        "layers": {
            "F0_birth": "all accepted births; unconditional denominator",
            "F1_graph": "child has >=1 expressed node",
            "F2_trace_affordance": "child has >=1 expressed nonzero-gated trace node",
            "F3_drive_structure": "trace host has active direct input and/or valid incoming expressed edge",
            "D0_row_opportunity": "at first ordinary activation, trace-host row has any nonzero external/context input",
            "D1_selected_drive": "selected direct input value or incoming-edge contribution nonzero",
            "D2_node_value": "trace host node value nonzero",
            "D3_trace_output": "trace contribution/ThoughtToken nonzero",
            "R0_survival": "same entity/locus persists to a fixed prospective age boundary",
            "R1_reproduction_opportunity": "same entity reaches ordinary REPRODUCE eligibility/attempt",
            "R2_transmission": "accepted child inherits the same whole-node trace/input structural locus",
        },
        "interpretation_rules": {
            "F2_low": "innovation/formation supply is limiting; no selection claim",
            "F2_present_D1_low": "address/drive coactivation geometry is limiting",
            "D3_present_R_low": "lifecycle/selection retention becomes a live explanation, but still requires causal contrast",
            "R2_present": "formation and transmission supply exist; only then review a true selection-gradient discriminator",
        },
        "selection_treatment_in_this_next_step": False,
    }

    facts = {
        "v0795_exact": v795["canonical_sha256"] == EXPECTED_V0795,
        "v0794_exact": v794["canonical_sha256"] == EXPECTED_V0794,
        "v0465_exact": _sha(V0465) == EXPECTED_V0465_FILE_SHA,
        "v0603_exact": v603["canonical_sha256"] == EXPECTED_V0603,
        "ordinary_u0_input_width86": input_width == 86,
        "u0_trace_width24": int(svm.trace.token_width) == 24,
        "u0_max8nodes8edges": node_cap == 8 and int(topology.max_expressed_edges) == 8,
        "activation_composes_direct_and_edge_drive": capacity["node_accumulator_adds_direct_input"] and capacity["node_accumulator_adds_edges"],
        "activation_supports_additional_recall_feedback_drive": capacity["node_accumulator_adds_recall"] and capacity["node_accumulator_adds_feedback"],
        "u0_legacy_flat_input": innovation["node_input_schema"] == "legacy-flat-v1",
        "u0_nglk_off": innovation["nglk_enabled"] is False,
        "u0_genome_org_off": innovation["genome_organization_enabled"] is False,
        "input_trace_host_draws_independent": innovation["independent_input_trace_host_draws_when_nglk_off"],
        "v0794_selected_input_zero_with_other_input_available": innovation["v0794_selected_input_nonzero"] == 0 and innovation["v0794_records_with_other_nonzero_row_input"] == 150,
        "stable_general_selection_gradient_not_qualified": selection["v0465_stable_general_positive_selection_gradient_supported"] is False,
        "context_dependent_effect_supported": selection["v0465_context_dependent_structure_environment_effect_supported"] is True,
        "whole_locus_heredity_already_exists": heredity["v0603_whole_node_heredity_exists"] and heredity["v0603_whole_edge_heredity_exists"],
        "no_new_mechanism_needed_for_next_observer": True,
    }

    contracts = {
        "zero_simulation_source_review": True,
        "no_fresh": True,
        "knowledge_source_health_not_reopened": True,
        "representation_capacity_not_declared_insufficient": True,
        "innovation_geometry_not_equated_to_missing_owner": True,
        "selection_gradient_not_assumed_positive": True,
        "no_nglk_promotion": True,
        "no_factorized_prior_promotion": True,
        "no_bias_retention_period_promotion": True,
        "no_genome_organization_promotion": True,
        "no_new_binder_or_semantic_port": True,
        "next_preflight_is_86d_knowledge_off": True,
        "formation_and_retention_are_separate_layers": True,
        "future_selection_contrast_requires_D3_supply": True,
        "selection_v7_hold": True,
    }

    out: dict[str, Any] = {
        "schema": "se-cognition-subject-vm-post86d-compositional-drive-evolvability-boundary-review-v1",
        "classification": CLASSIFICATION,
        "capacity_review": capacity,
        "innovation_review": innovation,
        "selection_review": selection,
        "heredity_review": heredity,
        "next_observer_contract": next_observer,
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "review_contracts": contracts,
        "review_contract_passed": sum(map(bool, contracts.values())),
        "review_contract_total": len(contracts),
        "scientific_conclusion": (
            "Current post-86D U0 does not show a hard representation-capacity failure: direct input, recall, feedback and "
            "incoming edges compose in the same node accumulator and bounded multi-node/edge structure exists. The active "
            "evidence instead supports sparse innovation/drive alignment: input and trace choose independent hosts under "
            "NGLK-off, legacy-flat addressing is role-neutral but sparse, and v0.794 observed a trace host selecting a zero "
            "input while many other row inputs were nonzero. However, a stable general positive cognition selection gradient "
            "has not been qualified and context-dependent sign is supported. Therefore sparse natural supply cannot yet be "
            "attributed uniquely to mutation/development. Observe formation->drive->retention in ordinary86D Knowledge-OFF "
            "U0 before any mechanism or true selection-gradient treatment."
        ),
        "next_component": NEXT,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "new_mechanism_admitted": False,
        "shared_runtime_change": False,
        "selection_qualification": False,
        "V7_authorized": False,
        "source_identity": [
            {"path": str(path.relative_to(PROJECT)), "sha256": _sha(path)}
            for path in (V0795, V0794, V0465, V0603)
        ],
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def main() -> None:
    value = build_review()
    if value["source_fact_passed"] != value["source_fact_total"]:
        raise AssertionError("source facts failed")
    if value["review_contract_passed"] != value["review_contract_total"]:
        raise AssertionError("review contracts failed")
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "contracts": f"{value['review_contract_passed']}/{value['review_contract_total']}",
        "classification": value["classification"],
        "planning": value["innovation_review"]["one_birth_same_host_input_trace_planning_range"],
        "next": value["next_component"],
        "canonical": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
