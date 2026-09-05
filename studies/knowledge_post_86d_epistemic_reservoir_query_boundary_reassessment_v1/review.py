from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

from se.knowledge.storage import KnowledgeArena
from se.subject_vm.action_candidate import derive_action_candidates
from se.subject_vm.profiles import unified_subject_vm_capability_config

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).with_name("review.json")


def _sha256_json(value: object) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def build_review() -> dict[str, object]:
    cfg = unified_subject_vm_capability_config()
    activation = cfg.activation
    request_cfg = cfg.thought_event.recall.request_emission

    groups = {
        "entity": tuple(int(x) for x in activation.entity_reference_token_ports),
        "relation": tuple(int(x) for x in activation.relation_reference_token_ports),
        "objective_item": tuple(int(x) for x in activation.objective_item_reference_token_ports),
        "action": tuple(int(x) for x in activation.candidate_action_token_ports),
        "argument": tuple(int(x) for x in activation.candidate_argument_token_ports),
        "thought_event_query": tuple(int(x) for x in request_cfg.query_token_ports),
    }
    token_width = int(cfg.trace.token_width)
    all_ports = tuple(sorted(x for values in groups.values() for x in values))
    query_port = groups["thought_event_query"][0]
    non_query_consumers = tuple(
        sorted(x for name, values in groups.items() if name != "thought_event_query" for x in values)
    )
    v0634_query_ports = tuple(i for i in range(token_width) if i != query_port)

    # A high-cosine reservoir query can simultaneously be a valid Action candidate,
    # because the candidate ports are part of the proposed 23D query surface.
    token = np.zeros((1, token_width), dtype=np.float32)
    token[0, activation.candidate_action_token_ports[0]] = 1.0
    token[0, query_port] = np.float32(0.5)
    candidates, accounting = derive_action_candidates(
        operation_tokens=token,
        emitted=np.asarray([True], dtype=bool),
        action_ports=tuple(activation.candidate_action_token_ports),
        argument_ports=tuple(activation.candidate_argument_token_ports),
        rows=np.asarray([0], dtype=np.int32),
        cognition_ordinals=np.asarray([1], dtype=np.int32),
    )
    query = token[0, list(v0634_query_ports)].astype(np.float64)
    identical_payload_query = query.copy()
    cosine = float(np.dot(query, identical_payload_query) / (np.linalg.norm(query) ** 2))

    # copy_id is append-order monotone. With increasing created ticks, the lowest
    # ID is therefore the older copy, so the proposed tie-break is not age-neutral.
    arena = KnowledgeArena(initial_capacity=2)
    first = arena.append(
        holder_subject_id=1,
        content_id=1,
        source_subject_id=2,
        confidence=0.0,
        sample_count=0,
        created_tick=10,
        last_verified_tick=0,
        encoded_bytes=64,
    )
    second = arena.append(
        holder_subject_id=1,
        content_id=2,
        source_subject_id=3,
        confidence=0.0,
        sample_count=0,
        created_tick=20,
        last_verified_tick=0,
        encoded_bytes=64,
    )

    source_facts = {
        "trace_width_is_24": token_width == 24,
        "consumer_codebook_covers_all_24": all_ports == tuple(range(24)),
        "consumer_ports_are_unique": len(set(all_ports)) == len(all_ports) == 24,
        "thought_event_query_is_port20": groups["thought_event_query"] == (20,),
        "v0634_23d_query_equals_all_nonquery_consumer_ports": v0634_query_ports == non_query_consumers,
        "query_counterexample_passes_v0634_similarity": abs(cosine - 1.0) < 1e-12,
        "same_query_counterexample_emits_action_candidate": candidates is not None and np.asarray(candidates.rows).size == 1 and accounting.emitted_candidates == 1,
        "copy_id_is_append_order_monotone": (first, second) == (1, 2),
        "lowest_copy_id_is_older_in_increasing_tick_example": int(arena.created_tick[first - 1]) < int(arena.created_tick[second - 1]),
        "v0634_gate_uses_existing_local_query_coordinate": query_port in groups["thought_event_query"] and abs(float(token[0, query_port])) >= 0.5,
    }

    conclusions = {
        "later_reservoir_readback_problem_remains_real": True,
        "v0634_content_query_is_role_neutral": False,
        "v0634_query_is_actuator_address_orthogonal": False,
        "v0634_external_request_is_independent_of_local_query_content": False,
        "v0634_lowest_copy_id_tie_is_age_neutral": False,
        "v0634_mechanical_preflight_should_remain_next": False,
        "next_action": "REVIEW_POST_86D_EPISTEMIC_RESERVOIR_NONALIASED_READBACK_ARCHITECTURES",
    }
    classification = (
        "PERSISTENT_READBACK_GAP_REMAINS_BUT_V0634_QUERY_SURFACE_ALIASES_FULL_OPERATION_CODEBOOK_"
        "PORT20_COUPLES_LOCAL_QUERY_WITH_EXTERNAL_GATE_LOWEST_COPY_ID_IS_PRIMACY_TIE_"
        "ORIGINAL_PREFLIGHT_BLOCKED_NONALIASED_ARCHITECTURE_REVIEW_NEXT"
    )
    core = {
        "schema": "knowledge-post-86d-epistemic-reservoir-query-boundary-reassessment-v1",
        "simulation_runs": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "token_width": token_width,
        "consumer_groups": {k: list(v) for k, v in groups.items()},
        "v0634_content_query_ports": list(v0634_query_ports),
        "counterexample_cosine": cosine,
        "counterexample_candidate_action_id": None if candidates is None else int(candidates.action_ids[0]),
        "copy_id_tick_example": {"first": [first, 10], "second": [second, 20]},
        "source_facts": source_facts,
        "conclusions": conclusions,
        "classification": classification,
    }
    core["source_facts_passed"] = sum(bool(v) for v in source_facts.values())
    core["source_facts_total"] = len(source_facts)
    core["canonical_sha256"] = _sha256_json(core)
    return core


def main() -> None:
    review = build_review()
    OUT.write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(review, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
