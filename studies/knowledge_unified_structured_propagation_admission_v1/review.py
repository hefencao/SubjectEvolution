from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = "se-unified-structured-knowledge-propagation-source-review-v1"
CLASSIFICATION = "ADMIT_EXISTING_OWNER_COMPOSITION_DESIGN_PACKET_SELECTION_EPISTEMIC_INGRESS_NEXT"

FILES = {
    "knowledge_system": "src/se/knowledge/system.py",
    "knowledge_storage": "src/se/knowledge/storage.py",
    "knowledge_outcomes": "src/se/knowledge/outcomes.py",
    "knowledge_latent": "src/se/knowledge/latent.py",
    "knowledge_types": "src/se/knowledge/types.py",
    "information": "src/se/information.py",
    "runtime": "src/se/runtime/sim.py",
    "subject_vm_feedback": "src/se/subject_vm/feedback_ingress.py",
    "subject_vm_config": "src/se/subject_vm/config.py",
    "subject_vm_ownership": "src/se/subject_vm/ownership.py",
    "capacity": "src/se/differentiation/capacity.py",
}


def _text(name: str) -> str:
    return (ROOT / FILES[name]).read_text(encoding="utf-8")


def _sha(path: str) -> str:
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def build_review() -> dict[str, object]:
    system = _text("knowledge_system")
    storage = _text("knowledge_storage")
    outcomes = _text("knowledge_outcomes")
    latent = _text("knowledge_latent")
    info = _text("information")
    runtime = _text("runtime")
    feedback = _text("subject_vm_feedback")
    cfg = _text("subject_vm_config")
    ownership = _text("subject_vm_ownership")
    capacity = _text("capacity")

    # Source-order audit: physical SIGNAL emission is committed first, then the
    # legacy knowledge transfer path independently plans/commits a copy.
    flush_pos = runtime.index("self._flush_signal_emissions(signal_plan)")
    plan_pos = runtime.index("transfer_plan = self.knowledge.plan_transfers(")
    commit_pos = runtime.index("transfer_stats = self.knowledge.commit_transfers(")

    findings = {
        "runtime_physical_signal_precedes_legacy_knowledge_transfer": flush_pos < plan_pos < commit_pos,
        "legacy_transfer_has_independent_gate": "Stream.KNOWLEDGE_TRANSFER" in system and "transfer_probability" in system,
        "legacy_transfer_has_independent_channel_loss_corruption": (
            "Stream.KNOWLEDGE_CHANNEL" in system
            and "self.cfg.information.channel_loss" in system
            and "self.cfg.information.classification_error" in system
        ),
        "legacy_transfer_directly_commits_copies": "def commit_transfers(" in system and "self.arena.append(" in system,
        "physical_transport_has_event_identity_delay_capacity_receiver_resolution": all(
            token in info
            for token in (
                "class ReceivedSignalEventBatch",
                "event_ids",
                "scheduled_receive_ticks",
                "direct_message_capacity",
                "pending_messages",
                "receiver_ids",
                "reception_confidences",
            )
        ),
        "physical_carrier_width_is_three": "SIGNAL_CARRIER_WIDTH = 3" in info,
        "knowledge_arena_capacity_eviction_is_content_neutral": (
            "def evict_oldest" in storage
            and "Evict by oldest copy ID only; never inspect content or outcomes." in storage
        ),
        "later_consequence_verification_exists": (
            "A copy received during this same commit cannot validate" in outcomes
            and "verification_energy_cost" in outcomes
            and "transferred_copy_verification_credit" in outcomes
        ),
        "private_experience_creation_uses_committed_local_outcome": (
            "ACQUISITION_PRIVATE_EXPERIENCE" in outcomes
            and "content_id = self.catalog.append(" in outcomes
            and "outcome_vector=outcome" in outcomes
        ),
        "storage_and_attention_have_heritable_capacity_genes": (
            "knowledge_capacity_bytes" in capacity
            and "knowledge_attention_slots" in capacity
            and "CAPACITY_GENE_COUNT = 4" in capacity
        ),
        "legacy_knowledge_response_bus_is_fixed_45d_per_copy": (
            "SUBJECT_VM_KNOWLEDGE_RESPONSE_CONTEXT_BITS = 32" in cfg
            and "SUBJECT_VM_KNOWLEDGE_RESPONSE_OUTCOME_WIDTH = 5" in cfg
            and "SUBJECT_VM_FEEDBACK_ACTION_WIDTH" in cfg
            and "knowledge_response_slots" in feedback
        ),
        "legacy_optional_knowledge_action_routes_conflict_with_subject_vm": (
            "knowledge-policy-residual" in ownership
            and "latent-router" in ownership
            and "active Subject VM is the sole optional action-routing owner" in ownership
        ),
        "latent_payload_is_fixed_semantic_hash_not_subject_generated_content": all(
            token in latent
            for token in (
                "def _root_values(",
                "outcome_component",
                "action_component",
                "context_component",
                "_signed_hash(0x41435449",
                "_signed_hash(0x434F4E54",
            )
        ),
    }
    if not all(findings.values()):
        missing = [name for name, value in findings.items() if not value]
        raise AssertionError(f"source audit drift: {missing}")

    return {
        "schema": SCHEMA,
        "classification": CLASSIFICATION,
        "simulation_runs": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "findings": findings,
        "retained_owners": {
            "physical_delivery": "InformationSystem direct SignalEvent / ReceivedSignalEventBatch",
            "copy_storage": "KnowledgeArena holder/copy lifecycle, byte capacity, maintenance and oldest-copy eviction",
            "local_verification": "ordinary later context-action-outcome verification with explicit energy cost",
            "heritable_machinery_capacity": "D1 knowledge bytes + attention-slot capacity genes",
        },
        "control_only_or_reference": {
            "legacy_direct_knowledge_transfer": "parallel delivery semantics; does not use actual ReceivedSignalEvent delivery result",
            "legacy_sparse_policy_residual": "direct Action residual; second cognition route under active SubjectVM",
            "legacy_latent_router": "variable-length representation reference only; semantic hash payload + direct Action residual are not natural route",
            "fixed_45d_per_copy_ingress": "existing component/control; fixed semantic expansion is not unified natural ingress authority",
        },
        "open_design_seams": {
            "physical_packet": (
                "bind opaque encoded payload bytes to one actual delivered SignalEvent; event owns sender/receiver/delay/detection/capacity, "
                "packet owns payload bytes/encoded size/corruption; receiver cannot dereference sender catalog by ID before delivery"
            ),
            "subject_owned_content_selection": (
                "ordinary Subject Graph communication must eventually choose whether/what to send; config transfer_probability/random-copy choice may be a mechanical fixture only"
            ),
            "epistemic_graph_ingress": (
                "received/held content enters Subject Graph as bounded epistemic evidence with provenance/confidence sidecars, not Objective-Fact truth, fixed Action/context codebook or Action residual"
            ),
        },
        "content_boundary": {
            "legacy_local_outcome_schema": "retain as one typed content/control schema, not universal knowledge ontology",
            "legacy_variable_latent_schema": "do not promote: values are fixed hashes/projections of legacy semantic fields",
            "global_catalog_rule": "implementation dedup is allowed only after actual payload receipt; content_id alone cannot grant receiver information",
        },
        "sequencing": [
            "design packet/content-envelope and epistemic-ingress ABI",
            "mechanically preflight delivery binding, byte/cost/corruption and storage commit without natural usefulness claims",
            "separately admit subject-owned content production/selection if existing graph surfaces are insufficient",
            "only then integrate Knowledge-ON long-horizon evolution; Knowledge-OFF remains an ablation/control",
        ],
        "next_p0": "DESIGN_UNIFIED_SUBJECT_GRAPH_KNOWLEDGE_PACKET_STORAGE_AND_EPISTEMIC_INGRESS",
        "source_sha256": {path: _sha(path) for path in FILES.values()},
    }


def main() -> None:
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
