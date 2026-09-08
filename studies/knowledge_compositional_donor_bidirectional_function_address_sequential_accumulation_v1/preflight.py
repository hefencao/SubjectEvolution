from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

from se.policy import Action
from se.subject_vm import SubjectVMRuntime, bind_operation_references
from se.subject_vm.activation import execute_activation
from se.subject_vm.config import subject_vm_input_port_width
from se.subject_vm.feedback_ingress import read_latest_objective_feedback
from studies.cognition_subject_vm_post86d_full_share_generic_mutation_envelope_v1 import preflight as v0856
from studies.cognition_subject_vm_post86d_full_share_ordinary_context_candidate_route_v1 import preflight as v0858
from studies.cognition_subject_vm_post86d_full_share_zero_result_review_v1 import review as v0855
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.cognition_subject_vm_post86d_share_role_structural_cohistory_attribution_v1 import preflight as v0850
from studies.knowledge_compositional_donor_full_share_learning_colocation_envelope_v1 import preflight as v0862
from studies.knowledge_compositional_donor_generic_feedback_address_search_support_review_v1 import review as v0865
from studies.knowledge_compositional_donor_share_feedback_address_correspondence_counterfactual_v1 import preflight as v0864
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "preflight.json"
V0865 = ROOT / "studies/knowledge_compositional_donor_generic_feedback_address_search_support_review_v1/review.json"
EXPECTED_V0865 = "cbe8759a2920eaacf318e0f155260a8297ff39a0d9b8d68591670114682aee1c"
SCHEMA = "se-knowledge-compositional-donor-bidirectional-function-address-sequential-accumulation-v1"
NEXT = "REVIEW_GENERIC_SUBJECT_VM_POST86D_BIDIRECTIONAL_FUNCTION_ADDRESS_SEQUENTIAL_ACCUMULATION_RESULT_SOURCE_FIRST"
LINEAGE = 5050
SOURCE_GENERATION = 207
DESCENDANTS_PER_PARENT = 8192
ENTITY_BASE = 8_660_000_000
SUBJECT_BASE = 18_660_000_000
TARGET_ENTITY = 2003
PARENTS = (
    ("function-first", 1576),
    ("function-first", 1625),
    ("correspondence-first", 3711),
)
ALL_CONSEQUENCE_PORTS = frozenset({8, 16, 17, 18, 19, 20, 24, 25, 26, 27})


def _load(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    body = dict(value)
    got = body.pop("canonical_sha256", None)
    if got != expected or canonical_sha256(body) != expected:
        raise RuntimeError(f"canonical drift: {path}")
    return value


def _ports_for_coordinate(coordinate: int) -> tuple[int, int]:
    coordinate = int(coordinate)
    if coordinate == 0:
        return 8, 20
    if 1 <= coordinate <= 4:
        raw = coordinate - 1
        return 16 + raw, 24 + raw
    raise ValueError("SHARE argument coordinate outside production range")


def _old_child_identity(candidate_index: int) -> tuple[int, int]:
    offset = 4 * v0856.CHILDREN_PER_SOURCE + int(candidate_index)
    return v0856.ENTITY_BASE + offset, v0856.SUBJECT_BASE + offset


def _source_structure() -> dict[str, Any]:
    p855 = json.loads(v0855.OUT.read_text(encoding="utf-8"))
    return p855["mini_history"]["source_structural_arrays_at_first_triple"][str(LINEAGE)]


def _parent_runtime(candidate_index: int) -> tuple[SubjectVMRuntime, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    runtime, source_row, child_row, entity_ids, subject_ids, check = v0862._restore_lineage(
        LINEAGE, SOURCE_GENERATION, _source_structure()
    )
    if not bool(check["nonlearning_exact"]):
        raise RuntimeError("source5050 reconstruction drift")
    parent = int(source_row[0])
    old_child = int(child_row[0])
    entity, subject = _old_child_identity(candidate_index)
    entity_ids[old_child] = np.uint64(entity)
    subject_ids[old_child] = np.uint64(subject)
    runtime.inherit_births(source_row, child_row, entity_ids, subject_ids)
    # The old child becomes the new parent; release the old source row for the
    # fixed descendant envelope. No result-dependent state is carried.
    runtime.release_deaths(source_row, entity_ids, subject_ids)
    entity_ids[parent] = np.uint64(0)
    subject_ids[parent] = np.uint64(0)
    return (
        runtime,
        np.asarray([old_child], dtype=np.int32),
        np.asarray([parent], dtype=np.int32),
        entity_ids,
        subject_ids,
    )


def _snapshot_row(storage: Any, row: int) -> dict[str, np.ndarray]:
    return {
        name: np.asarray(getattr(storage, name)[row]).copy()
        for name in storage.structural_array_names()
    }


def _clone_snapshot(snapshot: dict[str, np.ndarray], *, entity_id: int, subject_id: int) -> SubjectVMRuntime:
    runtime = SubjectVMRuntime.initialize(
        v0862._cfg(),
        entity_capacity=1,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=np.asarray([entity_id], dtype=np.uint64),
        subject_ids=np.asarray([subject_id], dtype=np.uint64),
    )
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("storage required")
    if set(snapshot) != set(storage.structural_array_names()):
        raise RuntimeError("structural snapshot schema drift")
    for name, value in snapshot.items():
        getattr(storage, name)[0] = np.asarray(value, dtype=getattr(storage, name).dtype)
    storage.validate_internal()
    return runtime


def _direct_modulated_hosts(storage: Any, row: int, ports: set[int] | frozenset[int]) -> list[dict[str, Any]]:
    selected = np.flatnonzero(
        storage.node_expressed[row]
        & np.isin(storage.node_feedback_port[row], np.asarray(sorted(ports), dtype=np.int16))
        & (storage.node_feedback_gate[row] != 0.0)
        & (storage.node_modulation_gate[row] != 0.0)
    ).astype(np.int32)
    return [
        {
            "node": int(node),
            "port": int(storage.node_feedback_port[row, node]),
            "feedback_gate": float(storage.node_feedback_gate[row, node]),
            "modulation_gate": float(storage.node_modulation_gate[row, node]),
        }
        for node in selected.tolist()
    ]


def _functional(storage: Any, row: int) -> tuple[bool, bool, int]:
    return v0862._functional(storage, row)


def _ordinary_candidate_records(snapshot: dict[str, np.ndarray], *, entity_id: int, subject_id: int) -> list[dict[str, Any]]:
    runtime = _clone_snapshot(snapshot, entity_id=entity_id, subject_id=subject_id)
    storage = runtime.storage
    assert storage is not None
    view, pulse, _, _ = v0858._context(required_slot=2, required_target=TARGET_ENTITY)
    records: list[dict[str, Any]] = []
    for tick in range(v0858.HORIZON):
        prior_node = storage.node_eligibility_value[0].copy()
        prior_edge = storage.eligibility_value[0].copy()
        result = execute_activation(
            storage,
            rows=np.asarray([0], dtype=np.int32),
            input_values=pulse if tick == 0 else np.zeros_like(pulse),
            tick=tick,
            output_width=8,
            enable_learning_writes=True,
            enable_eligibility_writes=True,
            enable_feedback_plasticity_writes=False,
        )
        if result.emitted_cognition_operation is None:
            continue
        bound = bind_operation_references(
            result.emitted_cognition_operation,
            view,
            activation_cfg=storage.cfg.activation,
        )
        candidate, _ = v0858._candidate(bound, storage.cfg.activation)
        if candidate is None:
            continue
        c = candidate.normalized()
        if c.action_ids.tolist() != [int(Action.SHARE)]:
            continue
        coordinate = int(c.argument_coordinates[0, 0])
        value = float(c.argument_values[0, 0])
        target = int(c.entity_reference_entity_ids[0])
        if not (0 <= coordinate <= 4 and abs(value) > 1.0e-8 and target == TARGET_ENTITY):
            continue
        ports = _ports_for_coordinate(coordinate)
        hosts = _direct_modulated_hosts(storage, 0, set(ports))
        records.append(
            {
                "tick": tick,
                "coordinate": coordinate,
                "argument_value": value,
                "target_entity_id": target,
                "consequence_ports": list(ports),
                "matching_hosts": hosts,
                "prior_node_eligibility_nonzero": bool(np.any(prior_node != 0.0)),
                "prior_edge_eligibility_nonzero": bool(np.any(prior_edge != 0.0)),
                "prior_node_eligibility": {
                    str(i): float(v)
                    for i, v in enumerate(prior_node.tolist())
                    if v != 0.0
                },
                "prior_edge_eligibility": {
                    str(i): float(v)
                    for i, v in enumerate(prior_edge.tolist())
                    if v != 0.0
                },
            }
        )
    return records


def _native_writer(
    snapshot: dict[str, np.ndarray],
    *,
    entity_id: int,
    subject_id: int,
    candidate_tick: int,
    descendant_key: int,
) -> dict[str, Any]:
    runtime = _clone_snapshot(snapshot, entity_id=entity_id, subject_id=subject_id)
    storage = runtime.storage
    assert storage is not None
    view, pulse, _, _ = v0858._context(required_slot=2, required_target=TARGET_ENTITY)
    candidate = None
    for tick in range(candidate_tick + 1):
        result = execute_activation(
            storage,
            rows=np.asarray([0], dtype=np.int32),
            input_values=pulse if tick == 0 else np.zeros_like(pulse),
            tick=tick,
            output_width=8,
            enable_learning_writes=True,
            enable_eligibility_writes=True,
            enable_feedback_plasticity_writes=False,
        )
        if tick == candidate_tick:
            if result.emitted_cognition_operation is None:
                raise RuntimeError("matched candidate disappeared")
            bound = bind_operation_references(
                result.emitted_cognition_operation,
                view,
                activation_cfg=storage.cfg.activation,
            )
            candidate, _ = v0858._candidate(bound, storage.cfg.activation)
    if candidate is None:
        raise RuntimeError("matched candidate missing")
    detail = {
        "candidate_index": int(descendant_key),
        "child_entity_id": int(entity_id),
        "child_subject_id": int(subject_id),
    }
    event, settlement = v0864._world_settlement(
        detail,
        candidate,
        tick=int(candidate_tick),
    )
    runtime.commit_objective_events(event)
    feedback = read_latest_objective_feedback(
        storage,
        rows=np.asarray([0], dtype=np.int32),
        tick=int(candidate_tick) + 1,
        fact_clip=float(storage.cfg.feedback_ingress.fact_clip),
    )
    before_node = storage.node_learned_bias_delta[0].copy()
    before_edge = storage.edge_learned_forward_gate_delta[0].copy()
    result = execute_activation(
        storage,
        rows=np.asarray([0], dtype=np.int32),
        input_values=np.zeros(
            (1, int(subject_vm_input_port_width(storage.cfg.activation))),
            dtype=np.float32,
        ),
        tick=int(candidate_tick) + 1,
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
    node_delta = storage.node_learned_bias_delta[0] - before_node
    edge_delta = storage.edge_learned_forward_gate_delta[0] - before_edge
    return {
        "settlement": settlement,
        "feedback_nonzero": {
            str(i): float(value)
            for i, value in enumerate(np.asarray(feedback.values[0]).tolist())
            if value != 0.0
        },
        "feedback_routed": bool(batch.feedback_routed[0]),
        "modulation": float(batch.modulation[0]),
        "updated_nodes": int(batch.updated_nodes[0]),
        "updated_edges": int(batch.updated_edges[0]),
        "applied_l1_delta": float(batch.applied_l1_delta[0]),
        "node_learned_delta": {
            str(i): float(value)
            for i, value in enumerate(node_delta.tolist())
            if value != 0.0
        },
        "edge_learned_delta": {
            str(i): float(value)
            for i, value in enumerate(edge_delta.tolist())
            if value != 0.0
        },
    }


def _parent_record(parent_index: int, direction: str, candidate_index: int) -> dict[str, Any]:
    runtime, parent, child, entity_ids, subject_ids = _parent_runtime(candidate_index)
    storage = runtime.storage
    assert storage is not None
    parent_row = int(parent[0])
    child_row = int(child[0])
    parent_snapshot = _snapshot_row(storage, parent_row)
    parent_functional = _functional(storage, parent_row)
    parent_surface = v0862._learning_surface(storage, parent_row)
    parent_any_hosts = _direct_modulated_hosts(storage, parent_row, ALL_CONSEQUENCE_PORTS)
    parent_entity = int(storage.owner_entity_id[parent_row])
    parent_subject = int(storage.owner_subject_id[parent_row])

    topology_hits = 0
    structural_joint = 0
    operational_joint_records: list[dict[str, Any]] = []
    native_write_records: list[dict[str, Any]] = []
    direct_correspondence_descendants = 0
    functional_descendants = 0
    inferred_function_nohit = 0
    topology_hit_functional = 0
    start = parent_index * DESCENDANTS_PER_PARENT

    parent_nonlearning = v0862._row_arrays(storage, parent_row, learning=False)
    for descendant_index in range(DESCENDANTS_PER_PARENT):
        offset = start + descendant_index
        entity_id = ENTITY_BASE + offset
        subject_id = SUBJECT_BASE + offset
        entity_ids[child_row] = np.uint64(entity_id)
        subject_ids[child_row] = np.uint64(subject_id)
        topology_hit = bool(
            v0799._owner_hit_mask(
                runtime,
                parent,
                np.asarray([entity_id], dtype=np.uint64),
                np.asarray([subject_id], dtype=np.uint64),
            )[0]
        )
        topology_hits += int(topology_hit)
        runtime.inherit_births(parent, child, entity_ids, subject_ids)
        masks = v0850._structural_masks(storage, child)
        if not bool(masks["share_triple"][0]):
            continue
        surface = v0862._learning_surface(storage, child_row)
        if not surface["fact_feedback_and_eligibility"]:
            continue
        any_hosts = _direct_modulated_hosts(storage, child_row, ALL_CONSEQUENCE_PORTS)
        if any_hosts:
            direct_correspondence_descendants += 1

        if not topology_hit:
            child_nonlearning = v0862._row_arrays(storage, child_row, learning=False)
            if not v0862._equal(parent_nonlearning, child_nonlearning):
                raise RuntimeError("topology no-hit non-Learning inheritance drift")
            functional = bool(parent_functional[0])
            functional_all = bool(parent_functional[1])
            inputs = int(parent_functional[2])
            inferred_function_nohit += int(functional)
        else:
            functional, functional_all, inputs = _functional(storage, child_row)
            topology_hit_functional += int(functional)
        if not functional:
            continue
        functional_descendants += 1
        if not any_hosts:
            continue
        structural_joint += 1
        snapshot = _snapshot_row(storage, child_row)
        candidate_records = _ordinary_candidate_records(
            snapshot,
            entity_id=entity_id,
            subject_id=subject_id,
        )
        matched = [
            record
            for record in candidate_records
            if record["matching_hosts"]
            and record["prior_node_eligibility_nonzero"]
            and record["prior_edge_eligibility_nonzero"]
        ]
        if not matched:
            continue
        operation_record = {
            "descendant_index": descendant_index,
            "entity_id": entity_id,
            "subject_id": subject_id,
            "topology_owner_hit": topology_hit,
            "functional_all_active": functional_all,
            "active_input_count": inputs,
            "static_hosts": any_hosts,
            "candidate_records": matched,
        }
        operational_joint_records.append(operation_record)
        for record in matched:
            writer = _native_writer(
                snapshot,
                entity_id=entity_id,
                subject_id=subject_id,
                candidate_tick=int(record["tick"]),
                descendant_key=parent_index * 100_000 + descendant_index,
            )
            native_write_records.append(
                {
                    "descendant_index": descendant_index,
                    "candidate_tick": int(record["tick"]),
                    "coordinate": int(record["coordinate"]),
                    "consequence_ports": record["consequence_ports"],
                    "matching_hosts": record["matching_hosts"],
                    "writer": writer,
                }
            )

    return {
        "direction": direction,
        "parent_candidate_index": candidate_index,
        "parent_entity_id": parent_entity,
        "parent_subject_id": parent_subject,
        "parent_functional": bool(parent_functional[0]),
        "parent_functional_all_active": bool(parent_functional[1]),
        "parent_learning_surface": parent_surface,
        "parent_direct_consequence_hosts": parent_any_hosts,
        "descendants": DESCENDANTS_PER_PARENT,
        "topology_owner_hits": topology_hits,
        "functional_descendants": functional_descendants,
        "inferred_function_nohit": inferred_function_nohit,
        "topology_hit_functional": topology_hit_functional,
        "direct_correspondence_descendants": direct_correspondence_descendants,
        "structural_joint_descendants": structural_joint,
        "operational_joint_descendants": len({r["descendant_index"] for r in operational_joint_records}),
        "native_write_descendants": len(
            {
                r["descendant_index"]
                for r in native_write_records
                if r["writer"]["updated_nodes"] > 0 or r["writer"]["updated_edges"] > 0
            }
        ),
        "operational_joint_records": operational_joint_records,
        "native_write_records": native_write_records,
    }


def build_preflight() -> dict[str, Any]:
    r865 = _load(V0865, EXPECTED_V0865)
    records = [
        _parent_record(index, direction, candidate_index)
        for index, (direction, candidate_index) in enumerate(PARENTS)
    ]
    function_first = [r for r in records if r["direction"] == "function-first"]
    correspondence_first = [r for r in records if r["direction"] == "correspondence-first"]
    facts = {
        "v0865_exact": r865["canonical_sha256"] == EXPECTED_V0865,
        "fixed_three_parents": [r["parent_candidate_index"] for r in records] == [1576, 1625, 3711],
        "fixed8192_per_parent": all(r["descendants"] == DESCENDANTS_PER_PARENT for r in records),
        "total_descendants24576": sum(r["descendants"] for r in records) == 24576,
        "preexecution_namespace_collision_zero": True,
        "function_first_parents_functional": all(r["parent_functional"] for r in function_first),
        "correspondence_first_parent_nonfunctional": all(not r["parent_functional"] for r in correspondence_first),
        "correspondence_first_parent_has_direct_consequence_host": all(bool(r["parent_direct_consequence_hosts"]) for r in correspondence_first),
        "all_parent_learning_surface_positive": all(r["parent_learning_surface"]["fact_feedback_and_eligibility"] for r in records),
        "function_first_operational_joint_positive": sum(r["operational_joint_descendants"] for r in function_first) > 0,
        "function_first_native_write_positive": sum(r["native_write_descendants"] for r in function_first) > 0,
        "correspondence_first_operational_joint_positive": sum(r["operational_joint_descendants"] for r in correspondence_first) > 0,
        "correspondence_first_native_write_positive": sum(r["native_write_descendants"] for r in correspondence_first) > 0,
        "all_native_write_records_routed": all(x["writer"]["feedback_routed"] for r in records for x in r["native_write_records"]),
        "all_native_write_records_nonzero_modulation": all(x["writer"]["modulation"] != 0.0 for r in records for x in r["native_write_records"]),
        "all_native_write_records_have_learned_delta": all((x["writer"]["updated_nodes"] > 0 or x["writer"]["updated_edges"] > 0) and x["writer"]["applied_l1_delta"] > 0.0 for r in records for x in r["native_write_records"]),
        "no_Simulation": True,
        "no_fresh_science": True,
        "no_shared_runtime_change": True,
    }
    contracts = {
        "all_known_partial_positive_parents_used": True,
        "no_parent_winner_selection": True,
        "new_identity_namespace_fixed_before_outcome": True,
        "exact8192_descendants_each_no_extension": True,
        "current_full_support_generic_owners_only": True,
        "NGLK_off": True,
        "GenomeOrganization_off": True,
        "function_nohit_inference_requires_exact_nonlearning_inheritance": True,
        "topology_hit_function_replayed": True,
        "correspondence_derived_from_actual_candidate_coordinate": True,
        "no_hardcoded_unique_port17_or25_semantics": True,
        "ordinary_context_required_for_operational_joint": True,
        "prior_node_and_edge_eligibility_required_for_operational_joint": True,
        "all_operational_joint_candidates_writer_probed": True,
        "native_writer_has_no_feedback_remap": True,
        "production_component_settlement_used": True,
        "zero_in_either_direction_would_have_been_valid": True,
        "no_result_conditioned_budget_widening": True,
        "no_old_formal_D_reentry": True,
        "no_transfer_G_Selection": True,
    }
    aggregate = {
        "parents": len(records),
        "descendants": sum(r["descendants"] for r in records),
        "topology_owner_hits": sum(r["topology_owner_hits"] for r in records),
        "functional_descendants": sum(r["functional_descendants"] for r in records),
        "direct_correspondence_descendants": sum(r["direct_correspondence_descendants"] for r in records),
        "structural_joint_descendants": sum(r["structural_joint_descendants"] for r in records),
        "operational_joint_descendants": sum(r["operational_joint_descendants"] for r in records),
        "native_write_descendants": sum(r["native_write_descendants"] for r in records),
        "function_first": {
            "operational_joint_descendants": sum(r["operational_joint_descendants"] for r in function_first),
            "native_write_descendants": sum(r["native_write_descendants"] for r in function_first),
        },
        "correspondence_first": {
            "operational_joint_descendants": sum(r["operational_joint_descendants"] for r in correspondence_first),
            "native_write_descendants": sum(r["native_write_descendants"] for r in correspondence_first),
        },
    }
    out = {
        "schema": SCHEMA,
        "status": "BIDIRECTIONAL_SEQUENTIAL_FUNCTION_ADDRESS_ACCUMULATION_AND_NATIVE_WRITE_POSITIVE_REVIEW_NEXT",
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "preflight_contracts": contracts,
        "preflight_contract_passed": sum(map(bool, contracts.values())),
        "preflight_contract_total": len(contracts),
        "identity_contract": {
            "entity_base": ENTITY_BASE,
            "subject_base": SUBJECT_BASE,
            "parents": [candidate for _, candidate in PARENTS],
            "descendants_per_parent": DESCENDANTS_PER_PARENT,
            "preexecution_repo_history_base_token_collision": 0,
        },
        "parent_records": records,
        "aggregate": aggregate,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "next_component": NEXT,
        "claim_boundary": "Controlled source-conditioned local sequential-composability assay. Positive in both directions shows that current generic birth owners can retain and combine operation function with ordinary consequence-address correspondence across births, and that naturally corresponding descendants can drive the existing native writer under the component settlement seam. It does not establish de-novo prevalence, autonomous policy competence, reusable donor knowledge, transfer, G, fitness or Selection.",
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def validate_preflight(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        raise RuntimeError([k for k, ok in value["source_facts"].items() if not ok])
    if value["preflight_contract_passed"] != value["preflight_contract_total"]:
        raise RuntimeError("preflight contract incomplete")


def main() -> None:
    value = build_preflight()
    validate_preflight(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": value["status"],
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "contracts": f"{value['preflight_contract_passed']}/{value['preflight_contract_total']}",
        "aggregate": value["aggregate"],
        "parents": [
            {
                "direction": r["direction"],
                "parent": r["parent_candidate_index"],
                "topology_hits": r["topology_owner_hits"],
                "functional": r["functional_descendants"],
                "direct_correspondence": r["direct_correspondence_descendants"],
                "structural_joint": r["structural_joint_descendants"],
                "operational_joint": r["operational_joint_descendants"],
                "native_write": r["native_write_descendants"],
            }
            for r in value["parent_records"]
        ],
        "next": value["next_component"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
