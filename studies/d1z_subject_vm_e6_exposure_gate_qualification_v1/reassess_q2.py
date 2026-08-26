"""v0.286 corrected Q2 reassessment over the frozen qualification raw records."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path


def canonical(value) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()


def reassess(result_root: Path, panel_report: dict) -> dict:
    per_source = []
    all_batch_ok = True
    all_row_ok = True
    for entry in sorted(panel_report["assessment"]["per_source"], key=lambda x: x["seed"]):
        seed = int(entry["seed"])
        report = json.loads(
            (result_root / f"seed_{seed}" / "observation_report.json").read_text(encoding="utf-8")
        )
        life = report["producer_audit"]["carrier_lifecycle_accounting"]["finals"]
        sb = int(life.get("staged_batches", 0))
        cb = int(life.get("consumed_batches", 0))
        sr = int(life.get("staged_rows", 0))
        cr = int(life.get("consumed_rows", 0))
        remap = int(life.get("remap_drops", 0))
        absent = int(life.get("absent_owner_row_drops", 0))
        dead = int(life.get("dead_owner_row_drops", 0))
        all_absent = int(life.get("all_rows_absent_drops", 0))

        terminal_flag = sb - cb - remap - all_absent
        batch_ok = terminal_flag in (0, 1)
        row_residual = sr - cr - remap - absent - dead
        row_ok = row_residual >= 0
        q2_source = bool(batch_ok and row_ok)
        all_batch_ok &= batch_ok
        all_row_ok &= row_ok
        per_source.append({
            "seed": seed,
            "staged_batches": sb,
            "consumed_batches": cb,
            "staged_rows": sr,
            "consumed_rows": cr,
            "remap_drops": remap,
            "absent_owner_row_drops": absent,
            "dead_owner_row_drops": dead,
            "all_rows_absent_drops": all_absent,
            "terminal_pending_envelopes": terminal_flag,
            "terminal_pending_matched_rows": row_residual,
            "batch_identity_ok": batch_ok,
            "row_identity_ok": row_ok,
            "corrected_q2_pass": q2_source,
        })
    return {
        "schema": "se-subject-vm-e6-exposure-gate-q2-corrected-reassessment-v1",
        "base_panel_sha256": panel_report["panel_sha256"],
        "frozen_identities": {
            "envelope": "SB - CB - remap_env - all_rows_absent in {0,1}",
            "row": "SR - CR - remap - absent - dead >= 0 (residual equals terminal envelope matched rows)",
        },
        "all_batch_identity_ok": bool(all_batch_ok),
        "all_row_identity_ok": bool(all_row_ok),
        "corrected_q2_pass_all_sources": bool(all_batch_ok and all_row_ok),
        "per_source": per_source,
    }


def main() -> None:
    root = Path(sys.argv[1]).resolve()
    panel = json.loads((root / "panel_report.json").read_text(encoding="utf-8"))
    out = reassess(root, panel)
    out["reassessment_sha256"] = canonical(out)
    target = root / "q2_corrected_reassessment.json"
    target.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "all_batch_identity_ok": out["all_batch_identity_ok"],
        "all_row_identity_ok": out["all_row_identity_ok"],
        "corrected_q2_pass_all_sources": out["corrected_q2_pass_all_sources"],
        "reassessment_sha256": out["reassessment_sha256"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
