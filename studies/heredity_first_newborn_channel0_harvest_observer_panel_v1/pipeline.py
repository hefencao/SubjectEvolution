from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from studies.generic_first_newborn_channel0_harvest_allocation_opportunity_observer_preflight_v1.core import run_mechanical_case
from studies.knowledge_first_newborn_post_conversion_resource_replenishment_panel_v1.pipeline import assert_source_identity

SCHEMA = "se-generic-first-newborn-channel0-harvest-observer-source-v1"
SOURCE_TARGET = Path(
    "studies/knowledge_first_newborn_post_conversion_resource_replenishment_panel_v1/target.json"
)
SOURCE_TARGET_CANONICAL_SHA256 = "e11b4ce9e2bef64c1df3d5aea889df19ed4c5268622236952303ba9a1b6e4d22"


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def load_existing_jobs() -> list[dict[str, Any]]:
    target = json.loads(SOURCE_TARGET.read_text())
    if target.get("canonical_sha256") != SOURCE_TARGET_CANONICAL_SHA256:
        raise RuntimeError("existing replenishment source target drift")
    jobs = [dict(item) for item in target["sources"]]
    if len(jobs) != 32:
        raise RuntimeError("existing source target must contain32 sources")
    return jobs


def execute_seed(expected: dict[str, Any], output_root: Path) -> dict[str, Any]:
    identity = assert_source_identity(expected)
    observed = run_mechanical_case(int(expected["seed"]), Path(output_root) / "T")
    if int(observed["source_entity_id"]) != int(expected["source_entity_id"]):
        raise RuntimeError("observer source identity disagrees with frozen source")
    out = {
        "schema": SCHEMA,
        "panel": str(expected["panel"]),
        "seed": int(expected["seed"]),
        "source_identity": identity,
        "source_identity_exact": True,
        "T_frozen_exact": bool(observed["T_frozen_exact"]),
        "branch_record_count": int(observed["branch_record_count"]),
        "harvest_record_count": int(observed["harvest_record_count"]),
        "harvest_records": list(observed["harvest_records"]),
        "max_whole_tick_store_error": float(observed["max_whole_tick_store_error"]),
        "max_realized_vs_converted0_error": float(observed["max_realized_vs_converted0_error"]),
        "scientific_assessment_performed": False,
    }
    out["canonical_sha256"] = canon(out)
    return out
