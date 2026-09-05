from __future__ import annotations

from dataclasses import fields
import hashlib
import inspect
import json
from pathlib import Path

import numpy as np

from se.knowledge.epistemic_packet import EpistemicIngressBatch
from se.knowledge.epistemic_storage import ThoughtTokenPayloadStore
from se.knowledge.storage import KnowledgeArena
from se.subject_vm.profiles import unified_subject_vm_capability_config
from se.subject_vm.runtime import SubjectVMPendingActivationMetadata
from se.subject_vm.signal_projection import SIGNAL_CARRIER_WIDTH
from se.subject_vm.storage import SubjectVMStorage
from se.subject_vm.thought_event import SubjectVMThoughtEventAppendBatch

OUT = Path(__file__).with_name("review.json")


def _sha(value: object) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def build_review() -> dict[str, object]:
    cfg = unified_subject_vm_capability_config()
    ingress_fields = {f.name for f in fields(EpistemicIngressBatch)}
    pending_fields = {f.name for f in fields(SubjectVMPendingActivationMetadata)}
    thought_event_fields = {f.name for f in fields(SubjectVMThoughtEventAppendBatch)}

    store = ThoughtTokenPayloadStore()
    payload = np.arange(24, dtype=np.int16)
    same_a = store.intern(holder_subject_id=7, payload_q=payload)
    same_b = store.intern(holder_subject_id=7, payload_q=payload)
    other_holder = store.intern(holder_subject_id=8, payload_q=payload)
    store.record_copy(
        copy_id=1,
        local_content_id=same_a,
        holder_subject_id=7,
        source_subject_id=2,
        source_action_event_id=11,
        physical_signal_event_id=21,
        receive_tick=10,
        transport_confidence=0.5,
    )
    store.record_copy(
        copy_id=2,
        local_content_id=same_b,
        holder_subject_id=7,
        source_subject_id=3,
        source_action_event_id=12,
        physical_signal_event_id=22,
        receive_tick=20,
        transport_confidence=0.5,
    )

    arena = KnowledgeArena(initial_capacity=1)
    storage_init_source = inspect.getsource(SubjectVMStorage.__init__)
    source_facts = {
        "stored_payload_width_is_24": payload.size == int(cfg.trace.token_width) == 24,
        "immediate_ingress_exposes_local_content_id": "local_content_ids" in ingress_fields,
        "pending_activation_has_no_content_or_copy_pointer": not ({"local_content_ids", "copy_ids", "local_content_id", "copy_id"} & pending_fields),
        "thought_event_has_no_content_or_copy_pointer": not ({"local_content_ids", "copy_ids", "local_content_id", "copy_id"} & thought_event_fields),
        "thought_event_capacity_is_64": int(cfg.thought_event.capacity_per_subject) == 64,
        "thought_event_retention_is_48_ticks": int(cfg.thought_event.retention_ticks) == 48,
        "knowledge_arena_has_no_fixed_retention_ticks_field": not hasattr(arena, "retention_ticks"),
        "current_signal_projection_is_disabled": cfg.signal_projection.enabled is False,
        "existing_signal_projection_implementation_is_three_dimensional": int(SIGNAL_CARRIER_WIDTH) == 3,
        "storage_has_independent_trace_and_signal_readout_fields": all(
            token in storage_init_source
            for token in (
                "self.node_trace_port",
                "self.node_trace_gate",
                "self.node_signal_port",
                "self.node_signal_gate",
            )
        ),
        "same_holder_identical_payload_is_deduplicated": same_a == same_b and store.content_count == 2,
        "different_holder_identical_payload_is_not_cross_holder_deduplicated": other_holder != same_a,
        "multiple_copy_provenance_can_share_one_local_content": store.copy_count == 2 and store.copy_provenance[1].local_content_id == store.copy_provenance[2].local_content_id == same_a,
    }

    architectures = {
        "thought_event_exact_dereference": {
            "same_graph_choice": True,
            "actuator_orthogonal": True,
            "long_horizon_authority": False,
            "requires_new_pointer_bridge": True,
            "disposition": "SHORT_HORIZON_CONTROL_ONLY",
            "reason": "Current ingress has local_content_id, but pending/ThoughtEvent cores do not; the local arena is bounded to64 events and48 ticks, so exact event dereference would inherit short-memory lifetime unless another persistent pointer owner is added.",
        },
        "dedicated_same_graph_epistemic_query_projection": {
            "same_graph_choice": True,
            "actuator_orthogonal": True,
            "long_horizon_authority": True,
            "requires_new_readout_family": True,
            "runtime_value_selector": False,
            "disposition": "SELECT_FOR_EXACT_DESIGN",
            "reason": "A separate read-only graph projection can preserve subject ownership without reusing the saturated operation token; existing trace/signal projection families establish the node-state-to-bounded-carrier pattern, while the new family remains epistemic-domain specific rather than reusing the3D external signal carrier.",
        },
        "v0634_operation_space_association": {
            "same_graph_choice": True,
            "actuator_orthogonal": False,
            "long_horizon_authority": True,
            "disposition": "EXPLICIT_SIDE_EFFECT_CONTROL_ONLY",
            "reason": "v0.635 mechanically showed operation/address aliasing and request coupling.",
        },
        "legacy_query_key_topk_router": {
            "same_graph_choice": False,
            "actuator_orthogonal": True,
            "long_horizon_authority": True,
            "runtime_value_selector": True,
            "disposition": "REJECT",
            "reason": "Inherited second knowledge selector/router remains outside the unified Subject Graph ownership contract.",
        },
    }

    design_direction = {
        "selected_architecture": "dedicated_same_graph_epistemic_query_projection",
        "query_content_basis": "receiver_local_stored_thought_token_payload_24d",
        "request_authority": "independent_graph_produced_readback_request_surface",
        "direct_signal_carrier_reuse": False,
        "direct_operation_token_reuse": False,
        "second_cognition_network": False,
        "retrieval_candidate_authority": "receiver_local_content_id",
        "eligibility_basis": "at_least_one_active_same_holder_copy_meets_age_and_same_tick_exclusion",
        "duplicate_copy_effect_on_content_ranking": "collapse_same_local_content_id_before_similarity_ranking",
        "equal_best_distinct_content_policy": "fail_closed_no_readback",
        "confidence_reward_truth_reputation_age_rank": False,
        "neural_readback_payload_abi": "reuse_existing_25d_epistemic_input",
        "next_action": "DESIGN_POST_86D_DEDICATED_EPISTEMIC_QUERY_READBACK",
    }

    architecture_contracts = {
        "thought_event_route_not_selected_as_general_long_term": architectures["thought_event_exact_dereference"]["disposition"] == "SHORT_HORIZON_CONTROL_ONLY",
        "legacy_router_rejected": architectures["legacy_query_key_topk_router"]["disposition"] == "REJECT",
        "operation_space_route_control_only": architectures["v0634_operation_space_association"]["disposition"] == "EXPLICIT_SIDE_EFFECT_CONTROL_ONLY",
        "dedicated_same_graph_projection_selected": design_direction["selected_architecture"] == "dedicated_same_graph_epistemic_query_projection",
        "no_direct_signal_carrier_reuse": design_direction["direct_signal_carrier_reuse"] is False,
        "no_direct_operation_token_reuse": design_direction["direct_operation_token_reuse"] is False,
        "no_second_cognition_network": design_direction["second_cognition_network"] is False,
        "content_not_copy_is_ranking_identity": design_direction["retrieval_candidate_authority"] == "receiver_local_content_id",
        "duplicate_copies_collapse_before_ranking": design_direction["duplicate_copy_effect_on_content_ranking"].startswith("collapse"),
        "distinct_exact_tie_fails_closed": design_direction["equal_best_distinct_content_policy"] == "fail_closed_no_readback",
        "value_semantics_absent_from_ranking": design_direction["confidence_reward_truth_reputation_age_rank"] is False,
        "existing_epistemic_neural_abi_retained": design_direction["neural_readback_payload_abi"] == "reuse_existing_25d_epistemic_input",
    }

    classification = (
        "SELECT_DEDICATED_SAME_GRAPH_EPISTEMIC_QUERY_PROJECTION_WITH_CONTENT_LEVEL_RETRIEVAL_"
        "THOUGHTEVENT_SHORT_HORIZON_CONTROL_OPERATIONSPACE_SIDE_EFFECT_CONTROL_LEGACY_ROUTER_REJECTED_"
        "EXACT_DESIGN_NEXT"
    )
    result: dict[str, object] = {
        "schema": "knowledge-post-86d-nonaliased-reservoir-readback-architecture-review-v1",
        "simulation_runs": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "source_facts": source_facts,
        "architectures": architectures,
        "design_direction": design_direction,
        "architecture_contracts": architecture_contracts,
        "classification": classification,
    }
    result["source_facts_passed"] = sum(bool(v) for v in source_facts.values())
    result["source_facts_total"] = len(source_facts)
    result["architecture_contracts_passed"] = sum(bool(v) for v in architecture_contracts.values())
    result["architecture_contracts_total"] = len(architecture_contracts)
    result["canonical_sha256"] = _sha(result)
    return result


def main() -> None:
    result = build_review()
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
