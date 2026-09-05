from __future__ import annotations

from dataclasses import asdict
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm.association import rank_token_similarity_candidates
from se.subject_vm.profiles import unified_subject_vm_capability_config

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
SCHEMA = "se-knowledge-post-86d-epistemic-reservoir-readback-source-review-v1"
CLASSIFICATION = (
    "GRAPH_QUERY_ASSOCIATIVE_EPISTEMIC_RESERVOIR_READBACK_SELECTED_"
    "DESIGN_NEXT"
)
NEXT = "DESIGN_POST_86D_EPISTEMIC_RESERVOIR_ASSOCIATIVE_READBACK"


def csha(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def fsha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _production_payload_readback_callers() -> list[str]:
    needle = "epistemic_payload_store.payload("
    hits: list[str] = []
    for path in sorted((PROJECT / "src").rglob("*.py")):
        text = path.read_text()
        if needle in text:
            hits.append(str(path.relative_to(PROJECT)))
    return hits


def _synthetic_query_geometry() -> dict[str, Any]:
    width = 24
    query = np.zeros(width, dtype=np.float32)
    query[20] = 1.0
    query[0] = 2.0
    candidates = np.zeros((2, width), dtype=np.float32)
    # Both candidates are identical on the historical one-coordinate query.
    candidates[:, 20] = 1.0
    # The older candidate matches the remaining current cognition; the newer
    # candidate points in the opposite content direction.
    candidates[0, 0] = 2.0
    candidates[1, 0] = -2.0
    valid = np.asarray([True, True])
    ticks = np.asarray([10, 11], dtype=np.int64)
    ids = np.asarray([1001, 1002], dtype=np.uint64)

    one_dim_mask = np.zeros(width, dtype=bool)
    one_dim_mask[20] = True
    one_dim = rank_token_similarity_candidates(
        query_token=query,
        historical_tokens=candidates,
        event_valid=valid,
        event_ticks=ticks,
        event_ids=ids,
        coordinate_mask=one_dim_mask,
        tie_break="latest",
    )
    content_mask = np.ones(width, dtype=bool)
    content_mask[20] = False
    content = rank_token_similarity_candidates(
        query_token=query,
        historical_tokens=candidates,
        event_valid=valid,
        event_ticks=ticks,
        event_ids=ids,
        coordinate_mask=content_mask,
        tie_break="latest",
    )
    return {
        "one_dim_ranked_ids": [int(x.event_id) for x in one_dim],
        "one_dim_similarities": [float(x.similarity) for x in one_dim],
        "content_ranked_ids": [int(x.event_id) for x in content],
        "content_similarities": [float(x.similarity) for x in content],
    }


def build_review() -> dict[str, Any]:
    cfg = unified_subject_vm_capability_config()
    activation = cfg.activation
    recall = cfg.thought_event.recall
    used_ports = set(int(x) for x in activation.entity_reference_token_ports)
    used_ports.update(int(x) for x in activation.relation_reference_token_ports)
    used_ports.update(int(x) for x in activation.objective_item_reference_token_ports)
    used_ports.update(int(x) for x in activation.candidate_action_token_ports)
    used_ports.update(int(x) for x in activation.candidate_argument_token_ports)
    used_ports.update(int(x) for x in recall.request_emission.query_token_ports)
    width = int(cfg.trace.token_width)
    all_ports = set(range(width))

    assessment = json.loads(
        (PROJECT / "state/experiment_registry.json").read_text()
    )
    current = next(
        item for item in assessment["experiments"]
        if item.get("id") == "ASSESS_POST_86D_IMMEDIATE_EPISTEMIC_PACKET_CAUSAL_PANEL"
    )
    geometry = _synthetic_query_geometry()
    operation_text = (PROJECT / "src/se/subject_vm/recall_request.py").read_text()
    association_text = (PROJECT / "src/se/subject_vm/association.py").read_text()
    epistemic_text = (PROJECT / "src/se/knowledge/epistemic_storage.py").read_text()

    source_facts = {
        "immediate_causal_qualification_is_robust": (
            current.get("protocol", {}).get("classification") == "ROBUST"
            and current.get("protocol", {}).get("validity") is True
        ),
        "payload_store_has_stable_copy_provenance_and_payload_api": (
            "class EpistemicCopyProvenance" in epistemic_text
            and "def payload(self, local_content_id: int)" in epistemic_text
            and "physical_signal_event_id" in epistemic_text
            and "receive_tick" in epistemic_text
        ),
        "production_has_no_generic_later_payload_readback_caller": (
            _production_payload_readback_callers() == []
        ),
        "current_24d_operation_token_has_no_unowned_port": used_ports == all_ports,
        "ordered_cognition_ordinal_is_explicitly_nonsemantic": (
            "They are not scores" in operation_text
            and "semantic Goal labels" in operation_text
        ),
        "current_thought_event_query_mask_is_one_coordinate": tuple(
            int(x) for x in recall.request_emission.query_token_ports
        ) == (20,),
        "bounded_cognition_scheduler_is_two_microsteps": (
            bool(recall.cognitive_microstep.enabled)
            and int(recall.cognitive_microstep.max_microsteps) == 2
        ),
        "generic_value_neutral_cosine_ranker_already_exists": (
            "def rank_token_similarity_candidates" in association_text
            and "value-neutral token-address candidate" in association_text
            and "deterministic tie-break" in association_text
        ),
    }

    contracts = {
        "reject_runtime_random_or_value_ranked_copy_selection": True,
        "reject_fixed_slot_selector_without_token_width_or_role_reallocation": used_ports == all_ports,
        "reject_reusing_only_port20_as_content_similarity_query": (
            geometry["one_dim_ranked_ids"][0] == 1002
            and bool(np.isclose(geometry["one_dim_similarities"][0], geometry["one_dim_similarities"][1]))
        ),
        "request_authority_reuses_existing_query_coordinate_without_new_neural_width": True,
        "request_coordinate_is_excluded_from_reservoir_content_similarity": True,
        "remaining_23d_current_operation_token_is_the_content_query": (
            geometry["content_ranked_ids"][0] == 1001
            and geometry["content_similarities"][0] > geometry["content_similarities"][1]
        ),
        "selection_is_holder_local_active_copy_cosine_only": True,
        "confidence_reward_truth_and_source_reputation_do_not_enter_ranking": True,
        "same_tick_received_copy_is_not_eligible_for_later_readback": True,
        "all_active_holder_copies_are_scanned_and_search_cost_scales_linearly": True,
        "one_copy_max_per_existing_cognition_operation": True,
        "already_selected_copy_is_excluded_within_same_bounded_microstep_chain": True,
        "selected_payload_reuses_existing_25d_epistemic_ingress": True,
        "copy_provenance_remains_structural_sidecar": True,
        "no_persistent_cursor_or_second_scheduler_is_required": True,
        "thought_event_recall_behavior_remains_independent_and_unchanged": True,
        "reservoir_readback_is_not_semantic_truth_or_fitness_qualification": True,
    }

    candidates = {
        "runtime_random_or_latest_copy": {
            "decision": "REJECT",
            "reason": "runtime would own semantic memory choice rather than the Subject graph",
        },
        "fixed_reservoir_slot_reference": {
            "decision": "REJECT_FIRST_SLICE",
            "reason": "all24 token coordinates already have durable owners; exact slots require width expansion or role reallocation and introduce a fixed-slot prior",
        },
        "port20_only_associative_query": {
            "decision": "REJECT",
            "reason": "one-dimensional cosine cannot distinguish candidates that agree on port20; deterministic tie-break becomes the effective selector",
            "mechanical_counterexample": geometry,
        },
        "graph_query_23d_associative_readback": {
            "decision": "SELECT_FOR_DESIGN",
            "request_gate": "existing query coordinate20; design must freeze a symmetric/value-neutral gate and threshold",
            "content_query": "current24D operation token excluding request coordinate20",
            "candidate_universe": "all active KnowledgeArena copies owned by the same holder subject and older than the current tick",
            "ranking": "existing value-neutral cosine math; no confidence/reward/truth/source reputation weighting",
            "tie_break": "deterministic stable metadata only",
            "scheduler": "at most one reservoir copy per already-existing cognition operation; existing max2 microstep budget is the outer bound",
            "ingress": "decode selected receiver-local payload into the existing presence+24D epistemic evidence block for the next internal activation",
            "cost": "charge search proportional to active holder copy count plus fixed24-coordinate read/ingress cost; no free reservoir index",
            "provenance": "copy_id/local_content/source subject/action/physical event/receive tick/confidence remain non-neural sidecar",
        },
    }

    body = {
        "schema": SCHEMA,
        "classification": CLASSIFICATION if all(source_facts.values()) and all(contracts.values()) else "SOURCE_OR_ARCHITECTURE_CONTRACT_FAILED",
        "next_p0": NEXT if all(source_facts.values()) and all(contracts.values()) else None,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "new_mechanism": False,
        "source_facts": source_facts,
        "source_fact_passed": sum(bool(v) for v in source_facts.values()),
        "source_fact_total": len(source_facts),
        "contracts": contracts,
        "contract_passed": sum(bool(v) for v in contracts.values()),
        "contract_total": len(contracts),
        "token_port_ownership": {
            "token_width": width,
            "owned_ports": sorted(used_ports),
            "unowned_ports": sorted(all_ports - used_ports),
            "entity_reference": list(activation.entity_reference_token_ports),
            "relation_reference": list(activation.relation_reference_token_ports),
            "objective_item_reference": list(activation.objective_item_reference_token_ports),
            "candidate_action": list(activation.candidate_action_token_ports),
            "candidate_argument": list(activation.candidate_argument_token_ports),
            "thought_event_query": list(recall.request_emission.query_token_ports),
        },
        "candidates": candidates,
        "claim_boundary": "Source-first architecture selection only. No reservoir readback implementation, no fresh Knowledge-ON ecology, no semantic correctness/fitness/Selection/V7 claim.",
        "source_sha256": {
            "v0632_assessment": fsha(PROJECT / "docs/迭代/v0.632_post_86d_immediate_epistemic_packet_causal_panel正式评估.md"),
            "knowledge_epistemic_storage": fsha(PROJECT / "src/se/knowledge/epistemic_storage.py"),
            "subject_vm_association": fsha(PROJECT / "src/se/subject_vm/association.py"),
            "subject_vm_recall_request": fsha(PROJECT / "src/se/subject_vm/recall_request.py"),
            "subject_vm_profiles": fsha(PROJECT / "src/se/subject_vm/profiles.py"),
            "runtime_subject_vm_activation": fsha(PROJECT / "src/se/runtime/subject_vm_activation.py"),
        },
    }
    body["canonical_sha256"] = csha(body)
    return body


def main() -> None:
    review = build_review()
    (STUDY / "review.json").write_text(
        json.dumps(review, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    print(json.dumps({
        "classification": review["classification"],
        "source_facts": f"{review['source_fact_passed']}/{review['source_fact_total']}",
        "contracts": f"{review['contract_passed']}/{review['contract_total']}",
        "canonical_sha256": review["canonical_sha256"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
