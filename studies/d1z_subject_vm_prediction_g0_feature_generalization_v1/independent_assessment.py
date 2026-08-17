from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", required=True)
    parser.add_argument("--records-root", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    target = json.loads(Path(args.target).read_text(encoding="utf-8"))
    thresholds = target["parameters"]
    expected = {(int(seed), int(fold)) for seed in target["development_seeds"] for fold in target["folds"]}
    records = []
    for path in sorted(Path(args.records_root).glob("*.json")):
        value = json.loads(path.read_text(encoding="utf-8"))
        if value.get("schema") == "se-subject-vm-prediction-g0-record-v1":
            records.append(value)
    keys = {(int(r["seed"]), int(r["fold"])) for r in records}
    if keys != expected or len(records) != len(expected):
        raise SystemExit("independent assessment: record panel incomplete/duplicated")
    failed = []
    max_error = 0.0
    max_weight_error = 0.0
    for r in records:
        key = [int(r["seed"]), int(r["fold"])]
        max_error = max(max_error, float(r["heldout_abs_error"]))
        max_weight_error = max(max_weight_error, *(float(v) for v in r["learned_prediction_edge_abs_error"]))
        gates = {
            "heldout_zero_samples": int(r["heldout_direct_outcome_samples"]) == 0,
            "heldout_accuracy": float(r["heldout_abs_error"]) <= float(thresholds["heldout_abs_error_max"]),
            "heldout_direction": bool(r["heldout_direction_correct"]),
            "weights": all(float(v) <= float(thresholds["learned_weight_abs_error_max"]) for v in r["learned_prediction_edge_abs_error"]),
            "edge_cut": int(r["edge_write_cut_nonzero_count"]) == 0 and float(r["edge_write_cut_prediction"]) == 0.0,
            "feature_cut": float(r["feature_cut_prediction"]) == 0.0,
            "source_mean_adversarial": bool(r["source_mean_direction_opposes_target"]),
            "action_zero": float(r["max_abs_action_potential"]) == 0.0,
            "node_write_zero": int(r["node_learned_delta_nonzero_count"]) == 0,
            "cross_edge_zero": r["nonprediction_edge_nonzero_indices"] == [],
        }
        if not all(gates.values()):
            failed.append({"cell": key, "failed": sorted(k for k, v in gates.items() if not v)})
    summary = {
        "schema": "se-subject-vm-prediction-g0-independent-assessment-v1",
        "target_sha256": target["canonical_sha256"],
        "record_count": len(records),
        "all_gates": not failed,
        "failed_cells": failed,
        "max_heldout_abs_error": max_error,
        "max_learned_weight_abs_error": max_weight_error,
        "assessor_independent_of_experiment_assembler": True,
    }
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
