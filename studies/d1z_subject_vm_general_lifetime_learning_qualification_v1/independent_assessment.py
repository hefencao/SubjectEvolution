"""Independent raw-only Q1-Q5 and cohort assessment."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
sys.path.insert(0, str(STUDY))
from contract import CONDITIONS, PANEL_SEEDS, RESULT_SUBDIR, assemble_panel, assess_pair, canonical_sha256, verify_target


def assess(*, target: Path, output_root: Path) -> dict:
    target_info = verify_target(project=PROJECT, target=target)
    if output_root.name != RESULT_SUBDIR:
        raise ValueError(f"output root must end with {RESULT_SUBDIR}")
    partials = sorted(output_root.glob("_partial_seed_*"))
    if partials:
        raise RuntimeError("partial seed directories exist; assessment forbidden")
    pairs = []
    for seed in PANEL_SEEDS:
        pair_dir = output_root / f"seed_{seed}"
        manifest_path = pair_dir / "pair_manifest.json"
        if not manifest_path.is_file():
            raise RuntimeError(f"missing pair manifest for seed {seed}")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest.get("scientific_assessment_performed") is not False:
            raise RuntimeError("runner manifest unexpectedly contains scientific assessment")
        arms = {}
        for condition in CONDITIONS:
            report_path = pair_dir / condition / "observation_report.json"
            if not report_path.is_file():
                raise RuntimeError(f"missing raw arm report: {report_path}")
            arms[condition] = json.loads(report_path.read_text(encoding="utf-8"))
        pairs.append(assess_pair(arms["intact"], arms["feedback_plasticity_write_cut"]))
    report = assemble_panel(pairs)
    report["target_sha256"] = target_info["target_sha256"]
    report["raw_only_assessment"] = True
    report["requested_or_resolved_worker_count_used_in_assessment"] = False
    unsigned = dict(report)
    report["panel_report_sha256"] = canonical_sha256(unsigned)
    path = output_root / "panel_report.json"
    if path.exists():
        raise FileExistsError("panel report already exists; assessment is single-use")
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", required=True, type=Path)
    parser.add_argument("--output-root", required=True, type=Path)
    args = parser.parse_args()
    report = assess(target=args.target.resolve(), output_root=args.output_root.resolve())
    print(json.dumps({
        "status": report["status"],
        "repeatable_across_fresh_cohorts": report["repeatable_across_fresh_cohorts"],
        "evaluable_pair_count": report["evaluable_pair_count"],
        "identified_pair_count": report["identified_pair_count"],
        "panel_report_sha256": report["panel_report_sha256"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
