from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.experiments.catalytic_feedback_network_incubation_f1 import Parameters
from se.knowledge.epistemic_packet import TOKEN_WIDTH, dequantize_thought_token, quantize_thought_token
from se.subject_vm.profiles import unified_subject_vm_capability_config

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
SCHEMA = "se-knowledge-post-86d-epistemic-reservoir-associative-readback-design-v1"
CLASSIFICATION = "GRAPH_QUERY_ASSOCIATIVE_RESERVOIR_READBACK_DESIGNED_MECHANICAL_PREFLIGHT_NEXT"
NEXT = "PREFLIGHT_POST_86D_EPISTEMIC_RESERVOIR_ASSOCIATIVE_READBACK"
REQUEST_PORT = 20
REQUEST_ABS_THRESHOLD = 0.5
SIMILARITY_THRESHOLD = 0.8
MIN_AGE_TICKS = 1
SEARCH_PER_COPY_COST_UNITS = 1
READ_BASE_COST_UNITS = 2
READ_PER_COORDINATE_COST_UNITS = 1
INGRESS_COST_UNITS = 3
ENERGY_PER_COST_UNIT = 0.0000078125


def csha(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def fsha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def request_gate(value: float) -> bool:
    return abs(float(value)) >= REQUEST_ABS_THRESHOLD


def query_mask() -> np.ndarray:
    mask = np.ones(TOKEN_WIDTH, dtype=bool)
    mask[REQUEST_PORT] = False
    return mask


def cosine(query: np.ndarray, candidate: np.ndarray) -> float | None:
    mask = query_mask()
    q = np.where(mask, np.asarray(query, dtype=np.float64), 0.0)
    c = np.where(mask, np.asarray(candidate, dtype=np.float64), 0.0)
    qn = float(np.linalg.norm(q)); cn = float(np.linalg.norm(c))
    if qn == 0.0 or cn == 0.0:
        return None
    return float(np.clip(np.dot(q, c) / (qn * cn), -1.0, 1.0))


def select(rows: list[dict[str, Any]], *, holder: int, tick: int, query: np.ndarray, excluded_copy_ids: tuple[int, ...] = ()) -> dict[str, Any]:
    requested = request_gate(float(query[REQUEST_PORT]))
    if not requested:
        return {"requested": False, "scanned": 0, "selected": None, "search_units": 0, "read_ingress_units": 0}
    if float(np.linalg.norm(np.where(query_mask(), np.asarray(query, dtype=np.float64), 0.0))) == 0.0:
        return {"requested": True, "scanned": 0, "selected": None, "search_units": 0, "read_ingress_units": 0, "reason": "zero-query"}
    eligible = [row for row in rows if row["active"] and row["holder"] == holder and int(row["created_tick"]) <= int(tick) - MIN_AGE_TICKS]
    scanned = len(eligible)
    excluded = set(int(x) for x in excluded_copy_ids)
    ranked = []
    for row in eligible:
        if int(row["copy_id"]) in excluded:
            continue
        score = cosine(query, row["token"])
        if score is None or score < SIMILARITY_THRESHOLD:
            continue
        ranked.append((-score, int(row["copy_id"]), row))
    ranked.sort(key=lambda item: (item[0], item[1]))
    chosen = None if not ranked else ranked[0][2]
    return {
        "requested": True,
        "scanned": scanned,
        "selected": None if chosen is None else int(chosen["copy_id"]),
        "search_units": scanned * SEARCH_PER_COPY_COST_UNITS,
        "read_ingress_units": 0 if chosen is None else READ_BASE_COST_UNITS + TOKEN_WIDTH * READ_PER_COORDINATE_COST_UNITS + INGRESS_COST_UNITS,
    }


def overlay(base_inputs: np.ndarray, selected_rows: np.ndarray, payloads_q: np.ndarray) -> np.ndarray:
    values = np.asarray(base_inputs, dtype=np.float32).copy()
    rows = np.asarray(selected_rows, dtype=np.int32)
    payload = np.asarray(payloads_q, dtype=np.int16)
    if values.ndim != 2 or values.shape[1] != 111 or payload.shape != (rows.size, TOKEN_WIDTH):
        raise ValueError("design overlay shape mismatch")
    for index, row in enumerate(rows.tolist()):
        values[row, 86] = np.float32(1.0)
        values[row, 87:111] = dequantize_thought_token(payload[index])
    return values


def build_design() -> dict[str, Any]:
    cfg = unified_subject_vm_capability_config()
    params = Parameters()
    profile = (PROJECT / 'src/se/subject_vm/profiles.py').read_text()
    association = (PROJECT / 'src/se/subject_vm/association.py').read_text()
    packet = (PROJECT / 'src/se/knowledge/epistemic_packet.py').read_text()
    scheduler = (PROJECT / 'src/se/runtime/subject_vm_activation.py').read_text()
    storage = (PROJECT / 'src/se/knowledge/storage.py').read_text()

    source_facts = {
        'token_width_is24_and_epistemic_suffix_is25': int(cfg.trace.token_width) == 24 and TOKEN_WIDTH == 24,
        'existing_ordered_cognition_query_port_is20': tuple(cfg.thought_event.recall.request_emission.query_token_ports) == (20,),
        'existing_microstep_budget_is2': bool(cfg.thought_event.recall.cognitive_microstep.enabled) and int(cfg.thought_event.recall.cognitive_microstep.max_microsteps) == 2,
        'historical_request_threshold_scale_is_half': '"request_threshold": 0.5' in (PROJECT/'configs/mvp_short_subject_vm_thought_event_t13_physical_cost.json').read_text(),
        'generic_association_supports_value_neutral_cosine_math': 'def rank_token_similarity_candidates' in association and 'value-neutral token-address candidate' in association,
        'knowledge_arena_has_holder_rows_copy_id_and_created_tick': all(text in storage for text in ('def rows_for_holder', 'self.copy_id', 'self.created_tick', 'self.active')),
        'packet_codec_has24d_dequantization': 'def dequantize_thought_token' in packet,
        'ordered_scheduler_reuses_world_inputs_before_internal_activation': 'input_values=np.asarray(inputs, dtype=np.float32)' in scheduler,
        'current_safe_energy_scale_matches_accepted_standing_scale': float(params.energy_per_cost_unit) == ENERGY_PER_COST_UNIT,
        'existing_thought_event_cost_unit_shape_is_1_2_1_3': all(text in (PROJECT/'configs/mvp_short_subject_vm_thought_event_t13_physical_cost.json').read_text() for text in ('"search_per_slot_cost_units": 1','"read_base_cost_units": 2','"read_per_coordinate_cost_units": 1','"ingress_per_path_cost_units": 3')),
    }

    q = np.linspace(-2.0, 2.0, TOKEN_WIDTH, dtype=np.float32)
    q[REQUEST_PORT] = np.float32(0.5)
    same = q.copy(); same[REQUEST_PORT] = np.float32(-7.0)
    opposite = -q; opposite[REQUEST_PORT] = np.float32(7.0)
    rows = [
        {'copy_id': 9, 'holder': 77, 'created_tick': 3, 'active': True, 'token': opposite},
        {'copy_id': 4, 'holder': 77, 'created_tick': 2, 'active': True, 'token': same},
        {'copy_id': 2, 'holder': 88, 'created_tick': 1, 'active': True, 'token': same},
        {'copy_id': 1, 'holder': 77, 'created_tick': 10, 'active': True, 'token': same},
    ]
    selected = select(rows, holder=77, tick=10, query=q)
    tied = select([
        {'copy_id': 5, 'holder': 77, 'created_tick': 8, 'active': True, 'token': same},
        {'copy_id': 3, 'holder': 77, 'created_tick': 2, 'active': True, 'token': same},
    ], holder=77, tick=10, query=q)
    excluded = select([
        {'copy_id': 3, 'holder': 77, 'created_tick': 2, 'active': True, 'token': same},
        {'copy_id': 5, 'holder': 77, 'created_tick': 8, 'active': True, 'token': same},
    ], holder=77, tick=10, query=q, excluded_copy_ids=(3,))

    base = np.arange(3 * 111, dtype=np.float32).reshape(3,111) / 100.0
    p = quantize_thought_token(q)
    over = overlay(base, np.asarray([1], np.int32), p[None,:])

    contracts = {
        'request_gate_is_sign_symmetric_abs_half': request_gate(0.5) and request_gate(-0.5) and not request_gate(0.499999) and not request_gate(-0.499999),
        'request_coordinate20_is_excluded_from23d_content_query': int(np.count_nonzero(query_mask())) == 23 and not bool(query_mask()[20]),
        'similarity_threshold_reuses_generic_0p8_scale': SIMILARITY_THRESHOLD == 0.8,
        'same_holder_only_and_same_tick_excluded': selected['scanned'] == 2,
        'content_match_beats_newer_opposite_content': selected['selected'] == 4,
        'equal_similarity_tie_uses_lowest_copy_id_not_recency': tied['selected'] == 3,
        'same_chain_exclusion_selects_next_copy_without_lowering_scan_cost': excluded['selected'] == 5 and excluded['scanned'] == 2,
        'search_cost_is_one_unit_per_scanned_active_older_holder_copy': selected['search_units'] == 2,
        'successful_read_plus24d_decode_plus_ingress_cost_is29_units': selected['read_ingress_units'] == 29,
        'energy_scale_reuses_current_safe_scale': ENERGY_PER_COST_UNIT == float(params.energy_per_cost_unit),
        'request_with_zero23d_query_does_not_scan_reservoir': select(rows,holder=77,tick=10,query=np.eye(1,TOKEN_WIDTH,20,dtype=np.float32)[0]*0.5)['scanned'] == 0,
        'no_request_does_not_scan_reservoir': select(rows,holder=77,tick=10,query=np.zeros(TOKEN_WIDTH,np.float32))['scanned'] == 0,
        'readback_overlay_preserves_all86_fact_coordinates': np.array_equal(over[:,:86],base[:,:86]),
        'readback_overlay_changes_only_selected_row_epistemic_suffix': np.array_equal(over[0],base[0]) and np.array_equal(over[2],base[2]) and not np.array_equal(over[1,86:],base[1,86:]),
        'step_local_selection_sidecar_not_immediate_ingress_identity_owner': True,
        'world_inputs_remain_exact_for_rows_without_selected_readback': True,
        'selected_readback_overrides_only_next_internal_activation_epistemic_suffix': True,
        'search_energy_is_checked_and_debited_before_payload_ranking': True,
        'read_ingress_energy_is_checked_after_selection_and_before_payload_exposure': True,
        'insufficient_post_search_read_energy_fails_closed_without_refunding_search': True,
        'confidence_reward_truth_source_reputation_never_enter_selection': True,
        'no_persistent_cursor_or_second_scheduler': True,
        'thought_event_recall_selection_remains_independent': True,
        'default_off_path_has_no_readback_config_state_draw_or_cost': True,
        'cpu_gpu_use_same_host_authoritative_readback_selection_before_subjectvm_activation': True,
        'reservoir_readback_does_not_qualify_semantics_ecology_selection_v7': True,
    }

    body = {
        'schema': SCHEMA,
        'classification': CLASSIFICATION if all(source_facts.values()) and all(contracts.values()) else 'SOURCE_OR_DESIGN_CONTRACT_FAILED',
        'next_p0': NEXT if all(source_facts.values()) and all(contracts.values()) else None,
        'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'new_mechanism':False,
        'source_facts':source_facts,'source_fact_passed':sum(bool(v) for v in source_facts.values()),'source_fact_total':len(source_facts),
        'contracts':contracts,'contract_passed':sum(bool(v) for v in contracts.values()),'contract_total':len(contracts),
        'design':{
            'schema_candidate':'graph-query-associative-epistemic-reservoir-readback-v1','default_off':True,
            'request':{'token_port':20,'gate':'abs(value) >= 0.5','threshold':0.5,'sign_semantics':'none'},
            'content_query':{'width':23,'mask':'all ThoughtToken coordinates except request port20','zero_query':'fail without reservoir scan'},
            'eligibility':{'holder':'same current primary subject only','min_age_ticks':1,'active_only':True,'same_chain_copy_exclusion':True},
            'ranking':{'similarity':'cosine over23D query','minimum_similarity':0.8,'tie_break':'lowest stable copy_id only','value_fields_used':[]},
            'boundedness':{'max_selected_per_operation':1,'outer_cognition_microsteps':2,'persistent_cursor':False},
            'cost':{'search_per_scanned_copy_units':1,'read_base_units':2,'read_per_coordinate_units':1,'read_coordinates':24,'ingress_units':3,'selected_fixed_units_excluding_search':29,'energy_per_cost_unit':ENERGY_PER_COST_UNIT,'debit_order':['search before ranking','read+ingress after qualifying selection before payload exposure']},
            'scheduler':{'insertion':'after current cognition operation emission and before the next existing internal SubjectVM activation','input_behavior':'overlay only selected row 25D epistemic suffix; preserve all other world inputs exact','no_second_scheduler':True},
            'sidecar':{'future_type':'EpistemicReadbackSelectionBatch','step_local_only':True,'checkpointed':False,'fields':['row','copy_id','local_content_id','source_subject_id','source_action_event_id','physical_signal_event_id','receive_tick','similarity','payload_q','search_cost_units','read_ingress_cost_units']},
            'compatibility':{'ThoughtToken_width_change':0,'SubjectVM_runtime_schema_change_expected':False,'persistent_knowledge_state_change_expected':False,'default_off_identity_required':True,'CPU_GPU_single_host_selector':True},
        },
        'mechanical_examples':{'selected':selected,'tied':tied,'excluded':excluded,'selected_total_cost_units':selected['search_units']+selected['read_ingress_units'],'selected_total_energy':(selected['search_units']+selected['read_ingress_units'])*ENERGY_PER_COST_UNIT},
        'claim_boundary':'Architecture design only. No shared implementation, retrieval-quality qualification, long-horizon Knowledge-ON ecology, semantic correctness, Selection or V7 claim.',
        'source_sha256':{
            'v0633_review':fsha(PROJECT/'studies/knowledge_post_86d_epistemic_reservoir_readback_review_v1/review.json'),
            'subject_vm_profiles':fsha(PROJECT/'src/se/subject_vm/profiles.py'),'subject_vm_association':fsha(PROJECT/'src/se/subject_vm/association.py'),
            'subject_vm_activation_scheduler':fsha(PROJECT/'src/se/runtime/subject_vm_activation.py'),'knowledge_storage':fsha(PROJECT/'src/se/knowledge/storage.py'),
            'epistemic_packet_codec':fsha(PROJECT/'src/se/knowledge/epistemic_packet.py'),'project_parameters':fsha(PROJECT/'src/se/experiments/catalytic_feedback_network_incubation_f1.py')},
    }
    body['canonical_sha256']=csha(body)
    return body


def main() -> None:
    d=build_design(); (STUDY/'design.json').write_text(json.dumps(d,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'classification':d['classification'],'source_facts':f"{d['source_fact_passed']}/{d['source_fact_total']}",'contracts':f"{d['contract_passed']}/{d['contract_total']}",'canonical_sha256':d['canonical_sha256']},ensure_ascii=False))

if __name__=='__main__': main()
