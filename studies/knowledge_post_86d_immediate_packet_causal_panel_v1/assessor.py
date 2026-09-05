from __future__ import annotations

import json
from pathlib import Path
from statistics import median

from contract import (
    ASSESSMENT_SCHEMA,
    RESULT_ROOT,
    SOURCE_COUNT,
    TARGET_PATH,
    canonical_sha256,
    file_sha256,
)


def _positive(raw: dict) -> bool:
    primary = raw["primary"]
    return (
        float(primary["tick1_downstream_non_direct_node_max_delta"]) > 0.0
        or float(primary["tick1_trace_max_delta"]) > 0.0
    )


def _primary_max(raw: dict) -> float:
    p = raw["primary"]
    return max(float(p["tick1_downstream_non_direct_node_max_delta"]), float(p["tick1_trace_max_delta"]))


def assess() -> dict:
    target = json.loads(TARGET_PATH.read_text())
    execution_path = RESULT_ROOT / "execution.json"
    assessment_path = RESULT_ROOT / "assessment.json"
    if assessment_path.exists():
        raise RuntimeError("single-use assessment already exists")
    if not execution_path.exists():
        raise RuntimeError("raw execution is incomplete")
    execution = json.loads(execution_path.read_text())
    if execution["target_sha256"] != target["canonical_sha256"] or execution["final_count"] != SOURCE_COUNT or execution["partial_count"] != 0:
        raise RuntimeError("raw execution completeness/target identity invalid")
    source_by_id = {item["source_id"]: item for item in target["receivers"]}
    raws: list[dict] = []
    validity = True
    for source_id, target_source in source_by_id.items():
        source_dir = RESULT_ROOT / f"source_{source_id}"
        raw_path = source_dir / "raw.json"
        manifest_path = source_dir / "manifest.json"
        if not raw_path.exists() or not manifest_path.exists():
            raise RuntimeError(f"missing raw source artifact {source_id}")
        manifest = json.loads(manifest_path.read_text())
        if manifest["raw_sha256"] != file_sha256(raw_path):
            raise RuntimeError(f"raw source SHA drift {source_id}")
        raw = json.loads(raw_path.read_text())
        if raw["source_target"] != target_source or raw["structural_sha256_rebuilt"] != target_source["structural_sha256"]:
            validity = False
        common = raw["primary_common_state"]
        transport = raw["transport_support"]
        validity &= bool(
            common["storage_exact"]
            and common["receiver_energy_exact"]
            and common["live_ingress_nonzero"]
            and common["cut_ingress_zero"]
            and common["arena_active_count"] == 1
            and common["arena_active_bytes"] == 64
            and transport["same_ordinary_event_id"]
            and transport["sidecar_absent"]
            and transport["arena_active_count"] == 0
            and transport["transfer_committed"] == 0
        )
        if target_source["stratum"] == "token":
            content = raw["content_support"]
            validity &= bool(
                content is not None
                and content["same_event_id"]
                and content["same_wire_bytes"]
                and content["presence_preserved"]
            )
        raws.append(raw)

    presence = [raw for raw in raws if raw["source_target"]["stratum"] == "presence"]
    token = [raw for raw in raws if raw["source_target"]["stratum"] == "token"]
    presence_support = sum(_positive(raw) for raw in presence)
    token_support = sum(_positive(raw) for raw in token)
    token_content_support = sum(float(raw["content_support"]["node_state_max_delta"]) > 0.0 for raw in token)
    presence_median = float(median(_primary_max(raw) for raw in presence))
    token_median = float(median(_primary_max(raw) for raw in token))
    if not validity:
        classification = "INVALID"
    elif (
        presence_support >= 12
        and token_support >= 12
        and token_content_support >= 12
        and presence_median > 0.0
        and token_median > 0.0
    ):
        classification = "ROBUST"
    elif presence_support == 0 and token_support == 0:
        classification = "ZERO"
    elif (presence_support == 0) != (token_support == 0):
        classification = "ASYMMETRIC"
    else:
        classification = "SPARSE"
    assessment = {
        "schema": ASSESSMENT_SCHEMA,
        "target_sha256": target["canonical_sha256"],
        "execution_sha256": file_sha256(execution_path),
        "source_count": SOURCE_COUNT,
        "presence_support": presence_support,
        "token_support": token_support,
        "token_content_support": token_content_support,
        "presence_primary_max_delta_median": presence_median,
        "token_primary_max_delta_median": token_median,
        "classification": classification,
        "validity": validity,
        "claim_boundary": target["claim_boundary"],
        "selection_qualification": False,
        "V7_authorized": False,
    }
    assessment["canonical_sha256"] = canonical_sha256(assessment)
    assessment_path.write_text(json.dumps(assessment, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    return assessment


def main() -> None:
    print(json.dumps(assess(), ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
