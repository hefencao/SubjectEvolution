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
    classify_supply,
    verify_target,
)


def _distribution(values: list[int]) -> dict[str, Any] | None:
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
    seen: set[tuple[int, int, int]] = set()
    for event in payload.get("pair_events", []):
        if int(event["body_genotype_width"]) != EXPECTED_BODY_GENOTYPE_WIDTH:
            raise ValueError("BODY genotype width drift in raw")
        if int(event["subject_vm_structural_width"]) != EXPECTED_SUBJECT_VM_STRUCTURAL_WIDTH:
            raise ValueError("SubjectVM structural width drift in raw")
        a, b = int(event["parent_a_entity_id"]), int(event["parent_b_entity_id"])
        if a >= b:
            raise ValueError("raw pair stable identity is not canonical")
        key = (int(event["tick"]), a, b)
        if key in seen:
            raise ValueError("raw canonical pair event duplicated")
        seen.add(key)
        if len(event["birth_request_indices"]) != 2 or len(set(event["birth_request_indices"])) != 2:
            raise ValueError("raw reciprocal pair does not bind two accepted birth requests")
        body = int(event["body_differing_locus_count"])
        svm = int(event["subject_vm_structural_differing_element_count"])
        if bool(event["any_direct_heritable_contrast"]) != bool(body > 0 or svm > 0):
            raise ValueError("raw direct-contrast flag mismatch")
        if int(event["periodic_chebyshev_cell_distance_descriptive"]) > 1:
            raise ValueError("raw pair violates production locality")
    if int(payload.get("canonical_pair_event_count", -1)) != len(payload.get("pair_events", [])):
        raise ValueError("raw pair-event count mismatch")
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
        raise ValueError("runner execution manifest improperly assessed science")
    if list(result_root.glob("_partial_seed_*")):
        raise ValueError("partial seed directories remain; assessment forbidden")

    records = [
        _load_record(result_root / f"seed_{seed}" / "seed_result.json", expected_target=info["target_sha256"], expected_seed=seed)
        for seed in SEEDS
    ]
    body: list[int] = []
    svm: list[int] = []
    same_lineage = 0
    ticks_with_pair = 0
    accepted = 0
    seeds_with_pair = 0
    for record in records:
        events = record["pair_events"]
        seeds_with_pair += int(bool(events))
        ticks_with_pair += int(record["ticks_with_at_least_one_canonical_pair"])
        accepted += int(record["accepted_reproduction_actor_ticks"])
        for event in events:
            body.append(int(event["body_differing_locus_count"]))
            svm.append(int(event["subject_vm_structural_differing_element_count"]))
            same_lineage += int(bool(event["same_legacy_lineage_descriptive"]))
    classification = classify_supply(body, svm)
    unsigned: dict[str, Any] = {
        "schema": ASSESSMENT_SCHEMA,
        "target_sha256": info["target_sha256"],
        "source_count": len(records),
        "panel_complete": True,
        "ticks_per_source": TICKS,
        "maximum_world_steps": len(SEEDS) * TICKS,
        "accepted_reproduction_actor_ticks": accepted,
        "seeds_with_at_least_one_canonical_pair": seeds_with_pair,
        "ticks_with_at_least_one_canonical_pair": ticks_with_pair,
        "body_differing_locus_distribution": _distribution(body),
        "subject_vm_structural_differing_element_distribution": _distribution(svm),
        "same_legacy_lineage_pair_count_descriptive": same_lineage,
        "different_legacy_lineage_pair_count_descriptive": len(body) - same_lineage,
        "classification": classification,
        "record_sha256": {str(record["seed"]): record["record_sha256"] for record in records},
        "adequacy_threshold": None,
        "adequacy_claim": False,
        "fitness_effect_claim": False,
        "automatic_mechanism_change": False,
        "selection_qualification": False,
        "V7_authorized": False,
        "next_component": classification["next_component"],
    }
    return {**unsigned, "assessment_sha256": canonical_sha256(unsigned)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--result-root", type=Path, default=RESULT_ROOT)
    args = parser.parse_args()
    root = args.result_root.resolve()
    output = root / "assessment.json"
    if output.exists():
        raise FileExistsError("assessment already exists; refuse overwrite")
    result = assess(target=args.target.resolve(), result_root=root)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"status": result["classification"]["status"], "pair_count": result["classification"]["canonical_pair_event_count"], "assessment_sha256": result["assessment_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
