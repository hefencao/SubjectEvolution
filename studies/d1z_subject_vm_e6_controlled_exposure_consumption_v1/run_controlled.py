"""Run the frozen controlled E6 exposure/consumption contract."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT / "src"))

from contract import REPORT_SCHEMA, STUDY_ID, evaluate_contract, verify_target


def run_contract(*, output_root: str | Path, target: str | Path) -> dict[str, object]:
    target_info = verify_target(project=PROJECT, target=Path(target))
    report = evaluate_contract()
    report["schema"] = REPORT_SCHEMA
    report["study_id"] = STUDY_ID
    report["target_sha256"] = target_info["target_sha256"]
    report["output_root_policy"] = "project-external"
    output = Path(output_root)
    output.mkdir(parents=True, exist_ok=True)
    (output / "controlled_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", required=True)
    parser.add_argument("--output-root", required=True)
    args = parser.parse_args()
    report = run_contract(output_root=args.output_root, target=args.target)
    intact = report["conditions"][0]
    print(
        json.dumps(
            {
                "study_id": STUDY_ID,
                "target_sha256": report["target_sha256"],
                "controlled_only": report["controlled_only"],
                "intact_matched": intact["scheduling"]["matched"],
                "intact_staged_rows": intact["lifecycle_before_consumption"]["staged_rows"],
                "intact_consumed_rows": intact["consumption"]["lifecycle_after_consumption"]["consumed_rows"],
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
