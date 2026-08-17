from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
from pathlib import Path

from se.experiments.subject_vm_prediction_candidate_interpretation_pci0 import (
    DEVELOPMENT_SEEDS,
    assemble,
    run_record,
    verify_target,
)
from se.experiments.subject_vm_short_paired_study import _write_json


def _one(seed: int, target_doc: dict) -> tuple[int, dict]:
    return int(seed), run_record(seed=int(seed), target=target_doc)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", default=".")
    parser.add_argument("--target", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--max-workers", type=int, required=True)
    args = parser.parse_args()
    if args.max_workers <= 0:
        raise SystemExit("--max-workers must be positive")
    project = Path(args.project).resolve()
    target = Path(args.target).resolve()
    output = Path(args.output).resolve()
    verify_target(project=project, target=target)
    target_doc = json.loads(target.read_text(encoding="utf-8"))
    output.mkdir(parents=True, exist_ok=True)
    raw = output / "raw"
    raw.mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=args.max_workers) as pool:
        futures = {pool.submit(_one, seed, target_doc): seed for seed in DEVELOPMENT_SEEDS}
        for future in as_completed(futures):
            seed, record = future.result()
            _write_json(raw / f"seed_{seed}.json", record)
    report = assemble(target=target, input_root=raw, output=output / "development_report.json")
    print(json.dumps({
        "status": "OK",
        "supported_seeds": report["supported_seeds"],
        "record_count": report["record_count"],
        "report_sha256": report["report_sha256"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
