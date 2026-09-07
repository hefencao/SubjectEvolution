from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
BASELINE = "e486c714739a2ba50edaaa184dc74d354d795451"
SEEDS = tuple(range(760101, 760133))
SOURCE_COUNT = 32
PHASE_STEPS_PER_SOURCE = 192
MAXIMUM_TOTAL_WORLD_STEPS = SOURCE_COUNT * PHASE_STEPS_PER_SOURCE
BREADTH_FLOOR = 8
RESULT_ROOT = Path("/home/unkloser/projects/SubjectEvolution-results/knowledge_natural_horizontal_exposure_panel_v1")
LOG_ROOT = Path("/home/unkloser/projects/SubjectEvolution-results/knowledge_natural_horizontal_exposure_panel_v1-logs")
TARGET_PATH = STUDY / "target.json"
TARGET_SCHEMA = "se-knowledge-natural-horizontal-exposure-panel-target-v1"
SEED_RESULT_SCHEMA = "se-knowledge-natural-horizontal-exposure-seed-result-v1"
EXECUTION_SCHEMA = "se-knowledge-natural-horizontal-exposure-execution-v1"
RAW_SCHEMA = "se-knowledge-natural-horizontal-exposure-raw-v1"
LAYER_IDS = (
    "L0_ACTIVE",
    "L1_PENDING_TOKEN",
    "L2_SIGNAL_TARGET",
    "L3_PACKET_FROZEN",
    "L4_PHYSICAL_DELIVERY",
    "L5_RECEIVER_COMMIT",
    "L6_ADDRESS_SUPPLY",
    "L7_RECEIVER_COEXPOSURE",
)


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_target(path: Path = TARGET_PATH) -> dict[str, Any]:
    return json.loads(path.read_text())


def verify_target(path: Path = TARGET_PATH) -> dict[str, Any]:
    target = load_target(path)
    if target.get("schema") != TARGET_SCHEMA:
        raise RuntimeError("natural horizontal target schema drift")
    frozen_sha = str(target.get("canonical_sha256", ""))
    body = dict(target)
    body.pop("canonical_sha256", None)
    if canonical_sha256(body) != frozen_sha:
        raise RuntimeError("natural horizontal target canonical drift")
    if tuple(target["seeds"]) != SEEDS:
        raise RuntimeError("natural horizontal seed identity drift")
    if int(target["source_count"]) != SOURCE_COUNT:
        raise RuntimeError("natural horizontal source count drift")
    if int(target["phase_steps_per_source"]) != PHASE_STEPS_PER_SOURCE:
        raise RuntimeError("natural horizontal horizon drift")
    if int(target["maximum_total_world_steps"]) != MAXIMUM_TOTAL_WORLD_STEPS:
        raise RuntimeError("natural horizontal budget drift")
    if int(target["breadth_floor"]) != BREADTH_FLOOR:
        raise RuntimeError("natural horizontal breadth floor drift")
    if tuple(target["layer_ids"]) != LAYER_IDS:
        raise RuntimeError("natural horizontal layer contract drift")
    if Path(target["result_root"]).resolve() != RESULT_ROOT.resolve():
        raise RuntimeError("natural horizontal result root drift")
    if Path(target["log_root"]).resolve() != LOG_ROOT.resolve():
        raise RuntimeError("natural horizontal log root drift")
    for relative, expected in target["source_sha256"].items():
        path = PROJECT / relative
        if file_sha256(path) != expected:
            raise RuntimeError(f"natural horizontal source fingerprint drift: {relative}")
    return {"target": target, "target_sha256": frozen_sha}
