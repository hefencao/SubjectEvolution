from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
RESULT_ROOT = Path(
    "/home/unkloser/projects/SubjectEvolution-results/generic_first_newborn_channel0_harvest_observer_panel_v1"
)
TARGET_SHA256 = "15a1c3f269ab7681ea6d9e4da22e9ed52f3b5e1c1dce30bb9514acdb0ce38901"
EXECUTION_SHA256 = "5bc536f385884b852a91d36326f7eb4bff61869c20c28d3b03d7c0d831162769"


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def build_manifest() -> dict[str, Any]:
    execution = json.loads((RESULT_ROOT / "execution.json").read_text())
    if execution.get("canonical_sha256") != EXECUTION_SHA256:
        raise RuntimeError("execution canonical drift")
    if execution.get("target_sha256") != TARGET_SHA256:
        raise RuntimeError("execution target drift")
    sources: list[dict[str, Any]] = []
    for item in execution["sources"]:
        panel = str(item["panel"])
        seed = int(item["seed"])
        raw = json.loads(
            (RESULT_ROOT / f"source_{panel}_{seed}" / "raw.json").read_text()
        )
        if raw.get("canonical_sha256") != item.get("raw_canonical_sha256"):
            raise RuntimeError(f"source raw canonical drift: {panel}/{seed}")
        sources.append(
            {
                "panel": panel,
                "seed": seed,
                "raw_canonical_sha256": str(raw["canonical_sha256"]),
                "source_identity_exact": bool(raw["source_identity_exact"]),
                "T_frozen_exact": bool(raw["T_frozen_exact"]),
                "branch_record_count": int(raw["branch_record_count"]),
                "harvest_record_count": int(raw["harvest_record_count"]),
                "scientific_assessment_performed": bool(
                    raw["scientific_assessment_performed"]
                ),
            }
        )
    out = {
        "schema": "se-generic-first-newborn-channel0-harvest-observer-raw-closeout-v1",
        "target_sha256": TARGET_SHA256,
        "execution_sha256": EXECUTION_SHA256,
        "result_root": str(RESULT_ROOT),
        "source_count": len(sources),
        "final_count": int(execution["final_count"]),
        "partial_count": int(execution["partial_count"]),
        "failure_file_present": (RESULT_ROOT / "failures.json").exists(),
        "max_workers": int(execution["max_workers"]),
        "single_cli_invocation": bool(execution["single_cli_invocation"]),
        "automatic_resume_rerun_overwrite": bool(
            execution["automatic_resume_rerun_overwrite"]
        ),
        "all_source_identity_exact": all(x["source_identity_exact"] for x in sources),
        "all_T_frozen_exact": all(x["T_frozen_exact"] for x in sources),
        "all_branch_record_count24": all(x["branch_record_count"] == 24 for x in sources),
        "all_raw_unassessed": all(not x["scientific_assessment_performed"] for x in sources),
        "harvest_event_total_raw_only": sum(x["harvest_record_count"] for x in sources),
        "scientific_assessment_performed": False,
        "sources": sources,
    }
    out["canonical_sha256"] = canon(out)
    return out


def main() -> None:
    manifest = build_manifest()
    (HERE / "raw_execution.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    print(
        json.dumps(
            {k: manifest[k] for k in (
                "source_count",
                "final_count",
                "partial_count",
                "failure_file_present",
                "all_source_identity_exact",
                "all_T_frozen_exact",
                "all_branch_record_count24",
                "all_raw_unassessed",
                "harvest_event_total_raw_only",
                "canonical_sha256",
            )},
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
