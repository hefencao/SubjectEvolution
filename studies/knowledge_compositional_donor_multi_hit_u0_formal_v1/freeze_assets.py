from __future__ import annotations

from dataclasses import replace
import hashlib
import json
from pathlib import Path
import tempfile
from typing import Any

import numpy as np

from se.runtime.sim import Simulation
from studies.knowledge_compositional_donor_multi_hit_u0_source_binding_preflight_v1 import preflight as v0832
from studies.knowledge_compositional_donor_source_health_world_training_runner_preflight_v1.preflight import compose_v11_u0_config

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "source_snapshot.npz"
SOURCE_MANIFEST = HERE / "source_snapshot_manifest.json"
BODY = HERE / "body_baseline.npz"
BODY_MANIFEST = HERE / "body_baseline_manifest.json"
FRESH_AUDIT = HERE / "fresh_identity_audit.json"
BODY_SEED = 834010001
SOURCE_COUNT = 136

BODY_ARRAYS = (
    "x", "y", "vx", "vy", "energy", "integrity", "oxygenation",
    "tissue_condition", "structure_condition", "metabolic_fatigue",
    "mobilization_messenger", "maintenance_messenger", "messenger_precursor",
    "physiology_sensor_multiplier", "resource_store", "material",
    "information_store", "fertility", "age", "generation", "genotype",
    "working_memory_capacity", "knowledge_capacity_bytes", "relation_capacity",
    "knowledge_attention_capacity", "memory", "working_memory_q",
    "working_memory_previous_observation_q", "harvested_energy_total",
    "shared_energy_received_total", "recent_contest_pressure",
)


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def payload_sha256(value: np.ndarray) -> str:
    return hashlib.sha256(np.ascontiguousarray(value).tobytes()).hexdigest()


def canonical_array_sha256(value: np.ndarray) -> str:
    return v0832._sha_array(np.asarray(value))


def _close(sim: Simulation) -> None:
    sim.metrics.close()
    sim.evolution_progress.close()
    sim.knowledge.close()


def verify_source_snapshot() -> dict[str, Any]:
    arrays = np.load(SOURCE, allow_pickle=False)
    structural, owner_hits_all, meta = v0832.replay_frozen_source()
    eligible = np.flatnonzero(owner_hits_all >= v0832.ELIGIBILITY_HITS).astype(np.int32)
    selected = v0832._subset(structural, eligible)
    if eligible.size != SOURCE_COUNT:
        raise RuntimeError("eligible source count drift")
    if not np.array_equal(arrays["endpoint_indices"], eligible):
        raise RuntimeError("source snapshot endpoint drift")
    if not np.array_equal(arrays["owner_hits"], owner_hits_all[eligible]):
        raise RuntimeError("source snapshot owner-hit drift")
    structural_names = tuple(sorted(selected))
    for name in structural_names:
        key = f"structural__{name}"
        if key not in arrays.files or not np.array_equal(arrays[key], selected[name]):
            raise RuntimeError(f"source snapshot structural drift: {name}")
    expected_keys = {"endpoint_indices", "owner_hits", *(f"structural__{x}" for x in structural_names)}
    if set(arrays.files) != expected_keys:
        raise RuntimeError("source snapshot key surface drift")
    manifest = {
        "schema": "se-knowledge-compositional-donor-multi-hit-u0-source-snapshot-v1",
        "source_authority": "v0.814 exact 1024x64 U0 replay via v0.832 binding helper",
        "eligibility": "topology_owner_hits >= 2 only",
        "eligible_count": SOURCE_COUNT,
        "endpoint_indices": eligible.tolist(),
        "hash_semantics": {
            "payload_sha256": "SHA256(contiguous array payload bytes only)",
            "v0832_array_sha256": "v0.832 canonical SHA256(dtype text + int64 shape bytes + contiguous payload bytes)",
            "structural_sha256": "v0.814/v0.832 structural dictionary authority hash",
        },
        "endpoint_indices_payload_sha256": payload_sha256(eligible),
        "endpoint_indices_v0832_array_sha256": canonical_array_sha256(eligible),
        "selected_owner_hits_payload_sha256": payload_sha256(owner_hits_all[eligible]),
        "selected_owner_hits_v0832_array_sha256": canonical_array_sha256(owner_hits_all[eligible]),
        "all_owner_hits_payload_sha256": meta["owner_hits_sha256"],
        "all_structural_sha256": meta["structural_sha256"],
        "eligible_structural_sha256": v0832._structural_row_sha(selected),
        "structural_array_names": list(structural_names),
        "snapshot_file_sha256": file_sha256(SOURCE),
        "fresh_scientific_runs": 0,
        "task_outcome_reads": 0,
    }
    return manifest


def body_config():
    base = compose_v11_u0_config()
    cfg = replace(
        base,
        world=replace(base.world, initial_entities=SOURCE_COUNT, max_entities=SOURCE_COUNT),
        run=replace(
            base.run,
            seed=BODY_SEED,
            ticks=1,
            metrics_period=2,
            checkpoint_period=2,
        ),
    )
    return cfg


def build_body_baseline() -> dict[str, np.ndarray]:
    audit = json.loads(FRESH_AUDIT.read_text())
    if audit["body_baseline_seed"] != BODY_SEED:
        raise RuntimeError("body seed differs from fresh audit")
    if not audit["single_use_result_root_absent_at_audit"]:
        raise RuntimeError("fresh audit did not establish an absent result root")
    with tempfile.TemporaryDirectory(prefix="se-v0834-body-baseline-") as tmp:
        sim = Simulation(body_config(), tmp, backend="cpu")
        try:
            rows = np.arange(SOURCE_COUNT, dtype=np.int32)
            if int(sim.tick) != 0:
                raise RuntimeError("body baseline must be a zero-step constructor snapshot")
            out: dict[str, np.ndarray] = {"source_ordinal": rows.copy()}
            for name in BODY_ARRAYS:
                value = np.asarray(getattr(sim.entities, name))
                out[f"body__{name}"] = value[rows].copy()
            return out
        finally:
            _close(sim)


def body_manifest(arrays: dict[str, np.ndarray]) -> dict[str, Any]:
    fields = [name.removeprefix("body__") for name in arrays if name.startswith("body__")]
    return {
        "schema": "se-knowledge-compositional-donor-multi-hit-u0-body-baseline-v1",
        "body_seed": BODY_SEED,
        "source_count": SOURCE_COUNT,
        "mapping": "frozen source ordinal o maps to zero-step current-body row o; the exact same row payload is copied into the E donor and F donor before source structure binding",
        "paired_fields": fields,
        "excluded_identity_fields": [
            "entity_id", "alive", "lineage_id", "primary_subject_id", "lineage_subject_id",
            "genetic_parent_count", "genetic_parent_entity_ids", "genetic_parent_subject_ids",
        ],
        "identity_rule": "task-local current entity/subject ownership is never copied from body baseline; E/F use disjoint focal local identities and disjoint audited task-seed namespaces",
        "constructor_simulation_objects": 1,
        "Simulation_step_calls": 0,
        "fresh_task_outcomes_read": False,
        "array_v0832_sha256": {k: canonical_array_sha256(v) for k, v in arrays.items()},
    }


def main() -> None:
    source_manifest = verify_source_snapshot()
    SOURCE_MANIFEST.write_text(json.dumps(source_manifest, ensure_ascii=False, indent=2) + "\n")
    body = build_body_baseline()
    np.savez_compressed(BODY, **body)
    bm = body_manifest(body)
    bm["body_file_sha256"] = file_sha256(BODY)
    BODY_MANIFEST.write_text(json.dumps(bm, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "source_count": source_manifest["eligible_count"],
        "source_file_sha256": source_manifest["snapshot_file_sha256"],
        "endpoint_v0832_sha256": source_manifest["endpoint_indices_v0832_array_sha256"],
        "owner_hits_v0832_sha256": source_manifest["selected_owner_hits_v0832_array_sha256"],
        "body_seed": BODY_SEED,
        "body_file_sha256": bm["body_file_sha256"],
        "body_fields": len(bm["paired_fields"]),
        "Simulation_step_calls": 0,
        "fresh_task_outcomes_read": False,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
