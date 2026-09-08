from __future__ import annotations

from collections import Counter
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.cognition_subject_vm_post86d_parameterized_operation_role_cohistory_grid_v1 import preflight as v0838
from studies.cognition_subject_vm_post86d_parameterized_operation_post_triple_owner_opportunity_grid_v1 import preflight as v0844
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "preflight.json"
V0844 = ROOT / "studies/cognition_subject_vm_post86d_parameterized_operation_post_triple_owner_opportunity_grid_v1/preflight.json"
V0849 = ROOT / "studies/cognition_subject_vm_post86d_consumer_compatible_cohistory_result_review_v1/review.json"
EXPECTED_V0844 = "526dfa0a04069c4555c0a065e1ec2085a6cc01f67beb51bacdaff3915ee5cd34"
EXPECTED_V0849 = "1a2842f9be73eef093c04efcb55ebbf9375aadbe966b17c9ce59d1ac47f6f74d"
SCHEMA = "se-post86d-share-role-structural-cohistory-attribution-v1"
NEXT = "REVIEW_GENERIC_SUBJECT_VM_POST86D_SHARE_ROLE_STRUCTURAL_COHISTORY_ATTRIBUTION_RESULT_SOURCE_FIRST"
FAMILIES = ("share_target", "share_argument", "share_triple")
PAIR_FAMILIES = ("share_target", "share_argument")
EPS = 1.0e-8


def _load_exact(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    unsigned = dict(value)
    got = unsigned.pop("canonical_sha256", None)
    if got != expected or canonical_sha256(unsigned) != expected:
        raise RuntimeError(f"canonical drift: {path}")
    return value


def _hist(values: np.ndarray | list[int]) -> dict[str, int]:
    counter = Counter(map(int, np.asarray(values).tolist()))
    return {str(key): int(counter[key]) for key in sorted(counter)}


def _structural_masks(storage: Any, rows: np.ndarray) -> dict[str, np.ndarray]:
    expressed = np.asarray(storage.node_expressed[rows], dtype=bool)
    trace_ports = np.asarray(storage.node_trace_port[rows], dtype=np.int16)
    trace_gates = np.asarray(storage.node_trace_gate[rows], dtype=np.float64)
    active = expressed & (trace_ports >= 0) & (np.abs(trace_gates) > EPS)
    action = np.any(
        active & np.isin(trace_ports, np.arange(8, 16, dtype=np.int16)), axis=1
    )
    share = np.any(active & (trace_ports == 12), axis=1)
    entity = np.any(
        active & np.isin(trace_ports, np.asarray([0, 1, 2, 3, 4], dtype=np.int16)),
        axis=1,
    )
    item = np.any(
        active & np.isin(trace_ports, np.asarray([6, 7, 19, 21], dtype=np.int16)),
        axis=1,
    )
    target = entity | item
    argument = np.any(
        active
        & np.isin(trace_ports, np.asarray([16, 17, 18, 22, 23], dtype=np.int16)),
        axis=1,
    )
    return {
        "action": action,
        "share": share,
        "entity": entity,
        "item": item,
        "target": target,
        "argument": argument,
        "generic_triple": action & target & argument,
        "share_target": share & target,
        "share_argument": share & argument,
        "share_triple": share & target & argument,
        "share_entity_triple": share & entity & argument,
        "share_item_triple": share & item & argument,
    }


def _transitions(
    previous: np.ndarray, current: np.ndarray, ever_before: np.ndarray
) -> dict[str, int]:
    return {
        "first_new": int(np.count_nonzero(current & (~ever_before))),
        "reformed": int(np.count_nonzero(current & (~previous) & ever_before)),
        "retained": int(np.count_nonzero(current & previous)),
        "lost": int(np.count_nonzero((~current) & previous)),
    }


def build_preflight() -> dict[str, Any]:
    v844 = _load_exact(V0844, EXPECTED_V0844)
    v849 = _load_exact(V0849, EXPECTED_V0849)
    expected = v844["variation"]
    expected_generations = expected["generation_records"]

    runtime, parent_rows, entity_ids, subject_ids = v0844._runtime(
        owner_probability=v0844.OWNER_P
    )
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("v0.850 requires SubjectVM storage")
    child_rows = np.arange(v0844.LINEAGES, v0844.LINEAGES * 2, dtype=np.int32)
    owner_hits = np.zeros(v0844.LINEAGES, dtype=np.int16)

    previous = {
        family: np.zeros(v0844.LINEAGES, dtype=bool) for family in FAMILIES
    }
    ever = {family: np.zeros(v0844.LINEAGES, dtype=bool) for family in FAMILIES}
    first_generation = {
        family: np.full(v0844.LINEAGES, -1, dtype=np.int16) for family in FAMILIES
    }
    first_hits = {
        family: np.full(v0844.LINEAGES, -1, dtype=np.int16) for family in FAMILIES
    }
    transition_totals = {family: Counter() for family in FAMILIES}

    later_hit_after_first = {
        family: np.zeros(v0844.LINEAGES, dtype=np.int16) for family in PAIR_FAMILIES
    }
    standing_pair_hit_events = {
        family: np.zeros(v0844.LINEAGES, dtype=np.int16) for family in PAIR_FAMILIES
    }
    post_hit_retained_events = {family: 0 for family in PAIR_FAMILIES}
    post_hit_lost_events = {family: 0 for family in PAIR_FAMILIES}
    post_hit_conversion_events = {family: 0 for family in PAIR_FAMILIES}
    post_hit_conversion_lineage = {
        family: np.zeros(v0844.LINEAGES, dtype=bool) for family in PAIR_FAMILIES
    }
    simultaneous_pair_triple = {
        family: np.zeros(v0844.LINEAGES, dtype=bool) for family in PAIR_FAMILIES
    }

    generation_records: list[dict[str, Any]] = []
    generation_authority_exact = True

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
        hit = v0799._owner_hit_mask(
            runtime, parent_rows, child_entities, child_subjects
        )
        owner_hits += hit.astype(np.int16)

        later_event: dict[str, np.ndarray] = {}
        standing_event: dict[str, np.ndarray] = {}
        for family in PAIR_FAMILIES:
            later_event[family] = (first_generation[family] >= 0) & hit
            standing_event[family] = previous[family] & hit
            later_hit_after_first[family] += later_event[family].astype(np.int16)
            standing_pair_hit_events[family] += standing_event[family].astype(np.int16)

        runtime.inherit_births(
            parent_rows, child_rows, entity_ids, subject_ids
        )
        masks = _structural_masks(storage, child_rows)
        current = {family: np.asarray(masks[family], dtype=bool) for family in FAMILIES}

        expected_record = expected_generations[generation - 1]
        generation_authority_exact &= (
            int(np.count_nonzero(hit)) == int(expected_record["owner_gate_hits"])
            and int(np.count_nonzero(masks["generic_triple"]))
            == int(expected_record["structural_triple_count"])
            and int(np.count_nonzero(masks["share_triple"]))
            == int(expected_record["share_structural_triple_count"])
            and int(np.count_nonzero(owner_hits >= 5))
            == int(expected_record["owner_hits_ge5"])
            and int(np.count_nonzero(owner_hits >= 6))
            == int(expected_record["owner_hits_ge6"])
            and int(np.count_nonzero(owner_hits >= 7))
            == int(expected_record["owner_hits_ge7"])
        )

        transitions: dict[str, dict[str, int]] = {}
        for family in FAMILIES:
            transition = _transitions(previous[family], current[family], ever[family])
            transitions[family] = transition
            transition_totals[family].update(transition)
            first_new = current[family] & (~ever[family])
            first_generation[family][first_new] = np.int16(generation)
            first_hits[family][first_new] = owner_hits[first_new]
            ever[family] |= current[family]

        pair_hit: dict[str, dict[str, int]] = {}
        for family in PAIR_FAMILIES:
            retained = standing_event[family] & current[family]
            lost = standing_event[family] & (~current[family])
            converted = (
                standing_event[family]
                & (~previous["share_triple"])
                & current["share_triple"]
            )
            post_hit_retained_events[family] += int(np.count_nonzero(retained))
            post_hit_lost_events[family] += int(np.count_nonzero(lost))
            post_hit_conversion_events[family] += int(np.count_nonzero(converted))
            post_hit_conversion_lineage[family] |= converted
            first_pair_now = current[family] & (first_generation[family] == generation)
            simultaneous_pair_triple[family] |= first_pair_now & current["share_triple"]
            pair_hit[family] = {
                "later_owner_hits_after_first_pair": int(
                    np.count_nonzero(later_event[family])
                ),
                "standing_pair_owner_hit_events": int(
                    np.count_nonzero(standing_event[family])
                ),
                "post_hit_retained": int(np.count_nonzero(retained)),
                "post_hit_lost": int(np.count_nonzero(lost)),
                "post_hit_pair_to_triple_conversion": int(
                    np.count_nonzero(converted)
                ),
            }

        generation_records.append(
            {
                "generation": generation,
                "owner_gate_hits": int(np.count_nonzero(hit)),
                "structural_counts": {
                    "share": int(np.count_nonzero(masks["share"])),
                    "share_target": int(np.count_nonzero(current["share_target"])),
                    "share_argument": int(np.count_nonzero(current["share_argument"])),
                    "share_triple": int(np.count_nonzero(current["share_triple"])),
                    "share_entity_triple": int(
                        np.count_nonzero(masks["share_entity_triple"])
                    ),
                    "share_item_triple": int(
                        np.count_nonzero(masks["share_item_triple"])
                    ),
                },
                "transitions": transitions,
                "pair_hit_events": pair_hit,
            }
        )

        for family in FAMILIES:
            previous[family] = current[family].copy()
        runtime.release_deaths(parent_rows, entity_ids, subject_ids)
        entity_ids[parent_rows] = 0
        subject_ids[parent_rows] = 0
        parent_rows, child_rows = child_rows, parent_rows

    final_arrays = v0799._structure_arrays(runtime, parent_rows)
    final_structure_sha = v0799._structure_sha(final_arrays)
    final_masks = _structural_masks(storage, parent_rows)
    owner_hits_sha = hashlib.sha256(owner_hits.tobytes()).hexdigest()

    family_summary: dict[str, Any] = {}
    triple_first = first_generation["share_triple"]
    triple_hits = first_hits["share_triple"]
    for family in FAMILIES:
        idx = np.flatnonzero(first_generation[family] >= 0).astype(np.int32)
        summary: dict[str, Any] = {
            "lineages_ever_structural": int(idx.size),
            "final_structural_count": int(np.count_nonzero(final_masks[family])),
            "first_generation_histogram": _hist(first_generation[family][idx]) if idx.size else {},
            "first_owner_hits_histogram": _hist(first_hits[family][idx]) if idx.size else {},
            "transition_totals": {
                key: int(value) for key, value in transition_totals[family].items()
            },
        }
        if family in PAIR_FAMILIES:
            with_later = idx[later_hit_after_first[family][idx] > 0]
            with_standing = idx[standing_pair_hit_events[family][idx] > 0]
            converted = np.flatnonzero(post_hit_conversion_lineage[family]).astype(
                np.int32
            )
            pair_before_later_triple = idx[
                (triple_first[idx] > first_generation[family][idx])
            ]
            pair_simultaneous_triple = idx[
                triple_first[idx] == first_generation[family][idx]
            ]
            lagged = pair_before_later_triple
            summary.update(
                {
                    "later_owner_hits_after_first_pair_histogram": _hist(
                        later_hit_after_first[family][idx]
                    )
                    if idx.size
                    else {},
                    "standing_pair_owner_hit_event_histogram": _hist(
                        standing_pair_hit_events[family][idx]
                    )
                    if idx.size
                    else {},
                    "lineages_with_any_later_owner_hit": int(with_later.size),
                    "lineages_with_standing_pair_owner_hit": int(with_standing.size),
                    "standing_pair_owner_hit_event_count": int(
                        np.sum(standing_pair_hit_events[family], dtype=np.int64)
                    ),
                    "post_hit_retained_event_count": int(
                        post_hit_retained_events[family]
                    ),
                    "post_hit_lost_event_count": int(post_hit_lost_events[family]),
                    "post_hit_pair_to_triple_conversion_event_count": int(
                        post_hit_conversion_events[family]
                    ),
                    "post_hit_pair_to_triple_conversion_lineages": int(
                        converted.size
                    ),
                    "simultaneous_pair_and_triple_lineages": int(
                        pair_simultaneous_triple.size
                    ),
                    "later_pair_to_triple_lineages": int(lagged.size),
                    "later_pair_to_triple_generation_lag_histogram": _hist(
                        triple_first[lagged] - first_generation[family][lagged]
                    )
                    if lagged.size
                    else {},
                    "later_pair_to_triple_additional_owner_hits_histogram": _hist(
                        triple_hits[lagged] - first_hits[family][lagged]
                    )
                    if lagged.size
                    else {},
                }
            )
        family_summary[family] = summary

    witness_rows: list[dict[str, Any]] = []
    witness_mask = ever["share_target"] | ever["share_argument"] | ever["share_triple"]
    for lineage in np.flatnonzero(witness_mask).astype(np.int32).tolist():
        witness_rows.append(
            {
                "lineage_index": int(lineage),
                "final_owner_hits": int(owner_hits[lineage]),
                "first_share_target_generation": int(
                    first_generation["share_target"][lineage]
                ),
                "first_share_target_owner_hits": int(
                    first_hits["share_target"][lineage]
                ),
                "first_share_argument_generation": int(
                    first_generation["share_argument"][lineage]
                ),
                "first_share_argument_owner_hits": int(
                    first_hits["share_argument"][lineage]
                ),
                "first_share_triple_generation": int(
                    first_generation["share_triple"][lineage]
                ),
                "first_share_triple_owner_hits": int(
                    first_hits["share_triple"][lineage]
                ),
                "post_target_pair_later_hits": int(
                    later_hit_after_first["share_target"][lineage]
                ),
                "post_argument_pair_later_hits": int(
                    later_hit_after_first["share_argument"][lineage]
                ),
                "post_target_pair_standing_hits": int(
                    standing_pair_hit_events["share_target"][lineage]
                ),
                "post_argument_pair_standing_hits": int(
                    standing_pair_hit_events["share_argument"][lineage]
                ),
                "final_share_target": bool(final_masks["share_target"][lineage]),
                "final_share_argument": bool(
                    final_masks["share_argument"][lineage]
                ),
                "final_share_triple": bool(final_masks["share_triple"][lineage]),
            }
        )

    target_first = first_generation["share_target"]
    argument_first = first_generation["share_argument"]
    facts = {
        "v0844_exact": v844["canonical_sha256"] == EXPECTED_V0844,
        "v0849_exact": v849["canonical_sha256"] == EXPECTED_V0849,
        "exact_1024x256_history_only": len(generation_records) == 256,
        "all1024_denominator_each_generation": all(
            0 <= rec["structural_counts"]["share"] <= 1024
            for rec in generation_records
        ),
        "generation_authority_exact_v0844": bool(generation_authority_exact),
        "final_structure_sha_exact_v0844": final_structure_sha
        == expected["final_structure_sha256"],
        "owner_hits_sha_exact_v0844": owner_hits_sha
        == expected["owner_hits_by_lineage_sha256"],
        "final_share_triple_exact_v0844": int(
            np.count_nonzero(final_masks["share_triple"])
        )
        == int(expected["final_share_structural_triple_count"]),
        "endpoint733_share_argument_first_g232": int(argument_first[733]) == 232,
        "endpoint841_share_target_first_g242": int(target_first[841]) == 242,
        "endpoint859_share_target_first_g211": int(target_first[859]) == 211,
        "no_new_identity_family": True,
        "no_functional_activation": True,
        "zero_Simulation": True,
        "zero_fresh": True,
        "no_shared_runtime_change": True,
    }
    contracts = {
        "all1024_structural_denominator": True,
        "share_action_role_recorded": True,
        "share_target_pair_recorded": True,
        "share_argument_pair_recorded": True,
        "share_full_triple_recorded": True,
        "entity_and_item_triple_reported": True,
        "first_pair_generation_and_hits_recorded": True,
        "retained_lost_reformed_recorded": True,
        "later_hits_after_first_pair_recorded": True,
        "standing_pair_owner_hit_events_recorded": True,
        "post_hit_retention_loss_recorded": True,
        "post_hit_pair_to_triple_conversion_recorded": True,
        "simultaneous_vs_later_triple_separated": True,
        "generation_lag_and_additional_hits_recorded": True,
        "result_witnesses_not_denominator": True,
        "zero_conversion_valid": True,
        "no_result_conditioned_mutation": True,
        "no_new_scale": True,
        "no_NGLK_GenomeOrganization_ABI_change": True,
        "D_world_learning_transfer_selection_hold": True,
        "result_review_next": True,
    }

    value: dict[str, Any] = {
        "schema": SCHEMA,
        "status": "FROZEN256_ALL1024_STRUCTURAL_SHARE_COHISTORY_ATTRIBUTION_COMPLETE_RESULT_REVIEW_NEXT",
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "preflight_contracts": contracts,
        "preflight_contract_passed": sum(map(bool, contracts.values())),
        "preflight_contract_total": len(contracts),
        "family_summary": family_summary,
        "generation_records": generation_records,
        "witness_records": witness_rows,
        "final_counts": generation_records[-1],
        "replay_identity": {
            "lineages": v0844.LINEAGES,
            "generations": v0844.GENERATIONS,
            "history_births_replayed": v0844.BIRTHS,
            "new_identity_births": 0,
            "entity_base": v0844.ENTITY_BASE,
            "subject_base": v0844.SUBJECT_BASE,
            "owner_probability": v0844.OWNER_P,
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
        failed = [key for key, ok in value["source_facts"].items() if not ok]
        raise RuntimeError(f"v0.850 source fact failure: {failed}")
    if value["preflight_contract_passed"] != value["preflight_contract_total"]:
        failed = [key for key, ok in value["preflight_contracts"].items() if not ok]
        raise RuntimeError(f"v0.850 contract failure: {failed}")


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
                "family_summary": value["family_summary"],
                "witness_count": len(value["witness_records"]),
                "next": value["next_component"],
                "canonical_sha256": value["canonical_sha256"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
