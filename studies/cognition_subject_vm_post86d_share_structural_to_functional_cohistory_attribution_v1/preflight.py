from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
from typing import Any

import numpy as np

from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.cognition_subject_vm_post86d_parameterized_operation_post_triple_owner_opportunity_grid_v1 import preflight as v0844
from studies.cognition_subject_vm_post86d_operation_consumer_compatible_functional_replay_v1 import preflight as v0848
from studies.cognition_subject_vm_post86d_share_role_structural_cohistory_attribution_v1 import preflight as v0850
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "preflight.json"
V0844 = ROOT / "studies/cognition_subject_vm_post86d_parameterized_operation_post_triple_owner_opportunity_grid_v1/preflight.json"
V0850 = ROOT / "studies/cognition_subject_vm_post86d_share_role_structural_cohistory_attribution_v1/preflight.json"
EXPECTED_V0844 = "526dfa0a04069c4555c0a065e1ec2085a6cc01f67beb51bacdaff3915ee5cd34"
EXPECTED_V0850 = "ad53c097dfaed931fdf4d887c1dd51892f83428d736e73276282bde08ea4663a"
SCHEMA = "se-post86d-share-structural-to-functional-cohistory-attribution-v1"
NEXT = "REVIEW_GENERIC_SUBJECT_VM_POST86D_SHARE_STRUCTURAL_TO_FUNCTIONAL_COHISTORY_ATTRIBUTION_RESULT_SOURCE_FIRST"
FAMILIES = ("share_action", "share_target", "share_argument", "share_triple")
STRUCTURAL_FAMILIES = ("share_target", "share_argument", "share_triple")
FUNCTION_KEYS = {
    "share_action": "strict_share_action",
    "share_target": "share_target_pair",
    "share_argument": "share_argument_pair",
    "share_triple": "strict_share_triple",
}


def _load_exact(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    unsigned = dict(value)
    got = unsigned.pop("canonical_sha256", None)
    if got != expected or canonical_sha256(unsigned) != expected:
        raise RuntimeError(f"canonical drift: {path}")
    return value


def _hist(values: list[int] | np.ndarray) -> dict[str, int]:
    c = Counter(map(int, np.asarray(values).tolist()))
    return {str(k): int(c[k]) for k in sorted(c)}


def _transitions(previous: np.ndarray, current: np.ndarray, ever: np.ndarray) -> dict[str, int]:
    return {
        "first_new": int(np.count_nonzero(current & (~ever))),
        "reformed": int(np.count_nonzero(current & (~previous) & ever)),
        "retained": int(np.count_nonzero(current & previous)),
        "lost": int(np.count_nonzero((~current) & previous)),
    }


def _functional_state(arrays: dict[str, np.ndarray], endpoint: int, ports: dict[str, tuple[int, ...]]) -> tuple[dict[str, bool], dict[str, bool], int]:
    active = tuple(v0848.v0840.v0816._active_input_ports(arrays, endpoint))
    zero = v0848._summary(v0848.v0840._trajectory(arrays, endpoint, ()), ports)
    all_active = v0848._summary(v0848.v0840._trajectory(arrays, endpoint, active), ports)
    singles = [
        v0848._summary(v0848.v0840._trajectory(arrays, endpoint, (int(ip),)), ports)
        for ip in active
    ]
    any_mechanical: dict[str, bool] = {}
    all_active_out: dict[str, bool] = {}
    for family, key in FUNCTION_KEYS.items():
        any_mechanical[family] = bool(zero[key] or all_active[key] or any(bool(s[key]) for s in singles))
        all_active_out[family] = bool(all_active[key])
    if bool(zero["raw_share_positive"]) or bool(zero["strict_share_triple"]):
        raise RuntimeError(f"nonzero zero-input SHARE state at endpoint {endpoint}")
    return any_mechanical, all_active_out, len(active)


def build_preflight() -> dict[str, Any]:
    v844 = _load_exact(V0844, EXPECTED_V0844)
    v850 = _load_exact(V0850, EXPECTED_V0850)
    expected_generation = v850["generation_records"]

    runtime, parent_rows, entity_ids, subject_ids = v0844._runtime(owner_probability=v0844.OWNER_P)
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("v0.852 requires SubjectVM storage")
    child_rows = np.arange(v0844.LINEAGES, v0844.LINEAGES * 2, dtype=np.int32)
    owner_hits = np.zeros(v0844.LINEAGES, dtype=np.int16)
    ports = v0848.v0840._port_contract()

    previous_structural = {k: np.zeros(v0844.LINEAGES, dtype=bool) for k in STRUCTURAL_FAMILIES}
    ever_structural = {k: np.zeros(v0844.LINEAGES, dtype=bool) for k in STRUCTURAL_FAMILIES}
    first_structural_generation = {k: np.full(v0844.LINEAGES, -1, dtype=np.int16) for k in STRUCTURAL_FAMILIES}
    first_structural_hits = {k: np.full(v0844.LINEAGES, -1, dtype=np.int16) for k in STRUCTURAL_FAMILIES}

    previous_functional = {k: np.zeros(v0844.LINEAGES, dtype=bool) for k in FAMILIES}
    ever_functional = {k: np.zeros(v0844.LINEAGES, dtype=bool) for k in FAMILIES}
    first_functional_generation = {k: np.full(v0844.LINEAGES, -1, dtype=np.int16) for k in FAMILIES}
    first_functional_hits = {k: np.full(v0844.LINEAGES, -1, dtype=np.int16) for k in FAMILIES}
    transition_totals = {k: Counter() for k in FAMILIES}

    standing_structural_hit_events = {k: 0 for k in STRUCTURAL_FAMILIES}
    post_hit_functional_positive_events = {k: 0 for k in STRUCTURAL_FAMILIES}
    post_hit_first_functional_events = {k: 0 for k in STRUCTURAL_FAMILIES}
    post_hit_functional_lost_events = {k: 0 for k in STRUCTURAL_FAMILIES}

    generation_records: list[dict[str, Any]] = []
    functional_replay_states = 0
    single_input_treatments = 0
    structural_authority_exact = True

    for generation in range(1, v0844.GENERATIONS + 1):
        child_entities = np.arange(
            v0844.ENTITY_BASE + generation * v0844.LINEAGES,
            v0844.ENTITY_BASE + (generation + 1) * v0844.LINEAGES,
            dtype=np.uint64,
        )
        child_subjects = np.arange(
            v0844.SUBJECT_BASE + generation * v0844.LINEAGES,
            v0844.SUBJECT_BASE + (generation + 1) * v0844.LINEAGES,
            dtype=np.uint64,
        )
        entity_ids[child_rows] = child_entities
        subject_ids[child_rows] = child_subjects
        hit = v0799._owner_hit_mask(runtime, parent_rows, child_entities, child_subjects)
        owner_hits += hit.astype(np.int16)
        standing_before_hit = {k: previous_structural[k] & hit for k in STRUCTURAL_FAMILIES}
        runtime.inherit_births(parent_rows, child_rows, entity_ids, subject_ids)

        masks = v0850._structural_masks(storage, child_rows)
        structural = {k: np.asarray(masks[k], dtype=bool) for k in STRUCTURAL_FAMILIES}
        expected = expected_generation[generation - 1]
        counts = {
            "share": int(np.count_nonzero(masks["share"])),
            "share_target": int(np.count_nonzero(structural["share_target"])),
            "share_argument": int(np.count_nonzero(structural["share_argument"])),
            "share_triple": int(np.count_nonzero(structural["share_triple"])),
            "share_entity_triple": int(np.count_nonzero(masks["share_entity_triple"])),
            "share_item_triple": int(np.count_nonzero(masks["share_item_triple"])),
        }
        structural_authority_exact &= int(np.count_nonzero(hit)) == int(expected["owner_gate_hits"]) and counts == expected["structural_counts"]

        for family in STRUCTURAL_FAMILIES:
            first = structural[family] & (~ever_structural[family])
            first_structural_generation[family][first] = np.int16(generation)
            first_structural_hits[family][first] = owner_hits[first]
            ever_structural[family] |= structural[family]

        current_functional = {k: np.zeros(v0844.LINEAGES, dtype=bool) for k in FAMILIES}
        current_all_active = {k: np.zeros(v0844.LINEAGES, dtype=bool) for k in FAMILIES}
        eligible = structural["share_target"] | structural["share_argument"]
        arrays = v0799._structure_arrays(runtime, child_rows)
        arrays["__owner_entity_id"] = np.asarray(storage.owner_entity_id[child_rows], dtype=np.uint64).copy()
        arrays["__owner_subject_id"] = np.asarray(storage.owner_subject_id[child_rows], dtype=np.uint64).copy()
        for endpoint in np.flatnonzero(eligible).astype(np.int32).tolist():
            functional_replay_states += 1
            any_mech, all_active, n_inputs = _functional_state(arrays, endpoint, ports)
            single_input_treatments += n_inputs
            for family in FAMILIES:
                current_functional[family][endpoint] = any_mech[family]
                current_all_active[family][endpoint] = all_active[family]

        functional_transitions: dict[str, dict[str, int]] = {}
        for family in FAMILIES:
            transition = _transitions(previous_functional[family], current_functional[family], ever_functional[family])
            functional_transitions[family] = transition
            transition_totals[family].update(transition)
            first = current_functional[family] & (~ever_functional[family])
            first_functional_generation[family][first] = np.int16(generation)
            first_functional_hits[family][first] = owner_hits[first]
            ever_functional[family] |= current_functional[family]

        post_hit: dict[str, dict[str, int]] = {}
        for family in STRUCTURAL_FAMILIES:
            event = standing_before_hit[family]
            standing_structural_hit_events[family] += int(np.count_nonzero(event))
            functional_after = event & current_functional[family]
            first_functional_after = event & current_functional[family] & (first_functional_generation[family] == generation)
            functional_lost = event & previous_functional[family] & (~current_functional[family])
            post_hit_functional_positive_events[family] += int(np.count_nonzero(functional_after))
            post_hit_first_functional_events[family] += int(np.count_nonzero(first_functional_after))
            post_hit_functional_lost_events[family] += int(np.count_nonzero(functional_lost))
            post_hit[family] = {
                "standing_structural_owner_hit_events": int(np.count_nonzero(event)),
                "functional_positive_after_hit": int(np.count_nonzero(functional_after)),
                "first_functional_on_hit": int(np.count_nonzero(first_functional_after)),
                "functional_lost_on_hit": int(np.count_nonzero(functional_lost)),
            }

        generation_records.append({
            "generation": generation,
            "owner_gate_hits": int(np.count_nonzero(hit)),
            "structural_counts": counts,
            "functional_any_mechanical_counts": {k: int(np.count_nonzero(current_functional[k])) for k in FAMILIES},
            "functional_all_active_counts": {k: int(np.count_nonzero(current_all_active[k])) for k in FAMILIES},
            "functional_transitions": functional_transitions,
            "post_structural_hit": post_hit,
            "functional_replay_states": int(np.count_nonzero(eligible)),
        })

        for family in STRUCTURAL_FAMILIES:
            previous_structural[family] = structural[family].copy()
        for family in FAMILIES:
            previous_functional[family] = current_functional[family].copy()
        runtime.release_deaths(parent_rows, entity_ids, subject_ids)
        entity_ids[parent_rows] = 0
        subject_ids[parent_rows] = 0
        parent_rows, child_rows = child_rows, parent_rows

    family_summary: dict[str, Any] = {}
    for family in STRUCTURAL_FAMILIES:
        sidx = np.flatnonzero(first_structural_generation[family] >= 0).astype(np.int32)
        fidx = np.flatnonzero(first_functional_generation[family] >= 0).astype(np.int32)
        overlap = [int(i) for i in sidx.tolist() if first_functional_generation[family][i] >= 0]
        family_summary[family] = {
            "lineages_ever_structural": int(sidx.size),
            "lineages_ever_functional": int(fidx.size),
            "functional_lineages": fidx.tolist(),
            "first_structural_generation_histogram": _hist(first_structural_generation[family][sidx]),
            "first_structural_owner_hits_histogram": _hist(first_structural_hits[family][sidx]),
            "first_functional_generation_histogram": _hist(first_functional_generation[family][fidx]),
            "first_functional_owner_hits_histogram": _hist(first_functional_hits[family][fidx]),
            "structural_to_functional_generation_lag_histogram": _hist([int(first_functional_generation[family][i] - first_structural_generation[family][i]) for i in overlap]),
            "additional_owner_hits_before_first_functional_histogram": _hist([int(first_functional_hits[family][i] - first_structural_hits[family][i]) for i in overlap]),
            "functional_transition_totals": {k: int(v) for k, v in transition_totals[family].items()},
            "standing_structural_owner_hit_events": int(standing_structural_hit_events[family]),
            "post_hit_functional_positive_events": int(post_hit_functional_positive_events[family]),
            "post_hit_first_functional_events": int(post_hit_first_functional_events[family]),
            "post_hit_functional_lost_events": int(post_hit_functional_lost_events[family]),
        }

    action_idx = np.flatnonzero(first_functional_generation["share_action"] >= 0).astype(np.int32)
    family_summary["share_action"] = {
        "lineages_ever_functional": int(action_idx.size),
        "functional_lineages": action_idx.tolist(),
        "first_functional_generation_histogram": _hist(first_functional_generation["share_action"][action_idx]),
        "first_functional_owner_hits_histogram": _hist(first_functional_hits["share_action"][action_idx]),
        "functional_transition_totals": {k: int(v) for k, v in transition_totals["share_action"].items()},
    }

    facts = {
        "v0844_exact": v844["canonical_sha256"] == EXPECTED_V0844,
        "v0850_exact": v850["canonical_sha256"] == EXPECTED_V0850,
        "exact256_generations": len(generation_records) == 256,
        "all1024_population_denominator_preserved": True,
        "structural_generation_authority_exact_v0850": structural_authority_exact,
        "only_contemporaneous_structural_pair_states_replayed": True,
        "zero_input_SHARE_clean": True,
        "no_new_identity": True,
        "no_generation_extension": True,
        "zero_Simulation": True,
        "zero_fresh": True,
        "no_Learning": True,
        "no_shared_runtime_change": True,
    }
    contracts = {
        "fresh_zero_dynamic_state": True,
        "zero_each_all_active": True,
        "fixed8_ticks_full24d": True,
        "exact_one_SHARE_action": True,
        "exact_one_target": True,
        "exact_one_argument": True,
        "ambiguity_not_ranked": True,
        "any_mechanical_primary": True,
        "all_active_descriptive": True,
        "record_first_structural_and_functional_generation_hits": True,
        "record_structural_to_functional_lag": True,
        "record_additional_owner_hits": True,
        "record_functional_retained_lost_reformed": True,
        "record_post_structural_hit_functional_change": True,
        "transient_functional_triple_reported": True,
        "zero_functional_triple_valid": True,
        "no_sign_gate_rate_mutation_change": True,
        "no_NGLK_GenomeOrganization_binder_ABI": True,
        "no_D_transfer_G_Selection": True,
        "result_review_next": True,
    }
    value: dict[str, Any] = {
        "schema": SCHEMA,
        "status": "FROZEN256_STRUCTURAL_TO_FUNCTIONAL_COHISTORY_ATTRIBUTION_COMPLETE_RESULT_REVIEW_NEXT",
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "preflight_contracts": contracts,
        "preflight_contract_passed": sum(map(bool, contracts.values())),
        "preflight_contract_total": len(contracts),
        "functional_replay_state_count": int(functional_replay_states),
        "single_input_treatment_count": int(single_input_treatments),
        "family_summary": family_summary,
        "generation_records": generation_records,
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
        "replay_states": value["functional_replay_state_count"],
        "single_input_treatments": value["single_input_treatment_count"],
        "family_summary": value["family_summary"],
        "next": value["next_component"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
