"""Zero-Simulation owner-by-owner composition of modern SubjectVM with F1 ecology."""
from __future__ import annotations

from dataclasses import asdict, replace
import hashlib
import importlib.util
import json
from pathlib import Path
from typing import Any

from se.experiments import catalytic_feedback_network_incubation_f1 as F1
from se.subject_vm import validate_subject_vm_config

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
STUDY_ID = "REVIEW_MODERN_SUBJECT_VM_CAPABILITY_F1_ECOLOGY_CONFIG_COMPOSITION"
SCHEMA = "se-subject-vm-modern-f1-ecology-config-composition-review-v1"
PROFILES = ("none", "standing", "ecological")
MODERN_PATH = PROJECT / "studies/d1z_subject_vm_source_recall_match_query_capable_static_preconditioned_mediation_v2/contract.py"

_spec = importlib.util.spec_from_file_location("modern_f1_unified_subject_vm_owner", MODERN_PATH)
if _spec is None or _spec.loader is None:
    raise RuntimeError("could not load modern unified SubjectVM owner")
MODERN = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(MODERN)


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _field_probability(profile: str, p: F1.Parameters) -> float:
    if profile == "none":
        return 0.0
    if profile == "standing":
        return float(p.standing_topology_field_mutation_probability)
    if profile == "ecological":
        return float(p.ecological_topology_field_mutation_probability)
    raise ValueError(profile)


def composed_subject_vm_config(profile: str):
    """Compose capability and ecology owners without executing a birth/runtime.

    Modern owns cognition ABI/ThoughtEvent/recall and graph-owned modulation.
    F1 owns ecology reception, eligibility ancestry, physical learning scale and
    standing/ecological mutation incidence.  The generic topology union adds
    only node input/modulation/trace at the existing 0.65 topology field anchor;
    Action output identity and expression geometry remain fixed.
    """
    if profile not in PROFILES:
        raise ValueError(profile)
    p = F1.Parameters()
    modern = MODERN.subject_vm_config()
    ecology = F1._subject_vm_config(p, plasticity_enabled=True, mutation_profile=profile)
    field = _field_probability(profile, p)

    topology = replace(
        ecology.topology_evolution,
        node_input_probability=field,
        node_trace_probability=field,
        node_modulation_probability=field,
        node_output_probability=0.0,
        node_expression_probability=0.0,
        edge_expression_probability=0.0,
    )
    ingress = replace(
        modern.feedback_ingress,
        max_ingress_paths=ecology.feedback_ingress.max_ingress_paths,
        interaction_event_slots=ecology.feedback_ingress.interaction_event_slots,
        interaction_event_routing_schema=ecology.feedback_ingress.interaction_event_routing_schema,
        evolution=ecology.feedback_ingress.evolution,
        physical_cost=ecology.feedback_ingress.physical_cost,
    )
    plasticity = replace(
        ecology.feedback_plasticity,
        modulation_readout_schema=modern.feedback_plasticity.modulation_readout_schema,
        emission_carrier_consumption_enabled=modern.feedback_plasticity.emission_carrier_consumption_enabled,
        emission_credit_binding_enabled=modern.feedback_plasticity.emission_credit_binding_enabled,
    )
    cfg = replace(
        modern,
        topology_evolution=topology,
        eligibility=ecology.eligibility,
        feedback_ingress=ingress,
        feedback_plasticity=plasticity,
        interaction_event_reception=ecology.interaction_event_reception,
    )
    validate_subject_vm_config(cfg)
    return cfg


def profile_record(profile: str) -> dict[str, Any]:
    cfg = composed_subject_vm_config(profile)
    top = cfg.topology_evolution
    ingress = cfg.feedback_ingress
    plasticity = cfg.feedback_plasticity
    return {
        "profile": profile,
        "node_state_width": int(cfg.node_state_width),
        "activation_input_port_schema": cfg.activation.input_port_schema,
        "objective_item_reference_token_ports": list(cfg.activation.objective_item_reference_token_ports),
        "trace_token_width": int(cfg.trace.token_width),
        "thought_event_enabled": bool(cfg.thought_event.enabled),
        "recall_enabled": bool(cfg.thought_event.recall.enabled),
        "query_token_ports": list(cfg.thought_event.recall.request_emission.query_token_ports),
        "topology": {
            "mutation_probability": float(top.mutation_probability),
            "node_expression_probability": float(top.node_expression_probability),
            "node_operator_probability": float(top.node_operator_probability),
            "node_phase_probability": float(top.node_phase_probability),
            "node_period_probability": float(top.node_period_probability),
            "node_bias_probability": float(top.node_bias_probability),
            "node_input_probability": float(top.node_input_probability),
            "node_trace_probability": float(top.node_trace_probability),
            "node_output_probability": float(top.node_output_probability),
            "node_modulation_probability": float(top.node_modulation_probability),
            "node_retention_probability": float(top.node_retention_probability),
            "edge_expression_probability": float(top.edge_expression_probability),
            "edge_routing_probability": float(top.edge_routing_probability),
            "edge_parameter_probability": float(top.edge_parameter_probability),
            "max_expressed_nodes": int(top.max_expressed_nodes),
            "max_expressed_edges": int(top.max_expressed_edges),
        },
        "feedback_ingress": {
            "max_ingress_paths": int(ingress.max_ingress_paths),
            "interaction_event_slots": int(ingress.interaction_event_slots),
            "interaction_event_routing_schema": ingress.interaction_event_routing_schema,
            "mutation_probability": float(ingress.evolution.mutation_probability),
            "port_mutation_probability": float(ingress.evolution.port_mutation_probability),
            "gate_mutation_probability": float(ingress.evolution.gate_mutation_probability),
            "physical_cost": asdict(ingress.physical_cost),
        },
        "feedback_plasticity": {
            "step_scale": float(plasticity.step_scale),
            "node_bias_delta_clip": float(plasticity.node_bias_delta_clip),
            "edge_forward_gate_delta_clip": float(plasticity.edge_forward_gate_delta_clip),
            "max_l1_delta_per_tick": float(plasticity.max_l1_delta_per_tick),
            "modulation_readout_schema": plasticity.modulation_readout_schema,
            "eligibility_source_schema": plasticity.eligibility_source_schema,
            "mutation_probability": float(plasticity.evolution.mutation_probability),
            "node_eligibility_probability": float(plasticity.evolution.node_eligibility_probability),
            "edge_eligibility_probability": float(plasticity.evolution.edge_eligibility_probability),
            "physical_cost": asdict(plasticity.physical_cost),
        },
        "eligibility": {
            "temporal_basis_schema": cfg.eligibility.temporal_basis_schema,
            "policy_decision_schema": cfg.eligibility.policy_decision_schema,
        },
        "interaction_event_reception_enabled": bool(cfg.interaction_event_reception.enabled),
    }


def audit_payload() -> dict[str, Any]:
    records = {profile: profile_record(profile) for profile in PROFILES}
    payload = {
        "schema": SCHEMA,
        "study_id": STUDY_ID,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_supply_runs": 0,
        "runtime_or_birth_instantiated": False,
        "profiles": records,
        "owner_contract": {
            "modern_owns": [
                "activation/composite input ABI",
                "objective-item/source-recall capability",
                "24-wide trace",
                "ThoughtEvent/recall/query emission",
                "graph-owned modulation readout",
            ],
            "f1_owns": [
                "world physics/reproduction outside SubjectVM",
                "interaction-event reception",
                "dual temporal eligibility and policy-decision ancestry",
                "feedback/plasticity physical cost and learning scale",
                "standing/ecological mutation incidence",
            ],
            "carrier_fixed": ["node_expression", "edge_expression", "node_output_identity"],
            "generic_support_added_at_existing_field_anchor": ["node_input", "node_modulation", "node_trace"],
            "intrinsic_scope_added": False,
            "new_owner_added": False,
        },
        "candidate_verdicts": {
            "reuse_old_f1_subject_vm_wholesale": "REJECT_STALE_COGNITION_CAPABILITY_SURFACE",
            "reuse_modern_subject_vm_wholesale": "REJECT_DROPS_F1_ECOLOGY_LEARNING_AND_EVOLUTION_OWNERS",
            "owner_by_owner_composition": "ADMIT",
            "node_or_edge_expression_mutation": "REJECT_CARRIER_GEOMETRY_INVARIANT",
            "node_output_mutation": "REJECT_ACTION_IDENTITY_INVARIANT",
            "bias_retention_period_scope_expansion": "NOT_ADMITTED_NO_EXISTING_COMPLETION_REQUIREMENT",
            "query_or_source_specific_mutation": "REJECT",
            "correlated_owner_gate": "REJECT",
            "latent_ownership": "HOLD_NOT_ADMITTED",
        },
        "next_gate": {
            "fresh_standing_bootstrap_supply_preregistration_admitted": True,
            "fresh_supply_executed_now": False,
            "selection_preregistration_admitted_now": False,
            "V7_authorized": False,
        },
    }
    payload["summary_sha256"] = canonical_sha256(payload)
    return payload
