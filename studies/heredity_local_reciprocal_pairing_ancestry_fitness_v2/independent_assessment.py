from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path
from typing import Any

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
sys.path.insert(0, str(STUDY))

from contract import (
    ARTIFACT_MANIFEST_SCHEMA,
    ASSESSMENT_SCHEMA,
    RESULT_ROOT,
    SEEDS,
    SEED_RESULT_SCHEMA,
    canonical_sha256,
    classify_primary_deltas,
    file_sha256,
    verify_target,
)


def _load_seed_result(path: Path, *, expected_seed: int, target_sha256: str) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if payload.get("schema") != SEED_RESULT_SCHEMA or int(payload.get("seed", -1)) != int(expected_seed):
        raise ValueError(f"seed result schema/identity mismatch: {path}")
    if payload.get("target_sha256") != target_sha256:
        raise ValueError(f"seed result target mismatch: {path}")
    digest = payload.get("record_sha256")
    unsigned = {k: v for k, v in payload.items() if k != "record_sha256"}
    if canonical_sha256(unsigned) != digest:
        raise ValueError(f"seed result canonical checksum mismatch: {path}")
    if payload.get("scientific_assessment_performed") is not False:
        raise ValueError(f"runner performed scientific assessment: {path}")
    if payload.get("selection_qualification") is not False or payload.get("V7_authorized") is not False:
        raise ValueError(f"runner exceeded claim boundary: {path}")
    exposed = bool(payload.get("common_exposure"))
    if exposed:
        if payload.get("primary_delta") is None or int(payload.get("landmark_founder_count", 0)) < 2:
            raise ValueError(f"exposed seed lacks primary/founder evidence: {path}")
        validity = payload.get("validity", {})
        required = (
            "common_source_disabled",
            "rolling_tick_start_checkpoint_exact",
            "branch_configs_equal_except_exchange_schema",
            "disabled_landmark_replay_exact_to_discarded_scout",
            "landmark_physical_birth_allocation_exact_between_arms",
            "enabled_parentage_exact_to_prospective_pairing",
            "study_local_materializer_used_both_arms",
        )
        if not all(validity.get(key) is True for key in required):
            raise ValueError(f"exposed seed validity gate failed: {path}")
        if validity.get("replay_identity_comparator") != "src/se/analysis/parity.py::_semantic_leaves exact path/type/value" or int(validity.get("replay_semantic_leaf_count", 0)) <= 0:
            raise ValueError(f"exposed seed lacks repaired replay comparator evidence: {path}")
        if validity.get("legacy_lineage_id_used") is not False:
            raise ValueError(f"legacy lineage used by ancestry estimand: {path}")
    else:
        if payload.get("primary_delta") is not None or int(payload.get("landmark_founder_count", -1)) != 0:
            raise ValueError(f"unexposed seed must not carry conditional primary: {path}")
        itt = payload.get("secondary_itt_delta", {})
        if float(itt.get("cumulative_births_per_initial", 1.0)) != 0.0 or float(itt.get("final_alive", 1.0)) != 0.0:
            raise ValueError(f"unexposed seed ITT must be structural zero: {path}")
    return payload


def assess(*, target: Path, result_root: Path) -> dict[str, Any]:
    info = verify_target(target)
    if result_root.resolve() != RESULT_ROOT.resolve():
        raise ValueError("assessment requires the frozen single-use result root")
    if list(result_root.glob("_partial_seed_*")):
        raise RuntimeError("partial source outputs exist; assessment forbidden")
    assessment_path = result_root / "assessment.json"
    manifest_path = result_root / "artifact_manifest.json"
    if assessment_path.exists() or manifest_path.exists():
        raise FileExistsError("independent assessment is single-use")

    records: list[dict[str, Any]] = []
    artifacts: list[dict[str, Any]] = []
    for seed in SEEDS:
        path = result_root / f"seed_{seed}" / "seed_result.json"
        if not path.is_file():
            raise FileNotFoundError(path)
        records.append(_load_seed_result(path, expected_seed=seed, target_sha256=info["target_sha256"]))
        artifacts.append({
            "seed": int(seed),
            "path": str(path.relative_to(result_root)),
            "sha256": file_sha256(path),
            "record_sha256": records[-1]["record_sha256"],
        })

    execution_path = result_root / "execution.json"
    if not execution_path.is_file():
        raise FileNotFoundError(execution_path)
    artifacts.append({
        "kind": "execution",
        "path": str(execution_path.relative_to(result_root)),
        "sha256": file_sha256(execution_path),
    })
    exposed = [record for record in records if record["common_exposure"]]
    primary = [float(record["primary_delta"]) for record in exposed]
    direction = classify_primary_deltas(primary)
    itt_birth = [float(record["secondary_itt_delta"]["cumulative_births_per_initial"]) for record in records]
    itt_alive = [float(record["secondary_itt_delta"]["final_alive"]) for record in records]
    mediation = [float(record["secondary_mediation_delta"]) for record in exposed]
    world_steps = sum(int(record["world_steps"]) for record in records)

    manifest: dict[str, Any] = {
        "schema": ARTIFACT_MANIFEST_SCHEMA,
        "target_sha256": info["target_sha256"],
        "source_count": len(records),
        "artifacts": artifacts,
    }
    manifest["manifest_sha256"] = canonical_sha256(manifest)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    assessment: dict[str, Any] = {
        "schema": ASSESSMENT_SCHEMA,
        "target_sha256": info["target_sha256"],
        "artifact_manifest_sha256": manifest["manifest_sha256"],
        "source_count": len(records),
        "panel_complete": len(records) == len(SEEDS),
        "world_steps_observed": int(world_steps),
        "world_step_budget_respected": int(world_steps) <= 98_368,
        "common_exposure_source_count": len(exposed),
        "common_exposure_seeds": [int(record["seed"]) for record in exposed],
        "direction_assessment": direction,
        "primary_delta_values": primary,
        "secondary_mediation_delta_values": mediation,
        "secondary_all_seed_itt": {
            "cumulative_births_per_initial_delta_mean": float(statistics.mean(itt_birth)),
            "cumulative_births_per_initial_delta_median": float(statistics.median(itt_birth)),
            "final_alive_delta_mean": float(statistics.mean(itt_alive)),
            "final_alive_delta_median": float(statistics.median(itt_alive)),
            "qualification_gate": False,
        },
        "selection_qualification": False,
        "V7_authorized": False,
        "claim_boundary": (
            "Assessment can qualify only the preregistered development-grade descendant-ancestry effect. "
            "Insufficient common exposure is not a negative effect claim; a positive effect is not Selection/V7 qualification."
        ),
        "source_summaries": [
            {
                "seed": int(record["seed"]),
                "common_exposure": bool(record["common_exposure"]),
                "first_opportunity_tick": record["first_opportunity_tick"],
                "landmark_founder_count": int(record["landmark_founder_count"]),
                "primary_delta": record["primary_delta"],
                "record_sha256": record["record_sha256"],
            }
            for record in records
        ],
    }
    assessment["assessment_sha256"] = canonical_sha256(assessment)
    assessment_path.write_text(json.dumps(assessment, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return assessment


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", required=True, type=Path)
    parser.add_argument("--result-root", type=Path, default=RESULT_ROOT)
    args = parser.parse_args()
    result = assess(target=args.target.resolve(), result_root=args.result_root.resolve())
    print(json.dumps({
        "status": result["direction_assessment"]["status"],
        "common_exposure_source_count": result["common_exposure_source_count"],
        "assessment_sha256": result["assessment_sha256"],
        "selection_qualification": result["selection_qualification"],
        "V7_authorized": result["V7_authorized"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
