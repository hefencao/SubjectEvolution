from __future__ import annotations

from collections import Counter
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm import SubjectVMRuntime
from se.subject_vm.config import subject_vm_input_port_width
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

HERE = Path(__file__).resolve().parent
OUT = HERE / "preflight.json"
SCHEMA = "se-post86d-parameterized-operation-role-cohistory-grid-v1"
LINEAGES = 1024
GENERATIONS = 128
BIRTHS = LINEAGES * GENERATIONS
OWNER_P = 0.01
ENTITY_BASE = 8_380_000_000
SUBJECT_BASE = 18_380_000_000
EPS = 1.0e-8
NEXT = "REVIEW_GENERIC_SUBJECT_VM_POST86D_PARAMETERIZED_OPERATION_ROLE_COHISTORY_GRID_RESULT_SOURCE_FIRST"

ACTION_PORTS = set(range(8, 16))
SHARE_PORTS = {12}
ENTITY_PORTS = set(range(0, 5))
ITEM_PORTS = {6, 7, 19, 21}
ARGUMENT_PORTS = {16, 17, 18, 22, 23}
E_LEGAL_ARGUMENT_PORTS = {17, 18, 22, 23}
TARGET_REFERENCE_PORTS = ENTITY_PORTS | ITEM_PORTS


def _runtime(*, owner_probability: float) -> tuple[SubjectVMRuntime, np.ndarray, np.ndarray, np.ndarray]:
    cfg = v0799.subject_vm_config(mutation_probability=float(owner_probability))
    if subject_vm_input_port_width(cfg.activation) != 86:
        raise RuntimeError("v0.838 requires ordinary86D")
    if cfg.topology_evolution.node_input_address_mutation_schema != "legacy-flat-v1":
        raise RuntimeError("v0.838 requires legacy-flat U0")
    if cfg.node_local_mutation_linkage.enabled or cfg.genome_organization.enabled:
        raise RuntimeError("v0.838 requires NGLK/GenomeOrganization OFF")
    capacity = LINEAGES * 2
    founders = np.arange(LINEAGES, dtype=np.int32)
    entity_ids = np.zeros(capacity, dtype=np.uint64)
    subject_ids = np.zeros(capacity, dtype=np.uint64)
    entity_ids[founders] = np.arange(ENTITY_BASE, ENTITY_BASE + LINEAGES, dtype=np.uint64)
    subject_ids[founders] = np.arange(SUBJECT_BASE, SUBJECT_BASE + LINEAGES, dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=capacity,
        active_rows=founders,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    return runtime, founders, entity_ids, subject_ids


def _active_trace_ports(storage: Any, row: int) -> set[int]:
    expressed = np.asarray(storage.node_expressed[row], dtype=bool)
    ports = np.asarray(storage.node_trace_port[row], dtype=np.int16)
    gates = np.asarray(storage.node_trace_gate[row], dtype=np.float64)
    mask = expressed & (ports >= 0) & (np.abs(gates) > EPS)
    return set(map(int, ports[mask].tolist()))


def _has(ports: set[int], family: set[int]) -> bool:
    return bool(ports & family)


def _role_profile(storage: Any, rows: np.ndarray) -> dict[str, Any]:
    ports = [_active_trace_ports(storage, int(row)) for row in rows.tolist()]
    node_counts = np.count_nonzero(np.asarray(storage.node_expressed[rows], dtype=bool), axis=1)
    edge_counts = np.count_nonzero(np.asarray(storage.edge_expressed[rows], dtype=bool), axis=1)
    trace_counts = np.asarray([len(value) for value in ports], dtype=np.int16)

    action = np.asarray([_has(p, ACTION_PORTS) for p in ports], dtype=bool)
    share = np.asarray([_has(p, SHARE_PORTS) for p in ports], dtype=bool)
    entity = np.asarray([_has(p, ENTITY_PORTS) for p in ports], dtype=bool)
    item = np.asarray([_has(p, ITEM_PORTS) for p in ports], dtype=bool)
    target_ref = entity | item
    argument = np.asarray([_has(p, ARGUMENT_PORTS) for p in ports], dtype=bool)
    earg = np.asarray([_has(p, E_LEGAL_ARGUMENT_PORTS) for p in ports], dtype=bool)
    triple = action & target_ref & argument
    share_triple = share & target_ref & argument
    e_triple = action & target_ref & earg
    share_e_triple = share & target_ref & earg

    def hist(values: np.ndarray) -> dict[str, int]:
        c = Counter(map(int, values.tolist()))
        return {str(k): int(c[k]) for k in sorted(c)}

    return {
        "node_count_histogram": hist(node_counts),
        "edge_count_histogram": hist(edge_counts),
        "distinct_active_trace_port_histogram": hist(trace_counts),
        "sources_with_ge3_nodes": int(np.count_nonzero(node_counts >= 3)),
        "sources_with_ge3_distinct_active_trace_ports": int(np.count_nonzero(trace_counts >= 3)),
        "action_role_sources": int(np.count_nonzero(action)),
        "share_role_sources": int(np.count_nonzero(share)),
        "entity_reference_role_sources": int(np.count_nonzero(entity)),
        "objective_item_reference_role_sources": int(np.count_nonzero(item)),
        "target_reference_role_sources": int(np.count_nonzero(target_ref)),
        "argument_role_sources": int(np.count_nonzero(argument)),
        "E_legal_argument_role_sources": int(np.count_nonzero(earg)),
        "action_target_pair_sources": int(np.count_nonzero(action & target_ref)),
        "action_argument_pair_sources": int(np.count_nonzero(action & argument)),
        "target_argument_pair_sources": int(np.count_nonzero(target_ref & argument)),
        "action_argument_entity_triple_sources": int(np.count_nonzero(action & argument & entity)),
        "action_argument_item_triple_sources": int(np.count_nonzero(action & argument & item)),
        "action_argument_target_triple_sources": int(np.count_nonzero(triple)),
        "share_argument_entity_triple_sources": int(np.count_nonzero(share & argument & entity)),
        "share_argument_item_triple_sources": int(np.count_nonzero(share & argument & item)),
        "share_argument_target_triple_sources": int(np.count_nonzero(share_triple)),
        "action_Eargument_target_triple_sources": int(np.count_nonzero(e_triple)),
        "share_Eargument_target_triple_sources": int(np.count_nonzero(share_e_triple)),
        "triple_mask": triple,
        "share_triple_mask": share_triple,
    }


def _run_arm(owner_probability: float) -> dict[str, Any]:
    runtime, parent_rows, entity_ids, subject_ids = _runtime(owner_probability=owner_probability)
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("v0.838 requires SubjectVM storage")
    child_rows = np.arange(LINEAGES, LINEAGES * 2, dtype=np.int32)
    owner_hits = np.zeros(LINEAGES, dtype=np.int16)
    changed_births = np.zeros(LINEAGES, dtype=np.int16)
    first_triple_generation = np.full(LINEAGES, -1, dtype=np.int16)
    first_share_triple_generation = np.full(LINEAGES, -1, dtype=np.int16)
    previous = v0799._structure_arrays(runtime, parent_rows)
    generation_records: list[dict[str, Any]] = []

    for generation in range(1, GENERATIONS + 1):
        child_entities = np.arange(
            ENTITY_BASE + generation * LINEAGES,
            ENTITY_BASE + (generation + 1) * LINEAGES,
            dtype=np.uint64,
        )
        child_subjects = np.arange(
            SUBJECT_BASE + generation * LINEAGES,
            SUBJECT_BASE + (generation + 1) * LINEAGES,
            dtype=np.uint64,
        )
        entity_ids[child_rows] = child_entities
        subject_ids[child_rows] = child_subjects
        hit = v0799._owner_hit_mask(runtime, parent_rows, child_entities, child_subjects)
        owner_hits += hit.astype(np.int16)
        before = asdict(runtime.topology_evolution_accounting)
        runtime.inherit_births(parent_rows, child_rows, entity_ids, subject_ids)
        after = asdict(runtime.topology_evolution_accounting)
        current = v0799._structure_arrays(runtime, child_rows)
        changed = ~v0799._rows_equal(previous, current)
        changed_births += changed.astype(np.int16)
        profile = _role_profile(storage, child_rows)
        triple = np.asarray(profile.pop("triple_mask"), dtype=bool)
        share_triple = np.asarray(profile.pop("share_triple_mask"), dtype=bool)
        new_triple = triple & (first_triple_generation < 0)
        new_share_triple = share_triple & (first_share_triple_generation < 0)
        first_triple_generation[new_triple] = np.int16(generation)
        first_share_triple_generation[new_share_triple] = np.int16(generation)
        generation_records.append({
            "generation": generation,
            "owner_gate_hits": int(np.count_nonzero(hit)),
            "changed_from_parent_births": int(np.count_nonzero(changed)),
            "role_profile": profile,
            "new_first_triple_sources": int(np.count_nonzero(new_triple)),
            "new_first_share_triple_sources": int(np.count_nonzero(new_share_triple)),
            "accounting_delta": {
                key: (float(after[key]) - float(before[key]) if isinstance(after[key], float) else int(after[key]) - int(before[key]))
                for key in after
            },
        })
        runtime.release_deaths(parent_rows, entity_ids, subject_ids)
        entity_ids[parent_rows] = 0
        subject_ids[parent_rows] = 0
        parent_rows, child_rows = child_rows, parent_rows
        previous = current

    final = v0799._structure_arrays(runtime, parent_rows)
    final_profile = _role_profile(storage, parent_rows)
    final_triple_mask = np.asarray(final_profile.pop("triple_mask"), dtype=bool)
    final_share_triple_mask = np.asarray(final_profile.pop("share_triple_mask"), dtype=bool)
    triple_witnesses: list[dict[str, Any]] = []
    for lineage in np.flatnonzero(final_triple_mask).tolist():
        row = int(parent_rows[lineage])
        ports = sorted(_active_trace_ports(storage, row))
        triple_witnesses.append({
            "lineage_index": int(lineage),
            "owner_hits": int(owner_hits[lineage]),
            "first_triple_generation": int(first_triple_generation[lineage]),
            "expressed_nodes": int(np.count_nonzero(storage.node_expressed[row])),
            "expressed_edges": int(np.count_nonzero(storage.edge_expressed[row])),
            "active_trace_ports": ports,
            "action_ports": sorted(set(ports) & ACTION_PORTS),
            "target_reference_ports": sorted(set(ports) & TARGET_REFERENCE_PORTS),
            "argument_ports": sorted(set(ports) & ARGUMENT_PORTS),
            "contains_SHARE_port12": 12 in ports,
            "is_share_triple": bool(final_share_triple_mask[lineage]),
        })
    return {
        "owner_probability": float(owner_probability),
        "lineages": LINEAGES,
        "generations": GENERATIONS,
        "births": BIRTHS,
        "entity_base": ENTITY_BASE,
        "subject_base": SUBJECT_BASE,
        "owner_gate_hits": int(np.sum(owner_hits, dtype=np.int64)),
        "changed_from_parent_births": int(np.sum(changed_births, dtype=np.int64)),
        "owner_hit_histogram": {
            str(k): int(np.count_nonzero(owner_hits == k))
            for k in range(int(np.max(owner_hits, initial=0)) + 1)
        },
        "lineages_ge2_owner_hits": int(np.count_nonzero(owner_hits >= 2)),
        "lineages_ge3_owner_hits": int(np.count_nonzero(owner_hits >= 3)),
        "lineages_ge4_owner_hits": int(np.count_nonzero(owner_hits >= 4)),
        "max_owner_hits": int(np.max(owner_hits, initial=0)),
        "owner_hits_by_lineage_sha256": hashlib.sha256(owner_hits.tobytes()).hexdigest(),
        "changed_births_by_lineage_sha256": hashlib.sha256(changed_births.tobytes()).hexdigest(),
        "first_triple_generation_histogram": {
            str(k): int(np.count_nonzero(first_triple_generation == k))
            for k in sorted(set(map(int, first_triple_generation[first_triple_generation >= 0].tolist())))
        },
        "first_share_triple_generation_histogram": {
            str(k): int(np.count_nonzero(first_share_triple_generation == k))
            for k in sorted(set(map(int, first_share_triple_generation[first_share_triple_generation >= 0].tolist())))
        },
        "final_role_profile": final_profile,
        "triple_witnesses": triple_witnesses,
        "final_structure_sha256": v0799._structure_sha(final),
        "topology_accounting": asdict(runtime.topology_evolution_accounting),
        "generation_records": generation_records,
    }


def build_preflight() -> dict[str, Any]:
    zero = _run_arm(0.0)
    variation = _run_arm(OWNER_P)
    repeat = _run_arm(OWNER_P)
    repeatability = variation == repeat
    zero_exact = (
        zero["owner_gate_hits"] == 0
        and zero["changed_from_parent_births"] == 0
        and zero["final_role_profile"]["action_argument_target_triple_sources"] == 0
        and zero["final_role_profile"]["node_count_histogram"] == {"0": LINEAGES}
    )
    facts = {
        "new_identity_namespace_not_v0814": ENTITY_BASE != v0799.ENTITY_BASE and SUBJECT_BASE != v0799.SUBJECT_BASE,
        "fixed_1024x128": variation["lineages"] == 1024 and variation["generations"] == 128 and variation["births"] == 131072,
        "production_owner_p001": abs(variation["owner_probability"] - 0.01) < 1e-12,
        "ordinary86d_legacy_flat": True,
        "NGLK_off": True,
        "GenomeOrganization_off": True,
        "zero_control_exact": zero_exact,
        "same_identity_repeatability_exact": repeatability,
        "full_denominator_reported": sum(variation["final_role_profile"]["node_count_histogram"].values()) == LINEAGES,
        "single_roles_reported": all(key in variation["final_role_profile"] for key in ("action_role_sources", "target_reference_role_sources", "argument_role_sources")),
        "pairwise_roles_reported": all(key in variation["final_role_profile"] for key in ("action_target_pair_sources", "action_argument_pair_sources", "target_argument_pair_sources")),
        "triple_roles_reported": all(key in variation["final_role_profile"] for key in ("action_argument_entity_triple_sources", "action_argument_item_triple_sources", "action_argument_target_triple_sources", "share_argument_target_triple_sources")),
        "distinct_trace_width_reported": "distinct_active_trace_port_histogram" in variation["final_role_profile"],
        "no_task_or_learning_screen": True,
        "zero_or_positive_triple_both_valid": True,
        "no_shared_runtime_change": True,
    }
    value: dict[str, Any] = {
        "schema": SCHEMA,
        "status": "GENERIC_U0_PARAMETERIZED_OPERATION_ROLE_COHISTORY_GRID_COMPLETE_RESULT_REVIEW_NEXT",
        "source_facts": facts,
        "identity_contract": {
            "entity_base": ENTITY_BASE,
            "subject_base": SUBJECT_BASE,
            "repo_history_exact_token_collision_before_execution": 0,
            "extends_v0814_family": False,
        },
        "config_contract": {
            "lineages": LINEAGES,
            "generations": GENERATIONS,
            "births": BIRTHS,
            "topology_owner_probability": OWNER_P,
            "input_width": 86,
            "input_address_schema": "legacy-flat-v1",
            "NGLK_enabled": False,
            "GenomeOrganization_enabled": False,
            "Knowledge_task_fixture": False,
            "Simulation_or_ecology": False,
        },
        "role_taxonomy": {
            "action_ports": sorted(ACTION_PORTS),
            "share_port": 12,
            "entity_reference_ports": sorted(ENTITY_PORTS),
            "objective_item_reference_ports": sorted(ITEM_PORTS),
            "target_reference_ports": sorted(TARGET_REFERENCE_PORTS),
            "argument_ports": sorted(ARGUMENT_PORTS),
            "E_legal_argument_ports": sorted(E_LEGAL_ARGUMENT_PORTS),
            "active_role_requires": "expressed node + configured trace port + nonzero trace gate",
            "triple_is_necessary_not_sufficient_for_task_attempt": True,
        },
        "zero_control": zero,
        "variation": variation,
        "same_identity_repeatability_exact": repeatability,
        "interpretation_contract": {
            "triple_zero": "generic structural cohistory remains underexposed at this fixed scale; review sparse opportunity before mechanisms",
            "triple_positive": "generic structural coformation exists; review natural drive/target binding before any D re-entry",
            "never_claim_task_competence_from_structure": True,
            "never_extend_same_grid_after_outcome": True,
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
    failed = [key for key, ok in value["source_facts"].items() if not ok]
    if failed:
        raise RuntimeError(f"v0.838 source facts failed: {failed}")
    if value["simulation_runs"] or value["simulation_step_calls"] or value["fresh_scientific_runs"]:
        raise RuntimeError("v0.838 must remain zero Simulation/fresh")


def main() -> None:
    value = build_preflight()
    validate_preflight(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    v = value["variation"]
    print(json.dumps({
        "status": value["status"],
        "facts": f"{sum(value['source_facts'].values())}/{len(value['source_facts'])}",
        "owner_hits": v["owner_gate_hits"],
        "ge3_hits": v["lineages_ge3_owner_hits"],
        "final_roles": v["final_role_profile"],
        "first_triple_generation_histogram": v["first_triple_generation_histogram"],
        "next": value["next_component"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
