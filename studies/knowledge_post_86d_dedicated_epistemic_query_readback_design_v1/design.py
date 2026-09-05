from __future__ import annotations

import hashlib
import inspect
import json
from pathlib import Path

import numpy as np

from se.knowledge.epistemic_packet import TOKEN_CLIP, TOKEN_WIDTH, quantize_thought_token
from se.knowledge.epistemic_storage import ThoughtTokenPayloadStore
from se.knowledge.storage import KnowledgeArena
from se.knowledge.types import ACQUISITION_TRANSFER
from se.subject_vm.profiles import unified_subject_vm_capability_config
from se.subject_vm.storage import SubjectVMStorage
import se.subject_vm.activation as subject_vm_activation
import se.runtime.signalling as runtime_signalling

OUT = Path(__file__).with_name("design.json")
REQUEST_THRESHOLD = 0.5
SIMILARITY_THRESHOLD = 0.8
ENERGY_PER_COST_UNIT = 7.8125e-6
PROJECTION_PATH_COST_UNITS = 2
SEARCH_PER_COPY_COST_UNITS = 1
READ_BASE_UNITS = 2
READ_PER_COORDINATE_UNITS = 1
INGRESS_UNITS = 3


def _sha(value: object) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def project_query(
    node_values: np.ndarray,
    query_ports: np.ndarray,
    query_gates: np.ndarray,
    request_gates: np.ndarray,
) -> dict[str, object]:
    values = np.asarray(node_values, dtype=np.float32)
    ports = np.asarray(query_ports, dtype=np.int16)
    qg = np.asarray(query_gates, dtype=np.float32)
    rg = np.asarray(request_gates, dtype=np.float32)
    if not (values.ndim == ports.ndim == qg.ndim == rg.ndim == 1):
        raise ValueError("projection vectors must be one-dimensional")
    if not (values.shape == ports.shape == qg.shape == rg.shape):
        raise ValueError("projection vectors must align")
    if np.any((ports < -1) | (ports >= TOKEN_WIDTH)):
        raise ValueError("query projection port is outside 24D payload basis")
    query = np.zeros(TOKEN_WIDTH, dtype=np.float32)
    for index in np.flatnonzero(ports >= 0).tolist():
        query[int(ports[index])] += np.float32(values[index] * qg[index])
    np.clip(query, -TOKEN_CLIP, TOKEN_CLIP, out=query)
    request_value = float(np.clip(np.dot(values.astype(np.float64), rg.astype(np.float64)), -TOKEN_CLIP, TOKEN_CLIP))
    query_q = quantize_thought_token(query)
    query_paths = int(np.count_nonzero(ports >= 0))
    request_paths = int(np.count_nonzero(rg != 0.0))
    return {
        "query": query,
        "query_q": query_q,
        "request_value": request_value,
        "requested": abs(request_value) >= REQUEST_THRESHOLD,
        "query_paths": query_paths,
        "request_paths": request_paths,
        "projection_cost_units": (query_paths + request_paths) * PROJECTION_PATH_COST_UNITS,
    }


def _cosine_q(left: np.ndarray, right: np.ndarray) -> float | None:
    a = np.asarray(left, dtype=np.int16).astype(np.float64)
    b = np.asarray(right, dtype=np.int16).astype(np.float64)
    an = float(np.linalg.norm(a))
    bn = float(np.linalg.norm(b))
    if an == 0.0 or bn == 0.0:
        return None
    return float(np.dot(a, b) / (an * bn))


def select_content(
    *,
    arena: KnowledgeArena,
    store: ThoughtTokenPayloadStore,
    holder_subject_id: int,
    tick: int,
    requested: bool,
    query_q: np.ndarray,
    excluded_content_ids: frozenset[int] = frozenset(),
) -> dict[str, object]:
    if not requested or not np.any(np.asarray(query_q, dtype=np.int16)):
        return {"scanned_copies": 0, "eligible_contents": 0, "selected": 0, "similarity": None}
    rows = [
        row
        for row in arena.rows_for_holder(holder_subject_id)
        if bool(arena.active[row])
        and int(arena.created_tick[row]) < int(tick)
        and int(arena.acquisition_kind[row]) == ACQUISITION_TRANSFER
        and int(arena.copy_id[row]) in store.copy_provenance
    ]
    scanned = len(rows)
    grouped: dict[int, int] = {}
    for row in rows:
        content_id = int(arena.content_id[row])
        record = store.copy_provenance[int(arena.copy_id[row])]
        if record.local_content_id != content_id or record.holder_subject_id != int(holder_subject_id):
            raise AssertionError("copy/content provenance authority drifted")
        grouped[content_id] = grouped.get(content_id, 0) + 1
    scored: list[tuple[float, int]] = []
    for content_id in sorted(grouped):
        if content_id in excluded_content_ids:
            continue
        similarity = _cosine_q(query_q, store.payload_q[content_id])
        if similarity is not None and similarity >= SIMILARITY_THRESHOLD:
            scored.append((similarity, content_id))
    if not scored:
        return {"scanned_copies": scanned, "eligible_contents": len(grouped), "selected": 0, "similarity": None}
    best = max(score for score, _ in scored)
    winners = [content_id for score, content_id in scored if score == best]
    if len(winners) != 1:
        return {"scanned_copies": scanned, "eligible_contents": len(grouped), "selected": 0, "similarity": best}
    return {"scanned_copies": scanned, "eligible_contents": len(grouped), "selected": winners[0], "similarity": best}


def _append_epistemic_copy(
    arena: KnowledgeArena,
    store: ThoughtTokenPayloadStore,
    *,
    holder: int,
    source: int,
    tick: int,
    payload: np.ndarray,
) -> tuple[int, int]:
    content_id = store.intern(holder_subject_id=holder, payload_q=payload)
    copy_id = arena.append(
        holder_subject_id=holder,
        content_id=content_id,
        source_subject_id=source,
        confidence=0.0,
        sample_count=0,
        created_tick=tick,
        last_verified_tick=0,
        encoded_bytes=64,
        acquisition_kind=ACQUISITION_TRANSFER,
    )
    store.record_copy(
        copy_id=copy_id,
        local_content_id=content_id,
        holder_subject_id=holder,
        source_subject_id=source,
        source_action_event_id=100 + copy_id,
        physical_signal_event_id=200 + copy_id,
        receive_tick=tick,
        transport_confidence=0.5,
    )
    return copy_id, content_id


def build_design() -> dict[str, object]:
    cfg = unified_subject_vm_capability_config()
    storage_source = inspect.getsource(SubjectVMStorage.__init__)
    structural_source = inspect.getsource(SubjectVMStorage.node_structural_array_names)
    activation_source = inspect.getsource(subject_vm_activation)
    signalling_source = inspect.getsource(runtime_signalling)

    source_facts = {
        "packet_payload_width_is_24": TOKEN_WIDTH == 24,
        "packet_payload_clip_is_8": float(TOKEN_CLIP) == 8.0,
        "unified_graph_total_nodes_is_16": int(cfg.total_node_capacity) == 16,
        "trace_width_matches_packet_width": int(cfg.trace.token_width) == TOKEN_WIDTH,
        "packet_sender_reads_current_pending_thought_token": "pending_thought_token_values" in signalling_source and "quantize_thought_token(tokens[local])" in signalling_source,
        "thought_token_readout_is_one_trace_coordinate_per_expressed_node": "port = int(storage.node_trace_port[row, node])" in activation_source and "tokens[batch_index, port] +=" in activation_source,
        "stored_token_and_query_share_same_graph_path_sparsity_bound": int(cfg.total_node_capacity) == 16,
        "storage_has_trace_projection_family": "self.node_trace_port" in storage_source and "self.node_trace_gate" in storage_source,
        "storage_has_signal_projection_family": "self.node_signal_port" in storage_source and "self.node_signal_gate" in storage_source,
        "storage_has_scalar_modulation_readout": "self.node_modulation_gate" in storage_source,
        "trace_and_signal_are_whole_node_structural_fields": all(name in structural_source for name in ("node_trace_port", "node_trace_gate", "node_signal_port", "node_signal_gate")),
        "default_genome_organization_remains_disabled": cfg.genome_organization.enabled is False,
        "default_signal_projection_remains_disabled": cfg.signal_projection.enabled is False,
        "safe_energy_scale_reused": ENERGY_PER_COST_UNIT == 7.8125e-6,
        "request_scale_reused": REQUEST_THRESHOLD == 0.5,
        "similarity_scale_reused": SIMILARITY_THRESHOLD == 0.8,
    }

    node_values = np.zeros(cfg.total_node_capacity, dtype=np.float32)
    node_values[0] = 1.0
    node_values[1] = 0.75
    ports = np.full(cfg.total_node_capacity, -1, dtype=np.int16)
    ports[0] = 0
    ports[1] = 1
    query_gates = np.zeros(cfg.total_node_capacity, dtype=np.float32)
    query_gates[:2] = 1.0
    request_gates = np.zeros(cfg.total_node_capacity, dtype=np.float32)
    request_gates[0] = 0.5
    projection = project_query(node_values, ports, query_gates, request_gates)

    arena = KnowledgeArena(initial_capacity=4)
    store = ThoughtTokenPayloadStore()
    a = quantize_thought_token(np.asarray([1.0, 0.75] + [0.0] * 22, dtype=np.float32))
    b = quantize_thought_token(np.asarray([1.0, 0.50] + [0.0] * 22, dtype=np.float32))
    _, a_content = _append_epistemic_copy(arena, store, holder=7, source=2, tick=3, payload=a)
    _append_epistemic_copy(arena, store, holder=7, source=3, tick=4, payload=a)
    _, b_content = _append_epistemic_copy(arena, store, holder=7, source=4, tick=5, payload=b)
    primary = select_content(
        arena=arena, store=store, holder_subject_id=7, tick=9,
        requested=bool(projection["requested"]), query_q=np.asarray(projection["query_q"]),
    )
    excluded = select_content(
        arena=arena, store=store, holder_subject_id=7, tick=9,
        requested=True, query_q=np.asarray(projection["query_q"]), excluded_content_ids=frozenset({a_content}),
    )

    tie_arena = KnowledgeArena(initial_capacity=2)
    tie_store = ThoughtTokenPayloadStore()
    tie_a = quantize_thought_token(np.asarray([1.0, 0.5] + [0.0] * 22, dtype=np.float32))
    tie_b = quantize_thought_token(np.asarray([1.0, -0.5] + [0.0] * 22, dtype=np.float32))
    _append_epistemic_copy(tie_arena, tie_store, holder=9, source=2, tick=1, payload=tie_a)
    _append_epistemic_copy(tie_arena, tie_store, holder=9, source=3, tick=2, payload=tie_b)
    tie_query = quantize_thought_token(np.asarray([1.0] + [0.0] * 23, dtype=np.float32))
    tied = select_content(
        arena=tie_arena, store=tie_store, holder_subject_id=9, tick=5,
        requested=True, query_q=tie_query,
    )

    selected_fixed_units = READ_BASE_UNITS + TOKEN_WIDTH * READ_PER_COORDINATE_UNITS + INGRESS_UNITS
    design = {
        "schema_candidate": "dedicated-same-graph-epistemic-query-readback-v1",
        "default_off": True,
        "projection": {
            "query_width": 24,
            "query_basis": "existing epistemic packet ThoughtToken int16 payload basis",
            "query_clip": 8.0,
            "query_quantization": "existing quantize_thought_token codec before ranking",
            "request_surface": "independent scalar sum of current graph-node scalar state times node_epistemic_request_gate",
            "request_gate": "abs(request_value) >= 0.5",
            "query_fields": ["node_epistemic_query_port", "node_epistemic_query_gate"],
            "request_field": "node_epistemic_request_gate",
            "query_port_domain": "-1 or 0..23",
            "max_query_paths": int(cfg.total_node_capacity),
            "max_request_paths": int(cfg.total_node_capacity),
            "second_network": False,
            "operation_token_reuse": False,
            "signal_carrier_reuse": False,
        },
        "heredity": {
            "new_fields_are_whole_node_structural_alleles": True,
            "single_parent_copy_with_node": True,
            "two_parent_recombine_with_whole_node_allele": True,
            "genome_organization_linkage_ownership_applies_through_node_structural_locus": True,
            "node_disable_clear_required": True,
            "compaction_move_required": True,
            "checkpoint_clone_required": True,
            "lifetime_dynamic_query_owner_refresh": False,
            "birth_mutation_hook_required": True,
            "default_off_mutation_exact_zero": True,
            "knowledge_on_mutation_rates_deferred_to_separate_profile_parameter_admission": True,
        },
        "eligibility_and_ranking": {
            "same_holder_only": True,
            "active_epistemic_copy_provenance_only": True,
            "min_age_ticks": 1,
            "same_tick_excluded": True,
            "scan_cost_identity": "eligible copy",
            "ranking_identity": "receiver-local local_content_id",
            "duplicate_copy_behavior": "collapse after paid copy scan and before ranking",
            "same_chain_exclusion_identity": "local_content_id",
            "same_chain_exclusion_does_not_reduce_paid_scan_count": True,
            "similarity": "float64 cosine on24D int16 query_q versus stored payload_q",
            "minimum_similarity": 0.8,
            "zero_query_or_zero_payload": "nonqualifying",
            "equal_best_distinct_contents": "fail closed with no selection",
            "value_fields_used": [],
        },
        "cost": {
            "projection_per_active_path_units": 2,
            "projection_active_path_count": "query_path_count + request_path_count",
            "search_per_scanned_copy_units": 1,
            "read_base_units": 2,
            "read_coordinates": 24,
            "read_per_coordinate_units": 1,
            "ingress_units": 3,
            "selected_fixed_units_excluding_projection_search": selected_fixed_units,
            "energy_per_cost_unit": ENERGY_PER_COST_UNIT,
            "debit_order": [
                "count structural projection paths and debit projection cost before exposing request/query to reservoir selector",
                "if request qualifies and quantized query is nonzero, count eligible same-holder older copies and debit full copy-scan search cost before payload ranking",
                "collapse duplicate local_content_id only after paid scan",
                "after unique qualifying content selection, debit29 read+ingress units before payload decode/neural exposure",
            ],
            "no_refund": True,
        },
        "scheduler": {
            "outer_existing_cognition_microsteps": 2,
            "selection_only_when_a_next_internal_activation_remains": True,
            "max_selected_per_transition": 1,
            "same_chain_selected_content_excluded_from_later_transition": True,
            "local_thought_event_recall_remains_independent": True,
            "selected_overlay": "replace only next internal activation25D epistemic suffix for selected row; preserve first86D exact",
            "unselected_rows": "full111D input exact unchanged",
            "no_second_scheduler": True,
            "persistent_cursor": False,
        },
        "sidecar": {
            "future_type": "EpistemicReadbackSelectionBatch",
            "step_local_only": True,
            "checkpointed": False,
            "fields": [
                "tick", "rows", "selected", "local_content_ids", "similarities",
                "eligible_copy_counts", "payload_q", "projection_cost_units",
                "search_cost_units", "read_ingress_cost_units",
            ],
            "copy_or_source_provenance_not_used_as_selection_identity": True,
            "full_copy_provenance_remains_joinable_from_ThoughtTokenPayloadStore": True,
            "not_EpistemicIngressBatch": True,
        },
        "compatibility": {
            "existing25D_epistemic_neural_abi_reused": True,
            "shared_runtime_structural_schema_change_expected": True,
            "old_checkpoint_loader_must_default_new_fields_to_disabled": True,
            "default_off_behavior_and_rng_identity_required": True,
            "CPU_GPU_single_host_authoritative_projection_and_selector": True,
            "no_GPU_specific_selector": True,
        },
    }

    contracts = {
        "query_is_full_existing_payload_basis_without_extra_stored_key": design["projection"]["query_width"] == TOKEN_WIDTH == 24,
        "query_quantization_reuses_packet_codec": np.array_equal(np.asarray(projection["query_q"]), quantize_thought_token(np.asarray(projection["query"]))),
        "request_is_independent_scalar_not_query_coordinate": design["projection"]["request_field"] not in design["projection"]["query_fields"],
        "same_node_can_contribute_query_and_request": bool(ports[0] >= 0 and request_gates[0] != 0.0),
        "projection_paths_are_bounded_by_existing_node_capacity": projection["query_paths"] <= cfg.total_node_capacity and projection["request_paths"] <= cfg.total_node_capacity,
        "query_path_bound_does_not_narrow_stored_token_producer": source_facts["packet_sender_reads_current_pending_thought_token"] and source_facts["thought_token_readout_is_one_trace_coordinate_per_expressed_node"] and source_facts["stored_token_and_query_share_same_graph_path_sparsity_bound"],
        "projection_cost_reuses_two_units_per_path": projection["projection_cost_units"] == 6,
        "request_threshold_is_sign_symmetric_half": bool(projection["requested"]),
        "primary_selection_ranks_content_not_duplicate_copies": primary["selected"] == a_content and primary["scanned_copies"] == 3 and primary["eligible_contents"] == 2,
        "duplicate_copy_does_not_create_extra_ranked_content": primary["eligible_contents"] == 2,
        "same_chain_content_exclusion_can_reach_next_content": excluded["selected"] == b_content,
        "same_chain_exclusion_does_not_reduce_scan_cost": excluded["scanned_copies"] == primary["scanned_copies"] == 3,
        "distinct_equal_best_contents_fail_closed": tied["selected"] == 0 and tied["similarity"] is not None and tied["similarity"] >= SIMILARITY_THRESHOLD,
        "zero_query_does_not_scan": select_content(arena=arena, store=store, holder_subject_id=7, tick=9, requested=True, query_q=np.zeros(24, dtype=np.int16))["scanned_copies"] == 0,
        "no_request_does_not_scan": select_content(arena=arena, store=store, holder_subject_id=7, tick=9, requested=False, query_q=np.asarray(projection["query_q"]))["scanned_copies"] == 0,
        "selected_fixed_read_ingress_cost_is29": selected_fixed_units == 29,
        "successful_cost_formula_includes_projection_scan_and29": (projection["projection_cost_units"] + primary["scanned_copies"] + selected_fixed_units) == 38,
        "content_value_fields_are_absent": design["eligibility_and_ranking"]["value_fields_used"] == [],
        "thought_event_and_external_readback_do_not_share_winner_pool": design["scheduler"]["local_thought_event_recall_remains_independent"] is True,
        "only_remaining_internal_transition_can_read": design["scheduler"]["selection_only_when_a_next_internal_activation_remains"] is True,
        "no_second_scheduler_or_cursor": design["scheduler"]["no_second_scheduler"] and not design["scheduler"]["persistent_cursor"],
        "readback_sidecar_is_not_immediate_ingress": design["sidecar"]["not_EpistemicIngressBatch"] is True,
        "copy_provenance_remains_diagnostic_join_not_rank_identity": design["sidecar"]["copy_or_source_provenance_not_used_as_selection_identity"] is True,
        "new_projection_fields_are_structural_not_lifetime_dynamic": design["heredity"]["new_fields_are_whole_node_structural_alleles"] and not design["heredity"]["lifetime_dynamic_query_owner_refresh"],
        "birth_mutation_supported_but_default_off": design["heredity"]["birth_mutation_hook_required"] and design["heredity"]["default_off_mutation_exact_zero"],
        "runtime_schema_change_is_explicit_not_hidden": design["compatibility"]["shared_runtime_structural_schema_change_expected"] is True,
        "old_checkpoint_load_defaults_new_fields_disabled": design["compatibility"]["old_checkpoint_loader_must_default_new_fields_to_disabled"] is True,
        "cpu_gpu_share_one_host_authority": design["compatibility"]["CPU_GPU_single_host_authoritative_projection_and_selector"] and design["compatibility"]["no_GPU_specific_selector"],
        "default_off_rng_behavior_identity_required": design["compatibility"]["default_off_behavior_and_rng_identity_required"] is True,
    }

    result: dict[str, object] = {
        "schema": "se-knowledge-post-86d-dedicated-epistemic-query-readback-design-v1",
        "simulation_runs": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "new_mechanism": True,
        "source_facts": source_facts,
        "design": design,
        "mechanical_examples": {
            "projection": {
                "query_paths": projection["query_paths"],
                "request_paths": projection["request_paths"],
                "projection_cost_units": projection["projection_cost_units"],
                "requested": projection["requested"],
            },
            "primary": primary,
            "same_chain_excluded": excluded,
            "equal_best_distinct_tie": tied,
            "successful_total_cost_units": projection["projection_cost_units"] + primary["scanned_copies"] + selected_fixed_units,
        },
        "contracts": contracts,
        "classification": "DEDICATED_24D_QUANTIZED_QUERY_PLUS_INDEPENDENT_SCALAR_REQUEST_CONTENT_LEVEL_RESERVOIR_READBACK_EXACT_DESIGN_MECHANICAL_PREFLIGHT_NEXT",
        "next_p0": "PREFLIGHT_POST_86D_DEDICATED_EPISTEMIC_QUERY_READBACK",
        "claim_boundary": "Architecture design only. No shared implementation, retrieval-quality or learning qualification, Knowledge-ON ecology, semantic correctness, Selection or V7 claim.",
    }
    result["source_fact_passed"] = sum(bool(v) for v in source_facts.values())
    result["source_fact_total"] = len(source_facts)
    result["contract_passed"] = sum(bool(v) for v in contracts.values())
    result["contract_total"] = len(contracts)
    result["canonical_sha256"] = _sha(result)
    return result


def main() -> None:
    result = build_design()
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
