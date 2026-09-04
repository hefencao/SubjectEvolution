from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path
from typing import Any

from contract import (
    ARTIFACT_MANIFEST_SCHEMA,
    ASSESSMENT_SCHEMA,
    BREADTH_METRICS,
    CURRENTNESS_METRICS,
    EXECUTION_SCHEMA,
    REFERENCE_AGE_BUCKETS,
    RESULT_ROOT,
    SEEDS,
    SEED_RESULT_SCHEMA,
    canonical_sha256,
    file_sha256,
    verify_target,
)
from recorder import METRICS


def load_seed(path: Path, seed: int, target_sha: str) -> dict[str, Any]:
    data = json.loads(path.read_text())
    record_sha = data.get("record_sha256")
    unsigned = {k: v for k, v in data.items() if k != "record_sha256"}
    if (
        data.get("schema") != SEED_RESULT_SCHEMA
        or data.get("seed") != seed
        or data.get("target_sha256") != target_sha
    ):
        raise ValueError(f"seed identity drift {seed}")
    if canonical_sha256(unsigned) != record_sha:
        raise ValueError(f"seed checksum drift {seed}")
    if (
        data.get("world_steps") != 1024
        or data.get("fixed_window_complete") is not True
        or data.get("scientific_assessment_performed") is not False
    ):
        raise ValueError(f"seed execution-contract drift {seed}")
    diagnostic = data["diagnostic"]
    counts = diagnostic["counts"]
    if tuple(counts) != METRICS:
        raise ValueError(f"seed metric schema drift {seed}")
    if any(int(value) != 0 for value in diagnostic["alignment"].values()):
        raise ValueError(f"seed recorder alignment drift {seed}")
    if diagnostic["movement_calls"] != 1024 or data["bearing_cut_audit"]["calls"] != 1024:
        raise ValueError(f"seed recorder/cut call-count drift {seed}")
    if int(counts["movement_requested"]) != int(data["bearing_cut_audit"]["requested_rows"]):
        raise ValueError(f"seed requested alignment drift {seed}")
    if int(counts["movement_current_observed"]) != int(
        data["bearing_cut_audit"]["current_observed_rows"]
    ):
        raise ValueError(f"seed current-observed alignment drift {seed}")
    if int(counts["movement_valid_target"]) != int(data["bearing_cut_audit"]["valid_target_rows"]):
        raise ValueError(f"seed valid-target alignment drift {seed}")
    if int(counts["move_social_single_external_selected_present"]) != int(
        counts["move_social_direct_external_bound"]
    ):
        raise ValueError(f"seed external selected-present/direct-bound drift {seed}")
    if (
        int(counts["move_social_direct_external_bound"])
        + int(counts["move_social_objective_item_external_bound"])
        + int(counts["move_social_other_external_bound"])
        != int(counts["move_social_external_bound"])
    ):
        raise ValueError(f"seed external binding-source partition drift {seed}")
    if int(counts["move_social_external_bound_current"]) + int(
        counts["move_social_external_bound_retained_only"]
    ) != int(counts["move_social_external_bound"]):
        raise ValueError(f"seed external bound currentness partition drift {seed}")
    if int(counts["movement_requested_external_prebind_current"]) + int(
        counts["movement_requested_external_prebind_retained_only"]
    ) != int(counts["movement_requested_external"]):
        raise ValueError(f"seed requested external currentness partition drift {seed}")
    external_hist = diagnostic["external_bound_age_histogram"]
    requested_hist = diagnostic["requested_external_age_histogram"]
    if len(external_hist) != REFERENCE_AGE_BUCKETS or len(requested_hist) != REFERENCE_AGE_BUCKETS:
        raise ValueError(f"seed reference-age histogram drift {seed}")
    if sum(int(v) for v in external_hist) != int(counts["move_social_external_bound"]):
        raise ValueError(f"seed external age histogram total drift {seed}")
    if sum(int(v) for v in requested_hist) != int(counts["movement_requested_external"]):
        raise ValueError(f"seed requested age histogram total drift {seed}")
    return data


def summary(values: list[int]) -> dict[str, float | int]:
    return {
        "count": len(values),
        "min": min(values) if values else 0,
        "median": float(statistics.median(values)) if values else 0.0,
        "mean": float(statistics.fmean(values)) if values else 0.0,
        "max": max(values) if values else 0,
    }


def assess(*, target: Path, result_root: Path) -> dict[str, Any]:
    if result_root.resolve() != RESULT_ROOT.resolve():
        raise ValueError("assessor requires frozen result root")
    assessment_path = result_root / "assessment.json"
    manifest_path = result_root / "artifact_manifest.json"
    if assessment_path.exists() or manifest_path.exists():
        raise FileExistsError("independent assessment is single-use")
    target_info = verify_target(target)
    records: list[dict[str, Any]] = []
    artifacts: list[dict[str, Any]] = []
    for seed in SEEDS:
        path = result_root / f"seed_{seed}" / "seed_result.json"
        if not path.is_file():
            raise FileNotFoundError(path)
        data = load_seed(path, seed, target_info["target_sha256"])
        records.append(data)
        artifacts.append(
            {
                "seed": seed,
                "path": str(path.relative_to(result_root)),
                "sha256": file_sha256(path),
                "record_sha256": data["record_sha256"],
            }
        )
    execution_path = result_root / "execution.json"
    execution = json.loads(execution_path.read_text())
    if (
        execution.get("schema") != EXECUTION_SCHEMA
        or execution.get("target_sha256") != target_info["target_sha256"]
        or execution.get("completed_source_count") != len(SEEDS)
        or execution.get("partial_source_count") != 0
        or execution.get("world_steps_observed") != 32768
        or execution.get("scientific_assessment_performed") is not False
    ):
        raise ValueError("execution identity/completeness drift")
    artifacts.append({"path": "execution.json", "sha256": file_sha256(execution_path)})

    row_totals = {
        metric: sum(int(record["diagnostic"]["counts"][metric]) for record in records)
        for metric in METRICS
    }
    source_support = {
        metric: sum(int(record["diagnostic"]["counts"][metric]) > 0 for record in records)
        for metric in METRICS
    }
    first_hit_summaries = {}
    for metric in METRICS:
        ticks = [
            int(record["diagnostic"]["first_hit_tick"][metric])
            for record in records
            if record["diagnostic"]["first_hit_tick"][metric] is not None
        ]
        first_hit_summaries[metric] = summary(ticks)

    move_support = int(source_support[BREADTH_METRICS["move_social_candidate"]])
    supply_support = int(source_support[BREADTH_METRICS["external_reference_supply"]])
    selection_support = int(source_support[BREADTH_METRICS["graph_external_selection"]])
    joint_support = int(source_support[BREADTH_METRICS["same_record_external_selection_present"]])
    direct_external_bound_support = int(source_support[BREADTH_METRICS["direct_external_bound"]])
    external_bound_support = int(source_support[BREADTH_METRICS["external_bound_all_routes"]])
    if joint_support != direct_external_bound_support:
        raise ValueError("joint selected-present/direct-external-bound source parity drift")
    if supply_support > move_support or selection_support > move_support:
        raise ValueError("breadth support exceeds MOVE_SOCIAL candidate source support")
    if joint_support > min(supply_support, selection_support):
        raise ValueError("joint breadth support exceeds factor support")

    supply_loss = move_support - supply_support
    selection_loss = move_support - selection_support
    if supply_support < selection_support:
        breadth_classification = "EXTERNAL_REFERENCE_SUPPLY_SUPPORT_BREADTH_SCARCER_THAN_GRAPH_EXTERNAL_SELECTION"
    elif selection_support < supply_support:
        breadth_classification = "GRAPH_EXTERNAL_SELECTION_SUPPORT_BREADTH_SCARCER_THAN_EXTERNAL_REFERENCE_SUPPLY"
    else:
        breadth_classification = "EXTERNAL_REFERENCE_SUPPLY_AND_GRAPH_SELECTION_SUPPORT_BREADTH_TIED"
    classification = f"DIAGNOSTIC_COMPLETE_{breadth_classification}"
    joint_alignment_gap = min(supply_support, selection_support) - joint_support

    external_bound_hist = [
        sum(int(record["diagnostic"]["external_bound_age_histogram"][index]) for record in records)
        for index in range(REFERENCE_AGE_BUCKETS)
    ]
    requested_external_hist = [
        sum(
            int(record["diagnostic"]["requested_external_age_histogram"][index])
            for record in records
        )
        for index in range(REFERENCE_AGE_BUCKETS)
    ]
    bearing_totals = {
        name: sum(int(record["bearing_cut_audit"][name]) for record in records)
        for name in records[0]["bearing_cut_audit"]
    }
    max_pending_prebind = max(int(record["diagnostic"]["max_pending_prebind_records"]) for record in records)
    max_pending_candidate = max(
        int(record["diagnostic"]["max_pending_candidate_records"]) for record in records
    )

    unsigned_manifest = {
        "schema": ARTIFACT_MANIFEST_SCHEMA,
        "target_sha256": target_info["target_sha256"],
        "source_count": len(records),
        "artifacts": artifacts,
    }
    manifest = {
        **unsigned_manifest,
        "canonical_sha256": canonical_sha256(unsigned_manifest),
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")

    unsigned = {
        "schema": ASSESSMENT_SCHEMA,
        "target_sha256": target_info["target_sha256"],
        "classification": classification,
        "breadth_classification": breadth_classification,
        "source_count": len(records),
        "source_support_counts": source_support,
        "row_totals": row_totals,
        "breadth_factor_source_support": {
            "move_social_candidate": move_support,
            "external_reference_supply": supply_support,
            "graph_external_selection": selection_support,
            "same_record_external_selection_present": joint_support,
            "direct_external_bound": direct_external_bound_support,
            "external_bound_all_routes": external_bound_support,
        },
        "breadth_losses_from_move_social_source_support": {
            "external_reference_supply_loss": supply_loss,
            "graph_external_selection_loss": selection_loss,
        },
        "joint_alignment_gap_source_count": joint_alignment_gap,
        "breadth_rule_is_diagnostic_not_causal_repair": True,
        "first_hit_tick_summaries": first_hit_summaries,
        "currentness_source_support": {
            name: int(source_support[metric]) for name, metric in CURRENTNESS_METRICS.items()
        },
        "currentness_row_totals": {
            name: int(row_totals[metric]) for name, metric in CURRENTNESS_METRICS.items()
        },
        "external_bound_age_histogram": external_bound_hist,
        "requested_external_age_histogram": requested_external_hist,
        "external_binding_route_source_support": {
            "direct_entity_port": int(source_support["move_social_direct_external_bound"]),
            "objective_item_continuation": int(source_support["move_social_objective_item_external_bound"]),
            "other": int(source_support["move_social_other_external_bound"]),
        },
        "external_binding_route_row_totals": {
            "direct_entity_port": int(row_totals["move_social_direct_external_bound"]),
            "objective_item_continuation": int(row_totals["move_social_objective_item_external_bound"]),
            "other": int(row_totals["move_social_other_external_bound"]),
        },
        "candidate_route_accounting_totals": {
            name: sum(
                int(record["diagnostic"]["candidate_route_accounting_totals"][name])
                for record in records
            )
            for name in records[0]["diagnostic"]["candidate_route_accounting_totals"]
        },
        "ordinary_match_row_totals": {
            "unbound": int(row_totals["ordinary_match_move_social_unbound"]),
            "external": int(row_totals["ordinary_match_move_social_external"]),
            "self": int(row_totals["ordinary_match_move_social_self"]),
        },
        "self_reference_source_support": {
            "move_social_self_bound": int(source_support["move_social_self_bound"]),
            "movement_requested_self": int(source_support["movement_requested_self"]),
            "movement_target_is_self": int(source_support["movement_target_is_self"]),
        },
        "self_reference_row_totals": {
            "move_social_self_bound": int(row_totals["move_social_self_bound"]),
            "movement_requested_self": int(row_totals["movement_requested_self"]),
            "movement_target_is_self": int(row_totals["movement_target_is_self"]),
        },
        "prebind_to_movement_currentness_cross": {
            "requested_external_prebind_current_and_current": int(
                row_totals["movement_requested_external_prebind_current_and_current"]
            ),
            "requested_external_prebind_current_but_not_current": int(
                row_totals["movement_requested_external_prebind_current_but_not_current"]
            ),
            "requested_external_prebind_retained_and_current": int(
                row_totals["movement_requested_external_prebind_retained_and_current"]
            ),
            "requested_external_prebind_retained_and_not_current": int(
                row_totals["movement_requested_external_prebind_retained_and_not_current"]
            ),
        },
        "bearing_cut_totals": bearing_totals,
        "max_pending_prebind_records": max_pending_prebind,
        "max_pending_candidate_records": max_pending_candidate,
        "historical_421_move_social_source_count_descriptive_only": 30,
        "historical_421_target_bound_source_count_descriptive_only": 12,
        "mechanical_5430001_is_scientific_evidence": False,
        "secondary_can_redefine_breadth_rule": False,
        "contact_effect_requalification": False,
        "policy_or_parameter_repair_authorized": False,
        "target_or_mate_selector_authorized": False,
        "selection_qualification": False,
        "V7_authorized": False,
        "artifact_manifest_canonical_sha256": manifest["canonical_sha256"],
    }
    result = {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}
    assessment_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    return result


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", type=Path, required=True)
    ap.add_argument("--result-root", type=Path, required=True)
    args = ap.parse_args()
    result = assess(target=args.target.resolve(), result_root=args.result_root.resolve())
    print(
        json.dumps(
            {
                "classification": result["classification"],
                "canonical_sha256": result["canonical_sha256"],
            }
        )
    )


if __name__ == "__main__":
    main()
