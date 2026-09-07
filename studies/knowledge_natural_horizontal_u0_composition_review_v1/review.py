from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any

from se.cfg import (
    EPISTEMIC_PACKET_SCHEMA,
    KNOWLEDGE_EPISTEMIC_SCHEMA,
    EpistemicPacketConfig,
    load_config,
    validate_config,
)
from se.subject_vm import (
    SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
    SubjectVMEpistemicIngressConfig,
    SubjectVMEpistemicReadbackConfig,
)
from se.subject_vm.config import subject_vm_input_port_width
from studies.cognition_entity_targeted_movement_unassisted_unified_topology_genesis_preflight_v1 import (
    preflight as historical_u0,
)
from studies.knowledge_post_86d_immediate_packet_causal_pipeline_preflight_v1.preflight import (
    _packet_cfg,
)
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import (
    canonical_sha256,
)

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
OUT = HERE / "review.json"
V0782 = PROJECT / "studies/knowledge_natural_horizontal_unassisted_baseline_authority_review_v1/review.json"
OWNERSHIP_AUTHORITY = PROJECT / "docs/alignment/SUBJECT_GRAPH_OWNERSHIP_ARCHITECTURE_AUTHORITY.md"
V0551_DOC = PROJECT / "docs/迭代/v0.551_current-observed_entity_targeted_move_social_unassisted_unified_topology_genesis机械预检.md"
V0560_DOC = PROJECT / "docs/迭代/v0.560_generic_subject_vm_input_binding_state_address_mutation_factorization_engineering_admission_source-first审查.md"
PACKET_ADMISSION = PROJECT / "studies/knowledge_thought_token_packet_shared_implementation_admission_v1/review.json"
MVP = PROJECT / "configs/mvp_small.json"
EXPECTED_V0782 = "a3fd0a23745941defa9bdacb24ccf3b2067aa09e688c7e21cfcfed35b9a6608a"
NEXT = "PREFLIGHT_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_KNOWLEDGE_U0_CONFIG_COMPOSITION"
CLASSIFICATION = (
    "U0_KNOWLEDGE_CONFIG_COMPOSITION_VALID_NO_MECHANISM_GAP_"
    "GENERIC_LEGACY_FLAT_TOPOLOGY_NGLK_OFF_PACKET_INGRESS_ONLY_"
    "MECHANICAL_PREFLIGHT_NEXT"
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


def _u0_subject_vm():
    base = historical_u0.subject_vm_config(mutation_probability=0.01)
    return replace(
        base,
        activation=replace(
            base.activation,
            epistemic_ingress=SubjectVMEpistemicIngressConfig(
                schema=SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
                enabled=True,
            ),
        ),
        epistemic_readback=SubjectVMEpistemicReadbackConfig(),
    )


def _epistemic_knowledge(base_knowledge):
    accepted = _packet_cfg().knowledge
    packet = accepted.epistemic_packet
    return replace(
        base_knowledge,
        enabled=True,
        schema=KNOWLEDGE_EPISTEMIC_SCHEMA,
        initial_content_count=0,
        initial_holders_fraction=0.0,
        holder_capacity_bytes=int(accepted.holder_capacity_bytes),
        attention_slots_per_tick=int(accepted.attention_slots_per_tick),
        transfer_probability=0.0,
        learning_enabled=False,
        policy_influence_enabled=False,
        latent_policy_enabled=False,
        routing_cost_enabled=False,
        working_memory_enabled=False,
        sparse_selection_enabled=False,
        sparse_selection_capacity_schema="fixed-config-topk-v1",
        candidate_tracking_enabled=False,
        epistemic_packet=EpistemicPacketConfig(
            schema=EPISTEMIC_PACKET_SCHEMA,
            enabled=True,
            send_base_energy_cost=float(packet.send_base_energy_cost),
            send_energy_per_byte=float(packet.send_energy_per_byte),
            receive_energy_per_byte=float(packet.receive_energy_per_byte),
            receive_byte_budget_per_tick=int(packet.receive_byte_budget_per_tick),
            damage_probability_per_payload_byte=float(packet.damage_probability_per_payload_byte),
        ),
    )


def build_candidate():
    base = load_config(MVP)
    candidate = replace(
        base,
        subject_vm=_u0_subject_vm(),
        knowledge=_epistemic_knowledge(base.knowledge),
    )
    validate_config(candidate)
    return base, candidate


def build_review() -> dict[str, Any]:
    v782 = json.loads(V0782.read_text())
    _verify(v782, EXPECTED_V0782, "v0.782 authority review")
    packet_admission = json.loads(PACKET_ADMISSION.read_text())
    base, candidate = build_candidate()
    svm = candidate.subject_vm
    topology = svm.topology_evolution
    packet = candidate.knowledge.epistemic_packet

    authority_facts = {
        "v0782_exact": v782["canonical_sha256"] == EXPECTED_V0782,
        "u0_authority_requires_nglk_off": _contains(
            OWNERSHIP_AUTHORITY,
            "Unassisted baseline non-regression authority",
            "`NGLK OFF`",
        ),
        "u0_authority_forbids_standing_bootstrap_and_strategy_surgery": _contains(
            OWNERSHIP_AUTHORITY,
            "standing bootstrap",
            "strategy neutralization",
        ),
        "v0551_qualified_empty_founder_nglk_off_generic_genesis": _contains(
            V0551_DOC,
            "NGLK=`OFF`",
            "3/3从empty长出current unified graph",
        ),
        "operations_schema_was_default_off_and_no_rate_selected": _contains(
            V0560_DOC,
            "shared engineering：AUTHORIZED，default-off only",
            "仍未授权：",
            "production presence/address rate",
        ),
        "packet_shared_implementation_default_off": (
            packet_admission["implementation_contract"]["packet_config"]["enabled_default"]
            is False
        ),
        "packet_transport_uses_existing_information_system": (
            packet_admission["implementation_contract"]["physical_transport"]["event_id_owner"]
            == "InformationSystem.emit_direct"
        ),
        "packet_does_not_add_transport_queue": (
            packet_admission["implementation_contract"]["physical_transport"]["new_queue_allowed"]
            is False
        ),
    }

    exact_unchanged_sections = {
        name: getattr(base, name) == getattr(candidate, name)
        for name in (
            "run",
            "world",
            "environment",
            "entities",
            "information",
            "differentiation",
            "functional_modules",
            "physiology",
            "policy",
            "social",
            "control",
        )
    }

    u0_subject = {
        "enabled": bool(svm.enabled),
        "base_input_width_without_epistemic_ingress": int(
            subject_vm_input_port_width(
                replace(
                    svm.activation,
                    epistemic_ingress=SubjectVMEpistemicIngressConfig(),
                )
            )
        ),
        "input_width_with_epistemic_ingress": int(
            subject_vm_input_port_width(svm.activation)
        ),
        "trace_width": int(svm.trace.token_width),
        "trace_clip": float(svm.trace.token_clip),
        "NGLK_enabled": bool(svm.node_local_mutation_linkage.enabled),
        "genome_organization_enabled": bool(svm.genome_organization.enabled),
        "epistemic_readback_enabled": bool(svm.epistemic_readback.enabled),
        "topology": {
            "enabled": bool(topology.enabled),
            "outer_mutation_probability": float(topology.mutation_probability),
            "node_expression_probability": float(topology.node_expression_probability),
            "node_input_probability": float(topology.node_input_probability),
            "node_input_address_mutation_schema": str(
                topology.node_input_address_mutation_schema
            ),
            "node_input_presence_probability": float(
                topology.node_input_presence_probability
            ),
            "node_trace_probability": float(topology.node_trace_probability),
            "node_output_probability": float(topology.node_output_probability),
            "node_modulation_probability": float(topology.node_modulation_probability),
            "edge_expression_probability": float(topology.edge_expression_probability),
            "edge_routing_probability": float(topology.edge_routing_probability),
            "edge_parameter_probability": float(topology.edge_parameter_probability),
            "max_expressed_nodes": int(topology.max_expressed_nodes),
            "max_expressed_edges": int(topology.max_expressed_edges),
        },
    }

    packet_contract = {
        "schema": str(packet.schema),
        "enabled": bool(packet.enabled),
        "send_base_energy_cost": float(packet.send_base_energy_cost),
        "send_energy_per_byte": float(packet.send_energy_per_byte),
        "receive_energy_per_byte": float(packet.receive_energy_per_byte),
        "receive_byte_budget_per_tick": int(packet.receive_byte_budget_per_tick),
        "damage_probability_per_payload_byte": float(
            packet.damage_probability_per_payload_byte
        ),
        "holder_capacity_bytes": int(candidate.knowledge.holder_capacity_bytes),
        "attention_slots_per_tick": int(candidate.knowledge.attention_slots_per_tick),
        "legacy_transfer_probability": float(candidate.knowledge.transfer_probability),
        "legacy_learning_enabled": bool(candidate.knowledge.learning_enabled),
        "policy_influence_enabled": bool(candidate.knowledge.policy_influence_enabled),
        "latent_policy_enabled": bool(candidate.knowledge.latent_policy_enabled),
        "working_memory_enabled": bool(candidate.knowledge.working_memory_enabled),
        "sparse_selection_enabled": bool(candidate.knowledge.sparse_selection_enabled),
    }

    world_shell = {
        "source": "configs/mvp_small.json",
        "world": json.loads(json.dumps(asdict(base.world))),
        "information": json.loads(json.dumps(asdict(base.information))),
        "policy_schema": str(base.policy.schema),
        "policy_mutation_probability": float(base.policy.mutation_probability),
        "policy_mutation_std": float(base.policy.mutation_std),
        "entity_targeted_movement_mediation_schema": str(
            base.policy.subject_entity_targeted_movement_mediation_schema
        ),
        "reproduction_schema": str(base.entities.reproduction_schema),
        "reproduction_transaction_schema": str(
            base.entities.reproduction_transaction_schema
        ),
        "reproduction_genetic_exchange_schema": str(
            base.entities.reproduction_genetic_exchange_schema
        ),
        "natal_dispersal_schema": str(base.entities.natal_dispersal_schema),
        "scientific_scale_selected": False,
        "reason": (
            "mvp_small is used here only as the least-coupled ordinary production config shell. "
            "Its 5000/8192 population and run horizon are not selected as a future scientific budget."
        ),
    }

    source_facts = {
        "authority_facts_all_pass": all(authority_facts.values()),
        "candidate_validate_config_passes": True,
        "ordinary_nonknowledge_sections_exact": all(exact_unchanged_sections.values()),
        "u0_nglk_off": not u0_subject["NGLK_enabled"],
        "u0_genome_organization_off": not u0_subject["genome_organization_enabled"],
        "u0_readback_off": not u0_subject["epistemic_readback_enabled"],
        "u0_generic_morphology_enabled": (
            u0_subject["topology"]["node_expression_probability"] > 0.0
            and u0_subject["topology"]["node_output_probability"] > 0.0
            and u0_subject["topology"]["edge_expression_probability"] > 0.0
        ),
        "u0_legacy_flat_address_owner_preserved": (
            u0_subject["topology"]["node_input_address_mutation_schema"]
            == "legacy-flat-v1"
            and u0_subject["topology"]["node_input_presence_probability"] == 0.0
        ),
        "epistemic_ingress_only_adds25_ports": (
            u0_subject["base_input_width_without_epistemic_ingress"] == 86
            and u0_subject["input_width_with_epistemic_ingress"] == 111
        ),
        "packet_schema_enabled_exact": (
            packet_contract["schema"] == EPISTEMIC_PACKET_SCHEMA
            and packet_contract["enabled"] is True
        ),
        "legacy_knowledge_routes_off": (
            packet_contract["legacy_transfer_probability"] == 0.0
            and packet_contract["legacy_learning_enabled"] is False
            and packet_contract["policy_influence_enabled"] is False
            and packet_contract["latent_policy_enabled"] is False
            and packet_contract["working_memory_enabled"] is False
            and packet_contract["sparse_selection_enabled"] is False
        ),
        "ordinary_information_physics_preserved": base.information == candidate.information,
        "ordinary_policy_preserved": base.policy == candidate.policy,
        "ordinary_entities_preserved": base.entities == candidate.entities,
        "no_entity_targeted_movement_fixture": (
            world_shell["entity_targeted_movement_mediation_schema"] == "disabled"
        ),
        "no_joint_reproduction_fixture": (
            world_shell["reproduction_transaction_schema"] == "independent-birth-v1"
        ),
        "no_natal_dispersal_fixture": world_shell["natal_dispersal_schema"] == "disabled",
        "future_scientific_scale_unselected": world_shell["scientific_scale_selected"] is False,
    }

    options = {
        "A_keep_F1_and_only_disable_NGLK": "REJECT_STILL_ASSISTED_BY_FIXED_SCAFFOLD_STANDING_BOOTSTRAP_STRATEGY_SURGERY",
        "B_use_schema_factorized_operations_065_in_U0": (
            "REJECT_AS_U0_DEFAULT: shared mechanism is generic/default-off but the operations schema and production rate are an explicit search prior/treatment; do not use it to guarantee epistemic-address supply"
        ),
        "C_reuse_entity_targeted_movement_joint_reproduction_shell": (
            "NOT_SELECTED_FOR_MINIMUM_COUPLING: those ordinary features may be valid elsewhere but are unnecessary for horizontal Knowledge composition"
        ),
        "D_mvp_small_plus_u0_generic_subjectvm_plus_packet_ingress": (
            "SELECT_AS_MINIMUM_CONFIG_COMPOSITION_CANDIDATE"
        ),
        "E_add_readback_alignment_or_lifetime_retarget_mechanism": "REJECT_NO_U0_MECHANISM_GAP_IDENTIFIED",
    }

    next_preflight_contract = {
        "zero_simulation_first": True,
        "base_shell": "configs/mvp_small.json",
        "world_scale_not_scientifically_selected": True,
        "subject_vm_source": "current unified capability plus generic de-novo topology evolution",
        "NGLK_enabled": False,
        "genome_organization_enabled": False,
        "fixed_scaffold": False,
        "standing_bootstrap": False,
        "strategy_surgery": False,
        "input_address_schema": "legacy-flat-v1",
        "input_presence_probability": 0.0,
        "schema_factorized_operations_treatment": False,
        "epistemic_readback_enabled": False,
        "epistemic_packet_enabled": True,
        "epistemic_ingress_enabled": True,
        "ordinary_information_physics_exact": True,
        "ordinary_policy_exact": True,
        "ordinary_entities_exact": True,
        "controlled_packet_fixture_may_only_test_typing": True,
        "empty_founder_birth_mechanics_may_be_used_without_world_steps": True,
        "fresh_identity_selected": False,
        "new_mechanism_admitted": False,
    }

    contracts = {
        "zero_simulation_source_config_review": True,
        "no_fresh_identity": True,
        "no_fresh_execution": True,
        "no_shared_runtime_change": True,
        "no_nglk": True,
        "no_fixed_scaffold": True,
        "no_standing_bootstrap": True,
        "no_strategy_surgery": True,
        "no_operations_prior_in_u0": True,
        "no_readback_or_alignment_mechanism": True,
        "packet_and_ingress_reuse_shared_accepted_owners": True,
        "ordinary_information_not_zeroed_for_control": True,
        "ordinary_policy_and_entities_not_replaced": True,
        "mvp_population_not_selected_as_science_budget": True,
        "mechanical_preflight_before_world_or_fresh": True,
        "utility_semantics_fitness_selection_v7_hold": True,
    }

    out: dict[str, Any] = {
        "schema": "se-knowledge-natural-horizontal-u0-composition-review-v1",
        "authority_facts": authority_facts,
        "exact_unchanged_sections": exact_unchanged_sections,
        "u0_subject_vm": u0_subject,
        "packet_contract": packet_contract,
        "world_shell": world_shell,
        "source_facts": source_facts,
        "source_fact_passed": sum(map(bool, source_facts.values())),
        "source_fact_total": len(source_facts),
        "architecture_options": options,
        "next_preflight_contract": next_preflight_contract,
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
        "shared_runtime_change": False,
        "new_mechanism_admitted": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def main() -> None:
    out = build_review()
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    print(
        json.dumps(
            {
                "source_facts": f"{out['source_fact_passed']}/{out['source_fact_total']}",
                "contracts": f"{out['review_contract_passed']}/{out['review_contract_total']}",
                "candidate": out["architecture_options"]["D_mvp_small_plus_u0_generic_subjectvm_plus_packet_ingress"],
                "u0_subject_vm": out["u0_subject_vm"],
                "unchanged_sections": out["exact_unchanged_sections"],
                "next_component": out["next_component"],
                "canonical_sha256": out["canonical_sha256"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
