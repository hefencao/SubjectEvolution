from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
from pathlib import Path

from se.experiments.subject_vm_prediction_g0_feature_generalization import (
    DEVELOPMENT_SEEDS,
    FOLDS,
    assemble,
    run_record,
    verify_target,
)
from se.experiments.subject_vm_short_paired_study import _write_json


def _one(seed: int, fold: int, target: dict) -> tuple[int, int, dict]:
    return seed, fold, run_record(seed=seed, fold=fold, target=target)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", default=".")
    parser.add_argument("--target", required=True)
    parser.add_argument("--output-root", required=True)
    parser.add_argument("--max-workers", type=int, default=4)
    args = parser.parse_args()
    project = Path(args.project).resolve()
    target_path = Path(args.target).resolve()
    output_root = Path(args.output_root).resolve()
    output_root.mkdir(parents=True, exist_ok=True)
    records_dir = output_root / "records"
    records_dir.mkdir(exist_ok=True)
    verify_target(project=project, target=target_path)
    target = json.loads(target_path.read_text(encoding="utf-8"))
    pending = []
    for seed in DEVELOPMENT_SEEDS:
        for fold in FOLDS:
            path = records_dir / f"seed_{seed}_fold_{fold}.json"
            if path.is_file():
                value = json.loads(path.read_text(encoding="utf-8"))
                if value.get("target_sha256") == target.get("canonical_sha256"):
                    continue
            pending.append((seed, fold, path))
    with ProcessPoolExecutor(max_workers=max(1, int(args.max_workers))) as pool:
        futures = {
            pool.submit(_one, seed, fold, target): (seed, fold, path)
            for seed, fold, path in pending
        }
        for future in as_completed(futures):
            seed, fold, path = futures[future]
            _, _, record = future.result()
            _write_json(path, record)
            print(f"OK {seed} fold={fold}", flush=True)
    report = assemble(
        target=target_path,
        input_root=records_dir,
        output=output_root / "development_report.json",
    )
    _write_json(
        output_root / "execution.json",
        {
            "schema": "se-subject-vm-prediction-g0-execution-v1",
            "target_sha256": target["canonical_sha256"],
            "record_count": report["record_count"],
            "max_workers": int(args.max_workers),
        },
    )
    print(json.dumps({
        "status": "COMPLETE",
        "record_count": report["record_count"],
        "supported_cell_count": report["supported_cell_count"],
        "development_supported": report["development_supported"],
    }))


if __name__ == "__main__":
    main()
