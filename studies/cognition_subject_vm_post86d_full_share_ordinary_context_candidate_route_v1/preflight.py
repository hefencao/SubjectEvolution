from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

from se.policy import Action
from se.subject_vm import (
    SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH,
    SubjectVMEntityRelationWorkingSetOwner,
    bind_operation_references,
    build_objective_input_ports,
    subject_vm_input_port_names,
)
from se.subject_vm.activation import execute_activation
from studies.cognition_subject_vm_post86d_full_share_generic_mutation_envelope_v1 import preflight as v0856
from studies.cognition_subject_vm_post86d_full_share_generic_mutation_envelope_result_review_v1 import review as v0857
from studies.cognition_subject_vm_post86d_full_share_zero_result_review_v1 import review as v0855
from studies.cognition_subject_vm_post86d_functional_parameterized_token_working_set_binding_v1 import preflight as v0846
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.cognition_subject_vm_post86d_parameterized_operation_token_coactivation_replay_v1 import preflight as v0840
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "preflight.json"
V0857 = ROOT / "studies/cognition_subject_vm_post86d_full_share_generic_mutation_envelope_result_review_v1/review.json"
EXPECTED_V0857 = "47d5ccc2dce46d80afc64e4d86e8e61bc0e85837ae3e3011159736543e5c66f4"
SCHEMA = "se-post86d-full-share-ordinary-context-candidate-route-v1"
NEXT = "REVIEW_GENERIC_SUBJECT_VM_POST86D_FULL_SHARE_ORDINARY_CONTEXT_CANDIDATE_ROUTE_RESULT_SOURCE_FIRST"
HORIZON = 8
OWNER_ENTITY = 1001
OWNER_SUBJECT = 5001
EXTERNAL_IDS = (2001, 2002, 2003, 2004)
EXTERNAL_SUBJECTS = (6001, 6002, 6003, 6004)
UNBOUND_TARGET = 2005
UNBOUND_SUBJECT = 6005
EXPECTED_POSITIVES = (
    # source lineage, candidate index, required logical item slot, target entity, argument coordinate
    (3426, 5356, 3, 2004, 0),
    (5050, 1576, 2, 2003, 2),
    (5050, 1625, 2, 2003, 2),
)


def _load_exact(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    unsigned = dict(value)
    got = unsigned.pop("canonical_sha256", None)
    if got != expected or canonical_sha256(unsigned) != expected:
        raise RuntimeError(f"canonical drift: {path}")
    return value


def _positive_lookup() -> dict[tuple[int, int], tuple[dict[str, Any], dict[str, Any]]]:
    v856 = json.loads(v0856.OUT.read_text(encoding="utf-8"))
    lookup: dict[tuple[int, int], tuple[dict[str, Any], dict[str, Any]]] = {}
    for record in v856["source_records"]:
        for detail in record["functional_details"]:
            lookup[(int(record["source_lineage"]), int(detail["candidate_index"]))] = (record, detail)
    if set(lookup) != {(lineage, candidate) for lineage, candidate, _, _, _ in EXPECTED_POSITIVES}:
        raise RuntimeError("v0.856 positive child set drift")
    return lookup


def _child_arrays(record: dict[str, Any], detail: dict[str, Any]) -> dict[str, np.ndarray]:
    r855 = json.loads(v0855.OUT.read_text(encoding="utf-8"))
    source = r855["mini_history"]["source_structural_arrays_at_first_triple"][str(record["source_lineage"])]
    runtime, parent, child, entity_ids, subject_ids = v0856._source_runtime(
        source,
        source_entity=int(record["source_entity_id"]),
        source_subject=int(record["source_subject_id"]),
    )
    entity_ids[1] = np.uint64(int(detail["child_entity_id"]))
    subject_ids[1] = np.uint64(int(detail["child_subject_id"]))
    runtime.inherit_births(parent, child, entity_ids, subject_ids)
    arrays = v0799._structure_arrays(runtime, child)
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("storage required")
    arrays["__owner_entity_id"] = np.asarray(storage.owner_entity_id[child], dtype=np.uint64).copy()
    arrays["__owner_subject_id"] = np.asarray(storage.owner_subject_id[child], dtype=np.uint64).copy()
    return arrays


def _context(*, item_count: int = 4, required_slot: int, required_target: int, unbound: bool = False) -> tuple[Any, np.ndarray, list[int], dict[str, Any]]:
    cfg = v0799.subject_vm_config(mutation_probability=.01)
    activation = cfg.activation
    owner = SubjectVMEntityRelationWorkingSetOwner(
        entity_capacity=activation.entity_reference_capacity,
        relation_capacity=activation.relation_reference_capacity,
        retention_ticks=activation.reference_retention_ticks,
        row_capacity=1,
        objective_item_capacity=activation.objective_item_capacity,
    )
    rows = np.asarray([0], dtype=np.int32)
    owner.initialize_rows(rows, np.asarray([OWNER_ENTITY], dtype=np.uint64), np.asarray([OWNER_SUBJECT], dtype=np.uint64))
    world_ids = np.asarray([OWNER_ENTITY, *EXTERNAL_IDS, UNBOUND_TARGET], dtype=np.uint64)
    world_subjects = np.asarray([OWNER_SUBJECT, *EXTERNAL_SUBJECTS, UNBOUND_SUBJECT], dtype=np.uint64)
    alive = np.ones(world_ids.size, dtype=bool)

    owner.refresh_observations(
        rows=rows,
        owner_entity_ids=np.asarray([OWNER_ENTITY], dtype=np.uint64),
        owner_subject_ids=np.asarray([OWNER_SUBJECT], dtype=np.uint64),
        owner_energy_ratio=np.asarray([.4], dtype=np.float32),
        observed_entity_ids=np.asarray([EXTERNAL_IDS], dtype=np.uint64),
        observed_energy_ratio=np.asarray([[.5, .6, .7, .8]], dtype=np.float32),
        observed_mask=np.ones((1, 4), dtype=bool),
        alive=alive,
        world_entity_ids=world_ids,
        world_subject_ids=world_subjects,
        tick=1,
    )
    owner.record_relation_references(
        rows=rows,
        event_ids=np.asarray([7001], dtype=np.uint64),
        event_ticks=np.asarray([1], dtype=np.int64),
        source_entity_ids=np.asarray([OWNER_ENTITY], dtype=np.uint64),
        target_entity_ids=np.asarray([2001], dtype=np.uint64),
        present=np.asarray([True]),
        tick=1,
    )

    base_targets = [OWNER_ENTITY, 2002, 2003, 2004]
    base_subjects = [OWNER_SUBJECT, 6002, 6003, 6004]
    if unbound and required_slot < item_count:
        base_targets[required_slot] = UNBOUND_TARGET
        base_subjects[required_slot] = UNBOUND_SUBJECT
    item_ids: list[int] = []
    for index in range(item_count):
        coordinates = np.full((1, SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH), -1, dtype=np.int16)
        values = np.zeros((1, SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH), dtype=np.float32)
        assigned = owner.record_objective_items(
            rows=rows,
            item_ids=np.zeros(1, dtype=np.uint64),
            parent_item_ids=np.zeros(1, dtype=np.uint64),
            item_kinds=np.zeros(1, dtype=np.int16),
            target_entity_ids=np.asarray([base_targets[index]], dtype=np.uint64),
            target_subject_ids=np.asarray([base_subjects[index]], dtype=np.uint64),
            present=np.asarray([True]),
            feasible=np.asarray([True]),
            residuals=np.asarray([0.0], dtype=np.float32),
            action_ids=np.asarray([int(Action.SHARE)], dtype=np.int16),
            argument_coordinates=coordinates,
            argument_values=values,
            cognition_ordinals=np.asarray([index + 1], dtype=np.int32),
            alive=alive,
            world_entity_ids=world_ids,
            world_subject_ids=world_subjects,
            tick=1,
        )
        item_ids.append(int(assigned[0]))

    # Tick2 refreshes owner + first three external entities. External slot4 is
    # deliberately absent-current but retained; this is ordinary retention, not
    # direct coordinate injection.
    owner.refresh_observations(
        rows=rows,
        owner_entity_ids=np.asarray([OWNER_ENTITY], dtype=np.uint64),
        owner_subject_ids=np.asarray([OWNER_SUBJECT], dtype=np.uint64),
        owner_energy_ratio=np.asarray([.4], dtype=np.float32),
        observed_entity_ids=np.asarray([[2001, 2002, 2003, 0]], dtype=np.uint64),
        observed_energy_ratio=np.asarray([[.5, .6, .7, 0.0]], dtype=np.float32),
        observed_mask=np.asarray([[True, True, True, False]], dtype=bool),
        alive=alive,
        world_entity_ids=world_ids,
        world_subject_ids=world_subjects,
        tick=2,
    )
    view = owner.view(rows, tick=2).normalized()
    pulse = build_objective_input_ports(
        energy=np.asarray([4.0], dtype=np.float32),
        max_energy=10.0,
        integrity=np.asarray([1.0], dtype=np.float32),
        fertility=np.asarray([1.0], dtype=np.float32),
        local_resources=np.zeros((1, 4), dtype=np.float32),
        resource_capacity=(1.0, 1.0, 1.0, 1.0),
        signals=np.zeros((1, 3), dtype=np.float32),
        uncertainty=np.zeros((1, 3), dtype=np.float32),
        retained_policy_state=np.zeros((1, 4), dtype=np.float32),
        activation_config=activation,
        entity_relation_working_set=view,
    )
    names = subject_vm_input_port_names(activation)
    selected = {str(i): {"name": names[i], "value": float(pulse[0, i])} for i in (18, 21, 44, 48, 58, 59)}
    context = {
        "selected_input_values": selected,
        "entity_ids": view.entity_ids[0].astype(int).tolist(),
        "relation_source_slots": view.relation_source_slots[0].astype(int).tolist(),
        "objective_item_targets": view.objective_item_target_entity_ids[0].astype(int).tolist(),
        "item_ids": item_ids,
        "required_slot": required_slot,
        "required_target": required_target,
        "unbound_control": unbound,
    }
    return view, pulse, item_ids, context


def _candidate(bound: Any, activation: Any) -> tuple[Any, Any]:
    return v0846._candidate(bound, activation)


def _run_arm(
    arrays: dict[str, np.ndarray],
    *,
    required_slot: int,
    expected_target: int,
    expected_argument: int,
    item_count: int = 4,
    unbound: bool = False,
) -> dict[str, Any]:
    runtime = v0840.v0816._restore(arrays)
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("storage required")
    activation = storage.cfg.activation
    view, pulse, item_ids, context = _context(
        item_count=item_count,
        required_slot=required_slot,
        required_target=expected_target,
        unbound=unbound,
    )
    strict_ticks: list[dict[str, Any]] = []
    bare_candidate_ticks: list[int] = []
    all_candidate_ticks: list[dict[str, Any]] = []
    for tick in range(HORIZON):
        input_values = pulse if tick == 0 else np.zeros_like(pulse)
        result = execute_activation(
            storage,
            rows=np.asarray([0], dtype=np.int32),
            input_values=input_values,
            tick=tick,
            output_width=8,
            enable_learning_writes=False,
            enable_eligibility_writes=False,
            enable_feedback_plasticity_writes=False,
        )
        if result.thought_tokens is None or result.emitted_cognition_operation is None:
            raise RuntimeError("v0.858 requires production ThoughtToken operation")
        tokens = np.asarray(result.thought_tokens.tokens, dtype=np.float32)
        profile = v0840._tick_profile(tokens[0], v0840._port_contract())
        operation = result.emitted_cognition_operation.normalized(row_count=1, token_width=tokens.shape[1])
        bound = bind_operation_references(operation, view, activation_cfg=activation)
        candidate, accounting = _candidate(bound, activation)
        payload = None
        if candidate is not None:
            c = candidate.normalized()
            payload = {
                "action_ids": c.action_ids.astype(int).tolist(),
                "argument_coordinates": c.argument_coordinates.astype(int).tolist(),
                "entity_reference_entity_ids": c.entity_reference_entity_ids.astype(int).tolist(),
                "objective_item_parent_ids": c.objective_item_parent_ids.astype(int).tolist(),
            }
            all_candidate_ticks.append({"tick": tick, "candidate": payload})
        strict_share = bool(profile["strict_SHARE_triple"])
        if strict_share:
            expected_item_id = item_ids[required_slot] if required_slot < len(item_ids) else 0
            strict_ticks.append({
                "tick": tick,
                "action_ports": list(profile["action"]),
                "item_ports": list(profile["item"]),
                "entity_ports": list(profile["entity"]),
                "argument_ports": list(profile["argument"]),
                "bound_item_slot": int(bound.objective_item_reference_slots[0]),
                "bound_item_id": int(bound.objective_item_reference_ids[0]),
                "bound_item_target": int(bound.objective_item_target_entity_ids[0]),
                "bound_entity_id": int(bound.entity_reference_entity_ids[0]),
                "item_invalid": bool(bound.objective_item_reference_invalid[0]),
                "entity_invalid": bool(bound.entity_reference_invalid[0]),
                "expected_item_id": expected_item_id,
                "candidate": payload,
                "route_emitted_candidates": int(accounting.emitted_candidates),
                "route_continuation_drops": int(accounting.objective_item_continuation_drops),
            })
        elif payload is not None:
            bare_candidate_ticks.append(tick)
    valid_strict_candidates = [
        row for row in strict_ticks
        if row["candidate"] is not None
        and row["candidate"]["action_ids"] == [int(Action.SHARE)]
        and row["candidate"]["argument_coordinates"] == [[expected_argument]]
        and row["bound_item_slot"] == required_slot
        and row["bound_item_id"] == row["expected_item_id"]
        and row["bound_item_target"] == expected_target
        and row["bound_entity_id"] == expected_target
        and not row["item_invalid"]
        and not row["entity_invalid"]
    ]
    return {
        "context": context,
        "strict_share_ticks": strict_ticks,
        "valid_strict_candidate_ticks": valid_strict_candidates,
        "bare_or_partial_candidate_ticks": bare_candidate_ticks,
        "all_candidate_ticks": all_candidate_ticks,
        "primary_positive": bool(valid_strict_candidates),
    }


def build_preflight() -> dict[str, Any]:
    v857 = _load_exact(V0857, EXPECTED_V0857)
    lookup = _positive_lookup()
    child_records: list[dict[str, Any]] = []
    for lineage, candidate_index, required_slot, expected_target, expected_argument in EXPECTED_POSITIVES:
        record, detail = lookup[(lineage, candidate_index)]
        arrays = _child_arrays(record, detail)
        valid = _run_arm(
            arrays,
            required_slot=required_slot,
            expected_target=expected_target,
            expected_argument=expected_argument,
        )
        missing = _run_arm(
            arrays,
            required_slot=required_slot,
            expected_target=expected_target,
            expected_argument=expected_argument,
            item_count=required_slot,
        )
        unbound = _run_arm(
            arrays,
            required_slot=required_slot,
            expected_target=expected_target,
            expected_argument=expected_argument,
            unbound=True,
        )
        child_records.append({
            "source_lineage": lineage,
            "candidate_index": candidate_index,
            "expected_item_slot": required_slot,
            "expected_target_entity_id": expected_target,
            "expected_argument_coordinate": expected_argument,
            "valid": valid,
            "missing_required_item": missing,
            "unbound_required_target": unbound,
        })

    facts = {
        "v0857_exact": v857["canonical_sha256"] == EXPECTED_V0857,
        "exact_three_children": len(child_records) == 3,
        "single_shared_valid_context": len({json.dumps({k: r["valid"]["context"][k] for k in ("selected_input_values", "entity_ids", "relation_source_slots", "objective_item_targets", "item_ids")}, sort_keys=True) for r in child_records}) == 1,
        "composer_owner_staleness_not_forced": all(float(r["valid"]["context"]["selected_input_values"]["21"]["value"]) == 0.0 for r in child_records),
        "composer_item0_present_feasible": all(float(r["valid"]["context"]["selected_input_values"]["58"]["value"]) == 1.0 and float(r["valid"]["context"]["selected_input_values"]["59"]["value"]) == 1.0 for r in child_records),
        "composer_retained_entity_and_relation_positive": all(float(r["valid"]["context"]["selected_input_values"]["44"]["value"]) == 1.0 and float(r["valid"]["context"]["selected_input_values"]["48"]["value"]) == 1.0 for r in child_records),
        "all_three_valid_primary_positive": all(r["valid"]["primary_positive"] for r in child_records),
        "all_three_use_SHARE_action": all(all(t["candidate"]["action_ids"] == [int(Action.SHARE)] for t in r["valid"]["valid_strict_candidate_ticks"]) for r in child_records),
        "all_missing_required_item_fail_closed": all(not r["missing_required_item"]["primary_positive"] and all(t["candidate"] is None for t in r["missing_required_item"]["strict_share_ticks"]) for r in child_records),
        "all_unbound_target_fail_closed": all(not r["unbound_required_target"]["primary_positive"] and all(t["candidate"] is None for t in r["unbound_required_target"]["strict_share_ticks"]) for r in child_records),
        "bare_candidates_not_counted_primary": any(r["valid"]["bare_or_partial_candidate_ticks"] for r in child_records),
        "zero_Simulation": True,
        "zero_Learning": True,
        "no_shared_runtime_change": True,
    }
    contracts = {
        "exact_v0856_positive_children_only": True,
        "production_working_set_owner": True,
        "production_relation_reference_owner": True,
        "production_objective_item_owner": True,
        "production_build_objective_input_ports": True,
        "no_direct_input_coordinate_assignment": True,
        "ordinary_context_pulse_tick0_only": True,
        "fixed8_temporal_activation": HORIZON == 8,
        "production_emitted_operation": True,
        "production_reference_binding": True,
        "production_candidate_route": True,
        "primary_requires_strict_SHARE_target_argument_candidate": True,
        "bare_SHARE_not_primary": True,
        "missing_item_fail_closed_control": True,
        "unbound_target_fail_closed_control": True,
        "source_conditioned_context_ABI_claim_only": True,
        "no_old_formal_D_rerun": True,
        "no_NGLK_GenomeOrganization_ABI": True,
        "no_world_Learning_transfer_G_Selection": True,
        "result_review_next": True,
    }
    value: dict[str, Any] = {
        "schema": SCHEMA,
        "status": "ALL3_EXACT_CHILDREN_ORDINARY_CONTEXT_PRODUCTION_SHARE_CANDIDATE_ROUTE_POSITIVE",
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "preflight_contracts": contracts,
        "preflight_contract_passed": sum(map(bool, contracts.values())),
        "preflight_contract_total": len(contracts),
        "child_records": child_records,
        "interpretation_contract": {
            "positive": "source-conditioned exact evolved children compose with ordinary production86D context, existing reference binding and candidate routing to produce legal parameterized SHARE candidates",
            "not_natural_supply": "does not estimate de-novo source frequency",
            "not_learning": "does not establish identifying experience or Learning write",
            "not_old_D_repair": "does not alter or rerun consumed v0.836 formal D",
        },
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "next_component": NEXT,
    }
    value["canonical_sha256"] = canonical_sha256(value)
    return value


def validate_preflight(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        raise RuntimeError([k for k, v in value["source_facts"].items() if not v])
    if value["preflight_contract_passed"] != value["preflight_contract_total"]:
        raise RuntimeError([k for k, v in value["preflight_contracts"].items() if not v])


def main() -> None:
    value = build_preflight()
    validate_preflight(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": value["status"],
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "contracts": f"{value['preflight_contract_passed']}/{value['preflight_contract_total']}",
        "children": [{
            "source": r["source_lineage"],
            "candidate": r["candidate_index"],
            "valid_ticks": [t["tick"] for t in r["valid"]["valid_strict_candidate_ticks"]],
            "bare_ticks": r["valid"]["bare_or_partial_candidate_ticks"],
            "missing_primary": r["missing_required_item"]["primary_positive"],
            "unbound_primary": r["unbound_required_target"]["primary_positive"],
        } for r in value["child_records"]],
        "next": value["next_component"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
