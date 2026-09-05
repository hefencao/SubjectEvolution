"""Source-first shared implementation admission for unified ThoughtToken packets."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

SCHEMA = "se-knowledge-thought-token-packet-shared-implementation-admission-v1"
CLASSIFICATION = (
    "ADMIT_DEFAULT_OFF_EPISTEMIC_PACKET_SHARED_SUBSTRATE_AS_SEPARATE_ENGINEERING_EPOCH_"
    "KEEP_FACT_ONLY_86D_WIP_PAUSED"
)
NEXT = "IMPLEMENT_UNIFIED_SUBJECT_GRAPH_KNOWLEDGE_THOUGHT_TOKEN_PACKET_EPISTEMIC_SUBSTRATE"


def _root() -> Path:
    return Path(__file__).resolve().parents[2]


def _read(path: str) -> str:
    return (_root() / path).read_text(encoding="utf-8")


def _sha(path: str) -> str:
    return hashlib.sha256((_root() / path).read_bytes()).hexdigest()


def source_facts() -> dict[str, bool]:
    signalling = _read("src/se/runtime/signalling.py")
    information = _read("src/se/information.py")
    gpu = _read("src/se/gpu_runtime.py")
    sim = _read("src/se/runtime/sim.py")
    checkpoint = _read("src/se/runtime/checkpointing.py")
    ksystem = _read("src/se/knowledge/system.py")
    kstorage = _read("src/se/knowledge/storage.py")
    cfg = _read("src/se/cfg.py")
    svm_cfg = _read("src/se/subject_vm/config.py")
    ports = _read("src/se/subject_vm/ports.py")
    svm_activation = _read("src/se/runtime/subject_vm_activation.py")
    ownership = _read("src/se/subject_vm/ownership.py")
    return {
        "physical_event_id_is_generated_inside_information_emit_direct": (
            "event_ids = _signal_event_ids" in information
            and "simulation.information.emit_direct(" in signalling
        ),
        "direct_pending_queue_owns_stable_event_source_receiver_and_timing": all(
            token in information
            for token in (
                "event_ids=event_ids[selected]",
                "source_ids=source_ids[selected]",
                "receiver_ids=receiver_ids[selected]",
                "receive_tick=tick + int(delay)",
            )
        ),
        "gpu_keeps_delayed_direct_event_queue_host_authoritative": (
            "direct_events = information._receive_direct_events(" in gpu
            and "Delayed messages are an event queue" in gpu
        ),
        "information_queue_is_full_checkpoint_and_clone_state": (
            '"information": copy.deepcopy(self.information)' in checkpoint
            and 'self.information = copy.deepcopy(state["information"])' in checkpoint
            and "branch.information = copy.deepcopy(self.information)" in checkpoint
        ),
        "knowledge_state_is_explicit_dict_with_backward_get_defaults": (
            '"knowledge": self.knowledge.snapshot_state()' in checkpoint
            and "def snapshot_state(self) -> dict[str, Any]" in ksystem
            and 'state.get("latent_store")' in ksystem
            and 'state.get("working_memory_ablation_enabled", False)' in ksystem
        ),
        "knowledge_arena_capacity_and_eviction_are_payload_semantics_neutral": (
            "def holder_bytes" in kstorage
            and "def evict_oldest" in kstorage
            and "never inspect content or outcomes" in kstorage
        ),
        "legacy_knowledge_observation_is_hard_bound_to_context_action_outcome_catalog": (
            "context_keys=_readonly(catalog.context_key[catalog_rows]" in kstorage
            and "action_ids=_readonly(catalog.action_id[catalog_rows]" in kstorage
            and "outcome_vectors=_readonly(self.outcome_mean[rows]" in kstorage
        ),
        "legacy_publish_is_centralized_and_can_be_schema_gated": (
            "def publish(self, tick: int) -> KnowledgeObservationPlan" in ksystem
            and "self.observation = self.arena.publish(self.catalog, tick)" in ksystem
        ),
        "current_knowledge_schema_set_has_no_epistemic_schema": (
            '"dynamic-knowledge-latent-v1"' in cfg
            and "dynamic-knowledge-epistemic-v1" not in cfg
        ),
        "active_subjectvm_forbids_parallel_legacy_action_routers": (
            "active Subject VM is the sole optional action-routing owner" in ownership
        ),
        "objective_input_builder_is_separate_from_runtime_activation_wrapper": (
            "def build_objective_input_ports(" in ports
            and "inputs = build_objective_input_ports(" in svm_activation
            and "result = runtime.activate(" in svm_activation
        ),
        "subjectvm_input_width_is_activation_config_owned_and_extensible": (
            "def subject_vm_input_port_width(cfg: SubjectVMActivationConfig)" in svm_cfg
            and "activation=_load_activation_config(raw.get(\"activation\"))" in svm_cfg
        ),
        "existing_cognitive_microstep_is_recall_operation_driven_not_external_evidence_queue": (
            "for step_index in range(int(micro_cfg.max_microsteps))" in svm_activation
            and "continuing_request = normalized_operation.as_recall_request(" in svm_activation
            and "input_values=np.asarray(inputs, dtype=np.float32)" in svm_activation
        ),
        "cpu_physical_observation_precedes_legacy_knowledge_routing_and_policy": (
            "info = self.information.observe(" in sim
            and sim.index("info = self.information.observe(")
            < sim.index("knowledge_policy_plan = build_knowledge_policy_plan(")
        ),
        "gpu_direct_delivery_precedes_legacy_knowledge_routing": (
            gpu.index("direct_events = information._receive_direct_events(")
            < gpu.index("knowledge_policy_plan = build_knowledge_policy_plan(")
        ),
        "signal_energy_is_charged_before_emit_direct": (
            signalling.index("ent.energy[actors] -= signal_energy.astype(np.float32)")
            < signalling.index("simulation.information.emit_direct(")
        ),
        "knowledge_system_always_exists_and_can_host_new_default_off_schema": (
            "self.knowledge = KnowledgeSystem(" in sim
        ),
    }


def implementation_contract() -> dict[str, object]:
    return {
        "engineering_epoch": "separate-from-paused-fact-only-86d",
        "engineering_version_target": "0.285.0",
        "knowledge_schema": {
            "name": "dynamic-knowledge-epistemic-v1",
            "default_off": True,
            "legacy_schema_coexecution": False,
            "requires_knowledge_enabled": True,
            "forbids": [
                "initial_legacy_contents",
                "legacy_direct_knowledge_transfer",
                "legacy_local_outcome_learning",
                "legacy_policy_residual",
                "latent_router",
                "working_memory_router",
                "sparse_selection_router",
                "candidate_tracking",
                "subjectvm_45d_per_copy_knowledge_response_bus",
            ],
        },
        "packet_config": {
            "owner": "KnowledgeConfig.epistemic_packet",
            "schema": "subject-thought-token-packet-v1",
            "enabled_default": False,
            "fixed_wire_bytes": 64,
            "payload_bytes": 48,
            "token_width_derived_from_subjectvm_trace": 24,
            "token_clip_derived_from_subjectvm_trace": 8.0,
            "fields": [
                "send_base_energy_cost",
                "send_energy_per_byte",
                "receive_energy_per_byte",
                "receive_byte_budget_per_tick",
                "damage_probability_per_payload_byte",
            ],
        },
        "physical_transport": {
            "new_queue_allowed": False,
            "event_id_owner": "InformationSystem.emit_direct",
            "sender_plan_before_event_id": True,
            "pending_owner": "PendingMessageBatch-same-physical-transaction",
            "opaque_sidecar": "optional raw packet bytes plus frozen source subject/action-event provenance",
            "physical_receive_owner": "InformationSystem._receive_direct_events",
            "damage_owner": "post-delivery knowledge receiver helper",
            "damage_stream": 93,
            "damage_phase": 194,
            "damage_key": "physical-signal-event-id",
            "damage_draw_index": "payload-byte-index",
        },
        "sender_order": [
            "ordinary SIGNAL resolved",
            "ordinary signal/target/projection energy charged",
            "exact SubjectVM-owner and current pending ThoughtToken packet eligibility evaluated",
            "packet send energy all-or-none charged if affordable",
            "optional opaque packet sidecar passed into InformationSystem.emit_direct",
        ],
        "receiver_order": [
            "physical direct event delivery/detection/capacity",
            "packet event join",
            "packet byte damage",
            "attention/byte/receive-energy whole-packet admission",
            "receiver-local payload dedup and KnowledgeArena copy commit",
            "authoritative host energy update",
            "epistemic ingress batch publish",
            "legacy knowledge routing / policy-energy snapshots",
            "SubjectVM activation",
        ],
        "storage": {
            "copy_capacity_owner": "existing KnowledgeArena",
            "new_payload_store": "receiver-local ThoughtTokenPayloadStore",
            "schema_is_exclusive_so_content_kind_field_not_required_v1": True,
            "arena_content_id_points_to": "ThoughtTokenPayloadStore under epistemic schema",
            "arena_encoded_bytes_per_copy": 64,
            "logical_capacity_discount_for_payload_dedup": False,
            "physical_memory_dedup_receiver_local": True,
            "legacy_KnowledgeObservationPlan_under_epistemic_schema": "always-empty",
            "epistemic_copy_provenance": [
                "source_subject_id",
                "source_action_event_id",
                "physical_signal_event_id",
                "receive_tick",
                "transport_confidence",
            ],
            "transport_confidence_is_truth_confidence": False,
        },
        "subjectvm_ingress": {
            "owner": "SubjectVMActivationConfig.epistemic_ingress",
            "schema": "received-thought-token-epistemic-ingress-v1",
            "default_off": True,
            "width": 25,
            "layout": "presence + 24D decoded ThoughtToken",
            "objective_fact_builder_modified_semantically": False,
            "implementation": "explicit suffix concatenation after build_objective_input_ports",
            "immediate_packets_per_receiver_tick_v1": 1,
            "selection": "first canonical physically accepted packet by stable physical event order",
            "selection_reads_payload_or_source_value": False,
            "additional_accepted_packets": "stored but not immediately graph-visible in v1",
            "multi_packet_external_evidence_scheduler": "deferred",
        },
        "cpu_gpu": {
            "packet_pending_and_delivery": "host-authoritative both backends",
            "receiver_helper_shared": True,
            "cpu_call_point": "immediately after InformationSystem.observe before knowledge routing",
            "gpu_call_point": "immediately after _receive_direct_events before knowledge routing",
            "gpu_energy_sync": "copy host energy to device whenever packet receive charge committed",
            "new_gpu_packet_kernel_required": False,
        },
        "checkpoint": {
            "InformationSystem_pending_sidecar": "covered by existing deepcopy checkpoint/clone",
            "KnowledgeSystem_payload_store": "new explicit snapshot field with missing-field empty default",
            "old_PendingMessageBatch_without_sidecar": "normalize via getattr/default to no-packet",
            "old_KnowledgeArena_without_epistemic_provenance": "epistemic schema cannot be enabled from such state; legacy schema restores exact",
            "disabled_path_old_checkpoint_semantics": "preserve",
        },
        "paused_86d": {
            "merge_same_epoch": False,
            "preserve_dirty_branch": True,
            "later_reusable_parts": [
                "fact-only Objective-Fact base ingress",
                "exact item-source ThoughtEvent provenance",
                "five-coordinate SHARE actuator repair",
            ],
            "later_rule": "epistemic suffix remains separate from fact vocabulary",
        },
        "acceptance": {
            "focused_contracts": [
                "config/default-off exact parity",
                "physical packet sidecar join/delay/damage",
                "sender exact ownership and energy orthogonality",
                "receiver attention/byte/energy/store/dedup",
                "KnowledgeSystem snapshot/restore/clone legacy compatibility",
                "25D epistemic suffix width and no-45D-route ownership",
                "CPU/GPU same packet delivery and energy semantics",
                "checkpoint delayed packet exact replay",
            ],
            "full_required": True,
            "full_reason": "shared runtime/config/checkpoint/input-width change",
            "fresh_simulation_required_for_engineering_acceptance": False,
            "knowledge_on_science_after_engineering": True,
        },
    }


def build_review() -> dict[str, object]:
    facts = source_facts()
    return {
        "schema": SCHEMA,
        "classification": CLASSIFICATION,
        "simulation_runs": 0,
        "shared_runtime_change": False,
        "source_facts": facts,
        "source_fact_passed": sum(bool(v) for v in facts.values()),
        "source_fact_total": len(facts),
        "implementation_contract": implementation_contract(),
        "source_sha256": {
            path: _sha(path)
            for path in (
                "src/se/runtime/signalling.py",
                "src/se/information.py",
                "src/se/gpu_runtime.py",
                "src/se/runtime/sim.py",
                "src/se/runtime/checkpointing.py",
                "src/se/knowledge/system.py",
                "src/se/knowledge/storage.py",
                "src/se/cfg.py",
                "src/se/subject_vm/config.py",
                "src/se/subject_vm/ports.py",
                "src/se/runtime/subject_vm_activation.py",
                "src/se/subject_vm/ownership.py",
            )
        },
        "next_p0": NEXT,
    }


def main() -> None:
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
