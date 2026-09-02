from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from contract import (
    ASSESSMENT_SCHEMA,
    EXECUTION_SCHEMA,
    EXPECTED_BODY_GENOTYPE_WIDTH,
    EXPECTED_SUBJECT_VM_STRUCTURAL_WIDTH,
    RESULT_ROOT,
    SEEDS,
    SEED_RESULT_SCHEMA,
    TICKS,
    canonical_sha256,
    classify_funnel,
    verify_target,
)


def _distribution_float(values: list[float]) -> dict[str, Any] | None:
    if not values:
        return None
    a = np.asarray(values, dtype=np.float64)
    return {
        "count": int(a.size),
        "min": float(a.min()),
        "q25": float(np.quantile(a, 0.25)),
        "median": float(np.median(a)),
        "q75": float(np.quantile(a, 0.75)),
        "max": float(a.max()),
    }


def _distribution_int(values: list[int]) -> dict[str, Any] | None:
    if not values:
        return None
    a = np.asarray(values, dtype=np.int64)
    return {
        "count": int(a.size),
        "min": int(a.min()),
        "q25": float(np.quantile(a, 0.25)),
        "median": float(np.median(a)),
        "q75": float(np.quantile(a, 0.75)),
        "max": int(a.max()),
    }


def _load_record(path: Path, *, expected_target: str, expected_seed: int) -> dict[str, Any]:
    payload = json.loads(path.read_text())
    record_sha = payload.pop("record_sha256", None)
    if canonical_sha256(payload) != record_sha:
        raise ValueError(f"seed record checksum mismatch: {expected_seed}")
    payload["record_sha256"] = record_sha
    if payload.get("schema") != SEED_RESULT_SCHEMA or int(payload.get("seed", -1)) != expected_seed:
        raise ValueError(f"seed record identity mismatch: {expected_seed}")
    if payload.get("target_sha256") != expected_target or int(payload.get("ticks", -1)) != TICKS:
        raise ValueError(f"seed target/budget mismatch: {expected_seed}")
    if payload.get("runtime_reproduction_genetic_exchange_schema") != "disabled" or int(payload.get("runtime_genetic_parentage_writes", -1)) != 0:
        raise ValueError(f"observer-only runtime contract failed: {expected_seed}")
    if payload.get("runner_scientific_assessment_performed") is not False:
        raise ValueError("runner must not perform scientific assessment")
    if payload.get("selection_qualification") is not False or payload.get("V7_authorized") is not False:
        raise ValueError("runner improperly changed Selection/V7 state")

    ticks = payload.get("funnel_tick_rows", [])
    if len(ticks) != TICKS or [int(row.get("tick", -1)) for row in ticks] != list(range(TICKS)):
        raise ValueError(f"seed funnel tick rows incomplete: {expected_seed}")
    sum_fields = {
        "persistent_existing_entity_ticks": "active_count",
        "realized_existing_entity_movement_count": "realized_existing_entity_movement_count",
        "movement_cell_transition_count": "movement_cell_transition_count",
        "birth_event_count": "birth_count",
        "radius1_living_contact_count": "radius1_living_contact_count",
        "radius1_living_same_lineage_count_descriptive": "radius1_living_same_lineage_count_descriptive",
        "radius1_living_cross_lineage_count_descriptive": "radius1_living_cross_lineage_count_descriptive",
        "accepted_reproduction_actor_ticks": "accepted_reproduction_actor_count",
        "local_accepted_reproducer_edge_count": "local_accepted_reproducer_edge_count",
        "local_accepted_reproducer_same_lineage_edge_count_descriptive": "local_accepted_reproducer_same_lineage_edge_count_descriptive",
        "local_accepted_reproducer_cross_lineage_edge_count_descriptive": "local_accepted_reproducer_cross_lineage_edge_count_descriptive",
        "canonical_pair_event_count": "canonical_pair_count",
        "canonical_same_lineage_pair_count_descriptive": "canonical_same_lineage_pair_count_descriptive",
        "canonical_cross_lineage_pair_count_descriptive": "canonical_cross_lineage_pair_count_descriptive",
    }
    for aggregate, tick_field in sum_fields.items():
        if int(payload.get(aggregate, -1)) != sum(int(row[tick_field]) for row in ticks):
            raise ValueError(f"seed aggregate mismatch {aggregate}: {expected_seed}")
    if int(payload["radius1_living_contact_count"]) != int(payload["radius1_living_same_lineage_count_descriptive"]) + int(payload["radius1_living_cross_lineage_count_descriptive"]):
        raise ValueError("living contact lineage partition mismatch")
    if int(payload["local_accepted_reproducer_edge_count"]) != int(payload["local_accepted_reproducer_same_lineage_edge_count_descriptive"]) + int(payload["local_accepted_reproducer_cross_lineage_edge_count_descriptive"]):
        raise ValueError("accepted-edge lineage partition mismatch")
    if int(payload["canonical_pair_event_count"]) != int(payload["canonical_same_lineage_pair_count_descriptive"]) + int(payload["canonical_cross_lineage_pair_count_descriptive"]):
        raise ValueError("canonical-pair lineage partition mismatch")
    cross_contact = int(payload["radius1_living_cross_lineage_count_descriptive"])
    cross_accepted = int(payload["local_accepted_reproducer_cross_lineage_edge_count_descriptive"])
    cross_canonical = int(payload["canonical_cross_lineage_pair_count_descriptive"])
    if not (0 <= cross_canonical <= cross_accepted <= cross_contact):
        raise ValueError("raw cross-lineage funnel violates subset ordering")
    movement = [float(v) for v in payload.get("movement_displacement_world", [])]
    births = [float(v) for v in payload.get("birth_displacement_world", [])]
    birth_cells = [int(v) for v in payload.get("birth_cell_offset_chebyshev", [])]
    if len(movement) != int(payload["realized_existing_entity_movement_count"]) or any(v <= 0.0 for v in movement):
        raise ValueError("movement displacement accounting mismatch")
    if len(births) != int(payload["birth_event_count"]) or len(birth_cells) != int(payload["birth_event_count"]):
        raise ValueError("birth displacement accounting mismatch")
    if any(v < 0.0 for v in births) or any(v < 0 for v in birth_cells):
        raise ValueError("negative displacement in raw")
    if int(payload["movement_cell_transition_count"]) > int(payload["realized_existing_entity_movement_count"]):
        raise ValueError("movement cell transitions exceed realized movements")

    pair_events = payload.get("pair_events", [])
    if len(pair_events) != int(payload["canonical_pair_event_count"]):
        raise ValueError("pair event count mismatch")
    seen: set[tuple[int, int, int]] = set()
    cross_pairs = 0
    for event in pair_events:
        a, b = int(event["parent_a_entity_id"]), int(event["parent_b_entity_id"])
        if a >= b:
            raise ValueError("canonical parent identity ordering drift")
        key = (int(event["tick"]), a, b)
        if key in seen:
            raise ValueError("canonical pair duplicated")
        seen.add(key)
        if len(event["birth_request_indices"]) != 2 or len(set(event["birth_request_indices"])) != 2:
            raise ValueError("canonical pair does not bind two accepted births")
        if int(event["body_genotype_width"]) != EXPECTED_BODY_GENOTYPE_WIDTH:
            raise ValueError("BODY genotype width drift")
        if int(event["subject_vm_structural_width"]) != EXPECTED_SUBJECT_VM_STRUCTURAL_WIDTH:
            raise ValueError("SubjectVM structural width drift")
        if int(event["periodic_chebyshev_cell_distance_descriptive"]) > 1:
            raise ValueError("canonical pair violates locality")
        body = int(event["body_differing_locus_count"]); svm = int(event["subject_vm_structural_differing_element_count"])
        if body < 0 or svm < 0 or bool(event["any_direct_heritable_contrast"]) != bool(body > 0 or svm > 0):
            raise ValueError("canonical pair contrast accounting mismatch")
        cross_pairs += int(not bool(event["same_legacy_lineage_descriptive"]))
    if cross_pairs != cross_canonical:
        raise ValueError("canonical cross-lineage sidecar count mismatch")
    return payload


def assess(*, target: Path, result_root: Path) -> dict[str, Any]:
    info = verify_target(target)
    execution_path = result_root / "execution.json"
    if not execution_path.is_file():
        raise FileNotFoundError("execution manifest missing")
    execution = json.loads(execution_path.read_text())
    if execution.get("schema") != EXECUTION_SCHEMA or execution.get("target_sha256") != info["target_sha256"]:
        raise ValueError("execution manifest identity mismatch")
    if int(execution.get("completed_source_count", -1)) != len(SEEDS) or int(execution.get("partial_source_count", -1)) != 0:
        raise ValueError("execution panel incomplete")
    if execution.get("scientific_assessment_performed") is not False:
        raise ValueError("execution manifest improperly assessed science")
    if list(result_root.glob("_partial_seed_*")):
        raise ValueError("partial seed directories remain; assessment forbidden")
    records = [
        _load_record(result_root / f"seed_{seed}" / "seed_result.json", expected_target=info["target_sha256"], expected_seed=seed)
        for seed in SEEDS
    ]

    movement: list[float] = []; births: list[float] = []; birth_cells: list[int] = []
    cross_contact = cross_accepted = cross_canonical = cross_canonical_svm_nonzero = 0
    contact_total = accepted_total = canonical_total = 0
    same_contact = same_accepted = same_canonical = 0
    persistent_entity_ticks = moved_count = cell_transition_count = birth_count = accepted_actor_ticks = 0
    body_cross: list[int] = []; svm_cross: list[int] = []
    for record in records:
        movement.extend(float(v) for v in record["movement_displacement_world"])
        births.extend(float(v) for v in record["birth_displacement_world"])
        birth_cells.extend(int(v) for v in record["birth_cell_offset_chebyshev"])
        persistent_entity_ticks += int(record["persistent_existing_entity_ticks"])
        moved_count += int(record["realized_existing_entity_movement_count"])
        cell_transition_count += int(record["movement_cell_transition_count"])
        birth_count += int(record["birth_event_count"])
        accepted_actor_ticks += int(record["accepted_reproduction_actor_ticks"])
        contact_total += int(record["radius1_living_contact_count"])
        same_contact += int(record["radius1_living_same_lineage_count_descriptive"])
        cross_contact += int(record["radius1_living_cross_lineage_count_descriptive"])
        accepted_total += int(record["local_accepted_reproducer_edge_count"])
        same_accepted += int(record["local_accepted_reproducer_same_lineage_edge_count_descriptive"])
        cross_accepted += int(record["local_accepted_reproducer_cross_lineage_edge_count_descriptive"])
        canonical_total += int(record["canonical_pair_event_count"])
        same_canonical += int(record["canonical_same_lineage_pair_count_descriptive"])
        cross_canonical += int(record["canonical_cross_lineage_pair_count_descriptive"])
        for event in record["pair_events"]:
            if not bool(event["same_legacy_lineage_descriptive"]):
                body_cross.append(int(event["body_differing_locus_count"]))
                svm = int(event["subject_vm_structural_differing_element_count"])
                svm_cross.append(svm)
                cross_canonical_svm_nonzero += int(svm > 0)
    classification = classify_funnel(
        cross_contact_count=cross_contact,
        cross_accepted_edge_count=cross_accepted,
        cross_canonical_pair_count=cross_canonical,
        cross_canonical_subject_vm_nonzero_count=cross_canonical_svm_nonzero,
    )
    unsigned: dict[str, Any] = {
        "schema": ASSESSMENT_SCHEMA,
        "target_sha256": info["target_sha256"],
        "source_count": len(records), "panel_complete": True,
        "ticks_per_source": TICKS, "maximum_world_steps": len(SEEDS) * TICKS,
        "persistent_existing_entity_ticks": persistent_entity_ticks,
        "realized_existing_entity_movement_count": moved_count,
        "movement_cell_transition_count": cell_transition_count,
        "realized_movement_fraction_of_persistent_entity_ticks_descriptive": (moved_count / persistent_entity_ticks if persistent_entity_ticks else None),
        "movement_cell_transition_fraction_of_realized_movements_descriptive": (cell_transition_count / moved_count if moved_count else None),
        "movement_displacement_world_distribution": _distribution_float(movement),
        "birth_event_count": birth_count,
        "birth_displacement_world_distribution": _distribution_float(births),
        "birth_cell_offset_chebyshev_distribution": _distribution_int(birth_cells),
        "accepted_reproduction_actor_ticks": accepted_actor_ticks,
        "radius1_living_contact_count": contact_total,
        "radius1_living_same_lineage_count_descriptive": same_contact,
        "radius1_living_cross_lineage_count_descriptive": cross_contact,
        "local_accepted_reproducer_edge_count": accepted_total,
        "local_accepted_reproducer_same_lineage_edge_count_descriptive": same_accepted,
        "local_accepted_reproducer_cross_lineage_edge_count_descriptive": cross_accepted,
        "canonical_pair_event_count": canonical_total,
        "canonical_same_lineage_pair_count_descriptive": same_canonical,
        "canonical_cross_lineage_pair_count_descriptive": cross_canonical,
        "cross_lineage_canonical_body_differing_locus_distribution": _distribution_int(body_cross),
        "cross_lineage_canonical_subject_vm_structural_differing_element_distribution": _distribution_int(svm_cross),
        "cross_lineage_canonical_subject_vm_nonzero_pair_count": cross_canonical_svm_nonzero,
        "classification": classification,
        "record_sha256": {str(record["seed"]): record["record_sha256"] for record in records},
        "adequacy_threshold": None, "adequacy_claim": False,
        "fitness_effect_claim": False, "automatic_mechanism_change": False,
        "selection_qualification": False, "V7_authorized": False,
        "next_component": classification["next_component"],
    }
    return {**unsigned, "assessment_sha256": canonical_sha256(unsigned)}


def main() -> None:
    parser = argparse.ArgumentParser(); parser.add_argument("--target", type=Path, required=True); parser.add_argument("--result-root", type=Path, default=RESULT_ROOT)
    args = parser.parse_args(); root = args.result_root.resolve(); output = root / "assessment.json"
    if output.exists():
        raise FileExistsError("assessment already exists; refuse overwrite")
    result = assess(target=args.target.resolve(), result_root=root)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"status": result["classification"]["status"], "cross_contact": result["radius1_living_cross_lineage_count_descriptive"], "cross_accepted": result["local_accepted_reproducer_cross_lineage_edge_count_descriptive"], "cross_canonical": result["canonical_cross_lineage_pair_count_descriptive"], "assessment_sha256": result["assessment_sha256"]}, ensure_ascii=False))

if __name__ == "__main__": main()
