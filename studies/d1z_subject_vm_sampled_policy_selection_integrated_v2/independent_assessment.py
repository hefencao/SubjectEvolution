"""Single-use independent raw-only assessor for integrated Selection co-localization."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
sys.path.insert(0, str(STUDY))
from contract import ASSIGNMENTS, BLOCKS, CELLS, RESULT_SUBDIR, STUDY_ID, assemble_panel, assess_block, canonical_sha256, file_sha256, verify_target


def assess(*, target: Path, result_root: Path) -> dict:
    info = verify_target(project=PROJECT, target=target)
    if result_root.name != RESULT_SUBDIR:
        raise ValueError("wrong result root")
    if list(result_root.glob("_partial_*")):
        raise RuntimeError("partials present; assessment forbidden")
    panel_path = result_root / "panel_report.json"; manifest_path = result_root / "artifact_manifest.json"
    if panel_path.exists() or manifest_path.exists():
        raise FileExistsError("assessment artifacts already exist; no reassessment")
    artifacts = []; block_results = []
    for block in BLOCKS:
        reports = {}
        for assignment in ASSIGNMENTS:
            for cell in CELLS:
                p = result_root / f"{block['id']}__{assignment}__{cell}" / "observation_report.json"
                if not p.is_file():
                    raise FileNotFoundError(p)
                payload = json.loads(p.read_text(encoding="utf-8")); reports[(assignment, cell)] = payload
                artifacts.append({"block_id": block["id"], "assignment": assignment, "cell": cell, "path": str(p.relative_to(result_root)), "sha256": file_sha256(p)})
        block_results.append(assess_block(reports, block["id"]))
    manifest = {"schema": "se-selection-integrated-colocalization-artifact-manifest-v2", "study_id": STUDY_ID, "target_sha256": info["target_sha256"], "artifacts": artifacts}
    manifest["manifest_sha256"] = canonical_sha256(manifest); manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    panel = assemble_panel(block_results); panel["target_sha256"] = info["target_sha256"]; panel["artifact_manifest_sha256"] = manifest["manifest_sha256"]
    unsigned = dict(panel); unsigned.pop("panel_report_sha256", None); panel["panel_report_sha256"] = canonical_sha256(unsigned)
    panel_path.write_text(json.dumps(panel, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return panel


def main() -> None:
    p = argparse.ArgumentParser(); p.add_argument("--target", required=True, type=Path); p.add_argument("--result-root", required=True, type=Path)
    a = p.parse_args(); result = assess(target=a.target.resolve(), result_root=a.result_root.resolve())
    print(json.dumps({k: result[k] for k in ("status", "repeatable_across_fresh_structure_panels", "selection_qualification", "identified_pair_count", "invalid_block_count", "invalid_branch_count", "panel_report_sha256")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
