"""Single-use independent raw-only assessor for integrated Selection co-localization."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
sys.path.insert(0, str(STUDY))
from contract import ASSIGNMENTS, BLOCKS, CELLS, RESULT_SUBDIR, STUDY_ID, assemble_panel, assess_block, canonical_sha256, file_sha256, verify_target, differing_intent_owners, owner_key


def _canonical_map(record: dict) -> dict[str, dict]:
    return {owner_key(item): item for item in record.get("canonical_intents", [])}


def _validate_branch_sidecar(branch: dict) -> tuple[bool, str | None]:
    if branch.get("raw_status") != "BRANCH_COMPLETE_ASSESSMENT_NOT_RUN":
        return True, None
    side = branch.get("policy_sidecar")
    if not isinstance(side, dict) or side.get("schema") != "se-subject-vm-integrated-compact-policy-sidecar-v1":
        return False, "MISSING_OR_WRONG_POLICY_SIDECAR"
    if side.get("observer_valid") is not True or side.get("invalid_reason") is not None:
        return False, str(side.get("invalid_reason") or "INVALID_POLICY_SIDECAR")
    records = list(branch.get("branch_records", []))
    first = None
    for rec in records:
        diff = list(differing_intent_owners(rec["learned"], rec["neutral"]))
        if diff:
            first = (int(rec["record_index"]), diff, rec)
            break
    b2 = side.get("B2_candidate_policy_snapshot")
    if first is None:
        if b2 is not None:
            return False, "SIDECAR_B2_WITHOUT_RAW_CANONICAL_DIVERGENCE"
        return True, None
    if not isinstance(b2, dict):
        return False, "MISSING_B2_CANDIDATE_POLICY_SNAPSHOT"
    index, diff, rec = first
    if int(b2.get("record_index", -1)) != index or list(b2.get("raw_first_divergent_owner_keys", [])) != diff:
        return False, "B2_SIDECAR_RAW_DIVERGENCE_MISMATCH"
    lm, nm = _canonical_map(rec["learned"]), _canonical_map(rec["neutral"])
    for arm, raw_map in (("learned", lm), ("neutral", nm)):
        snap = b2.get(arm, {})
        if not isinstance(snap, dict):
            return False, "B2_SIDECAR_ARM_MISSING"
        for key, item in snap.items():
            if int(item.get("recomputed_action", -999)) != int(item.get("sampled_action", -998)):
                return False, "INVALID_OBSERVER_RECOMPUTED_ACTION_MISMATCH"
            if item.get("canonical_intent") != raw_map.get(key):
                return False, "B2_SIDECAR_CANONICAL_INTENT_MISMATCH"
    return True, None


def _validate_report_sidecars(payload: dict) -> int:
    checked = 0
    for branch in payload.get("mediation_branches", []):
        if branch.get("raw_status") != "BRANCH_COMPLETE_ASSESSMENT_NOT_RUN":
            continue
        checked += 1
        ok, reason = _validate_branch_sidecar(branch)
        if not ok:
            raise RuntimeError(f"compact policy sidecar fail-closed: {reason}")
    return checked


def assess(*, target: Path, result_root: Path) -> dict:
    info = verify_target(project=PROJECT, target=target)
    if result_root.name != RESULT_SUBDIR:
        raise ValueError("wrong result root")
    if list(result_root.glob("_partial_*")):
        raise RuntimeError("partials present; assessment forbidden")
    panel_path = result_root / "panel_report.json"; manifest_path = result_root / "artifact_manifest.json"
    if panel_path.exists() or manifest_path.exists():
        raise FileExistsError("assessment artifacts already exist; no reassessment")
    artifacts = []; block_results = []; sidecar_branches_checked = 0
    for block in BLOCKS:
        reports = {}
        for assignment in ASSIGNMENTS:
            for cell in CELLS:
                p = result_root / f"{block['id']}__{assignment}__{cell}" / "observation_report.json"
                if not p.is_file():
                    raise FileNotFoundError(p)
                payload = json.loads(p.read_text(encoding="utf-8")); sidecar_branches_checked += _validate_report_sidecars(payload); reports[(assignment, cell)] = payload
                artifacts.append({"block_id": block["id"], "assignment": assignment, "cell": cell, "path": str(p.relative_to(result_root)), "sha256": file_sha256(p)})
        block_results.append(assess_block(reports, block["id"]))
    manifest = {"schema": "se-selection-integrated-colocalization-artifact-manifest-v3", "study_id": STUDY_ID, "target_sha256": info["target_sha256"], "artifacts": artifacts}
    manifest["manifest_sha256"] = canonical_sha256(manifest); manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    panel = assemble_panel(block_results); panel["target_sha256"] = info["target_sha256"]; panel["artifact_manifest_sha256"] = manifest["manifest_sha256"]; panel["compact_policy_sidecar_integrity"] = "PASS"; panel["sidecar_branches_checked"] = int(sidecar_branches_checked)
    unsigned = dict(panel); unsigned.pop("panel_report_sha256", None); panel["panel_report_sha256"] = canonical_sha256(unsigned)
    panel_path.write_text(json.dumps(panel, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return panel


def main() -> None:
    p = argparse.ArgumentParser(); p.add_argument("--target", required=True, type=Path); p.add_argument("--result-root", required=True, type=Path)
    a = p.parse_args(); result = assess(target=a.target.resolve(), result_root=a.result_root.resolve())
    print(json.dumps({k: result[k] for k in ("status", "repeatable_across_fresh_structure_panels", "selection_qualification", "identified_pair_count", "invalid_block_count", "invalid_branch_count", "panel_report_sha256")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
