"""Observer-only trajectory-matched comparison of frozen G4 reversal and G5 geometry.

This is descriptive root-cause triage, not a qualification gate.  It pairs the
same frozen G4 formal seeds / intact RNG trajectories with G5's corrected
eligibility decomposition and reports simple associations without feeding any
observer result back into a Subject Graph.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.experiments.subject_vm_short_paired_study import _sha256_file, _write_json

SCHEMA = "se-subject-vm-g4-g5-reversal-root-cause-comparison-v1"


def _pearson(x: list[float], y: list[float]) -> float:
    a = np.asarray(x, dtype=np.float64)
    b = np.asarray(y, dtype=np.float64)
    if a.size != b.size or a.size < 2:
        raise ValueError("paired root-cause comparison requires aligned samples")
    ac = a - float(np.mean(a))
    bc = b - float(np.mean(b))
    den = float(np.sqrt(np.sum(ac * ac) * np.sum(bc * bc)))
    return float(np.sum(ac * bc) / den) if den > 0.0 else 0.0


def compare(g4: dict[str, Any], g5: dict[str, Any]) -> dict[str, Any]:
    g5_rows = {
        (int(record["seed"]), name): payload
        for record in g5["records"]
        for name, payload in record["schemes"].items()
    }
    pairs: list[dict[str, Any]] = []
    forward_diffs: list[float] = []
    legacy_ratio_diffs: list[float] = []
    for record in g4["records"]:
        seed = int(record["seed"])
        for name, arms in record["schemes"].items():
            intact = arms["intact"]
            geometry = g5_rows[(seed, name)]["geometry_probe"]
            old_probe = intact["eligibility_history_probe"]
            old_ratio = float(old_probe["mean_abs_history_eligibility"]) / max(
                float(old_probe["mean_abs_terminal_increment"]), 1e-12
            )
            forward_diffs.extend([
                abs(float(intact["pre_forward"]["correct_probability_mean"]) - float(g5_rows[(seed, name)]["pre_forward"]["correct_probability_mean"])),
                abs(float(intact["post_forward"]["correct_probability_mean"]) - float(g5_rows[(seed, name)]["post_forward"]["correct_probability_mean"])),
                abs(float(intact["forward_gain"]) - float(g5_rows[(seed, name)]["forward_gain"])),
            ])
            legacy_ratio_diffs.append(abs(old_ratio - float(geometry["legacy_history_to_terminal_ratio"])))
            pairs.append({
                "seed": seed,
                "scheme": name,
                "pre_reversal_correct_probability": float(intact["pre_reversed"]["correct_probability_mean"]),
                "reversal_phase_correct_fraction": float(intact["phase2"]["correct_fraction"]),
                "reversal_gain": float(intact["reversal_gain"]),
                "post_reversal_correct_probability": float(intact["post_reversed"]["correct_probability_mean"]),
                "old_mapping_probability_after_reversal": float(intact["forward_after_reversal"]["correct_probability_mean"]),
                "corrected_history_to_terminal_ratio": float(geometry["corrected_history_to_terminal_ratio"]),
                "corrected_history_dominance_fraction": float(geometry["corrected_history_dominance_fraction"]),
                "fast_basis_recency_ratio_gap": float(geometry["fast_to_slow_terminal_abs_ratio"] - geometry["fast_to_slow_history_abs_ratio"]),
                "forward_terminal_sampled_probability_mean": float(geometry["terminal_sampled_probability_mean"]),
                "forward_hidden_sampled_probability_mean": float(geometry["hidden_sampled_probability_mean"]),
            })

    outcome = [row["reversal_gain"] for row in pairs]
    candidate_metrics = (
        "pre_reversal_correct_probability",
        "reversal_phase_correct_fraction",
        "corrected_history_to_terminal_ratio",
        "corrected_history_dominance_fraction",
        "fast_basis_recency_ratio_gap",
        "forward_terminal_sampled_probability_mean",
        "forward_hidden_sampled_probability_mean",
    )
    associations = {
        metric: _pearson([row[metric] for row in pairs], outcome)
        for metric in candidate_metrics
    }
    return {
        "schema": SCHEMA,
        "pair_count": len(pairs),
        "trajectory_match": {
            "formal_seed_panels_identical": sorted(int(x) for x in g4["parameters"]["seeds"]) == sorted(int(x) for x in g5["parameters"]["seeds"]),
            "max_forward_metric_abs_diff": max(forward_diffs, default=0.0),
            "max_legacy_probe_ratio_abs_diff": max(legacy_ratio_diffs, default=0.0),
        },
        "descriptive_pearson_with_reversal_gain": associations,
        "descriptive_ranges": {
            metric: [
                float(min(row[metric] for row in pairs)),
                float(max(row[metric] for row in pairs)),
            ]
            for metric in candidate_metrics
        },
        "pairs": pairs,
        "interpretation_boundary": {
            "causal_claim": False,
            "independent_samples_claim": False,
            "observer_result_writes_back": False,
            "use": "root-cause triage only; choose the next controlled mechanism test without changing G4/G5 qualification",
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--g4-report", required=True)
    parser.add_argument("--g5-report", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    g4_path = Path(args.g4_report).resolve()
    g5_path = Path(args.g5_report).resolve()
    g4 = json.loads(g4_path.read_text(encoding="utf-8"))
    g5 = json.loads(g5_path.read_text(encoding="utf-8"))
    result = compare(g4, g5)
    result["g4_report_sha256"] = _sha256_file(g4_path)
    result["g5_report_sha256"] = _sha256_file(g5_path)
    _write_json(Path(args.output).resolve(), result)
    print(json.dumps({
        "pair_count": result["pair_count"],
        "trajectory_match": result["trajectory_match"],
        "associations": result["descriptive_pearson_with_reversal_gain"],
    }, indent=2))


if __name__ == "__main__":
    main()
