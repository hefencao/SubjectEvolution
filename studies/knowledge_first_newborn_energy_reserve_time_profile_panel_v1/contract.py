from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
TARGET_PATH = STUDY / "target.json"
RESULT_ROOT = Path(
    "/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_energy_reserve_time_profile_panel_v1"
)
PANEL_SEEDS = {
    "P1": tuple(range(65700101, 65700133)),
    "P2": tuple(range(65700133, 65700165)),
}
MAX_WORKERS = 16
TARGET_SCHEMA = "se-first-newborn-energy-reserve-time-profile-panel-target-v1"
RAW_SOURCE_SCHEMA = "se-first-newborn-energy-reserve-time-profile-raw-source-v1"
RAW_EXECUTION_SCHEMA = "se-first-newborn-energy-reserve-time-profile-raw-execution-v1"


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_target(
    path: Path = TARGET_PATH, *, require_result_root_absent: bool = True
) -> dict[str, Any]:
    if not path.is_file():
        raise RuntimeError("time-profile target is not frozen")
    target = json.loads(path.read_text())
    if target.get("schema") != TARGET_SCHEMA:
        raise RuntimeError("target schema drift")
    unsigned = {key: value for key, value in target.items() if key != "canonical_sha256"}
    if canonical_sha256(unsigned) != target.get("canonical_sha256"):
        raise RuntimeError("target canonical drift")
    expected = {name: list(seeds) for name, seeds in PANEL_SEEDS.items()}
    if target.get("panels") != expected:
        raise RuntimeError("panel seed drift")
    for item in target.get("source_identity", []):
        source = PROJECT / item["path"]
        if not source.is_file() or file_sha256(source) != item["sha256"]:
            raise RuntimeError(f"source drift: {item['path']}")
    if require_result_root_absent and RESULT_ROOT.exists():
        raise RuntimeError("single-use time-profile result root already exists")
    return {
        "target_sha256": target["canonical_sha256"],
        "independent_source_count": 64,
        "source_identity_count": len(target.get("source_identity", [])),
        "result_root_absent": not RESULT_ROOT.exists(),
    }


__all__ = [
    "MAX_WORKERS",
    "PANEL_SEEDS",
    "RAW_EXECUTION_SCHEMA",
    "RAW_SOURCE_SCHEMA",
    "RESULT_ROOT",
    "TARGET_PATH",
    "TARGET_SCHEMA",
    "canonical_sha256",
    "file_sha256",
    "verify_target",
]
