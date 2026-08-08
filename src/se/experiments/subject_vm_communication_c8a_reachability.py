"""COMM-C8a: audit whether a clean Subject VM can reach communication structure.

C8a is intentionally a negative-capability prerequisite.  It does not add any
bootstrap or ecological pressure.  It asks whether the already-qualified C6/C7
signal carrier/target mutation mechanisms can create a usable communication
path when the ordinary Subject VM begins with no expressed graph nodes.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import shutil
from typing import Any

import numpy as np

from .. import __version__
from ..cfg import load_config
from ..subject_vm.runtime import SubjectVMRuntime
from .subject_vm_communication_target_c7 import _configured as _configured_c7
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json

TARGET_SCHEMA = "se-subject-vm-communication-c8a-reachability-target-v1"
STUDY_SCHEMA = "se-subject-vm-communication-c8a-reachability-study-v1"
SEEDS = (15501, 15502, 15503, 15504, 15505, 15506)


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = SEEDS
    parents: int = 16

    def validate(self) -> None:
        if self.seeds != SEEDS:
            raise ValueError("C8a seed panel changed")
        if self.parents != 16:
            raise ValueError("C8a parent count changed")


def load_target(path: str | Path) -> dict[str, Any]:
    target_path = Path(path).resolve()
    payload = json.loads(target_path.read_text(encoding="utf-8"))
    if payload.get("schema") != TARGET_SCHEMA:
        raise ValueError("unsupported C8a target schema")
    unsigned = dict(payload)
    recorded = str(unsigned.pop("registry_sha256", ""))
    if recorded != _canonical_sha256(unsigned):
        raise ValueError("C8a target checksum mismatch")
    root = target_path.parent.parent.parent
    for key, item in payload["dependencies"].items():
        dependency = root / item["path"]
        if _sha256_file(dependency) != item["file_sha256"]:
            raise ValueError(f"C8a dependency file changed: {key}")
        content = json.loads(dependency.read_text(encoding="utf-8"))
        if str(content.get(item["identity_key"])) != str(item["identity"]):
            raise ValueError(f"C8a dependency identity changed: {key}")
    return payload


def _probe(base: Any, seed: int, p: Parameters) -> dict[str, Any]:
    # Reuse the already-qualified C7 configuration, but do not prime any graph.
    cfg = _configured_c7(base, seed, __import__(
        "se.experiments.subject_vm_communication_target_c7",
        fromlist=["Parameters"],
    ).Parameters(), evolution=True)
    capacity = p.parents * 2
    parents = np.arange(p.parents, dtype=np.int32)
    children = np.arange(p.parents, capacity, dtype=np.int32)
    entity_ids = (
        np.uint64(seed) * np.uint64(100_000)
        + np.arange(1, capacity + 1, dtype=np.uint64)
    )
    subject_ids = entity_ids + np.uint64(30_000_000)
    runtime = SubjectVMRuntime.initialize(
        cfg.subject_vm,
        entity_capacity=capacity,
        active_rows=parents,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("C8a requires enabled Subject VM")

    initial = {
        "expressed_nodes": int(np.count_nonzero(storage.node_expressed[parents])),
        "signal_paths": int(np.count_nonzero(
            storage.node_expressed[parents] & (storage.node_signal_port[parents] >= 0)
        )),
        "target_paths": int(np.count_nonzero(
            storage.node_expressed[parents] & (storage.node_target_port[parents] >= 0)
        )),
        "action_output_paths": int(np.count_nonzero(
            storage.node_expressed[parents] & (storage.node_output_port[parents] >= 0)
        )),
    }
    carrier = runtime.project_signal_carriers(parents)
    candidates = np.stack(
        [np.roll(children, -slot) for slot in range(int(cfg.subject_vm.signal_target_projection.target_width))],
        axis=1,
    ).astype(np.int32)
    target = runtime.project_signal_target_slots(parents, candidates)
    runtime.inherit_births(parents, children, entity_ids, subject_ids)
    inherited = {
        "expressed_nodes": int(np.count_nonzero(storage.node_expressed[children])),
        "signal_paths": int(np.count_nonzero(
            storage.node_expressed[children] & (storage.node_signal_port[children] >= 0)
        )),
        "target_paths": int(np.count_nonzero(
            storage.node_expressed[children] & (storage.node_target_port[children] >= 0)
        )),
        "action_output_paths": int(np.count_nonzero(
            storage.node_expressed[children] & (storage.node_output_port[children] >= 0)
        )),
    }
    return {
        "seed": int(seed),
        "initial": initial,
        "initial_carrier_active_paths": int(carrier.total_active_paths),
        "initial_carrier_nonzero_rows": int(np.count_nonzero(np.any(carrier.carriers != 0.0, axis=1))),
        "initial_target_active_paths": int(target.total_active_paths),
        "initial_target_selected_slot_zero_fraction": float(np.mean(target.selected_slots == 0)),
        "after_one_inherited_birth_generation": inherited,
        "signal_projection_accounting": asdict(runtime.signal_projection_accounting),
        "signal_target_projection_accounting": asdict(runtime.signal_target_projection_accounting),
        "clean_graph_expression_mutation_exists": False,
    }


def run(target: str | Path, output: str | Path, *, overwrite: bool = False) -> dict[str, Any]:
    target_path = Path(target).resolve()
    registered = load_target(target_path)
    p = Parameters(seeds=tuple(int(v) for v in registered["seed_panel"]))
    p.validate()
    base_path = target_path.parent.parent.parent / registered["base_config"]
    if _sha256_file(base_path) != registered["base_config_file_sha256"]:
        raise ValueError("C8a base config checksum mismatch")
    root = Path(output).resolve()
    if root.exists():
        if not overwrite:
            raise FileExistsError(root)
        shutil.rmtree(root)
    root.mkdir(parents=True)
    base = load_config(base_path)
    records = [_probe(base, seed, p) for seed in p.seeds]
    report = {
        "schema": STUDY_SCHEMA,
        "project_version": __version__,
        "target_registry_sha256": registered["registry_sha256"],
        "parameters": asdict(p),
        "records": records,
        "bootstrap_added": False,
        "sender_receiver_roles_assigned": False,
        "communication_reward_or_value_added": False,
        "resource_or_lineage_feedback_added": False,
        "c8_ecological_selection_run": False,
    }
    report["study_sha256"] = _canonical_sha256(report)
    _write_json(root / "study_report.json", report)
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    result = run(args.target, args.output, overwrite=args.overwrite)
    print(json.dumps({"study_sha256": result["study_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
