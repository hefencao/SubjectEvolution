from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import sys

from contract import (
    RESULT_ROOT,
    RAW_EXECUTION_SCHEMA,
    TARGET_PATH,
    canonical_sha256,
    execute_source,
    file_sha256,
    verify_target,
)


def _write_json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n")


def run_panel() -> dict:
    verification = verify_target(TARGET_PATH)
    target = json.loads(TARGET_PATH.read_text())
    if RESULT_ROOT.exists():
        raise RuntimeError("single-use result root already exists; resume/rerun/overwrite forbidden")
    RESULT_ROOT.mkdir(parents=True, exist_ok=False)
    finals: list[dict] = []
    try:
        for source in target["receivers"]:
            source_id = source["source_id"]
            partial = RESULT_ROOT / f"_partial_{source_id}"
            final = RESULT_ROOT / f"source_{source_id}"
            if partial.exists() or final.exists():
                raise RuntimeError(f"single-use source path already exists: {source_id}")
            partial.mkdir()
            raw = execute_source(source, partial)
            _write_json(partial / "raw.json", raw)
            manifest = {
                "source_id": source_id,
                "raw_sha256": file_sha256(partial / "raw.json"),
                "raw_canonical_sha256": raw["canonical_sha256"],
            }
            _write_json(partial / "manifest.json", manifest)
            os.replace(partial, final)
            finals.append(manifest)
        execution = {
            "schema": RAW_EXECUTION_SCHEMA,
            "target_sha256": target["canonical_sha256"],
            "source_count": len(finals),
            "final_count": len(finals),
            "partial_count": len(list(RESULT_ROOT.glob("_partial_*"))),
            "scientific_assessment_performed": False,
            "automatic_resume_rerun_overwrite": False,
            "sources": finals,
        }
        execution["canonical_sha256"] = canonical_sha256(execution)
        _write_json(RESULT_ROOT / "execution.json", execution)
        return execution
    except BaseException:
        # Preserve root and partial artifacts as fail-closed forensic evidence.
        raise


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-panel", action="store_true")
    args = parser.parse_args()
    if not args.run_panel:
        raise SystemExit("formal runner requires explicit --run-panel")
    result = run_panel()
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
