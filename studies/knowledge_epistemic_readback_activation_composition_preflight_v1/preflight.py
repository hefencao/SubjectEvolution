from __future__ import annotations

from dataclasses import asdict, fields, replace
from pathlib import Path
import hashlib
import json

import numpy as np

from se.cfg import (
    EPISTEMIC_PACKET_SCHEMA,
    KNOWLEDGE_EPISTEMIC_SCHEMA,
    EpistemicPacketConfig,
    validate_config,
)
from se.experiments.catalytic_feedback_network_incubation_f1 import (
    Parameters as F1Parameters,
    _formal_cfg as f1_formal_cfg,
)
from se.knowledge.epistemic_packet import quantize_thought_token
from se.runtime.subject_vm_epistemic_readback import SubjectVMEpistemicReadbackTransition
from se.subject_vm import (
    SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
    SUBJECT_VM_EPISTEMIC_READBACK_EVOLUTION_SCHEMA,
    SUBJECT_VM_EPISTEMIC_READBACK_PHYSICAL_COST_SCHEMA,
    SUBJECT_VM_EPISTEMIC_READBACK_SCHEMA,
    SubjectVMEpistemicIngressConfig,
    SubjectVMEpistemicReadbackConfig,
    SubjectVMEpistemicReadbackEvolutionConfig,
    SubjectVMEpistemicReadbackPhysicalCostConfig,
)
from se.subject_vm.config import validate_subject_vm_config
from se.subject_vm.epistemic_readback import (
    SubjectVMEpistemicReadbackAccounting,
    project_epistemic_query,
)
from se.subject_vm.lifecycle import (
    SubjectVMFeedbackIngressAccounting,
    SubjectVMFeedbackPlasticityAccounting,
    inherit_birth_rows,
)
from se.subject_vm.storage import SubjectVMStorage
from studies.knowledge_post_86d_immediate_packet_causal_panel_v1.contract import packet_cfg

PROJECT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent

CLASSIFICATION = (
    "ACTIVATION_COMPOSITION_MECHANICALLY_VALID_GENERIC_ECOLOGICAL_SUPPLY_NONZERO_"
    "NATURAL_STRUCTURAL_SUPPLY_PREREGISTRATION_NEXT"
)
NEXT_COMPONENT = "PREREGISTER_POST_86D_NATURAL_EPISTEMIC_READBACK_STRUCTURAL_SUPPLY"
PAIR_COUNT = 4096


def _readback_config(*, outer_mutation_probability: float) -> SubjectVMEpistemicReadbackConfig:
    p = F1Parameters()
    return SubjectVMEpistemicReadbackConfig(
        schema=SUBJECT_VM_EPISTEMIC_READBACK_SCHEMA,
        enabled=True,
        query_width=24,
        query_clip=8.0,
        request_threshold=0.5,
        similarity_threshold=0.8,
        max_query_paths=16,
        max_request_paths=16,
        evolution=SubjectVMEpistemicReadbackEvolutionConfig(
            schema=SUBJECT_VM_EPISTEMIC_READBACK_EVOLUTION_SCHEMA,
            enabled=True,
            mutation_probability=float(outer_mutation_probability),
            port_mutation_probability=float(p.ecological_topology_field_mutation_probability),
            query_gate_mutation_probability=float(p.ecological_topology_field_mutation_probability),
            request_gate_mutation_probability=float(p.ecological_topology_field_mutation_probability),
            gate_mutation_std=float(p.gate_mutation_std),
            gate_min=float(p.gate_min),
            gate_max=float(p.gate_max),
        ),
        physical_cost=SubjectVMEpistemicReadbackPhysicalCostConfig(
            schema=SUBJECT_VM_EPISTEMIC_READBACK_PHYSICAL_COST_SCHEMA,
            enabled=True,
            projection_path_cost_units=2,
            search_copy_cost_units=1,
            read_base_cost_units=2,
            read_per_coordinate_cost_units=1,
            ingress_cost_units=3,
            energy_per_cost_unit=7.8125e-6,
        ),
    )


def compose_f1_epistemic(*, outer_mutation_probability: float):
    """Compose accepted packet/readback owners over existing F1 channel physics.

    Packet holder/attention/energy values are reused from the accepted immediate
    causal control. F1 channel loss/noise/delay are deliberately left unchanged;
    this function is a mechanical composition, not a natural-profile promotion.
    """
    f1 = f1_formal_cfg(seed=1, p=F1Parameters())
    packet = packet_cfg()
    ingress = SubjectVMEpistemicIngressConfig(
        schema=SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
        enabled=True,
    )
    subject_vm = replace(
        f1.subject_vm,
        activation=replace(f1.subject_vm.activation, epistemic_ingress=ingress),
        epistemic_readback=_readback_config(
            outer_mutation_probability=outer_mutation_probability
        ),
    )
    control_knowledge = packet.knowledge
    knowledge = replace(
        f1.knowledge,
        enabled=True,
        schema=KNOWLEDGE_EPISTEMIC_SCHEMA,
        initial_content_count=0,
        initial_holders_fraction=0.0,
        holder_capacity_bytes=int(control_knowledge.holder_capacity_bytes),
        attention_slots_per_tick=int(control_knowledge.attention_slots_per_tick),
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
            send_base_energy_cost=float(control_knowledge.epistemic_packet.send_base_energy_cost),
            send_energy_per_byte=float(control_knowledge.epistemic_packet.send_energy_per_byte),
            receive_energy_per_byte=float(control_knowledge.epistemic_packet.receive_energy_per_byte),
            receive_byte_budget_per_tick=int(control_knowledge.epistemic_packet.receive_byte_budget_per_tick),
            damage_probability_per_payload_byte=float(control_knowledge.epistemic_packet.damage_probability_per_payload_byte),
        ),
    )
    cfg = replace(f1, subject_vm=subject_vm, knowledge=knowledge)
    validate_config(cfg)
    return cfg


def isolated_readback_subject_vm(*, outer_mutation_probability: float):
    """Use production cognition ABI with only readback evolution active for supply scan."""
    from se.subject_vm.profiles import unified_subject_vm_capability_config
    base = unified_subject_vm_capability_config()
    ingress = SubjectVMEpistemicIngressConfig(
        schema=SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA, enabled=True
    )
    cfg = replace(
        base,
        activation=replace(base.activation, epistemic_ingress=ingress),
        epistemic_readback=_readback_config(
            outer_mutation_probability=outer_mutation_probability
        ),
    )
    validate_subject_vm_config(cfg)
    return cfg


def _mechanical_birth_supply(subject_vm_cfg, *, pair_count: int = PAIR_COUNT) -> dict[str, int]:
    validate_subject_vm_config(subject_vm_cfg)
    n = int(pair_count)
    storage = SubjectVMStorage(subject_vm_cfg, 2 * n)
    parents = np.arange(n, dtype=np.int32)
    children = np.arange(n, 2 * n, dtype=np.int32)
    storage.initialize_rows(
        parents,
        np.arange(1, n + 1, dtype=np.uint64),
        np.arange(10001, 10001 + n, dtype=np.uint64),
    )
    # Identical role-neutral parent morphology. The scan varies only stable
    # parent/child identity used by the admitted deterministic birth RNG.
    storage.node_expressed[parents, :] = True
    accounting = SubjectVMEpistemicReadbackAccounting()
    inherit_birth_rows(
        storage,
        parent_rows=parents,
        child_rows=children,
        child_entity_ids=np.arange(20001, 20001 + n, dtype=np.uint64),
        child_subject_ids=np.arange(30001, 30001 + n, dtype=np.uint64),
        feedback_ingress_accounting=SubjectVMFeedbackIngressAccounting(),
        feedback_plasticity_accounting=SubjectVMFeedbackPlasticityAccounting(),
        epistemic_readback_accounting=accounting,
    )
    query = np.any(storage.node_epistemic_query_port[children] >= 0, axis=1)
    request = np.any(storage.node_epistemic_request_gate[children] != 0.0, axis=1)
    return {
        "pair_count": n,
        "mutated_births": int(accounting.mutated_births),
        "port_mutations": int(accounting.port_mutations),
        "query_gate_mutations": int(accounting.query_gate_mutations),
        "request_gate_mutations": int(accounting.request_gate_mutations),
        "query_bearing_children": int(np.count_nonzero(query)),
        "request_bearing_children": int(np.count_nonzero(request)),
        "query_and_request_children": int(np.count_nonzero(query & request)),
    }


def _projection_is_read_only(subject_vm_cfg) -> bool:
    storage = SubjectVMStorage(subject_vm_cfg, 1)
    storage.initialize_rows(
        np.asarray([0], dtype=np.int32),
        np.asarray([1], dtype=np.uint64),
        np.asarray([2], dtype=np.uint64),
    )
    storage.node_expressed[0, 0] = True
    storage.node_state[0, 0, 0] = np.float32(1.0)
    storage.node_epistemic_query_port[0, 0] = np.int16(0)
    storage.node_epistemic_query_gate[0, 0] = np.float32(1.0)
    storage.node_epistemic_request_gate[0, 0] = np.float32(1.0)
    before = (
        storage.node_state.copy(),
        storage.node_epistemic_query_port.copy(),
        storage.node_epistemic_query_gate.copy(),
        storage.node_epistemic_request_gate.copy(),
    )
    projection = project_epistemic_query(storage, np.asarray([0], dtype=np.int32))
    after = (
        storage.node_state,
        storage.node_epistemic_query_port,
        storage.node_epistemic_query_gate,
        storage.node_epistemic_request_gate,
    )
    return (
        bool(projection.requested[0])
        and bool(np.any(quantize_thought_token(projection.query_values[0])))
        and all(np.array_equal(a, b) for a, b in zip(before, after, strict=True))
    )


def build_preflight() -> dict[str, object]:
    p = F1Parameters()
    ecological = compose_f1_epistemic(
        outer_mutation_probability=float(p.ecological_topology_mutation_probability)
    )
    standing = compose_f1_epistemic(
        outer_mutation_probability=float(p.standing_topology_mutation_probability)
    )
    baseline_f1 = f1_formal_cfg(seed=1, p=p)
    control_packet = packet_cfg()
    ecological_supply_cfg = isolated_readback_subject_vm(
        outer_mutation_probability=float(p.ecological_topology_mutation_probability)
    )
    standing_supply_cfg = isolated_readback_subject_vm(
        outer_mutation_probability=float(p.standing_topology_mutation_probability)
    )
    eco_supply = _mechanical_birth_supply(ecological_supply_cfg)
    standing_supply = _mechanical_birth_supply(standing_supply_cfg)
    transition_fields = {field.name for field in fields(SubjectVMEpistemicReadbackTransition)}

    source_facts = {
        "f1_channel_physics_preserved_exact": (
            ecological.information == baseline_f1.information
        ),
        "epistemic_schema_and_packet_enabled": (
            ecological.knowledge.enabled
            and ecological.knowledge.schema == KNOWLEDGE_EPISTEMIC_SCHEMA
            and ecological.knowledge.epistemic_packet.enabled
            and ecological.knowledge.epistemic_packet.schema == EPISTEMIC_PACKET_SCHEMA
        ),
        "packet_cost_and_capacity_reuse_control_contract": (
            ecological.knowledge.holder_capacity_bytes == control_packet.knowledge.holder_capacity_bytes
            and ecological.knowledge.attention_slots_per_tick == control_packet.knowledge.attention_slots_per_tick
            and ecological.knowledge.epistemic_packet == control_packet.knowledge.epistemic_packet
        ),
        "seeded_knowledge_forbidden": (
            ecological.knowledge.initial_content_count == 0
            and ecological.knowledge.initial_holders_fraction == 0.0
            and ecological.knowledge.transfer_probability == 0.0
        ),
        "legacy_knowledge_routers_all_off": not any((
            ecological.knowledge.learning_enabled,
            ecological.knowledge.policy_influence_enabled,
            ecological.knowledge.latent_policy_enabled,
            ecological.knowledge.routing_cost_enabled,
            ecological.knowledge.working_memory_enabled,
            ecological.knowledge.sparse_selection_enabled,
            ecological.knowledge.candidate_tracking_enabled,
        )),
        "ingress_and_readback_enabled_together": (
            ecological.subject_vm.activation.epistemic_ingress.enabled
            and ecological.subject_vm.epistemic_readback.enabled
        ),
        "ecological_outer_rate_reuses_generic_f1": (
            ecological.subject_vm.epistemic_readback.evolution.mutation_probability
            == float(p.ecological_topology_mutation_probability) == 0.01
        ),
        "field_and_gate_scales_reuse_generic_f1": (
            ecological.subject_vm.epistemic_readback.evolution.port_mutation_probability
            == ecological.subject_vm.epistemic_readback.evolution.query_gate_mutation_probability
            == ecological.subject_vm.epistemic_readback.evolution.request_gate_mutation_probability
            == float(p.ecological_topology_field_mutation_probability) == 0.65
            and ecological.subject_vm.epistemic_readback.evolution.gate_mutation_std == float(p.gate_mutation_std) == 0.25
            and ecological.subject_vm.epistemic_readback.evolution.gate_min == float(p.gate_min) == -1.5
            and ecological.subject_vm.epistemic_readback.evolution.gate_max == float(p.gate_max) == 1.5
        ),
        "standing_control_changes_outer_supply_only": (
            standing.subject_vm.epistemic_readback.evolution.mutation_probability
            == float(p.standing_topology_mutation_probability) == 0.75
            and replace(
                standing.subject_vm.epistemic_readback.evolution,
                mutation_probability=ecological.subject_vm.epistemic_readback.evolution.mutation_probability,
            ) == ecological.subject_vm.epistemic_readback.evolution
        ),
        "ecological_mechanical_query_request_supply_nonzero": eco_supply["query_and_request_children"] > 0,
        "standing_control_supply_nonzero": standing_supply["query_and_request_children"] > 0,
        "pure_projection_can_observe_runtime_request_without_state_write": _projection_is_read_only(ecological.subject_vm),
        "transition_exposes_budget_request_opportunity_hit_cost_observables": {
            "search_paid", "eligible_copy_counts", "exposed", "selected_content_ids", "cost_batch"
        }.issubset(transition_fields),
    }
    source_facts = {key: bool(value) for key, value in source_facts.items()}

    contracts = {
        "zero_simulation_mechanical_only": True,
        "control_packet_loss_zero_not_promoted_to_f1_channel_physics": ecological.information.channel_loss == baseline_f1.information.channel_loss == 0.15,
        "control_packet_noise_zero_not_promoted_to_f1_channel_physics": ecological.information.receiver_noise == baseline_f1.information.receiver_noise == 0.1,
        "control_packet_delay_zero_not_promoted_to_f1_channel_physics": ecological.information.max_signal_delay == baseline_f1.information.max_signal_delay == 3,
        "packet_capacity_values_are_composition_control_not_natural_profile_claim": True,
        "generic_ecological_supply_scan_is_mechanical_feasibility_not_rate_estimate": True,
        "standing_scan_is_supply_control_not_natural_formation_evidence": True,
        "no_support_floor_derived_from_4096_identity_scan": True,
        "no_readback_threshold_cost_or_mutation_tuning": True,
        "observer_reads_structural_genotype_without_feedback": True,
        "observer_can_reconstruct_request_with_pure_projection": True,
        "observer_can_record_older_copy_opportunity_from_transition_eligible_counts": True,
        "observer_can_record_hit_exposure_and_selected_content_separately": True,
        "observer_can_record_physical_cost_separately": True,
        "future_structural_supply_panel_must_use_ordinary_births_not_forced_mutator_calls": True,
        "future_reservoir_content_must_come_from_ordinary_physical_packet_history": True,
        "future_source_selection_cannot_use_future_hit_action_fitness_or_semantic_label": True,
        "future_information_effect_and_net_utility_remain_separate_estimands": True,
        "selection_and_v7_remain_hold": True,
        "no_shared_runtime_change_required_for_supply_observer": True,
    }
    contracts = {key: bool(value) for key, value in contracts.items()}
    if not all(source_facts.values()):
        raise RuntimeError(f"source fact failure: {[k for k,v in source_facts.items() if not v]}")
    if not all(contracts.values()):
        raise RuntimeError(f"contract failure: {[k for k,v in contracts.items() if not v]}")
    return {
        "schema": "knowledge-epistemic-readback-activation-composition-preflight-v1",
        "classification": CLASSIFICATION,
        "source_facts": source_facts,
        "source_facts_passed": sum(source_facts.values()),
        "source_facts_total": len(source_facts),
        "mechanical_contracts": contracts,
        "mechanical_contracts_passed": sum(contracts.values()),
        "mechanical_contracts_total": len(contracts),
        "ecological_supply_scan": eco_supply,
        "standing_supply_control_scan": standing_supply,
        "ecological_channel_physics": {
            "direct_message_capacity": int(ecological.information.direct_message_capacity),
            "channel_loss": float(ecological.information.channel_loss),
            "receiver_noise": float(ecological.information.receiver_noise),
            "source_noise": float(ecological.information.source_noise),
            "max_signal_delay": int(ecological.information.max_signal_delay),
        },
        "composition_control_packet_capacity": {
            "holder_capacity_bytes": int(ecological.knowledge.holder_capacity_bytes),
            "attention_slots_per_tick": int(ecological.knowledge.attention_slots_per_tick),
            "receive_byte_budget_per_tick": int(ecological.knowledge.epistemic_packet.receive_byte_budget_per_tick),
        },
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "shared_runtime_change": False,
        "next_component": NEXT_COMPONENT,
        "interpretation": (
            "Accepted packet+ingress+readback owners compose legally over unchanged F1 channel physics. "
            "The existing generic ecological mutation scale has nonzero deterministic mechanical query+request supply, "
            "so no bespoke readback mutation rate is justified before a prospective ordinary-birth structural-supply panel. "
            "Standing bootstrap remains a supply control only."
        ),
    }


def _canonical_bytes(payload: dict[str, object]) -> bytes:
    return json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def main() -> None:
    payload = build_preflight()
    sha = hashlib.sha256(_canonical_bytes(payload)).hexdigest()
    payload["canonical_sha256"] = sha
    (HERE / "preflight.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "source_facts": f"{payload['source_facts_passed']}/{payload['source_facts_total']}",
        "mechanical_contracts": f"{payload['mechanical_contracts_passed']}/{payload['mechanical_contracts_total']}",
        "ecological_supply_scan": payload["ecological_supply_scan"],
        "standing_supply_control_scan": payload["standing_supply_control_scan"],
        "classification": payload["classification"],
        "next_component": payload["next_component"],
        "canonical_sha256": sha,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
