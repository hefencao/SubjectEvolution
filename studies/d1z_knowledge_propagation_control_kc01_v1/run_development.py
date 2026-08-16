from __future__ import annotations

import argparse
from pathlib import Path
import json

from se.experiments.knowledge_propagation_control_kc01 import (
    DEVELOPMENT_SEEDS,
    assemble_development,
    run_record,
    verify_target,
)
from se.experiments.subject_vm_short_paired_study import _write_json


def main() -> None:
    parser = argparse.ArgumentParser(description="Run KNOW-CONTROL-01 existing-route propagation development")
    parser.add_argument("--project", type=Path, default=Path("."))
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--output-root", type=Path, required=True)
    args = parser.parse_args()
    project = args.project.resolve()
    target_path = args.target.resolve()
    output_root = args.output_root.resolve()
    target = json.loads(target_path.read_text(encoding="utf-8"))
    verify_target(project=project, target=target_path)
    records_dir = output_root / "records"
    records_dir.mkdir(parents=True, exist_ok=True)
    records = []
    for seed in DEVELOPMENT_SEEDS:
        path = records_dir / f"seed_{seed}.json"
        if path.exists():
            row = json.loads(path.read_text(encoding="utf-8"))
            if row.get("target_sha256") != target.get("canonical_sha256"):
                raise RuntimeError(f"stale KNOW-CONTROL-01 record: {path}")
        else:
            row = run_record(project=project, seed=seed, target=target)
            _write_json(path, row)
        records.append(row)
    report = assemble_development(target=target, records=records)
    _write_json(output_root / "development_report.json", report)
    print(
        f"KNOW-CONTROL-01: {report['qualified_seed_count']}/{report['required_seed_count']} seeds | "
        f"{report['status']}"
    )


if __name__ == "__main__":
    main()
