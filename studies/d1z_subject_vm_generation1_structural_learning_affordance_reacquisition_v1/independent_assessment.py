"""Single-use independent raw-only assessor for generation>=1 structural Learning reacquisition."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
sys.path.insert(0, str(STUDY))
from contract import (
    MANIFEST_SCHEMA, RESULT_SUBDIR, RUNS, STUDY_ID,
    assemble_panel, assess_run, canonical_sha256, file_sha256, verify_target,
)


def assess(*, target: Path, output_root: Path) -> dict:
    info = verify_target(project=PROJECT, target=target)
    if output_root.name != RESULT_SUBDIR:
        raise ValueError(f"output root must end with {RESULT_SUBDIR}")
    partials = sorted(output_root.glob("_partial_run_*"))
    if partials:
        raise RuntimeError("partial run directories exist; assessment forbidden")
    panel_path = output_root / "panel_report.json"
    manifest_path = output_root / "artifact_manifest.json"
    if panel_path.exists() or manifest_path.exists():
        raise FileExistsError("assessment artifacts already exist; no reassessment")
    artifacts: list[dict] = []
    assessed: list[dict] = []
    for task in RUNS:
        run_dir = output_root / f"run_{task['id']}"
        raw_path = run_dir / "observation_report.json"
        run_manifest_path = run_dir / "run_manifest.json"
        if not raw_path.is_file() or not run_manifest_path.is_file():
            raise FileNotFoundError(f"missing frozen raw artifacts for {task['id']}")
        run_manifest = json.loads(run_manifest_path.read_text(encoding="utf-8"))
        if run_manifest.get("scientific_assessment_performed") is not False:
            raise RuntimeError("runner manifest unexpectedly contains scientific assessment")
        if run_manifest.get("target_sha256") != info["target_sha256"]:
            raise RuntimeError("run manifest target identity mismatch")
        if run_manifest.get("raw_report_sha256") != file_sha256(raw_path):
            raise RuntimeError("run manifest raw report checksum mismatch")
        raw = json.loads(raw_path.read_text(encoding="utf-8"))
        assessed.append(assess_run(raw, task))
        artifacts.extend([
            {
                "run_id": task["id"],
                "kind": "observation_report",
                "path": str(raw_path.relative_to(output_root)),
                "sha256": file_sha256(raw_path),
            },
            {
                "run_id": task["id"],
                "kind": "run_manifest",
                "path": str(run_manifest_path.relative_to(output_root)),
                "sha256": file_sha256(run_manifest_path),
            },
        ])
    manifest = {
        "schema": MANIFEST_SCHEMA,
        "study_id": STUDY_ID,
        "target_sha256": info["target_sha256"],
        "artifacts": artifacts,
    }
    manifest["manifest_sha256"] = canonical_sha256(manifest)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    panel = assemble_panel(assessed)
    panel["target_sha256"] = info["target_sha256"]
    panel["artifact_manifest_sha256"] = manifest["manifest_sha256"]
    panel["raw_only_assessment"] = True
    panel["requested_or_resolved_worker_count_used_in_assessment"] = False
    unsigned = dict(panel)
    panel["panel_report_sha256"] = canonical_sha256(unsigned)
    panel_path.write_text(json.dumps(panel, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return panel


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", required=True, type=Path)
    parser.add_argument("--output-root", required=True, type=Path)
    args = parser.parse_args()
    report = assess(target=args.target.resolve(), output_root=args.output_root.resolve())
    print(json.dumps({
        "status": report["status"],
        "repeatable_across_fresh_structure_panels": report["repeatable_across_fresh_structure_panels"],
        "generation1_structural_learning_affordance_reacquisition_supported": report["generation1_structural_learning_affordance_reacquisition_supported"],
        "invalid_run_count": report["invalid_run_count"],
        "panel_report_sha256": report["panel_report_sha256"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
