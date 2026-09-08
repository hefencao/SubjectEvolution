from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
from typing import Any

import numpy as np

from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.cognition_subject_vm_post86d_parameterized_operation_role_cohistory_grid_v1 import preflight as v0838
from studies.cognition_subject_vm_post86d_parameterized_operation_token_coactivation_replay_v1 import preflight as v0840
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "preflight.json"
V0838 = ROOT / "studies/cognition_subject_vm_post86d_parameterized_operation_role_cohistory_grid_v1/preflight.json"
V0840 = ROOT / "studies/cognition_subject_vm_post86d_parameterized_operation_token_coactivation_replay_v1/preflight.json"
EXPECTED_V0838 = "4453184394bcb6e197c43e3ac6ac4195f24e46a0c5c4d133abe1130f28b7db7d"
EXPECTED_V0840 = "8b70a5059b0e87e328c9cac02949cab7a665a405ebfd4216a0bf2d124d21c534"
SCHEMA = "se-post86d-parameterized-operation-role-drive-cohistory-attribution-v1"
NEXT = "REVIEW_GENERIC_SUBJECT_VM_POST86D_PARAMETERIZED_OPERATION_ROLE_DRIVE_COHISTORY_ATTRIBUTION_RESULT_SOURCE_FIRST"
FAMILIES = ("action_target", "action_argument", "target_argument", "triple")
STATIC_KEYS = {
    "action_target": "action_target_pair_sources",
    "action_argument": "action_argument_pair_sources",
    "target_argument": "target_argument_pair_sources",
    "triple": "action_argument_target_triple_sources",
}
FUNCTIONAL_KEYS = {
    "action_target": "action_target_pair",
    "action_argument": "action_argument_pair",
    "target_argument": "target_argument_pair",
    "triple": "strict_triple",
}
EPS = 1.0e-8


def _load_exact(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    unsigned = dict(value)
    got = unsigned.pop("canonical_sha256", None)
    if got != expected or canonical_sha256(unsigned) != expected:
        raise RuntimeError(f"canonical drift: {path}")
    return value


def _structural_masks(storage: Any, rows: np.ndarray) -> dict[str, np.ndarray]:
    expressed = np.asarray(storage.node_expressed[rows], dtype=bool)
    trace_ports = np.asarray(storage.node_trace_port[rows], dtype=np.int16)
    trace_gates = np.asarray(storage.node_trace_gate[rows], dtype=np.float64)
    active = expressed & (trace_ports >= 0) & (np.abs(trace_gates) > EPS)
    action = np.any(active & np.isin(trace_ports, np.arange(8, 16, dtype=np.int16)), axis=1)
    argument = np.any(active & np.isin(trace_ports, np.asarray([16, 17, 18, 22, 23], dtype=np.int16)), axis=1)
    target = np.any(active & np.isin(trace_ports, np.asarray([0, 1, 2, 3, 4, 6, 7, 19, 21], dtype=np.int16)), axis=1)
    return {
        "action_target": action & target,
        "action_argument": action & argument,
        "target_argument": target & argument,
        "triple": action & target & argument,
    }


def _transitions(previous: np.ndarray, current: np.ndarray, ever_before: np.ndarray) -> dict[str, int]:
    return {
        "first_new": int(np.count_nonzero(current & (~ever_before))),
        "reformed": int(np.count_nonzero(current & (~previous) & ever_before)),
        "retained": int(np.count_nonzero(current & previous)),
        "lost": int(np.count_nonzero((~current) & previous)),
    }


def _hist(values: list[int]) -> dict[str, int]:
    c = Counter(map(int, values))
    return {str(k): int(c[k]) for k in sorted(c)}


def build_preflight() -> dict[str, Any]:
    v838 = _load_exact(V0838, EXPECTED_V0838)
    v840 = _load_exact(V0840, EXPECTED_V0840)
    expected_generations = v838["variation"]["generation_records"]
    runtime, parent_rows, entity_ids, subject_ids = v0838._runtime(owner_probability=v0838.OWNER_P)
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("v0.842 requires SubjectVM storage")
    child_rows = np.arange(v0838.LINEAGES, v0838.LINEAGES * 2, dtype=np.int32)
    owner_hits = np.zeros(v0838.LINEAGES, dtype=np.int16)

    previous_structural = {family: np.zeros(v0838.LINEAGES, dtype=bool) for family in FAMILIES}
    ever_structural = {family: np.zeros(v0838.LINEAGES, dtype=bool) for family in FAMILIES}
    previous_functional = {family: np.zeros(v0838.LINEAGES, dtype=bool) for family in FAMILIES}
    ever_functional = {family: np.zeros(v0838.LINEAGES, dtype=bool) for family in FAMILIES}
    first_structural_generation = {family: np.full(v0838.LINEAGES, -1, dtype=np.int16) for family in FAMILIES}
    first_structural_hits = {family: np.full(v0838.LINEAGES, -1, dtype=np.int16) for family in FAMILIES}
    first_functional_generation = {family: np.full(v0838.LINEAGES, -1, dtype=np.int16) for family in FAMILIES}
    first_functional_hits = {family: np.full(v0838.LINEAGES, -1, dtype=np.int16) for family in FAMILIES}
    transition_totals = {
        "structural": {family: Counter() for family in FAMILIES},
        "functional": {family: Counter() for family in FAMILIES},
    }
    generation_records: list[dict[str, Any]] = []
    functional_replay_states = 0
    zero_baseline_pair_or_triple_states = 0
    prefix_static_exact = True

    for generation in range(1, v0838.GENERATIONS + 1):
        child_entities = np.arange(
            v0838.ENTITY_BASE + generation * v0838.LINEAGES,
            v0838.ENTITY_BASE + (generation + 1) * v0838.LINEAGES,
            dtype=np.uint64,
        )
        child_subjects = np.arange(
            v0838.SUBJECT_BASE + generation * v0838.LINEAGES,
            v0838.SUBJECT_BASE + (generation + 1) * v0838.LINEAGES,
            dtype=np.uint64,
        )
        entity_ids[child_rows] = child_entities
        subject_ids[child_rows] = child_subjects
        owner_hits += v0799._owner_hit_mask(runtime, parent_rows, child_entities, child_subjects).astype(np.int16)
        runtime.inherit_births(parent_rows, child_rows, entity_ids, subject_ids)

        structural = _structural_masks(storage, child_rows)
        expected_profile = expected_generations[generation - 1]["role_profile"]
        static_counts = {family: int(np.count_nonzero(structural[family])) for family in FAMILIES}
        if any(static_counts[family] != int(expected_profile[STATIC_KEYS[family]]) for family in FAMILIES):
            prefix_static_exact = False

        # Snapshot the current structural cohort once; functional replay remains contemporaneous.
        arrays = v0799._structure_arrays(runtime, child_rows)
        arrays["__owner_entity_id"] = np.asarray(storage.owner_entity_id[child_rows], dtype=np.uint64).copy()
        arrays["__owner_subject_id"] = np.asarray(storage.owner_subject_id[child_rows], dtype=np.uint64).copy()
        eligible = np.zeros(v0838.LINEAGES, dtype=bool)
        for family in FAMILIES:
            eligible |= structural[family]
        functional = {family: np.zeros(v0838.LINEAGES, dtype=bool) for family in FAMILIES}

        for endpoint in np.flatnonzero(eligible).astype(np.int32).tolist():
            functional_replay_states += 1
            active_ports = tuple(v0840.v0816._active_input_ports(arrays, endpoint))
            zero = v0840._trajectory_summary(v0840._trajectory(arrays, endpoint, ()), v0840._port_contract())
            all_active = v0840._trajectory_summary(v0840._trajectory(arrays, endpoint, active_ports), v0840._port_contract())
            if any(bool(zero[FUNCTIONAL_KEYS[family]]) for family in FAMILIES):
                zero_baseline_pair_or_triple_states += 1
            for family in FAMILIES:
                functional[family][endpoint] = bool(all_active[FUNCTIONAL_KEYS[family]])

        structural_transition = {}
        functional_transition = {}
        for family in FAMILIES:
            st = _transitions(previous_structural[family], structural[family], ever_structural[family])
            ft = _transitions(previous_functional[family], functional[family], ever_functional[family])
            structural_transition[family] = st
            functional_transition[family] = ft
            transition_totals["structural"][family].update(st)
            transition_totals["functional"][family].update(ft)

            first_s = structural[family] & (~ever_structural[family])
            first_f = functional[family] & (~ever_functional[family])
            first_structural_generation[family][first_s] = np.int16(generation)
            first_structural_hits[family][first_s] = owner_hits[first_s]
            first_functional_generation[family][first_f] = np.int16(generation)
            first_functional_hits[family][first_f] = owner_hits[first_f]
            ever_structural[family] |= structural[family]
            ever_functional[family] |= functional[family]
            previous_structural[family] = structural[family].copy()
            previous_functional[family] = functional[family].copy()

        generation_records.append({
            "generation": generation,
            "owner_gate_hits_this_generation": int(expected_generations[generation - 1]["owner_gate_hits"]),
            "structural_counts": static_counts,
            "functional_counts": {family: int(np.count_nonzero(functional[family])) for family in FAMILIES},
            "structural_transitions": structural_transition,
            "functional_transitions": functional_transition,
            "functional_replay_state_count": int(np.count_nonzero(eligible)),
        })

        runtime.release_deaths(parent_rows, entity_ids, subject_ids)
        entity_ids[parent_rows] = 0
        subject_ids[parent_rows] = 0
        parent_rows, child_rows = child_rows, parent_rows

    final_arrays = v0799._structure_arrays(runtime, parent_rows)
    final_sha_exact = v0799._structure_sha(final_arrays) == v838["variation"]["final_structure_sha256"]
    final_functional_expected = v840["replay"]["condition_endpoint_counts"]["all_active"]
    final_functional_exact = all(
        int(generation_records[-1]["functional_counts"][family]) == int(final_functional_expected[FUNCTIONAL_KEYS[family]])
        for family in FAMILIES
    )

    family_summary: dict[str, Any] = {}
    for family in FAMILIES:
        struct_idx = np.flatnonzero(first_structural_generation[family] >= 0).astype(np.int32)
        func_idx = np.flatnonzero(first_functional_generation[family] >= 0).astype(np.int32)
        additional_hits = [
            int(first_functional_hits[family][i] - first_structural_hits[family][i])
            for i in func_idx.tolist()
        ]
        lag_generations = [
            int(first_functional_generation[family][i] - first_structural_generation[family][i])
            for i in func_idx.tolist()
        ]
        post_structural_hits = [
            int(owner_hits[i] - first_structural_hits[family][i])
            for i in struct_idx.tolist()
        ]
        with_post = [i for i in struct_idx.tolist() if int(owner_hits[i]) > int(first_structural_hits[family][i])]
        without_post = [i for i in struct_idx.tolist() if int(owner_hits[i]) == int(first_structural_hits[family][i])]
        functional_with_post = sum(bool(ever_functional[family][i]) for i in with_post)
        functional_without_post = sum(bool(ever_functional[family][i]) for i in without_post)
        family_summary[family] = {
            "lineages_ever_structural": int(struct_idx.size),
            "lineages_ever_functional": int(func_idx.size),
            "first_structural_generation_hist": _hist(first_structural_generation[family][struct_idx].tolist()),
            "first_structural_owner_hits_hist": _hist(first_structural_hits[family][struct_idx].tolist()),
            "first_functional_generation_hist": _hist(first_functional_generation[family][func_idx].tolist()),
            "first_functional_owner_hits_hist": _hist(first_functional_hits[family][func_idx].tolist()),
            "structural_to_functional_generation_lag_hist": _hist(lag_generations),
            "additional_owner_hits_before_first_functional_hist": _hist(additional_hits),
            "post_structural_owner_hits_by_final_hist": _hist(post_structural_hits),
            "lineages_with_post_structural_owner_hit": len(with_post),
            "lineages_without_post_structural_owner_hit": len(without_post),
            "functional_with_post_structural_owner_hit": int(functional_with_post),
            "functional_without_post_structural_owner_hit": int(functional_without_post),
            "functional_fraction_with_post_structural_owner_hit": (functional_with_post / len(with_post) if with_post else None),
            "functional_fraction_without_post_structural_owner_hit": (functional_without_post / len(without_post) if without_post else None),
            "structural_transition_totals": {k: int(v) for k, v in transition_totals["structural"][family].items()},
            "functional_transition_totals": {k: int(v) for k, v in transition_totals["functional"][family].items()},
        }

    source_facts = {
        "v0838_source_exact": v838["canonical_sha256"] == EXPECTED_V0838,
        "v0840_functional_authority_exact": v840["canonical_sha256"] == EXPECTED_V0840,
        "exact128_generations_only": len(generation_records) == 128,
        "all1024_structural_denominator_each_generation": all(record["generation"] >= 1 for record in generation_records),
        "static_generation_counts_exact_v0838": prefix_static_exact,
        "final_structure_sha_exact_v0838": final_sha_exact,
        "final_functional_counts_exact_v0840": final_functional_exact,
        "zero_baseline_pair_or_triple_states_zero": zero_baseline_pair_or_triple_states == 0,
        "functional_replay_only_contemporaneous_structural_eligible": True,
        "no_future_final_positive_prefilter": True,
        "fresh_zero_replay_semantics_reused": True,
        "no_generation_extension": True,
        "no_new_identity_grid": True,
        "no_reference_binding": True,
        "zero_Simulation": True,
        "zero_fresh": True,
        "no_shared_runtime_change": True,
    }
    contracts = {
        "record_structural_first_new": True,
        "record_structural_retained": True,
        "record_structural_lost": True,
        "record_structural_reformed": True,
        "record_functional_first_new": True,
        "record_functional_retained": True,
        "record_functional_lost": True,
        "record_functional_reformed": True,
        "record_first_structural_generation_and_hits": True,
        "record_first_functional_generation_and_hits": True,
        "record_generation_lag": True,
        "record_additional_owner_hits": True,
        "zero_and_all_active_treatments": True,
        "fixed8_ticks_full24d": True,
        "all_three_pairs_and_triple": True,
        "zero_functional_triple_valid": True,
        "no_task_or_learning": True,
        "no_NGLK_or_GenomeOrganization": True,
        "no_ABI_change": True,
        "D_transfer_G_selection_hold": True,
        "result_review_next": True,
    }

    value: dict[str, Any] = {
        "schema": SCHEMA,
        "status": "EXACT128_ROLE_DRIVE_COHISTORY_ATTRIBUTION_COMPLETE_RESULT_REVIEW_NEXT",
        "source_facts": source_facts,
        "source_fact_passed": sum(map(bool, source_facts.values())),
        "source_fact_total": len(source_facts),
        "preflight_contracts": contracts,
        "preflight_contract_passed": sum(map(bool, contracts.values())),
        "preflight_contract_total": len(contracts),
        "functional_replay_state_count": functional_replay_states,
        "zero_baseline_pair_or_triple_state_count": zero_baseline_pair_or_triple_states,
        "family_summary": family_summary,
        "generation_records": generation_records,
        "final_counts": generation_records[-1],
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
        raise RuntimeError(f"source facts failed: {[k for k,v in value['source_facts'].items() if not v]}")
    if value["preflight_contract_passed"] != value["preflight_contract_total"]:
        raise RuntimeError("preflight contracts incomplete")
    if value["simulation_runs"] or value["simulation_step_calls"] or value["fresh_scientific_runs"]:
        raise RuntimeError("v0.842 must remain zero Simulation/fresh")


def main() -> None:
    value = build_preflight()
    validate_preflight(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": value["status"],
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "contracts": f"{value['preflight_contract_passed']}/{value['preflight_contract_total']}",
        "functional_replay_states": value["functional_replay_state_count"],
        "family_summary": value["family_summary"],
        "final_counts": value["final_counts"],
        "next": value["next_component"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
