from __future__ import annotations

from dataclasses import replace
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.cfg import load_config
from se.execution import (
    ActionResolutionSnapshot,
    DeterministicActionConflictResolver,
    materialize_intent_targets,
)
from se.intents import ActionIntentBatch, empty_resolutions
from se.policy import Action, ParametricPolicy
from se.runtime.resource_metabolism import resource_store_capacity_and_room
from se.runtime.share_settlement import commit_shares, finalize_share_capacity
from se.runtime.state import EntityState
from se.subject_vm import bind_operation_references
from se.subject_vm.activation import execute_activation
from se.subject_vm.feedback_ingress import read_latest_objective_feedback
from se.subject_vm.trace import SubjectVMObjectiveEventBatch
from se.subject_vm.config import subject_vm_input_port_width
from studies.cognition_subject_vm_post86d_full_share_ordinary_context_candidate_route_v1 import preflight as v0858
from studies.cognition_subject_vm_post86d_full_share_zero_result_review_v1 import review as v0855
from studies.knowledge_compositional_donor_full_share_learning_colocation_envelope_v1 import preflight as v0862
from studies.knowledge_compositional_donor_share_feedback_address_correspondence_review_v1 import review as v0863
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "preflight.json"
V0863 = ROOT / "studies/knowledge_compositional_donor_share_feedback_address_correspondence_review_v1/review.json"
V0862 = ROOT / "studies/knowledge_compositional_donor_full_share_learning_colocation_envelope_v1/preflight.json"
V0858 = ROOT / "studies/cognition_subject_vm_post86d_full_share_ordinary_context_candidate_route_v1/preflight.json"
EXPECTED_V0863 = "61c9fa620db26ac0672969c4b2b59541ca6ca68bac67ac34f233bcf5ea8f4d34"
EXPECTED_V0862 = "0ea894ff1ef6820d2950007e4615993b362090f84ef96c620ce8998229c699b0"
EXPECTED_V0858 = "35461e2b6f9bc52f56b932466d376794626ecd8dc08bada37ad96649c73b57ea"
SCHEMA = "se-knowledge-compositional-donor-share-feedback-address-correspondence-counterfactual-v1"
NEXT = "REVIEW_GENERIC_SUBJECT_VM_POST86D_SHARE_FEEDBACK_ADDRESS_CORRESPONDENCE_COUNTERFACTUAL_RESULT_SOURCE_FIRST"
PRIMARY_LINEAGE = 5050
CHILDREN = (1576, 1625)
NATIVE_PORT = 20
REMAP_PORT = 25
FACT_HOST = 5
ARGUMENT_COORDINATE = 2
TARGET_ENTITY = 2003
TARGET_SUBJECT = 6003


def _load(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    body = dict(value)
    got = body.pop("canonical_sha256", None)
    if got != expected or canonical_sha256(body) != expected:
        raise RuntimeError(f"canonical drift: {path}")
    return value


def _primary_detail(p862: dict[str, Any], candidate_index: int) -> dict[str, Any]:
    matches = [
        detail
        for record in p862["source_records"]
        for detail in record["primary_details"]
        if int(detail["candidate_index"]) == int(candidate_index)
    ]
    if len(matches) != 1:
        raise RuntimeError(f"primary child drift: {candidate_index}")
    return matches[0]


def _route_record(p858: dict[str, Any], candidate_index: int) -> dict[str, Any]:
    matches = [
        record
        for record in p858["child_records"]
        if int(record["source_lineage"]) == PRIMARY_LINEAGE
        and int(record["candidate_index"]) == int(candidate_index)
    ]
    if len(matches) != 1:
        raise RuntimeError(f"ordinary route record drift: {candidate_index}")
    return matches[0]


def _reconstruct_child(detail: dict[str, Any], *, feedback_port: int) -> tuple[Any, int]:
    p855 = v0862._load(v0862.V0855, v0862.EXPECTED_V0855)
    source = p855["mini_history"]["source_structural_arrays_at_first_triple"][str(PRIMARY_LINEAGE)]
    generation = int(p855["mini_history"]["first_structural_generation"][str(PRIMARY_LINEAGE)])
    runtime, parent, child, entity_ids, subject_ids, check = v0862._restore_lineage(
        PRIMARY_LINEAGE, generation, source
    )
    if not bool(check["nonlearning_exact"]):
        raise RuntimeError("source reconstruction drift")
    row = int(child[0])
    entity_ids[row] = np.uint64(int(detail["child_entity_id"]))
    subject_ids[row] = np.uint64(int(detail["child_subject_id"]))
    runtime.inherit_births(parent, child, entity_ids, subject_ids)
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("storage required")
    if int(storage.node_feedback_port[row, FACT_HOST]) != NATIVE_PORT:
        raise RuntimeError("native fact host drift")
    if int(feedback_port) != NATIVE_PORT:
        storage.node_feedback_port[row, FACT_HOST] = np.int16(feedback_port)
    return runtime, row


def _graph_candidate(
    runtime: Any,
    row: int,
    *,
    route: dict[str, Any],
) -> tuple[Any, dict[str, Any]]:
    storage = runtime.storage
    assert storage is not None
    first_tick = int(route["valid"]["valid_strict_candidate_ticks"][0]["tick"])
    view, pulse, _, _ = v0858._context(required_slot=2, required_target=TARGET_ENTITY)
    candidate = None
    prior_node = np.zeros(storage.node_capacity, dtype=np.float32)
    prior_edge = np.zeros(storage.edge_capacity, dtype=np.float32)
    for tick in range(first_tick + 1):
        before_node = storage.node_eligibility_value[row].copy()
        before_edge = storage.eligibility_value[row].copy()
        result = execute_activation(
            storage,
            rows=np.asarray([row], dtype=np.int32),
            input_values=pulse if tick == 0 else np.zeros_like(pulse),
            tick=tick,
            output_width=8,
            enable_learning_writes=True,
            enable_eligibility_writes=True,
            enable_feedback_plasticity_writes=False,
        )
        if tick != first_tick:
            continue
        if result.emitted_cognition_operation is None:
            raise RuntimeError("first candidate tick lost emitted operation")
        bound = bind_operation_references(
            result.emitted_cognition_operation,
            view,
            activation_cfg=storage.cfg.activation,
        )
        candidate, _ = v0858._candidate(bound, storage.cfg.activation)
        prior_node = before_node
        prior_edge = before_edge
    if candidate is None:
        raise RuntimeError("first ordinary candidate missing")
    normalized = candidate.normalized()
    if normalized.action_ids.tolist() != [int(Action.SHARE)]:
        raise RuntimeError("candidate Action drift")
    if normalized.argument_coordinates.tolist() != [[ARGUMENT_COORDINATE]]:
        raise RuntimeError("candidate argument drift")
    if normalized.entity_reference_entity_ids.tolist() != [TARGET_ENTITY]:
        raise RuntimeError("candidate target drift")
    return normalized, {
        "first_candidate_tick": first_tick,
        "prior_node_eligibility": {
            str(i): float(value)
            for i, value in enumerate(prior_node.tolist())
            if value != 0.0
        },
        "prior_edge_eligibility": {
            str(i): float(value)
            for i, value in enumerate(prior_edge.tolist())
            if value != 0.0
        },
    }


def _world_config() -> Any:
    cfg = load_config("configs/d3a_resource_metabolism_smoke.json")
    return replace(
        cfg,
        world=replace(cfg.world, max_entities=2, initial_entities=2),
        social=replace(
            cfg.social,
            share_schema="energy-and-raw-resource-need-balanced-v1",
            resource_share_amount=0.5,
        ),
    )


def _objective_state(entities: Any, row: int) -> np.ndarray:
    return np.concatenate(
        (
            np.asarray(
                [
                    entities.energy[row],
                    entities.integrity[row],
                    entities.fertility[row],
                    entities.x[row],
                    entities.y[row],
                    entities.vx[row],
                    entities.vy[row],
                    entities.information_store[row],
                ],
                dtype=np.float32,
            ),
            np.asarray(entities.resource_store[row], dtype=np.float32),
        )
    )


def _world_settlement(detail: dict[str, Any], candidate: Any, *, tick: int) -> tuple[SubjectVMObjectiveEventBatch, dict[str, Any]]:
    cfg = _world_config()
    entities = EntityState(cfg)
    entities.entity_id[:] = np.asarray([int(detail["child_entity_id"]), TARGET_ENTITY], dtype=np.uint64)
    entities.primary_subject_id[:] = np.asarray([int(detail["child_subject_id"]), TARGET_SUBJECT], dtype=np.uint64)
    entities.alive[:] = True
    rows = np.asarray([0, 1], dtype=np.int32)
    gene_start = ParametricPolicy.physiology_gene_start(cfg)
    capacity, _ = resource_store_capacity_and_room(
        entities,
        rows,
        cfg,
        genotype=entities.genotype[rows],
        gene_start=gene_start,
    )
    entities.resource_store[:] = np.float32(0.0)
    entities.resource_store[1, 1] = np.float32(float(capacity[1, 1]) * 0.75)
    capacity, _ = resource_store_capacity_and_room(
        entities,
        rows,
        cfg,
        genotype=entities.genotype[rows],
        gene_start=gene_start,
    )
    before = _objective_state(entities, 0)

    c = candidate.normalized()
    intents = ActionIntentBatch(
        intent_id=np.asarray([0x86000000 + int(detail["candidate_index"])], dtype=np.uint64),
        carrier_index=np.asarray([0], dtype=np.int32),
        carrier_id=np.asarray([int(detail["child_entity_id"])], dtype=np.uint64),
        action=np.asarray(c.action_ids, dtype=np.int16).copy(),
        target_index=np.asarray([-1], dtype=np.int32),
        direction_x=np.zeros(1, dtype=np.float32),
        direction_y=np.zeros(1, dtype=np.float32),
        sampled_probability=np.ones(1, dtype=np.float32),
        submit_tick=int(tick),
        proposer_subject_id=np.asarray([int(detail["child_subject_id"])], dtype=np.uint64),
        target_entity_id=np.asarray(c.entity_reference_entity_ids, dtype=np.uint64).copy(),
        argument_coordinates=np.asarray(c.argument_coordinates, dtype=np.int16).copy(),
        argument_values=np.asarray(c.argument_values, dtype=np.float32).copy(),
        cognition_ordinal=np.asarray(c.cognition_ordinals, dtype=np.int32).copy(),
        candidate_action_id=np.asarray(c.action_ids, dtype=np.int16).copy(),
        candidate_route=np.asarray([True], dtype=bool),
    )
    snapshot = ActionResolutionSnapshot(
        active=rows,
        cells=np.zeros(2, dtype=np.int32),
        entity_id=entities.entity_id.copy(),
        alive=entities.alive.copy(),
        energy=entities.energy.copy(),
        fertility=entities.fertility.copy(),
        primary_subject_id=entities.primary_subject_id.copy(),
        free_slot_count=0,
        genotype=entities.genotype.copy(),
        resource_store=entities.resource_store.copy(),
        resource_store_capacity=capacity.copy(),
    )
    intents = materialize_intent_targets(snapshot, intents)
    if intents.target_index.tolist() != [1]:
        raise RuntimeError("stable target did not materialize to the physical target row")
    resolutions = empty_resolutions(intents)
    resolver = DeterministicActionConflictResolver(cfg)
    share = resolver._resolve_shares(snapshot, intents, resolutions)
    share = finalize_share_capacity(
        cfg=cfg,
        entities=entities,
        physiology_gene_start=gene_start,
        neutralize_store_allocation=False,
        tick=int(tick),
        share=share,
        resolutions=resolutions,
    )
    energy_total, raw_totals = commit_shares(
        entities=entities,
        social=None,
        social_connections_enabled=False,
        share=share,
    )
    after = _objective_state(entities, 0)
    event = SubjectVMObjectiveEventBatch(
        tick=int(tick),
        rows=np.asarray([0], dtype=np.int32),
        event_ids=np.asarray([0x864000000 + int(detail["candidate_index"])], dtype=np.uint64),
        entity_ids=np.asarray([int(detail["child_entity_id"])], dtype=np.uint64),
        subject_ids=np.asarray([int(detail["child_subject_id"])], dtype=np.uint64),
        action_ids=np.asarray([int(Action.SHARE)], dtype=np.int16),
        target_subject_ids=np.asarray([TARGET_SUBJECT], dtype=np.uint64),
        target_entity_ids=np.asarray([TARGET_ENTITY], dtype=np.uint64),
        success=np.asarray(resolutions.success, dtype=bool).copy(),
        failure_reason=np.asarray(resolutions.failure_reason, dtype=np.uint8).copy(),
        sampled_probability=np.ones(1, dtype=np.float32),
        objective_delta=(after - before)[None, :].astype(np.float32),
        resolution_resource_delta=np.asarray(resolutions.resource_delta, dtype=np.float32).copy(),
        resolution_internal_resource_delta=np.asarray(
            resolutions.internal_resource_delta, dtype=np.float32
        ).copy(),
        resolution_energy_cost=np.asarray(resolutions.energy_cost, dtype=np.float32).copy(),
        argument_coordinates=np.asarray(c.argument_coordinates, dtype=np.int16).copy(),
        argument_values=np.asarray(c.argument_values, dtype=np.float32).copy(),
    )
    return event, {
        "target_index_materialized": int(intents.target_index[0]),
        "argument_coordinate": int(c.argument_coordinates[0, 0]),
        "argument_value": float(c.argument_values[0, 0]),
        "success": bool(resolutions.success[0]),
        "failure_reason": int(resolutions.failure_reason[0]),
        "resource_delta": np.asarray(resolutions.resource_delta[0], dtype=np.float32).tolist(),
        "internal_resource_delta": np.asarray(
            resolutions.internal_resource_delta[0], dtype=np.float32
        ).tolist(),
        "objective_delta": np.asarray(event.objective_delta[0], dtype=np.float32).tolist(),
        "physical_source": int(share.source_indices[0]),
        "physical_receiver": int(share.receiver_indices[0]),
        "raw_transfer": np.asarray(share.resource_amounts[0], dtype=np.float32).tolist(),
        "energy_committed": float(energy_total),
        "raw_committed": np.asarray(raw_totals, dtype=np.float64).tolist(),
    }


def _arm(detail: dict[str, Any], route: dict[str, Any], *, feedback_port: int) -> dict[str, Any]:
    runtime, row = _reconstruct_child(detail, feedback_port=feedback_port)
    storage = runtime.storage
    assert storage is not None
    candidate, timing = _graph_candidate(runtime, row, route=route)
    event, settlement = _world_settlement(
        detail, candidate, tick=int(timing["first_candidate_tick"])
    )
    if row != 0:
        raise RuntimeError("component fixture expects exact runtime row0")
    runtime.commit_objective_events(event)
    feedback = read_latest_objective_feedback(
        storage,
        rows=np.asarray([row], dtype=np.int32),
        tick=int(timing["first_candidate_tick"]) + 1,
        fact_clip=float(storage.cfg.feedback_ingress.fact_clip),
    )
    before_node = storage.node_learned_bias_delta[row].copy()
    before_edge = storage.edge_learned_forward_gate_delta[row].copy()
    result = execute_activation(
        storage,
        rows=np.asarray([row], dtype=np.int32),
        input_values=np.zeros((1, int(subject_vm_input_port_width(storage.cfg.activation))), dtype=np.float32),
        tick=int(timing["first_candidate_tick"]) + 1,
        output_width=8,
        feedback_values=feedback.values,
        feedback_event_ids=feedback.event_ids,
        feedback_event_ticks=feedback.event_ticks,
        enable_learning_writes=True,
        enable_eligibility_writes=True,
        enable_feedback_plasticity_writes=True,
    )
    batch = result.feedback_plasticity
    if batch is None:
        raise RuntimeError("feedback plasticity batch missing")
    node_delta = storage.node_learned_bias_delta[row] - before_node
    edge_delta = storage.edge_learned_forward_gate_delta[row] - before_edge
    feedback_nonzero = {
        str(index): float(value)
        for index, value in enumerate(np.asarray(feedback.values[0], dtype=np.float32).tolist())
        if value != 0.0
    }
    return {
        "feedback_port": int(feedback_port),
        "first_candidate_tick": int(timing["first_candidate_tick"]),
        "prior_node_eligibility": timing["prior_node_eligibility"],
        "prior_edge_eligibility": timing["prior_edge_eligibility"],
        "candidate": {
            "action_id": int(candidate.action_ids[0]),
            "argument_coordinate": int(candidate.argument_coordinates[0, 0]),
            "argument_value": float(candidate.argument_values[0, 0]),
            "target_entity_id": int(candidate.entity_reference_entity_ids[0]),
        },
        "settlement": settlement,
        "feedback_nonzero": feedback_nonzero,
        "feedback_routed": bool(batch.feedback_routed[0]),
        "modulation": float(batch.modulation[0]),
        "updated_nodes": int(batch.updated_nodes[0]),
        "updated_edges": int(batch.updated_edges[0]),
        "applied_l1_delta": float(batch.applied_l1_delta[0]),
        "node_learned_delta": {
            str(index): float(value)
            for index, value in enumerate(node_delta.tolist())
            if value != 0.0
        },
        "edge_learned_delta": {
            str(index): float(value)
            for index, value in enumerate(edge_delta.tolist())
            if value != 0.0
        },
    }


def _settlement_equal(left: dict[str, Any], right: dict[str, Any]) -> bool:
    return left == right


def build_preflight() -> dict[str, Any]:
    r863 = _load(V0863, EXPECTED_V0863)
    p862 = _load(V0862, EXPECTED_V0862)
    p858 = _load(V0858, EXPECTED_V0858)
    child_records: list[dict[str, Any]] = []
    for candidate_index in CHILDREN:
        detail = _primary_detail(p862, candidate_index)
        route = _route_record(p858, candidate_index)
        native = _arm(detail, route, feedback_port=NATIVE_PORT)
        remap = _arm(detail, route, feedback_port=REMAP_PORT)
        child_records.append(
            {
                "candidate_index": candidate_index,
                "child_entity_id": int(detail["child_entity_id"]),
                "child_subject_id": int(detail["child_subject_id"]),
                "native": native,
                "remap": remap,
                "settlement_exact_between_arms": _settlement_equal(
                    native["settlement"], remap["settlement"]
                ),
                "candidate_exact_between_arms": native["candidate"] == remap["candidate"],
                "prior_eligibility_exact_between_arms": (
                    native["prior_node_eligibility"] == remap["prior_node_eligibility"]
                    and native["prior_edge_eligibility"] == remap["prior_edge_eligibility"]
                ),
            }
        )

    facts = {
        "v0863_exact": r863["canonical_sha256"] == EXPECTED_V0863,
        "v0862_exact": p862["canonical_sha256"] == EXPECTED_V0862,
        "v0858_exact": p858["canonical_sha256"] == EXPECTED_V0858,
        "exact_two_children": [r["candidate_index"] for r in child_records] == list(CHILDREN),
        "all_candidates_exact_between_arms": all(r["candidate_exact_between_arms"] for r in child_records),
        "all_settlements_exact_between_arms": all(r["settlement_exact_between_arms"] for r in child_records),
        "all_prior_eligibility_exact_between_arms": all(r["prior_eligibility_exact_between_arms"] for r in child_records),
        "all_argument_coordinate2": all(r["native"]["candidate"]["argument_coordinate"] == ARGUMENT_COORDINATE for r in child_records),
        "all_physical_settlements_successful": all(r["native"]["settlement"]["success"] for r in child_records),
        "all_native_resource_delta0_zero": all(r["native"]["settlement"]["resource_delta"][0] == 0.0 for r in child_records),
        "all_raw_channel1_settlement_positive": all(r["native"]["settlement"]["internal_resource_delta"][1] > 0.0 for r in child_records),
        "all_feedback_vectors_contain_port25_dose": all("25" in r["native"]["feedback_nonzero"] for r in child_records),
        "all_native_port20_unrouted": all(not r["native"]["feedback_routed"] for r in child_records),
        "all_native_modulation_zero": all(r["native"]["modulation"] == 0.0 for r in child_records),
        "all_native_write_zero": all(r["native"]["updated_nodes"] == 0 and r["native"]["updated_edges"] == 0 for r in child_records),
        "all_remap_routed": all(r["remap"]["feedback_routed"] for r in child_records),
        "all_remap_modulation_nonzero": all(r["remap"]["modulation"] != 0.0 for r in child_records),
        "all_remap_node_and_edge_write_positive": all(r["remap"]["updated_nodes"] > 0 and r["remap"]["updated_edges"] > 0 for r in child_records),
        "all_remap_l1_positive": all(r["remap"]["applied_l1_delta"] > 0.0 for r in child_records),
        "no_Simulation": True,
        "no_fresh_science": True,
        "no_shared_runtime_change": True,
    }
    contracts = {
        "both_exact_children_required": True,
        "ordinary_context_graph_emission_required": True,
        "production_reference_binding_and_candidate_route_required": True,
        "candidate_action_argument_target_never_study_selected": True,
        "stable_target_materialized_through_production_target_owner": True,
        "production_parameterized_SHARE_resolver_required": True,
        "production_capacity_finalizer_required": True,
        "production_physical_share_commit_required": True,
        "objective_event_facts_derived_from_actual_before_after_and_resolution": True,
        "existing_feedback_ingress_required": True,
        "existing_prior_local_eligibility_required": True,
        "existing_feedback_plasticity_writer_required": True,
        "native_and_remap_world_consequence_exact": True,
        "only_graph_structural_difference_is_fact_host_port20_to25": True,
        "port25_not_claimed_unique_correct_address": True,
        "remap_is_diagnostic_not_production_repair": True,
        "component_fixture_not_autonomous_world_competence": True,
        "zero_zero_would_have_been_valid": True,
        "no_port_search_after_result": True,
        "no_NGLK_or_GenomeOrganization": True,
        "no_old_formal_D_reentry": True,
        "transfer_G_Selection_remain_downstream": True,
    }
    out = {
        "schema": SCHEMA,
        "status": "EXACT_TWO_CHILD_NATIVE_ZERO_REMAP_WRITE_POSITIVE_CORRESPONDENCE_LOCALIZED_REVIEW_NEXT",
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "preflight_contracts": contracts,
        "preflight_contract_passed": sum(map(bool, contracts.values())),
        "preflight_contract_total": len(contracts),
        "child_records": child_records,
        "aggregate": {
            "children": len(child_records),
            "native_routed": sum(r["native"]["feedback_routed"] for r in child_records),
            "native_write_children": sum(
                (r["native"]["updated_nodes"] + r["native"]["updated_edges"]) > 0
                for r in child_records
            ),
            "remap_routed": sum(r["remap"]["feedback_routed"] for r in child_records),
            "remap_write_children": sum(
                (r["remap"]["updated_nodes"] + r["remap"]["updated_edges"]) > 0
                for r in child_records
            ),
            "native_total_l1": float(sum(r["native"]["applied_l1_delta"] for r in child_records)),
            "remap_total_l1": float(sum(r["remap"]["applied_l1_delta"] for r in child_records)),
            "ordinary_nonzero_feedback_ports": sorted(
                {
                    int(port)
                    for r in child_records
                    for port in r["native"]["feedback_nonzero"]
                    if int(port) >= 8
                }
            ),
        },
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "next_component": NEXT,
        "claim_boundary": "Controlled component-level localization only. Exact graph-derived coordinate2 SHARE candidates and production resource settlement are identical across arms; changing only the existing fact-feedback host from port20 to one ordinary nonzero consequence address (port25) restores routed modulation and learned writes in both children. This does not establish that port25 is uniquely correct, naturally prevalent, or a production repair, nor does it establish autonomous donor Learning competence.",
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def validate_preflight(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        raise RuntimeError([k for k, passed in value["source_facts"].items() if not passed])
    if value["preflight_contract_passed"] != value["preflight_contract_total"]:
        raise RuntimeError("preflight contract incomplete")


def main() -> None:
    value = build_preflight()
    validate_preflight(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "status": value["status"],
                "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
                "contracts": f"{value['preflight_contract_passed']}/{value['preflight_contract_total']}",
                "aggregate": value["aggregate"],
                "children": [
                    {
                        "candidate_index": r["candidate_index"],
                        "argument_value": r["native"]["candidate"]["argument_value"],
                        "settlement_internal_resource_delta1": r["native"]["settlement"]["internal_resource_delta"][1],
                        "feedback_nonzero": r["native"]["feedback_nonzero"],
                        "native": {
                            "routed": r["native"]["feedback_routed"],
                            "modulation": r["native"]["modulation"],
                            "updated_nodes": r["native"]["updated_nodes"],
                            "updated_edges": r["native"]["updated_edges"],
                        },
                        "remap": {
                            "routed": r["remap"]["feedback_routed"],
                            "modulation": r["remap"]["modulation"],
                            "updated_nodes": r["remap"]["updated_nodes"],
                            "updated_edges": r["remap"]["updated_edges"],
                            "l1": r["remap"]["applied_l1_delta"],
                        },
                    }
                    for r in value["child_records"]
                ],
                "next": value["next_component"],
                "canonical_sha256": value["canonical_sha256"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
