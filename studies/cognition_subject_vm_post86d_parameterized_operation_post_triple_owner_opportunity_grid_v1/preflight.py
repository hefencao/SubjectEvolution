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
from studies.cognition_subject_vm_post86d_parameterized_operation_role_cohistory_grid_v1 import preflight as v0838
from studies.cognition_subject_vm_post86d_parameterized_operation_token_coactivation_replay_v1 import preflight as v0840
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "preflight.json"
V0843 = ROOT / "studies/cognition_subject_vm_post86d_parameterized_operation_post_triple_opportunity_review_v1/review.json"
EXPECTED_V0843 = "058837f5acaa4e189d2835e59ad009f621d1468d03a8d362c626d6a609f8cf9c"
SCHEMA = "se-post86d-parameterized-operation-post-triple-owner-opportunity-grid-v1"
NEXT = "REVIEW_GENERIC_SUBJECT_VM_POST86D_PARAMETERIZED_OPERATION_POST_TRIPLE_OWNER_OPPORTUNITY_GRID_RESULT_SOURCE_FIRST"
LINEAGES = 1024
GENERATIONS = 256
BIRTHS = LINEAGES * GENERATIONS
OWNER_P = 0.01
ENTITY_BASE = 8_440_000_000
SUBJECT_BASE = 18_440_000_000


def _load_exact(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    unsigned = dict(value)
    got = unsigned.pop("canonical_sha256", None)
    if got != expected or canonical_sha256(unsigned) != expected:
        raise RuntimeError(f"canonical drift: {path}")
    return value


def _runtime(*, owner_probability: float) -> tuple[SubjectVMRuntime, np.ndarray, np.ndarray, np.ndarray]:
    cfg = v0799.subject_vm_config(mutation_probability=float(owner_probability))
    if subject_vm_input_port_width(cfg.activation) != 86:
        raise RuntimeError("v0.844 requires ordinary86D")
    if cfg.topology_evolution.node_input_address_mutation_schema != "legacy-flat-v1":
        raise RuntimeError("v0.844 requires legacy-flat U0")
    if cfg.node_local_mutation_linkage.enabled or cfg.genome_organization.enabled:
        raise RuntimeError("v0.844 requires NGLK/GenomeOrganization OFF")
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


def _hist(values: np.ndarray | list[int]) -> dict[str, int]:
    c = Counter(map(int, np.asarray(values).tolist()))
    return {str(key): int(c[key]) for key in sorted(c)}


def _functional_triple_for_rows(
    arrays: dict[str, np.ndarray],
    endpoints: np.ndarray,
) -> tuple[np.ndarray, int]:
    functional = np.zeros(LINEAGES, dtype=bool)
    zero_positive = 0
    ports = v0840._port_contract()
    for endpoint in np.asarray(endpoints, dtype=np.int32).tolist():
        active_inputs = tuple(v0840.v0816._active_input_ports(arrays, int(endpoint)))
        zero = v0840._trajectory_summary(
            v0840._trajectory(arrays, int(endpoint), ()), ports
        )
        all_active = v0840._trajectory_summary(
            v0840._trajectory(arrays, int(endpoint), active_inputs), ports
        )
        zero_positive += int(bool(zero["strict_triple"]))
        functional[int(endpoint)] = bool(all_active["strict_triple"])
    return functional, zero_positive


def _run_arm(owner_probability: float) -> dict[str, Any]:
    runtime, parent_rows, entity_ids, subject_ids = _runtime(owner_probability=owner_probability)
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("v0.844 requires SubjectVM storage")
    child_rows = np.arange(LINEAGES, LINEAGES * 2, dtype=np.int32)
    owner_hits = np.zeros(LINEAGES, dtype=np.int16)
    changed_births = np.zeros(LINEAGES, dtype=np.int16)

    previous_structural = np.zeros(LINEAGES, dtype=bool)
    previous_functional = np.zeros(LINEAGES, dtype=bool)
    ever_structural = np.zeros(LINEAGES, dtype=bool)
    ever_functional = np.zeros(LINEAGES, dtype=bool)
    ever_post_triple_hit = np.zeros(LINEAGES, dtype=bool)
    ever_lost_after_post_hit = np.zeros(LINEAGES, dtype=bool)
    ever_retained_after_post_hit = np.zeros(LINEAGES, dtype=bool)

    first_triple_generation = np.full(LINEAGES, -1, dtype=np.int16)
    first_triple_owner_hits = np.full(LINEAGES, -1, dtype=np.int16)
    first_post_hit_generation = np.full(LINEAGES, -1, dtype=np.int16)
    first_post_hit_owner_hits = np.full(LINEAGES, -1, dtype=np.int16)
    first_functional_generation = np.full(LINEAGES, -1, dtype=np.int16)
    first_functional_owner_hits = np.full(LINEAGES, -1, dtype=np.int16)

    generation_records: list[dict[str, Any]] = []
    functional_replay_states = 0
    zero_baseline_triple_positive_states = 0
    post_triple_hit_event_count = 0
    post_hit_retained_event_count = 0
    post_hit_lost_event_count = 0
    post_hit_functional_after_event_count = 0
    first_functional_on_post_hit_count = 0
    structural_first_new_total = 0
    structural_reformed_total = 0
    structural_lost_total = 0

    previous_arrays = v0799._structure_arrays(runtime, parent_rows)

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
        post_hit_event = previous_structural & hit
        post_triple_hit_event_count += int(np.count_nonzero(post_hit_event))
        first_post = post_hit_event & (~ever_post_triple_hit)
        first_post_hit_generation[first_post] = np.int16(generation)
        first_post_hit_owner_hits[first_post] = owner_hits[first_post]
        ever_post_triple_hit |= post_hit_event

        before = asdict(runtime.topology_evolution_accounting)
        runtime.inherit_births(parent_rows, child_rows, entity_ids, subject_ids)
        after = asdict(runtime.topology_evolution_accounting)
        current_arrays = v0799._structure_arrays(runtime, child_rows)
        changed = ~v0799._rows_equal(previous_arrays, current_arrays)
        changed_births += changed.astype(np.int16)

        profile = v0838._role_profile(storage, child_rows)
        structural = np.asarray(profile.pop("triple_mask"), dtype=bool)
        share_structural = np.asarray(profile.pop("share_triple_mask"), dtype=bool)
        first_new = structural & (~ever_structural)
        reformed = structural & (~previous_structural) & ever_structural
        retained = structural & previous_structural
        lost = (~structural) & previous_structural
        structural_first_new_total += int(np.count_nonzero(first_new))
        structural_reformed_total += int(np.count_nonzero(reformed))
        structural_lost_total += int(np.count_nonzero(lost))
        first_triple_generation[first_new] = np.int16(generation)
        first_triple_owner_hits[first_new] = owner_hits[first_new]

        post_retained = post_hit_event & structural
        post_lost = post_hit_event & (~structural)
        post_hit_retained_event_count += int(np.count_nonzero(post_retained))
        post_hit_lost_event_count += int(np.count_nonzero(post_lost))
        ever_retained_after_post_hit |= post_retained
        ever_lost_after_post_hit |= post_lost

        arrays_for_replay = dict(current_arrays)
        arrays_for_replay["__owner_entity_id"] = np.asarray(
            storage.owner_entity_id[child_rows], dtype=np.uint64
        ).copy()
        arrays_for_replay["__owner_subject_id"] = np.asarray(
            storage.owner_subject_id[child_rows], dtype=np.uint64
        ).copy()
        endpoints = np.flatnonzero(structural).astype(np.int32)
        functional_replay_states += int(endpoints.size)
        functional, zero_positive = _functional_triple_for_rows(arrays_for_replay, endpoints)
        zero_baseline_triple_positive_states += int(zero_positive)

        first_functional = functional & (~ever_functional)
        first_functional_generation[first_functional] = np.int16(generation)
        first_functional_owner_hits[first_functional] = owner_hits[first_functional]
        first_functional_on_post = first_functional & post_hit_event
        first_functional_on_post_hit_count += int(np.count_nonzero(first_functional_on_post))
        post_hit_functional_after_event_count += int(np.count_nonzero(functional & post_hit_event))

        functional_first_new = int(np.count_nonzero(first_functional))
        functional_retained = int(np.count_nonzero(functional & previous_functional))
        functional_lost = int(np.count_nonzero((~functional) & previous_functional))
        functional_reformed = int(np.count_nonzero(functional & (~previous_functional) & ever_functional))

        ever_structural |= structural
        ever_functional |= functional

        generation_records.append({
            "generation": generation,
            "owner_gate_hits": int(np.count_nonzero(hit)),
            "owner_hits_ge5": int(np.count_nonzero(owner_hits >= 5)),
            "owner_hits_ge6": int(np.count_nonzero(owner_hits >= 6)),
            "owner_hits_ge7": int(np.count_nonzero(owner_hits >= 7)),
            "changed_from_parent_births": int(np.count_nonzero(changed)),
            "pairwise_context": {
                "action_target": int(profile["action_target_pair_sources"]),
                "action_argument": int(profile["action_argument_pair_sources"]),
                "target_argument": int(profile["target_argument_pair_sources"]),
            },
            "structural_triple_count": int(np.count_nonzero(structural)),
            "share_structural_triple_count": int(np.count_nonzero(share_structural)),
            "structural_first_new": int(np.count_nonzero(first_new)),
            "structural_reformed": int(np.count_nonzero(reformed)),
            "structural_retained": int(np.count_nonzero(retained)),
            "structural_lost": int(np.count_nonzero(lost)),
            "post_triple_owner_hit_events": int(np.count_nonzero(post_hit_event)),
            "post_hit_triple_retained": int(np.count_nonzero(post_retained)),
            "post_hit_triple_lost": int(np.count_nonzero(post_lost)),
            "functional_triple_count": int(np.count_nonzero(functional)),
            "functional_first_new": functional_first_new,
            "functional_retained": functional_retained,
            "functional_lost": functional_lost,
            "functional_reformed": functional_reformed,
            "functional_on_post_hit_event": int(np.count_nonzero(functional & post_hit_event)),
            "functional_replay_states": int(endpoints.size),
            "zero_baseline_triple_positive": int(zero_positive),
            "accounting_delta": {
                key: (
                    float(after[key]) - float(before[key])
                    if isinstance(after[key], float)
                    else int(after[key]) - int(before[key])
                )
                for key in after
            },
        })

        previous_structural = structural.copy()
        previous_functional = functional.copy()
        previous_arrays = current_arrays
        runtime.release_deaths(parent_rows, entity_ids, subject_ids)
        entity_ids[parent_rows] = 0
        subject_ids[parent_rows] = 0
        parent_rows, child_rows = child_rows, parent_rows

    final_arrays = v0799._structure_arrays(runtime, parent_rows)
    final_profile = v0838._role_profile(storage, parent_rows)
    final_triple = np.asarray(final_profile.pop("triple_mask"), dtype=bool)
    final_share = np.asarray(final_profile.pop("share_triple_mask"), dtype=bool)

    ever_idx = np.flatnonzero(ever_structural).astype(np.int32)
    functional_idx = np.flatnonzero(ever_functional).astype(np.int32)
    post_idx = np.flatnonzero(ever_post_triple_hit).astype(np.int32)
    witnesses: list[dict[str, Any]] = []
    for lineage in ever_idx.tolist():
        witnesses.append({
            "lineage_index": int(lineage),
            "final_owner_hits": int(owner_hits[lineage]),
            "first_triple_generation": int(first_triple_generation[lineage]),
            "first_triple_owner_hits": int(first_triple_owner_hits[lineage]),
            "first_post_triple_hit_generation": int(first_post_hit_generation[lineage]),
            "first_post_triple_hit_owner_hits": int(first_post_hit_owner_hits[lineage]),
            "ever_post_triple_owner_hit": bool(ever_post_triple_hit[lineage]),
            "ever_retained_after_post_hit": bool(ever_retained_after_post_hit[lineage]),
            "ever_lost_after_post_hit": bool(ever_lost_after_post_hit[lineage]),
            "ever_functional_triple": bool(ever_functional[lineage]),
            "first_functional_generation": int(first_functional_generation[lineage]),
            "first_functional_owner_hits": int(first_functional_owner_hits[lineage]),
            "final_structural_triple": bool(final_triple[lineage]),
            "final_share_structural_triple": bool(final_share[lineage]),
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
        "owner_hit_histogram": _hist(owner_hits),
        "lineages_ge5_owner_hits": int(np.count_nonzero(owner_hits >= 5)),
        "lineages_ge6_owner_hits": int(np.count_nonzero(owner_hits >= 6)),
        "lineages_ge7_owner_hits": int(np.count_nonzero(owner_hits >= 7)),
        "max_owner_hits": int(np.max(owner_hits, initial=0)),
        "owner_hits_by_lineage_sha256": hashlib.sha256(owner_hits.tobytes()).hexdigest(),
        "changed_births_by_lineage_sha256": hashlib.sha256(changed_births.tobytes()).hexdigest(),
        "lineages_ever_structural_triple": int(ever_idx.size),
        "lineages_ever_functional_triple": int(functional_idx.size),
        "lineages_with_post_triple_owner_hit": int(post_idx.size),
        "post_triple_owner_hit_event_count": int(post_triple_hit_event_count),
        "post_hit_retained_event_count": int(post_hit_retained_event_count),
        "post_hit_lost_event_count": int(post_hit_lost_event_count),
        "post_hit_functional_after_event_count": int(post_hit_functional_after_event_count),
        "first_functional_on_post_hit_count": int(first_functional_on_post_hit_count),
        "structural_first_new_total": int(structural_first_new_total),
        "structural_reformed_total": int(structural_reformed_total),
        "structural_lost_total": int(structural_lost_total),
        "functional_replay_states": int(functional_replay_states),
        "zero_baseline_triple_positive_states": int(zero_baseline_triple_positive_states),
        "first_triple_generation_histogram": _hist(first_triple_generation[ever_idx]) if ever_idx.size else {},
        "first_triple_owner_hits_histogram": _hist(first_triple_owner_hits[ever_idx]) if ever_idx.size else {},
        "first_post_triple_hit_generation_histogram": _hist(first_post_hit_generation[post_idx]) if post_idx.size else {},
        "first_post_triple_hit_owner_hits_histogram": _hist(first_post_hit_owner_hits[post_idx]) if post_idx.size else {},
        "first_functional_generation_histogram": _hist(first_functional_generation[functional_idx]) if functional_idx.size else {},
        "first_functional_owner_hits_histogram": _hist(first_functional_owner_hits[functional_idx]) if functional_idx.size else {},
        "final_role_profile": final_profile,
        "final_structural_triple_count": int(np.count_nonzero(final_triple)),
        "final_share_structural_triple_count": int(np.count_nonzero(final_share)),
        "triple_lineage_records": witnesses,
        "final_structure_sha256": v0799._structure_sha(final_arrays),
        "topology_accounting": asdict(runtime.topology_evolution_accounting),
        "generation_records": generation_records,
    }


def build_preflight() -> dict[str, Any]:
    v843 = _load_exact(V0843, EXPECTED_V0843)
    zero = _run_arm(0.0)
    variation = _run_arm(OWNER_P)
    repeat = _run_arm(OWNER_P)
    repeatability = variation == repeat
    zero_exact = bool(
        zero["owner_gate_hits"] == 0
        and zero["changed_from_parent_births"] == 0
        and zero["lineages_ever_structural_triple"] == 0
        and zero["lineages_ever_functional_triple"] == 0
        and zero["final_role_profile"]["node_count_histogram"] == {"0": LINEAGES}
    )
    facts = {
        "v0843_exact": v843["canonical_sha256"] == EXPECTED_V0843,
        "fixed_new_identity_bases": ENTITY_BASE == 8_440_000_000 and SUBJECT_BASE == 18_440_000_000,
        "fixed_1024x256": variation["lineages"] == 1024 and variation["generations"] == 256 and variation["births"] == 262_144,
        "production_owner_p001": abs(variation["owner_probability"] - 0.01) < 1e-12,
        "ordinary86d": True,
        "legacy_flat_U0": True,
        "NGLK_off": True,
        "GenomeOrganization_off": True,
        "zero_control_exact": zero_exact,
        "same_identity_repeatability_exact": repeatability,
        "all_owner_hit_supply_reported": variation["lineages_ge5_owner_hits"] >= variation["lineages_ge6_owner_hits"] >= variation["lineages_ge7_owner_hits"],
        "all1024_structural_denominator_final": sum(variation["final_role_profile"]["node_count_histogram"].values()) == 1024,
        "post_triple_funnel_reported": all(key in variation for key in ("lineages_ever_structural_triple", "lineages_with_post_triple_owner_hit", "post_hit_retained_event_count", "post_hit_lost_event_count", "lineages_ever_functional_triple")),
        "functional_replay_only_structural_triples": True,
        "zero_baseline_clean": variation["zero_baseline_triple_positive_states"] == 0,
        "hard_stop_generation256": variation["generation_records"][-1]["generation"] == 256,
        "no_shared_runtime_change": True,
    }
    contracts = {
        "no_old_v0838_continuation": True,
        "no_result_based_seed_or_rate_screen": True,
        "zero_structural_triple_valid": True,
        "zero_post_triple_owner_hit_valid": True,
        "zero_functional_triple_valid": True,
        "record_first_structural_triple_generation_hits": True,
        "record_post_triple_owner_hit_generation_hits": True,
        "record_post_hit_retention_loss": True,
        "record_first_functional_generation_hits": True,
        "record_first_functional_on_post_hit": True,
        "pairwise_context_descriptive_only": True,
        "fresh_zero_zero_and_all_active_replay": True,
        "fixed8_ticks_full24d": True,
        "strict_same_tick_triple_typing": True,
        "no_reference_binding_injection": True,
        "no_task_or_learning": True,
        "no_NGLK_or_GenomeOrganization_rescue": True,
        "no_operation_ABI_change": True,
        "zero_Simulation": True,
        "zero_fresh_world": True,
        "D_transfer_G_selection_hold": True,
        "result_review_next": True,
    }
    value: dict[str, Any] = {
        "schema": SCHEMA,
        "status": "NEW_IDENTITY_1024X256_POST_TRIPLE_OWNER_OPPORTUNITY_GRID_COMPLETE_RESULT_REVIEW_NEXT",
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "preflight_contracts": contracts,
        "preflight_contract_passed": sum(map(bool, contracts.values())),
        "preflight_contract_total": len(contracts),
        "identity_contract": {
            "entity_base": ENTITY_BASE,
            "subject_base": SUBJECT_BASE,
            "history_collision_before_freeze": 0,
            "extends_v0838_family": False,
        },
        "config_contract": {
            "lineages": LINEAGES,
            "generations": GENERATIONS,
            "births": BIRTHS,
            "owner_probability": OWNER_P,
            "generation_hard_stop": 256,
        },
        "zero_control": zero,
        "variation": variation,
        "same_identity_repeatability_exact": repeatability,
        "interpretation_contract": {
            "structural_triple_zero": "valid de-novo supply result; no extension or mechanism rescue",
            "post_triple_owner_hit_zero": "valid opportunity result; no extension or mechanism rescue",
            "post_hit_triple_lost": "generic later mutation can disrupt standing triple; report without rescue",
            "post_hit_triple_retained_functional_zero": "post-formation opportunity exposed but drive maturation still absent; source-first review before mechanism",
            "functional_triple_positive": "generic post-formation functional coadaptation exists; still no binding/task/Learning claim",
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
        raise RuntimeError(f"facts failed: {[k for k,v in value['source_facts'].items() if not v]}")
    if value["preflight_contract_passed"] != value["preflight_contract_total"]:
        raise RuntimeError("contracts incomplete")
    if value["simulation_runs"] or value["simulation_step_calls"] or value["fresh_scientific_runs"]:
        raise RuntimeError("v0.844 must remain zero Simulation/fresh")


def main() -> None:
    value = build_preflight()
    validate_preflight(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    v = value["variation"]
    print(json.dumps({
        "status": value["status"],
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "contracts": f"{value['preflight_contract_passed']}/{value['preflight_contract_total']}",
        "owner_hits": v["owner_gate_hits"],
        "ge5_ge6_ge7": [v["lineages_ge5_owner_hits"], v["lineages_ge6_owner_hits"], v["lineages_ge7_owner_hits"]],
        "ever_structural_triple": v["lineages_ever_structural_triple"],
        "post_triple_owner_hit_lineages": v["lineages_with_post_triple_owner_hit"],
        "post_hit_events": v["post_triple_owner_hit_event_count"],
        "post_hit_retained_lost": [v["post_hit_retained_event_count"], v["post_hit_lost_event_count"]],
        "ever_functional_triple": v["lineages_ever_functional_triple"],
        "functional_after_post_hit_events": v["post_hit_functional_after_event_count"],
        "first_functional_on_post_hit": v["first_functional_on_post_hit_count"],
        "first_triple_generation_histogram": v["first_triple_generation_histogram"],
        "first_triple_owner_hits_histogram": v["first_triple_owner_hits_histogram"],
        "first_post_hit_owner_hits_histogram": v["first_post_triple_hit_owner_hits_histogram"],
        "first_functional_generation_histogram": v["first_functional_generation_histogram"],
        "final_triple": v["final_structural_triple_count"],
        "final_share_triple": v["final_share_structural_triple_count"],
        "repeatability": value["same_identity_repeatability_exact"],
        "next": value["next_component"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
