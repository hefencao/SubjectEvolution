"""Run the deterministic parameterized evaluation-context contract check."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT / "src"))

from contract import STUDY_ID, evaluate_contract, verify_target  # noqa: E402


def run_contract(*, output_root: str | Path, target: str | Path) -> dict[str, object]:
    target_info = verify_target(project=PROJECT, target=Path(target))
    report = evaluate_contract()
    report["target_sha256"] = target_info["target_sha256"]
    report["output_root_policy"] = "project-external"
    output = Path(output_root)
    output.mkdir(parents=True, exist_ok=True)
    (output / "contract_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", required=True)
    parser.add_argument("--output-root", required=True)
    args = parser.parse_args()
    report = run_contract(output_root=args.output_root, target=args.target)
    print(
        json.dumps(
            {
                "study_id": STUDY_ID,
                "target_sha256": report["target_sha256"],
                "contract_validation_only": report["contract_validation_only"],
                "e4_reason": report["positive_context"]["e4_reason"],
                "fail_closed": report["fail_closed_controls"],
                "legacy_disabled_equivalence": report["legacy_disabled_equivalence"][
                    "padded_equivalent"
                ],
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
