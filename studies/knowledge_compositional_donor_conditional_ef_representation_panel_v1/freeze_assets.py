from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from studies.knowledge_compositional_donor_native_write_learned_only_future_causal_readback_v1 import preflight as v0868
from studies.knowledge_compositional_donor_conditional_ef_representation_apparatus_v1 import preflight as v0870
from studies.knowledge_compositional_donor_conditional_ef_panel_prereg_review_v1 import review as v0871
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
SOURCE = HERE / "source_snapshot.npz"
SOURCE_MANIFEST = HERE / "source_snapshot_manifest.json"
BODY = HERE / "body_baseline.npz"
BODY_MANIFEST = HERE / "body_baseline_manifest.json"
FRESH_AUDIT = HERE / "fresh_identity_audit.json"
V0868 = ROOT / "studies/knowledge_compositional_donor_native_write_learned_only_future_causal_readback_v1/preflight.json"
V0870 = ROOT / "studies/knowledge_compositional_donor_conditional_ef_representation_apparatus_v1/preflight.json"
V0871 = ROOT / "studies/knowledge_compositional_donor_conditional_ef_panel_prereg_review_v1/review.json"
OLD_BODY = ROOT / "studies/knowledge_compositional_donor_multi_hit_u0_formal_v1/body_baseline.npz"
OLD_BODY_MANIFEST = ROOT / "studies/knowledge_compositional_donor_multi_hit_u0_formal_v1/body_baseline_manifest.json"
OLD_FRESH_AUDIT = ROOT / "studies/knowledge_compositional_donor_conditional_ef_panel_prereg_review_v1/fresh_identity_audit.json"
EXPECTED_V0868 = "a807218eaad141e2de266f42c34a0c5152d5f5fec037c4912ee5994f5268552c"
EXPECTED_V0870 = "1d7417a976178395a30aa4966f8034c0487b94068e98fce9a47a6ac12e43bf0f"
EXPECTED_V0871 = "f4017b364526ae02e6d02f3ff68b0adfe6de110b783294c43111eaf93447f89a"
SOURCE_COUNT = 8


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _load(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    body = dict(value)
    got = body.pop("canonical_sha256", None)
    if got != expected or canonical_sha256(body) != expected:
        raise RuntimeError(f"canonical drift: {path}")
    return value


def _array_sha(value: np.ndarray) -> str:
    a = np.ascontiguousarray(value)
    h = hashlib.sha256()
    h.update(str(a.dtype).encode())
    h.update(np.asarray(a.shape, dtype=np.int64).tobytes())
    h.update(a.tobytes())
    return h.hexdigest()


def freeze_source() -> dict[str, Any]:
    v868 = _load(V0868, EXPECTED_V0868)
    v870 = _load(V0870, EXPECTED_V0870)
    records = list(v868["records"])
    if len(records) != SOURCE_COUNT:
        raise RuntimeError("exact-eight source count drift")
    snapshots: list[dict[str, np.ndarray]] = []
    descriptors: list[dict[str, Any]] = []
    for ordinal, record in enumerate(records):
        spec = {
            k: record[k]
            for k in (
                "parent_index",
                "direction",
                "parent_candidate_index",
                "descendant_index",
                "candidate_tick",
                "expected_write_l1",
            )
        }
        snapshot, entity_id, subject_id = v0868._descendant_snapshot(spec)
        expected = v870["source_descriptors"][ordinal]
        got_sha = v0870._row_sha(snapshot)
        if got_sha != expected["structural_sha256"]:
            raise RuntimeError(f"source {ordinal} structural SHA drift")
        snapshots.append(snapshot)
        descriptors.append(
            {
                "source_ordinal": ordinal,
                **spec,
                "historical_entity_id": int(entity_id),
                "historical_subject_id": int(subject_id),
                "structural_sha256": got_sha,
            }
        )
    names = tuple(sorted(snapshots[0]))
    if any(tuple(sorted(x)) != names for x in snapshots):
        raise RuntimeError("source structural ABI mismatch")
    arrays: dict[str, np.ndarray] = {
        "source_ordinal": np.arange(SOURCE_COUNT, dtype=np.int32),
    }
    for name in names:
        arrays[f"structural__{name}"] = np.stack([np.asarray(x[name]) for x in snapshots], axis=0)
    np.savez_compressed(SOURCE, **arrays)
    manifest: dict[str, Any] = {
        "schema": "se-knowledge-conditional-ef-exact8-source-snapshot-v1",
        "source_authority": "v0.868 exact eight native-write descendants reconstructed at structural birth state; acquired state excluded",
        "source_count": SOURCE_COUNT,
        "source_descriptors": descriptors,
        "structural_array_names": list(names),
        "structural_array_sha256": {
            name: _array_sha(arrays[f"structural__{name}"])
            for name in names
        },
        "source_ordinal_sha256": _array_sha(arrays["source_ordinal"]),
        "snapshot_file_sha256": file_sha256(SOURCE),
        "v0868_canonical_sha256": EXPECTED_V0868,
        "v0870_canonical_sha256": EXPECTED_V0870,
        "acquired_learned_state_included": False,
        "dynamic_state_included": False,
        "task_outcomes_read": False,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
    }
    manifest["canonical_sha256"] = canonical_sha256(manifest)
    SOURCE_MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def freeze_body() -> dict[str, Any]:
    old_manifest = json.loads(OLD_BODY_MANIFEST.read_text(encoding="utf-8"))
    old = np.load(OLD_BODY, allow_pickle=False)
    fields = list(old_manifest["paired_fields"])
    arrays: dict[str, np.ndarray] = {"source_ordinal": np.arange(SOURCE_COUNT, dtype=np.int32)}
    for field in fields:
        key = f"body__{field}"
        if key not in old.files or int(old[key].shape[0]) < SOURCE_COUNT:
            raise RuntimeError(f"old body baseline missing rows for {field}")
        arrays[key] = np.asarray(old[key][:SOURCE_COUNT]).copy()
    np.savez_compressed(BODY, **arrays)
    review = _load(V0871, EXPECTED_V0871)
    expected_shas = {
        int(x["source_ordinal"]): x["E_body_sha256"]
        for x in review["body_pair_records"]
    }
    row_shas: list[dict[str, Any]] = []
    for ordinal in range(SOURCE_COUNT):
        parts = []
        for field in fields:
            value = np.asarray(arrays[f"body__{field}"][ordinal])
            parts.append({"field": field, "sha256": _array_sha(value)})
        row_sha = canonical_sha256(parts)
        if row_sha != expected_shas[ordinal]:
            raise RuntimeError(f"body row {ordinal} SHA drift")
        row_shas.append({"source_ordinal": ordinal, "body_sha256": row_sha})
    manifest: dict[str, Any] = {
        "schema": "se-knowledge-conditional-ef-paired-body-baseline-v1",
        "source_count": SOURCE_COUNT,
        "mapping": "source ordinal o uses copied historical outcome-blind body baseline row o in both E and F",
        "paired_fields": fields,
        "excluded_identity_fields": old_manifest["excluded_identity_fields"],
        "row_sha256": row_shas,
        "source_old_body_file_sha256": file_sha256(OLD_BODY),
        "source_old_body_manifest_sha256": file_sha256(OLD_BODY_MANIFEST),
        "body_file_sha256": file_sha256(BODY),
        "task_current_identity_not_copied": True,
        "task_outcomes_read": False,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
    }
    manifest["canonical_sha256"] = canonical_sha256(manifest)
    BODY_MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def freeze_fresh_audit() -> dict[str, Any]:
    value = json.loads(OLD_FRESH_AUDIT.read_text(encoding="utf-8"))
    if value.get("single_use_result_root_absent_at_audit") is not True:
        raise RuntimeError("fresh audit did not establish absent result root")
    if value.get("candidate_integer_count") != 16:
        raise RuntimeError("fresh audit seed count drift")
    FRESH_AUDIT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return value


def main() -> None:
    source = freeze_source()
    body = freeze_body()
    audit = freeze_fresh_audit()
    print(json.dumps({
        "source_count": source["source_count"],
        "source_snapshot_sha256": source["snapshot_file_sha256"],
        "body_count": body["source_count"],
        "body_snapshot_sha256": body["body_file_sha256"],
        "fresh_seed_count": audit["candidate_integer_count"],
        "result_root_absent_at_audit": audit["single_use_result_root_absent_at_audit"],
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
