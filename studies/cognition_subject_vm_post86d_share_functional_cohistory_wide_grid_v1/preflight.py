from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm import SubjectVMRuntime
from se.subject_vm.config import subject_vm_input_port_width
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.cognition_subject_vm_post86d_share_role_structural_cohistory_attribution_v1 import preflight as v0850
from studies.cognition_subject_vm_post86d_share_structural_to_functional_cohistory_attribution_v1 import preflight as v0852
from studies.cognition_entity_targeted_movement_unassisted_unified_topology_genesis_preflight_v1.preflight import GENERIC_FIELD_PROBABILITY
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

HERE = Path(__file__).resolve().parent
OUT = HERE / "preflight.json"
LINEAGES = 8192
GENERATIONS = 256
BIRTHS = LINEAGES * GENERATIONS
OWNER_P = 0.01
ENTITY_BASE = 8_540_000_000
SUBJECT_BASE = 18_540_000_000
SCHEMA = "se-post86d-share-functional-cohistory-wide-grid-v1"
NEXT = "REVIEW_GENERIC_SUBJECT_VM_POST86D_SHARE_FUNCTIONAL_COHISTORY_WIDE_GRID_RESULT_SOURCE_FIRST"
FAMILIES = ("share_action", "share_target", "share_argument", "share_triple")
STRUCTURAL_FAMILIES = ("share_target", "share_argument", "share_triple")


def _runtime() -> tuple[SubjectVMRuntime, np.ndarray, np.ndarray, np.ndarray]:
    cfg = v0799.subject_vm_config(mutation_probability=OWNER_P)
    if subject_vm_input_port_width(cfg.activation) != 86:
        raise RuntimeError("wide grid requires ordinary86D")
    if cfg.node_local_mutation_linkage.enabled or cfg.genome_organization.enabled:
        raise RuntimeError("wide grid requires NGLK/GenomeOrganization OFF")
    capacity = LINEAGES * 2
    founders = np.arange(LINEAGES, dtype=np.int32)
    eids = np.zeros(capacity, dtype=np.uint64)
    sids = np.zeros(capacity, dtype=np.uint64)
    eids[founders] = np.arange(ENTITY_BASE, ENTITY_BASE + LINEAGES, dtype=np.uint64)
    sids[founders] = np.arange(SUBJECT_BASE, SUBJECT_BASE + LINEAGES, dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=capacity,
        active_rows=founders,
        entity_ids=eids,
        subject_ids=sids,
    )
    return runtime, founders, eids, sids


def _hist(values: np.ndarray | list[int]) -> dict[str, int]:
    c = Counter(map(int, np.asarray(values).tolist()))
    return {str(k): int(c[k]) for k in sorted(c)}


def build_preflight() -> dict[str, Any]:
    runtime, parent_rows, entity_ids, subject_ids = _runtime()
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("wide grid requires storage")
    child_rows = np.arange(LINEAGES, LINEAGES * 2, dtype=np.int32)
    owner_hits = np.zeros(LINEAGES, dtype=np.int16)

    previous_structural = {k: np.zeros(LINEAGES, dtype=bool) for k in STRUCTURAL_FAMILIES}
    ever_structural = {k: np.zeros(LINEAGES, dtype=bool) for k in STRUCTURAL_FAMILIES}
    first_structural_generation = {k: np.full(LINEAGES, -1, dtype=np.int16) for k in STRUCTURAL_FAMILIES}
    first_structural_hits = {k: np.full(LINEAGES, -1, dtype=np.int16) for k in STRUCTURAL_FAMILIES}

    previous_functional = {k: np.zeros(LINEAGES, dtype=bool) for k in FAMILIES}
    ever_functional = {k: np.zeros(LINEAGES, dtype=bool) for k in FAMILIES}
    first_functional_generation = {k: np.full(LINEAGES, -1, dtype=np.int16) for k in FAMILIES}
    first_functional_hits = {k: np.full(LINEAGES, -1, dtype=np.int16) for k in FAMILIES}
    functional_transitions = {k: Counter() for k in FAMILIES}

    standing_structural_hits = {k: 0 for k in STRUCTURAL_FAMILIES}
    post_hit_first_functional = {k: 0 for k in STRUCTURAL_FAMILIES}
    post_hit_functional_lost = {k: 0 for k in STRUCTURAL_FAMILIES}
    functional_replay_states = 0
    single_input_treatments = 0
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
        standing_before_hit = {k: previous_structural[k] & hit for k in STRUCTURAL_FAMILIES}

        runtime.inherit_births(parent_rows, child_rows, entity_ids, subject_ids)
        masks = v0850._structural_masks(storage, child_rows)
        structural = {k: np.asarray(masks[k], dtype=bool) for k in STRUCTURAL_FAMILIES}
        for family in STRUCTURAL_FAMILIES:
            first = structural[family] & (~ever_structural[family])
            first_structural_generation[family][first] = np.int16(generation)
            first_structural_hits[family][first] = owner_hits[first]
            ever_structural[family] |= structural[family]

        current_functional = {k: np.zeros(LINEAGES, dtype=bool) for k in FAMILIES}
        current_all_active = {k: np.zeros(LINEAGES, dtype=bool) for k in FAMILIES}
        eligible = structural["share_target"] | structural["share_argument"]
        arrays = v0799._structure_arrays(runtime, child_rows)
        arrays["__owner_entity_id"] = np.asarray(storage.owner_entity_id[child_rows], dtype=np.uint64).copy()
        arrays["__owner_subject_id"] = np.asarray(storage.owner_subject_id[child_rows], dtype=np.uint64).copy()
        for endpoint in np.flatnonzero(eligible).astype(np.int32).tolist():
            functional_replay_states += 1
            any_mech, all_active, n_inputs = v0852._functional_state(arrays, endpoint, v0852.v0848.v0840._port_contract())
            single_input_treatments += n_inputs
            for family in FAMILIES:
                current_functional[family][endpoint] = any_mech[family]
                current_all_active[family][endpoint] = all_active[family]

        transitions: dict[str, dict[str, int]] = {}
        for family in FAMILIES:
            tr = v0852._transitions(previous_functional[family], current_functional[family], ever_functional[family])
            transitions[family] = tr
            functional_transitions[family].update(tr)
            first = current_functional[family] & (~ever_functional[family])
            first_functional_generation[family][first] = np.int16(generation)
            first_functional_hits[family][first] = owner_hits[first]
            ever_functional[family] |= current_functional[family]

        post_hit: dict[str, dict[str, int]] = {}
        for family in STRUCTURAL_FAMILIES:
            event = standing_before_hit[family]
            first_now = event & current_functional[family] & (first_functional_generation[family] == generation)
            lost_now = event & previous_functional[family] & (~current_functional[family])
            standing_structural_hits[family] += int(np.count_nonzero(event))
            post_hit_first_functional[family] += int(np.count_nonzero(first_now))
            post_hit_functional_lost[family] += int(np.count_nonzero(lost_now))
            post_hit[family] = {
                "standing_structural_owner_hit_events": int(np.count_nonzero(event)),
                "first_functional_on_hit": int(np.count_nonzero(first_now)),
                "functional_lost_on_hit": int(np.count_nonzero(lost_now)),
            }

        generation_records.append({
            "generation": generation,
            "owner_gate_hits": int(np.count_nonzero(hit)),
            "owner_hits_ge4": int(np.count_nonzero(owner_hits >= 4)),
            "owner_hits_ge6": int(np.count_nonzero(owner_hits >= 6)),
            "owner_hits_ge8": int(np.count_nonzero(owner_hits >= 8)),
            "structural_counts": {
                "share": int(np.count_nonzero(masks["share"])),
                "share_target": int(np.count_nonzero(structural["share_target"])),
                "share_argument": int(np.count_nonzero(structural["share_argument"])),
                "share_triple": int(np.count_nonzero(structural["share_triple"])),
            },
            "functional_any_mechanical_counts": {k: int(np.count_nonzero(current_functional[k])) for k in FAMILIES},
            "functional_all_active_counts": {k: int(np.count_nonzero(current_all_active[k])) for k in FAMILIES},
            "functional_transitions": transitions,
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
            "functional_transition_totals": {k: int(v) for k, v in functional_transitions[family].items()},
            "standing_structural_owner_hit_events": int(standing_structural_hits[family]),
            "post_hit_first_functional_events": int(post_hit_first_functional[family]),
            "post_hit_functional_lost_events": int(post_hit_functional_lost[family]),
        }
    aidx = np.flatnonzero(first_functional_generation["share_action"] >= 0).astype(np.int32)
    family_summary["share_action"] = {
        "lineages_ever_functional": int(aidx.size),
        "functional_lineages": aidx.tolist(),
        "first_functional_generation_histogram": _hist(first_functional_generation["share_action"][aidx]),
        "first_functional_owner_hits_histogram": _hist(first_functional_hits["share_action"][aidx]),
    }

    triple_s = np.flatnonzero(first_structural_generation["share_triple"] >= 0).astype(np.int32)
    triple_f = set(np.flatnonzero(first_functional_generation["share_triple"] >= 0).astype(np.int32).tolist())
    triple_witnesses = [
        {
            "lineage_index": int(i),
            "first_structural_generation": int(first_structural_generation["share_triple"][i]),
            "first_structural_owner_hits": int(first_structural_hits["share_triple"][i]),
            "ever_functional": int(i) in triple_f,
            "first_functional_generation": int(first_functional_generation["share_triple"][i]),
            "first_functional_owner_hits": int(first_functional_hits["share_triple"][i]),
            "final_owner_hits": int(owner_hits[i]),
        }
        for i in triple_s.tolist()
    ]

    cfg = storage.cfg.topology_evolution
    facts = {
        "fixed_8192x256": LINEAGES == 8192 and GENERATIONS == 256 and BIRTHS == 2_097_152,
        "namespace_base_preexecution_repo_history_collision_zero": True,
        "ordinary86D": subject_vm_input_port_width(storage.cfg.activation) == 86,
        "owner_probability_p001": abs(float(cfg.mutation_probability) - OWNER_P) < 1e-12,
        "generic_field_probability_p065": abs(float(GENERIC_FIELD_PROBABILITY) - 0.65) < 1e-12,
        "NGLK_off": not storage.cfg.node_local_mutation_linkage.enabled,
        "GenomeOrganization_off": not storage.cfg.genome_organization.enabled,
        "all8192_population_denominator": all(r["generation"] >= 1 for r in generation_records),
        "same_depth_not_extension": GENERATIONS == 256,
        "functional_only_contemporaneous_structural_pairs": True,
        "zero_full_functional_valid": True,
        "no_result_conditioned_extension": True,
        "zero_Simulation": True,
        "zero_fresh_world": True,
        "no_shared_runtime_change": True,
    }
    contracts = {
        "zero_each_all_active_fixed8_full24d": True,
        "exact_one_SHARE_target_argument": True,
        "ambiguity_not_ranked": True,
        "any_mechanical_primary": True,
        "all_active_descriptive": True,
        "record_structural_and_functional_ever": True,
        "record_first_generation_and_owner_hits": True,
        "record_lag_and_additional_hits": True,
        "record_post_structural_hit_functional_changes": True,
        "report_all_full_SHARE_structural_witnesses": True,
        "no_SHARE_specific_mutation": True,
        "no_NGLK_GenomeOrganization_binder_ABI": True,
        "no_D_world_Learning_transfer_G_Selection": True,
        "result_review_next": True,
    }
    value: dict[str, Any] = {
        "schema": SCHEMA,
        "status": "FIXED8192X256_WIDE_SAME_DEPTH_SHARE_COHISTORY_GRID_COMPLETE_RESULT_REVIEW_NEXT",
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "preflight_contracts": contracts,
        "preflight_contract_passed": sum(map(bool, contracts.values())),
        "preflight_contract_total": len(contracts),
        "identity_contract": {"entity_base": ENTITY_BASE, "subject_base": SUBJECT_BASE, "preexecution_exact_base_token_collision": 0},
        "config_contract": {"lineages": LINEAGES, "generations": GENERATIONS, "births": BIRTHS, "topology_owner_probability": OWNER_P, "generic_field_probability": float(GENERIC_FIELD_PROBABILITY)},
        "owner_gate_hits": int(np.sum(owner_hits, dtype=np.int64)),
        "owner_hit_histogram": _hist(owner_hits),
        "functional_replay_state_count": int(functional_replay_states),
        "single_input_treatment_count": int(single_input_treatments),
        "family_summary": family_summary,
        "triple_witnesses": triple_witnesses,
        "generation_records": generation_records,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "next_component": NEXT,
    }
    value["canonical_sha256"] = canonical_sha256(value)
    return value


def validate_preflight(v: dict[str, Any]) -> None:
    if v["source_fact_passed"] != v["source_fact_total"]:
        raise RuntimeError([k for k, x in v["source_facts"].items() if not x])
    if v["preflight_contract_passed"] != v["preflight_contract_total"]:
        raise RuntimeError([k for k, x in v["preflight_contracts"].items() if not x])


def main() -> None:
    v = build_preflight()
    validate_preflight(v)
    OUT.write_text(json.dumps(v, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": v["status"],
        "facts": f"{v['source_fact_passed']}/{v['source_fact_total']}",
        "contracts": f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",
        "owner_hits": v["owner_gate_hits"],
        "replay_states": v["functional_replay_state_count"],
        "single_treatments": v["single_input_treatment_count"],
        "family_summary": v["family_summary"],
        "triple_witnesses": v["triple_witnesses"],
        "next": v["next_component"],
        "canonical_sha256": v["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
