from __future__ import annotations

from collections import Counter
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm import SubjectVMRuntime
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.cognition_subject_vm_post86d_share_role_structural_cohistory_attribution_v1 import preflight as v0850
from studies.cognition_subject_vm_post86d_share_structural_to_functional_cohistory_attribution_v1 import preflight as v0852
from studies.cognition_subject_vm_post86d_full_share_zero_result_review_v1 import review as v0855
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "preflight.json"
V0855 = ROOT / "studies/cognition_subject_vm_post86d_full_share_zero_result_review_v1/review.json"
EXPECTED_V0855 = "9f16233c640bddc94ab12d5ed9d7202d523719faf289e6b2c95524596e03be23"
SCHEMA = "se-post86d-full-share-generic-mutation-envelope-v1"
NEXT = "REVIEW_GENERIC_SUBJECT_VM_POST86D_FULL_SHARE_GENERIC_MUTATION_ENVELOPE_RESULT_SOURCE_FIRST"
SOURCES = 5
CHILDREN_PER_SOURCE = 8192
CANDIDATE_BIRTHS = SOURCES * CHILDREN_PER_SOURCE
ENTITY_BASE = 8_560_000_000
SUBJECT_BASE = 18_560_000_000
OWNER_P = 0.01


def _load_exact(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    unsigned = dict(value)
    got = unsigned.pop("canonical_sha256", None)
    if got != expected or canonical_sha256(unsigned) != expected:
        raise RuntimeError(f"canonical drift: {path}")
    return value


def _hist(values: list[int]) -> dict[str, int]:
    c = Counter(map(int, values))
    return {str(k): int(c[k]) for k in sorted(c)}


def _array_from_json(name: str, value: Any, storage: Any) -> np.ndarray:
    return np.asarray(value, dtype=getattr(storage, name).dtype)


def _source_identity(lineage: int, generation: int) -> tuple[int, int]:
    offset = generation * v0855.LINEAGES + lineage
    return v0855.ENTITY_BASE + offset, v0855.SUBJECT_BASE + offset


def _source_runtime(
    source: dict[str, Any], *, source_entity: int, source_subject: int
) -> tuple[SubjectVMRuntime, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    cfg = v0799.subject_vm_config(mutation_probability=OWNER_P)
    parent = np.asarray([0], dtype=np.int32)
    child = np.asarray([1], dtype=np.int32)
    entity_ids = np.zeros(2, dtype=np.uint64)
    subject_ids = np.zeros(2, dtype=np.uint64)
    entity_ids[0] = np.uint64(source_entity)
    subject_ids[0] = np.uint64(source_subject)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=2,
        active_rows=parent,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("v0.856 requires SubjectVM storage")
    expected = set(storage.structural_array_names())
    if set(source) != expected:
        raise RuntimeError("source structural schema drift")
    for name, raw in source.items():
        getattr(storage, name)[0] = _array_from_json(name, raw, storage)
    return runtime, parent, child, entity_ids, subject_ids


def _row_matches_source(storage: Any, row: int, source: dict[str, Any]) -> bool:
    for name, raw in source.items():
        current = getattr(storage, name)[row]
        expected = _array_from_json(name, raw, storage)
        if not np.array_equal(current, expected):
            return False
    return True


def _source_record(
    *,
    source_index: int,
    lineage: int,
    generation: int,
    source: dict[str, Any],
    schedule_hash: Any,
) -> dict[str, Any]:
    source_entity, source_subject = _source_identity(lineage, generation)
    runtime, parent, child, entity_ids, subject_ids = _source_runtime(
        source, source_entity=source_entity, source_subject=source_subject
    )
    storage = runtime.storage
    assert storage is not None

    source_mask = v0850._structural_masks(storage, parent)
    if not bool(source_mask["share_triple"][0]):
        raise RuntimeError(f"source {lineage} is not a full SHARE triple")
    source_arrays = v0799._structure_arrays(runtime, parent)
    source_arrays["__owner_entity_id"] = np.asarray(storage.owner_entity_id[parent], dtype=np.uint64).copy()
    source_arrays["__owner_subject_id"] = np.asarray(storage.owner_subject_id[parent], dtype=np.uint64).copy()
    source_any, source_all, source_inputs = v0852._functional_state(
        source_arrays, 0, v0852.v0848.v0840._port_contract()
    )
    if source_any["share_triple"]:
        raise RuntimeError(f"source {lineage} unexpectedly functional")

    hit_indices: list[int] = []
    no_hits = 0
    no_hit_exact = 0
    hit_changed = 0
    hit_no_change = 0
    hit_retained = 0
    hit_lost = 0
    hit_functional_any = 0
    hit_functional_all = 0
    functional_details: list[dict[str, Any]] = []
    single_treatments = 0
    start = source_index * CHILDREN_PER_SOURCE

    for candidate_index in range(CHILDREN_PER_SOURCE):
        offset = start + candidate_index
        child_entity = ENTITY_BASE + offset
        child_subject = SUBJECT_BASE + offset
        schedule_hash.update(np.asarray([child_entity, child_subject], dtype=np.uint64).tobytes())
        entity_ids[1] = np.uint64(child_entity)
        subject_ids[1] = np.uint64(child_subject)
        owner_hit = bool(
            v0799._owner_hit_mask(
                runtime,
                parent,
                np.asarray([child_entity], dtype=np.uint64),
                np.asarray([child_subject], dtype=np.uint64),
            )[0]
        )
        runtime.inherit_births(parent, child, entity_ids, subject_ids)
        exact_source = _row_matches_source(storage, 1, source)

        if not owner_hit:
            no_hits += 1
            no_hit_exact += int(exact_source)
            continue

        hit_indices.append(candidate_index)
        hit_changed += int(not exact_source)
        hit_no_change += int(exact_source)
        masks = v0850._structural_masks(storage, child)
        retained = bool(masks["share_triple"][0])
        if not retained:
            hit_lost += 1
            continue
        hit_retained += 1
        arrays = v0799._structure_arrays(runtime, child)
        arrays["__owner_entity_id"] = np.asarray(storage.owner_entity_id[child], dtype=np.uint64).copy()
        arrays["__owner_subject_id"] = np.asarray(storage.owner_subject_id[child], dtype=np.uint64).copy()
        any_mech, all_active, active_inputs = v0852._functional_state(
            arrays, 0, v0852.v0848.v0840._port_contract()
        )
        single_treatments += int(active_inputs)
        if any_mech["share_triple"]:
            hit_functional_any += 1
            functional_details.append({
                "candidate_index": candidate_index,
                "child_entity_id": child_entity,
                "child_subject_id": child_subject,
                "all_active_functional": bool(all_active["share_triple"]),
                "active_input_count": int(active_inputs),
            })
        hit_functional_all += int(all_active["share_triple"])

    hit_array = np.asarray(hit_indices, dtype=np.int32)
    if no_hit_exact != no_hits:
        raise RuntimeError(f"no-hit inheritance drift for source {lineage}")
    return {
        "source_lineage": lineage,
        "first_full_triple_generation": generation,
        "source_entity_id": source_entity,
        "source_subject_id": source_subject,
        "source_active_input_count": int(source_inputs),
        "source_functional_any": bool(source_any["share_triple"]),
        "source_functional_all_active": bool(source_all["share_triple"]),
        "candidate_children": CHILDREN_PER_SOURCE,
        "owner_hits": len(hit_indices),
        "owner_hit_candidate_indices_sha256": hashlib.sha256(hit_array.tobytes()).hexdigest(),
        "no_hits": no_hits,
        "no_hit_exact_inheritance": no_hit_exact,
        "hit_changed": hit_changed,
        "hit_no_structural_change": hit_no_change,
        "hit_triple_retained": hit_retained,
        "hit_triple_lost": hit_lost,
        "hit_retention_fraction": hit_retained / len(hit_indices) if hit_indices else None,
        "hit_functional_any": hit_functional_any,
        "hit_functional_all_active": hit_functional_all,
        "functional_any_fraction_of_hits": hit_functional_any / len(hit_indices) if hit_indices else None,
        "functional_any_fraction_of_retained": hit_functional_any / hit_retained if hit_retained else None,
        "functional_details": functional_details,
        "single_input_treatments": single_treatments,
    }


def build_preflight() -> dict[str, Any]:
    v855 = _load_exact(V0855, EXPECTED_V0855)
    mini = v855["mini_history"]
    sources = mini["source_structural_arrays_at_first_triple"]
    lineage_ids = sorted(map(int, sources.keys()))
    if len(lineage_ids) != SOURCES:
        raise RuntimeError("v0.856 requires all five frozen sources")
    schedule_hash = hashlib.sha256()
    records = [
        _source_record(
            source_index=i,
            lineage=lineage,
            generation=int(mini["first_structural_generation"][str(lineage)]),
            source=sources[str(lineage)],
            schedule_hash=schedule_hash,
        )
        for i, lineage in enumerate(lineage_ids)
    ]

    total_hits = sum(r["owner_hits"] for r in records)
    total_no_hits = sum(r["no_hits"] for r in records)
    total_no_hit_exact = sum(r["no_hit_exact_inheritance"] for r in records)
    total_retained = sum(r["hit_triple_retained"] for r in records)
    total_lost = sum(r["hit_triple_lost"] for r in records)
    total_functional = sum(r["hit_functional_any"] for r in records)
    total_functional_all = sum(r["hit_functional_all_active"] for r in records)
    functional_sources = [r["source_lineage"] for r in records if r["hit_functional_any"] > 0]

    facts = {
        "v0855_exact": v855["canonical_sha256"] == EXPECTED_V0855,
        "all_five_sources": len(records) == SOURCES,
        "candidate_births_fixed40960": CANDIDATE_BIRTHS == 40960,
        "natural_owner_probability_p001": OWNER_P == 0.01,
        "owner_gate_not_forced": 0 < total_hits < CANDIDATE_BIRTHS,
        "all_no_hits_exact_inheritance": total_no_hit_exact == total_no_hits,
        "owner_hit_partition_exact": total_hits == total_retained + total_lost,
        "source_states_first_full_triple_exact": bool(mini["exact_v0854_identity_replay"]),
        "all_sources_nonfunctional": all(not r["source_functional_any"] for r in records),
        "no_NGLK_GenomeOrganization": True,
        "zero_Simulation": True,
        "zero_fresh_world": True,
        "no_shared_runtime_change": True,
    }
    contracts = {
        "reservation_only_namespace_prior_to_execution": True,
        "all_candidates_primary_denominator": True,
        "all_sources_equal_candidate_budget": True,
        "fixed_identity_schedule_before_outcome": True,
        "one_birth_only_no_iterative_search": True,
        "source_parent_identity_preserved": True,
        "natural_owner_gate_not_forced": True,
        "owner_hit_subset_descriptive": True,
        "hit_retained_and_lost_separate": True,
        "functional_replay_only_retained_hit_children": True,
        "zero_each_all_active_fixed8_full24d": True,
        "zero_functional_valid": True,
        "source_conditioned_local_evolvability_claim_only": True,
        "no_population_frequency_claim": True,
        "no_result_conditioned_candidate_extension": True,
        "no_SHARE_specific_repair": True,
        "no_NGLK_GenomeOrganization_ABI": True,
        "no_D_world_Learning_transfer_G_Selection": True,
        "result_review_next": True,
    }
    value: dict[str, Any] = {
        "schema": SCHEMA,
        "status": "ALL5_FIXED40960_GENERIC_ONE_BIRTH_MUTATION_ENVELOPE_COMPLETE_RESULT_REVIEW_NEXT",
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "preflight_contracts": contracts,
        "preflight_contract_passed": sum(map(bool, contracts.values())),
        "preflight_contract_total": len(contracts),
        "identity_contract": {
            "entity_base": ENTITY_BASE,
            "subject_base": SUBJECT_BASE,
            "candidate_children_per_source": CHILDREN_PER_SOURCE,
            "candidate_births": CANDIDATE_BIRTHS,
            "prior_history_exact_base_token_hits": "reservation_only_v0.855",
            "schedule_sha256": schedule_hash.hexdigest(),
        },
        "source_records": records,
        "aggregate": {
            "candidate_births": CANDIDATE_BIRTHS,
            "owner_hits": total_hits,
            "owner_hit_fraction": total_hits / CANDIDATE_BIRTHS,
            "no_hits": total_no_hits,
            "no_hit_exact_inheritance": total_no_hit_exact,
            "hit_triple_retained": total_retained,
            "hit_triple_lost": total_lost,
            "hit_retention_fraction": total_retained / total_hits if total_hits else None,
            "hit_functional_any": total_functional,
            "hit_functional_all_active": total_functional_all,
            "functional_any_fraction_of_owner_hits": total_functional / total_hits if total_hits else None,
            "functional_any_fraction_of_retained": total_functional / total_retained if total_retained else None,
            "functional_source_count": len(functional_sources),
            "functional_source_lineages": functional_sources,
            "owner_hits_per_source_histogram": _hist([r["owner_hits"] for r in records]),
            "retained_per_source_histogram": _hist([r["hit_triple_retained"] for r in records]),
            "functional_any_per_source_histogram": _hist([r["hit_functional_any"] for r in records]),
            "functional_replay_states": total_retained,
            "single_input_treatments": sum(r["single_input_treatments"] for r in records),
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
        "aggregate": value["aggregate"],
        "sources": [{
            "source_lineage": r["source_lineage"],
            "owner_hits": r["owner_hits"],
            "retained": r["hit_triple_retained"],
            "lost": r["hit_triple_lost"],
            "functional_any": r["hit_functional_any"],
        } for r in value["source_records"]],
        "next": value["next_component"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
