"""Independent raw-only assessment for the frozen source-recall natural-use panel."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
sys.path.insert(0, str(STUDY))
from contract import CONDITIONS, PANEL_SEEDS, assemble_panel, assess_pair, canonical_sha256, verify_target


def assess(*, target: Path, raw_root: Path, output: Path) -> dict:
    target_info = verify_target(project=PROJECT, target=target)
    if output.exists():
        raise FileExistsError(output)
    pairs = []
    for seed in PANEL_SEEDS:
        reports = {}
        for condition in CONDITIONS:
            path = raw_root / f"seed_{seed}" / condition / "arm_report.json"
            if not path.is_file():
                raise FileNotFoundError(path)
            reports[condition] = json.loads(path.read_text(encoding="utf-8"))
        pairs.append(assess_pair(reports["intact"], reports["source_recall_match_neural_cut"]))
    report = assemble_panel(pairs)
    report["target_sha256"] = target_info["target_sha256"]
    report["raw_root"] = str(raw_root)
    report["assessment_reads_raw_only"] = True
    report["panel_report_sha256"] = canonical_sha256(report)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--raw-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = assess(target=args.target.resolve(), raw_root=args.raw_root.resolve(), output=args.output.resolve())
    print(json.dumps({k: report[k] for k in ["panel_seed_count", "structural_supply_source_count", "exact_match_exposure_source_count", "direct_action_potential_manifestation_source_count", "eligibility_manifestation_source_count", "learned_state_divergence_source_count", "strict_later_readback_source_count", "panel_report_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
