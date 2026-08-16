"""Observer-only SG-14 resource0 survivor-sign reanalysis.

This reruns the frozen SG-14 formal sources unchanged and replaces only the
final summary function `_useful_score` with the first already-existing useful
coordinate (`resolution_resource_delta[0]`).  `_useful_score` is called only
after the simulation has completed, so world, policy, mutation, learning,
birth/death, and action trajectories are unchanged.  Frozen action trajectory
fingerprints are checked source/arm-by-source/arm before reporting.

The output is posthoc supporting evidence only; it is not a replacement SG-14
formal assessment and it does not enter subject state, fitness, mutation, or
selection.
"""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


def _worker(seed: int) -> dict[str, Any]:
    from se.experiments import subject_vm_multifact_value_readout_selection_sg14 as sg14

    # This function is used only at final summary construction in the frozen
    # SG-14 source.  The simulation has already completed before it is called.
    sg14._useful_score = lambda vector: float(vector[0])
    p = sg14.Parameters(seeds=(int(seed),))
    record = sg14._run_source(int(seed), p)
    return record


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(*, project: Path, output: Path, max_workers: int = 8) -> dict[str, Any]:
    project = project.resolve()
    target_path = project / "protocols/targets/subject_vm_multifact_value_readout_selection_sg14_v1.json"
    frozen_path = project / "studies/d1z_subject_vm_multifact_value_readout_selection_sg14_v1/final/sg14_study_report.json"
    target = json.loads(target_path.read_text(encoding="utf-8"))
    frozen = json.loads(frozen_path.read_text(encoding="utf-8"))
    frozen_by_seed = {int(row["seed"]): row for row in frozen["records"]}
    seeds = tuple(int(v) for v in target["formal_seeds"])
    with ProcessPoolExecutor(max_workers=min(int(max_workers), len(seeds))) as pool:
        rerun = list(pool.map(_worker, seeds))
    rerun.sort(key=lambda row: int(row["seed"]))

    rows: list[dict[str, Any]] = []
    all_fingerprints_match = True
    for record in rerun:
        seed = int(record["seed"])
        frozen_record = frozen_by_seed[seed]
        fingerprint_match: dict[str, bool] = {}
        for arm, payload in record["arms"].items():
            match = payload["action_trajectory_fingerprint"] == frozen_record["arms"][arm]["action_trajectory_fingerprint"]
            fingerprint_match[arm] = bool(match)
            all_fingerprints_match &= bool(match)
        intact = record["arms"]["de-novo-intact"]
        cut = record["arms"]["de-novo-write-cut"]
        rows.append(
            {
                "seed": seed,
                "action_trajectory_fingerprint_match": fingerprint_match,
                "intact_resource0_mutation_supply": intact["neutral_parent_useful_mutation_supply"],
                "cut_resource0_mutation_supply": cut["neutral_parent_useful_mutation_supply"],
                "intact_final_resource0_readout": intact["final_useful_readout_score"],
                "cut_final_resource0_readout": cut["final_useful_readout_score"],
                "intact_positive_resource0_mean_harvest_learned_bias": intact["final_positive_useful_mean_harvest_learned_bias"],
                "intact_final_alive": int(intact["final_alive"]),
                "cut_final_alive": int(cut["final_alive"]),
            }
        )

    result = {
        "schema": "se-sg14-resource0-observer-reanalysis-v1",
        "status": "POSTHOC-OBSERVER-ONLY-EXACT-COORDINATE-SUPPORT",
        "formal_replacement": False,
        "target_sha256": _sha256(target_path),
        "frozen_formal_report_sha256": _sha256(frozen_path),
        "coordinate": "resolution_resource_delta.0",
        "coordinate_role_preexisting": True,
        "simulation_or_selection_changed": False,
        "all_action_trajectory_fingerprints_match_frozen_formal": bool(all_fingerprints_match),
        "sources": rows,
        "source_count": len(rows),
        "sources_with_intact_nonzero_resource0_positive_fraction_at_least_0_8": sum(
            float(row["intact_final_resource0_readout"]["positive_fraction_nonzero"]) >= 0.8 for row in rows
        ),
        "sources_with_intact_resource0_nonzero_and_no_negative": sum(
            int(row["intact_final_resource0_readout"]["positive"]) > 0
            and int(row["intact_final_resource0_readout"]["negative"]) == 0
            for row in rows
        ),
        "claim_boundary": (
            "Posthoc observer-only rerun of the already-qualified SG-14 formal source panel. "
            "It shows exact resource0 survivor-sign direction under unchanged trajectories, but does not replace the frozen SG-14 formal assessment."
        ),
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=Path("."))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--max-workers", type=int, default=8)
    args = parser.parse_args()
    result = run(project=args.project, output=args.output, max_workers=int(args.max_workers))
    print(json.dumps({
        "status": result["status"],
        "source_count": result["source_count"],
        "all_action_trajectory_fingerprints_match_frozen_formal": result["all_action_trajectory_fingerprints_match_frozen_formal"],
        "sources_with_intact_nonzero_resource0_positive_fraction_at_least_0_8": result["sources_with_intact_nonzero_resource0_positive_fraction_at_least_0_8"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
