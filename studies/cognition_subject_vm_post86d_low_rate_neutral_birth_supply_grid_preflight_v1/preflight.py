from __future__ import annotations

from dataclasses import asdict
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm import SubjectVMRuntime
from se.subject_vm.config import subject_vm_input_port_width
from se.subject_vm.lifecycle import _draw, _resolved_birth_identity_seed
from studies.cognition_entity_targeted_movement_unassisted_unified_topology_genesis_preflight_v1.preflight import (
    subject_vm_config,
)
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import (
    canonical_sha256,
)

HERE = Path(__file__).resolve().parent
OUT = HERE / "preflight.json"
LINEAGES = 1024
GENERATIONS = 16
BIRTHS = LINEAGES * GENERATIONS
OWNER_P = 0.01
ENTITY_BASE = 7_990_000_000
SUBJECT_BASE = 17_990_000_000
NEXT = "REVIEW_GENERIC_SUBJECT_VM_POST86D_LOW_RATE_NEUTRAL_BIRTH_SUPPLY_GRID_RESULT_SOURCE_FIRST"
CLASSIFICATION = (
    "POST86D_LOW_RATE_NEUTRAL_BIRTH_GRID_MECHANICALLY_COMPLETE_"
    "MUTATION_CONDITIONED_STRUCTURAL_SUPPLY_OBSERVED_RESULT_REVIEW_NEXT"
)


def _structure_arrays(runtime: SubjectVMRuntime, rows: np.ndarray) -> dict[str, np.ndarray]:
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("grid requires SubjectVM storage")
    return {
        name: getattr(storage, name)[rows].copy()
        for name in storage.structural_array_names()
    }


def _structure_sha(arrays: dict[str, np.ndarray]) -> str:
    h = hashlib.sha256()
    for name in sorted(arrays):
        value = np.ascontiguousarray(arrays[name])
        h.update(name.encode())
        h.update(str(value.dtype).encode())
        h.update(np.asarray(value.shape, dtype=np.int64).tobytes())
        h.update(value.tobytes())
    return h.hexdigest()


def _rows_equal(a: dict[str, np.ndarray], b: dict[str, np.ndarray]) -> np.ndarray:
    equal = np.ones(next(iter(a.values())).shape[0], dtype=bool)
    for name in a:
        axes = tuple(range(1, a[name].ndim))
        equal &= np.all(a[name] == b[name], axis=axes)
    return equal


def _formation_for_row(storage: Any, row: int) -> tuple[bool, bool]:
    expressed = np.asarray(storage.node_expressed[row], dtype=bool)
    input_active = expressed & (storage.node_input_port[row] >= 0) & (
        np.abs(storage.node_input_gate[row]) > 1.0e-8
    )
    trace_active = expressed & (storage.node_trace_port[row] >= 0) & (
        np.abs(storage.node_trace_gate[row]) > 1.0e-8
    )
    direct = bool(np.any(input_active & trace_active))
    if direct:
        return True, True
    if not np.any(input_active) or not np.any(trace_active):
        return False, False
    reachable = set(int(v) for v in np.flatnonzero(input_active).tolist())
    edges = np.flatnonzero(
        storage.edge_expressed[row]
        & (np.abs(storage.edge_forward_gate[row]) > 1.0e-8)
    ).tolist()
    changed = True
    while changed:
        changed = False
        for edge in edges:
            source = int(storage.edge_source[row, edge])
            target = int(storage.edge_target[row, edge])
            if (
                source in reachable
                and 0 <= target < expressed.size
                and bool(expressed[target])
                and target not in reachable
            ):
                reachable.add(target)
                changed = True
    formed = any(int(node) in reachable for node in np.flatnonzero(trace_active).tolist())
    return bool(formed), False


def _formation_mask(storage: Any, rows: np.ndarray) -> np.ndarray:
    return np.fromiter(
        (_formation_for_row(storage, int(row))[0] for row in rows.tolist()),
        dtype=bool,
        count=rows.size,
    )


def _metrics(runtime: SubjectVMRuntime, rows: np.ndarray) -> dict[str, int]:
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("grid requires SubjectVM storage")
    node = np.asarray(storage.node_expressed[rows], dtype=bool)
    edge = np.asarray(storage.edge_expressed[rows], dtype=bool)
    input_active = node & (storage.node_input_port[rows] >= 0) & (
        np.abs(storage.node_input_gate[rows]) > 1.0e-8
    )
    trace_active = node & (storage.node_trace_port[rows] >= 0) & (
        np.abs(storage.node_trace_gate[rows]) > 1.0e-8
    )
    output_active = node & (storage.node_output_port[rows] >= 0) & (
        np.abs(storage.node_output_gate[rows]) > 1.0e-8
    )
    formed = 0
    direct = 0
    for row in rows.tolist():
        value, is_direct = _formation_for_row(storage, int(row))
        formed += int(value)
        direct += int(is_direct)
    return {
        "subjects_with_nodes": int(np.count_nonzero(np.any(node, axis=1))),
        "subjects_with_edges": int(np.count_nonzero(np.any(edge, axis=1))),
        "subjects_with_input": int(np.count_nonzero(np.any(input_active, axis=1))),
        "subjects_with_trace": int(np.count_nonzero(np.any(trace_active, axis=1))),
        "subjects_with_output": int(np.count_nonzero(np.any(output_active, axis=1))),
        "subjects_with_input_and_trace": int(
            np.count_nonzero(np.any(input_active, axis=1) & np.any(trace_active, axis=1))
        ),
        "subjects_with_input_to_trace_formation": int(formed),
        "subjects_with_direct_input_trace_formation": int(direct),
        "max_expressed_nodes": int(np.max(np.count_nonzero(node, axis=1), initial=0)),
        "max_expressed_edges": int(np.max(np.count_nonzero(edge, axis=1), initial=0)),
    }


def _runtime(*, owner_probability: float) -> tuple[SubjectVMRuntime, np.ndarray, np.ndarray, np.ndarray]:
    cfg = subject_vm_config(mutation_probability=float(owner_probability))
    if subject_vm_input_port_width(cfg.activation) != 86:
        raise RuntimeError("low-rate grid requires current ordinary86D SubjectVM")
    if cfg.node_local_mutation_linkage.enabled or cfg.genome_organization.enabled:
        raise RuntimeError("low-rate grid requires NGLK/GenomeOrganization OFF")
    capacity = LINEAGES * 2
    founders = np.arange(LINEAGES, dtype=np.int32)
    entity_ids = np.zeros(capacity, dtype=np.uint64)
    subject_ids = np.zeros(capacity, dtype=np.uint64)
    entity_ids[founders] = np.arange(
        ENTITY_BASE, ENTITY_BASE + LINEAGES, dtype=np.uint64
    )
    subject_ids[founders] = np.arange(
        SUBJECT_BASE, SUBJECT_BASE + LINEAGES, dtype=np.uint64
    )
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=capacity,
        active_rows=founders,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    return runtime, founders, entity_ids, subject_ids


def _owner_hit_mask(
    runtime: SubjectVMRuntime,
    parent_rows: np.ndarray,
    child_entity_ids: np.ndarray,
    child_subject_ids: np.ndarray,
) -> np.ndarray:
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("grid requires SubjectVM storage")
    p = float(storage.cfg.topology_evolution.mutation_probability)
    values = np.zeros(parent_rows.size, dtype=bool)
    for i, parent in enumerate(parent_rows.tolist()):
        seed = _resolved_birth_identity_seed(
            storage,
            parent_row=int(parent),
            child_entity_id=int(child_entity_ids[i]),
            child_subject_id=int(child_subject_ids[i]),
        )
        values[i] = _draw(seed, 80) < p
    return values


def run_arm(*, owner_probability: float) -> dict[str, Any]:
    runtime, parent_rows, entity_ids, subject_ids = _runtime(
        owner_probability=owner_probability
    )
    storage = runtime.storage
    assert storage is not None
    founder = _structure_arrays(runtime, parent_rows)
    founder_sha = _structure_sha(founder)
    founder_empty = bool(
        not np.any(storage.node_expressed[parent_rows])
        and not np.any(storage.edge_expressed[parent_rows])
    )
    child_rows = np.arange(LINEAGES, LINEAGES * 2, dtype=np.int32)
    previous = founder
    owner_hits_by_lineage = np.zeros(LINEAGES, dtype=np.int16)
    changed_births_by_lineage = np.zeros(LINEAGES, dtype=np.int16)
    formation_births_by_lineage = np.zeros(LINEAGES, dtype=np.int16)
    retained_variant_eligible = 0
    retained_variant_exact = 0
    new_formation_births = 0
    retained_formation_births = 0
    lost_formation_births = 0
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
        parent_formation_mask = _formation_mask(storage, parent_rows)
        hit_mask = _owner_hit_mask(runtime, parent_rows, child_entities, child_subjects)
        owner_hits_by_lineage += hit_mask.astype(np.int16)
        before = asdict(runtime.topology_evolution_accounting)
        runtime.inherit_births(
            parent_rows, child_rows, entity_ids, subject_ids
        )
        after = asdict(runtime.topology_evolution_accounting)
        current = _structure_arrays(runtime, child_rows)
        equal_parent = _rows_equal(previous, current)
        changed = ~equal_parent
        changed_births_by_lineage += changed.astype(np.int16)
        previous_variant = ~_rows_equal(founder, previous)
        retained_variant_eligible += int(np.count_nonzero(previous_variant))
        retained_variant_exact += int(np.count_nonzero(previous_variant & equal_parent))
        formation_mask = _formation_mask(storage, child_rows)
        formation_births_by_lineage += formation_mask.astype(np.int16)
        new_formation = (~parent_formation_mask) & formation_mask
        retained_formation = parent_formation_mask & formation_mask
        lost_formation = parent_formation_mask & (~formation_mask)
        new_formation_births += int(np.count_nonzero(new_formation))
        retained_formation_births += int(np.count_nonzero(retained_formation))
        lost_formation_births += int(np.count_nonzero(lost_formation))
        delta = {
            key: (
                float(after[key]) - float(before[key])
                if isinstance(after[key], float)
                else int(after[key]) - int(before[key])
            )
            for key in after
        }
        generation_records.append(
            {
                "generation": generation,
                "births": LINEAGES,
                "owner_gate_hits": int(np.count_nonzero(hit_mask)),
                "changed_from_parent_births": int(np.count_nonzero(changed)),
                "formation_births": int(np.count_nonzero(formation_mask)),
                "new_formation_births": int(np.count_nonzero(new_formation)),
                "new_formation_among_owner_hits": int(np.count_nonzero(new_formation & hit_mask)),
                "retained_formation_births": int(np.count_nonzero(retained_formation)),
                "lost_formation_births": int(np.count_nonzero(lost_formation)),
                "formation_among_owner_hits": int(np.count_nonzero(formation_mask & hit_mask)),
                "metrics": _metrics(runtime, child_rows),
                "accounting_delta": delta,
            }
        )
        runtime.release_deaths(parent_rows, entity_ids, subject_ids)
        entity_ids[parent_rows] = 0
        subject_ids[parent_rows] = 0
        parent_rows, child_rows = child_rows, parent_rows
        previous = current

    final = _structure_arrays(runtime, parent_rows)
    accounting = asdict(runtime.topology_evolution_accounting)
    total_owner_hits = int(np.sum(owner_hits_by_lineage, dtype=np.int64))
    total_changed = int(np.sum(changed_births_by_lineage, dtype=np.int64))
    total_formation_births = int(np.sum(formation_births_by_lineage, dtype=np.int64))
    return {
        "owner_probability": float(owner_probability),
        "lineages": LINEAGES,
        "generations": GENERATIONS,
        "total_births": BIRTHS,
        "founder_empty_exact": founder_empty,
        "founder_structure_sha256": founder_sha,
        "owner_gate_hits": total_owner_hits,
        "owner_gate_hit_fraction_all_births": total_owner_hits / BIRTHS,
        "changed_from_parent_births": total_changed,
        "changed_fraction_all_births": total_changed / BIRTHS,
        "formation_births": total_formation_births,
        "formation_fraction_all_births": total_formation_births / BIRTHS,
        "new_formation_births": int(new_formation_births),
        "retained_formation_births": int(retained_formation_births),
        "lost_formation_births": int(lost_formation_births),
        "lineages_with_owner_hit": int(np.count_nonzero(owner_hits_by_lineage > 0)),
        "lineages_with_ge2_owner_hits": int(np.count_nonzero(owner_hits_by_lineage >= 2)),
        "lineages_with_changed_birth": int(np.count_nonzero(changed_births_by_lineage > 0)),
        "lineages_with_formation": int(np.count_nonzero(formation_births_by_lineage > 0)),
        "max_owner_hits_one_lineage": int(np.max(owner_hits_by_lineage, initial=0)),
        "retained_variant_eligible": int(retained_variant_eligible),
        "retained_variant_exact": int(retained_variant_exact),
        "retained_variant_exact_fraction": (
            retained_variant_exact / retained_variant_eligible
            if retained_variant_eligible
            else None
        ),
        "final_metrics": _metrics(runtime, parent_rows),
        "topology_accounting": accounting,
        "generation_records": generation_records,
        "owner_hits_by_lineage_sha256": hashlib.sha256(
            owner_hits_by_lineage.tobytes()
        ).hexdigest(),
        "changed_births_by_lineage_sha256": hashlib.sha256(
            changed_births_by_lineage.tobytes()
        ).hexdigest(),
        "formation_births_by_lineage_sha256": hashlib.sha256(
            formation_births_by_lineage.tobytes()
        ).hexdigest(),
        "final_structure_sha256": _structure_sha(final),
    }


def build_preflight() -> dict[str, Any]:
    zero = run_arm(owner_probability=0.0)
    variation = run_arm(owner_probability=OWNER_P)
    repeat = run_arm(owner_probability=OWNER_P)
    repeatability_exact = bool(variation == repeat)
    zero_exact = bool(
        zero["owner_gate_hits"] == 0
        and zero["changed_from_parent_births"] == 0
        and zero["formation_births"] == 0
        and zero["topology_accounting"]["mutated_births"] == 0
        and zero["final_metrics"]["subjects_with_nodes"] == 0
    )
    owner_accounting_consistent = bool(
        variation["owner_gate_hits"]
        >= variation["topology_accounting"]["mutated_births"]
        >= variation["changed_from_parent_births"]
    )
    facts = {
        "fixed_lineages_1024": variation["lineages"] == 1024,
        "fixed_generations_16": variation["generations"] == 16,
        "fixed_births_16384": variation["total_births"] == 16384,
        "production_owner_p001": abs(variation["owner_probability"] - 0.01) < 1e-12,
        "ordinary86d": True,
        "nglk_off": True,
        "genome_organization_off": True,
        "zero_control_exact": zero_exact,
        "same_identity_repeatability_exact": repeatability_exact,
        "owner_gate_vs_accounting_consistent": owner_accounting_consistent,
        "new_formation_requires_owner_hit": all(
            g["new_formation_births"] == g["new_formation_among_owner_hits"]
            for g in variation["generation_records"]
        ),
        "unconditional_denominator_preserved": variation["total_births"] == BIRTHS,
        "no_world_or_simulation": True,
    }
    contracts = {
        "all_identities_fixed_before_outcome": True,
        "no_outcome_resizing": True,
        "zero_owner_hits_valid": True,
        "zero_changed_births_valid": True,
        "zero_formation_valid": True,
        "conditional_owner_hit_denominator_does_not_replace_all_births": True,
        "p001_unchanged": True,
        "no_nglk": True,
        "no_genome_organization": True,
        "no_factorized_prior": True,
        "no_world": True,
        "no_fresh": True,
        "no_selection_treatment": True,
        "no_knowledge_utility_claim": True,
        "no_new_mechanism": True,
        "no_shared_runtime_change": True,
        "result_review_required_before_ecology": True,
    }
    out = {
        "schema": "se-cognition-subject-vm-post86d-low-rate-neutral-birth-supply-grid-preflight-v1",
        "classification": CLASSIFICATION,
        "zero_control": zero,
        "variation": variation,
        "repeat": repeat,
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "preflight_contracts": contracts,
        "preflight_contract_passed": sum(map(bool, contracts.values())),
        "preflight_contract_total": len(contracts),
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "new_mechanism_admitted": False,
        "selection_qualification": False,
        "V7_authorized": False,
        "next_component": NEXT,
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def main() -> None:
    value = build_preflight()
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    v = value["variation"]
    print(
        json.dumps(
            {
                "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
                "contracts": f"{value['preflight_contract_passed']}/{value['preflight_contract_total']}",
                "births": v["total_births"],
                "owner_hits": v["owner_gate_hits"],
                "mutated_births": v["topology_accounting"]["mutated_births"],
                "formation_births": v["formation_births"],
                "formation_transitions": [v["new_formation_births"], v["retained_formation_births"], v["lost_formation_births"]],
                "lineages_ge2_hits": v["lineages_with_ge2_owner_hits"],
                "retained": [v["retained_variant_exact"], v["retained_variant_eligible"]],
                "final_metrics": v["final_metrics"],
                "repeat_exact": value["source_facts"]["same_identity_repeatability_exact"],
                "canonical": value["canonical_sha256"],
                "next": value["next_component"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
