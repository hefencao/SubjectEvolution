"""T10 controlled source-health and hereditary-variation audit.

The study drives the T9 hereditary recall-structure substrate through four
complete birth/death replacements of a stable 16-lineage source population.
It measures inheritance, mutation persistence, diversity, neutralization and
count-only cost.  Population size is held constant by the audit harness, so
this is not a fitness or selection experiment.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, replace
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..cfg import load_config
from ..checkpointing import config_sha256
from ..subject_vm import (
    SUBJECT_VM_RECALL_STRUCTURE_EVOLUTION_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_SCHEMA,
    SubjectVMRecallStructureEvolutionConfig,
    SubjectVMRuntime,
    SubjectVMThoughtEventRecallConfig,
    validate_subject_vm_config,
)
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_event_t4_delayed_utility import _prepare_output
from .subject_vm_thought_event_t9_evolvable_recall_structure import (
    ThoughtEventT9Parameters,
    _append_parent_events_and_activate,
    _expression_probe,
    _prime_parent_structure,
    _structure_arrays,
    _structure_sha,
)

T10_STUDY_SCHEMA = "se-subject-vm-thought-event-t10-source-health-study-v1"
T10_RECORD_SCHEMA = "se-subject-vm-thought-event-t10-source-health-seed-record-v1"


@dataclass(frozen=True)
class ThoughtEventT10Parameters:
    seeds: tuple[int, ...]
    lineages: int = 16
    replacement_generations: int = 4
    mutation_probability: float = 0.55
    field_mutation_probability: float = 0.50
    gate_mutation_std: float = 0.25
    gate_min: float = -1.5
    gate_max: float = 1.5

    def validate(self) -> None:
        if len(self.seeds) < 3 or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("T10 requires at least three unique seeds")
        if self.lineages != 16 or self.replacement_generations != 4:
            raise ValueError("T10 source population contract changed")
        if not 0.0 < self.mutation_probability < 1.0:
            raise ValueError("T10 mutation probability must be interior")
        if not 0.0 < self.field_mutation_probability < 1.0:
            raise ValueError("T10 field mutation probability must be interior")
        if (self.gate_min, self.gate_max, self.gate_mutation_std) != (-1.5, 1.5, 0.25):
            raise ValueError("T10 gate mutation contract changed")


def _evolution_config(*, enabled: bool, mutate: bool, p: ThoughtEventT10Parameters) -> SubjectVMRecallStructureEvolutionConfig:
    if not enabled:
        return SubjectVMRecallStructureEvolutionConfig()
    probability = p.mutation_probability if mutate else 0.0
    field = p.field_mutation_probability if mutate else 0.0
    return SubjectVMRecallStructureEvolutionConfig(
        schema=SUBJECT_VM_RECALL_STRUCTURE_EVOLUTION_SCHEMA,
        enabled=True,
        mutation_probability=probability,
        port_mutation_probability=field,
        gate_mutation_probability=field,
        routing_mutation_probability=field,
        gate_mutation_std=p.gate_mutation_std,
        gate_min=p.gate_min,
        gate_max=p.gate_max,
        birth_mutation_base_cost_units=3,
        birth_mutation_per_field_cost_units=2,
        maintenance_per_active_path_tick_cost_units=5,
        maintenance_per_routed_edge_tick_cost_units=7,
    )


def _run_config(base: Any, *, seed: int, enabled: bool, mutate: bool, p: ThoughtEventT10Parameters) -> Any:
    recall = SubjectVMThoughtEventRecallConfig(
        schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_SCHEMA,
        enabled=True,
        content_mode="identity",
        min_age_ticks=1,
        max_ingress_paths=1,
        search_per_slot_cost_units=1,
        read_base_cost_units=1,
        read_per_coordinate_cost_units=1,
        ingress_per_path_cost_units=1,
        structure_evolution=_evolution_config(enabled=enabled, mutate=mutate, p=p),
    )
    subject_vm = replace(base.subject_vm, thought_event=replace(base.subject_vm.thought_event, recall=recall))
    validate_subject_vm_config(subject_vm)
    return replace(base, run=replace(base.run, seed=int(seed)), subject_vm=subject_vm)


def _row_fingerprints(arrays: dict[str, np.ndarray]) -> list[str]:
    count = next(iter(arrays.values())).shape[0]
    result: list[str] = []
    for row in range(count):
        h = hashlib.sha256()
        for name in sorted(arrays):
            value = np.ascontiguousarray(arrays[name][row])
            h.update(name.encode("utf-8"))
            h.update(str(value.dtype).encode("ascii"))
            h.update(np.asarray(value.shape, dtype=np.int64).tobytes())
            h.update(value.tobytes())
        result.append(h.hexdigest())
    return result


def _rows_equal(a: dict[str, np.ndarray], b: dict[str, np.ndarray]) -> np.ndarray:
    count = next(iter(a.values())).shape[0]
    equal = np.ones(count, dtype=bool)
    for key in a:
        equal &= np.all(a[key] == b[key], axis=tuple(range(1, a[key].ndim)))
    return equal


def _active_recall_fraction(runtime: SubjectVMRuntime, rows: np.ndarray) -> float:
    storage = runtime.storage
    assert storage is not None
    active = np.any(storage.node_expressed[rows] & (storage.node_recall_port[rows] >= 0), axis=1)
    return float(np.mean(active))


def _seed_arm(base: Any, *, seed: int, arm: str, enabled: bool, mutate: bool, p: ThoughtEventT10Parameters) -> dict[str, Any]:
    cfg = _run_config(base, seed=seed, enabled=enabled, mutate=mutate, p=p)
    capacity = p.lineages * 2
    block_a = np.arange(p.lineages, dtype=np.int32)
    block_b = np.arange(p.lineages, capacity, dtype=np.int32)
    entity_ids = np.zeros(capacity, dtype=np.uint64)
    subject_ids = np.zeros(capacity, dtype=np.uint64)
    entity_ids[block_a] = np.arange(1, p.lineages + 1, dtype=np.uint64) + np.uint64(seed * 100000)
    subject_ids[block_a] = np.arange(1, p.lineages + 1, dtype=np.uint64) + np.uint64(seed * 1000000)
    runtime = SubjectVMRuntime.initialize(
        cfg.subject_vm,
        entity_capacity=capacity,
        active_rows=block_a,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    t9p = ThoughtEventT9Parameters(seeds=(seed, seed + 1, seed + 2))
    _prime_parent_structure(runtime, block_a, t9p)
    founder = _structure_arrays(runtime, block_a)
    parent_rows = block_a
    child_rows = block_b
    parent_arrays = founder
    parent_fingerprints = _row_fingerprints(parent_arrays)
    founder_fingerprints = list(parent_fingerprints)
    generation_records: list[dict[str, Any]] = []
    retained_variant_eligible = 0
    retained_variant_exact = 0
    total_births = 0

    for generation in range(1, p.replacement_generations + 1):
        entity_ids[child_rows] = (
            np.arange(1, p.lineages + 1, dtype=np.uint64)
            + np.uint64(seed * 100000 + generation * 1000)
        )
        subject_ids[child_rows] = (
            np.arange(1, p.lineages + 1, dtype=np.uint64)
            + np.uint64(seed * 1000000 + generation * 1000)
        )
        before = asdict(runtime.thought_event_recall_accounting)
        runtime.inherit_births(parent_rows, child_rows, entity_ids, subject_ids)
        child_arrays = _structure_arrays(runtime, child_rows)
        child_fingerprints = _row_fingerprints(child_arrays)
        direct_equal = _rows_equal(parent_arrays, child_arrays)
        founder_equal = np.asarray([
            child_fingerprints[i] == founder_fingerprints[i] for i in range(p.lineages)
        ], dtype=bool)
        parent_is_variant = np.asarray([
            parent_fingerprints[i] != founder_fingerprints[i] for i in range(p.lineages)
        ], dtype=bool)
        retained_variant_eligible += int(np.count_nonzero(parent_is_variant))
        retained_variant_exact += int(np.count_nonzero(parent_is_variant & direct_equal))
        expression = _expression_probe(runtime, child_rows, seed + generation * 100)
        _append_parent_events_and_activate(
            runtime, child_rows, entity_ids, subject_ids, seed + generation * 100
        )
        after = asdict(runtime.thought_event_recall_accounting)
        delta = {key: int(after[key]) - int(before[key]) for key in after}
        storage = runtime.storage
        assert storage is not None
        active_nodes = storage.node_expressed[child_rows] & (storage.node_recall_port[child_rows] >= 0)
        active_ports = storage.node_recall_port[child_rows][active_nodes].astype(int).tolist()
        active_gates = storage.node_recall_gate[child_rows][active_nodes].astype(float).tolist()
        route_targets = storage.edge_target[child_rows, t9p.route_edge].astype(int).tolist()
        generation_records.append({
            "generation": generation,
            "population_before": p.lineages,
            "births": p.lineages,
            "population_after_replacement": p.lineages,
            "founder_replacement_fraction": 1.0,
            "direct_parent_exact_fraction": float(np.mean(direct_equal)),
            "founder_exact_fraction": float(np.mean(founder_equal)),
            "changed_from_parent_count": int(np.count_nonzero(~direct_equal)),
            "variant_parent_count": int(np.count_nonzero(parent_is_variant)),
            "retained_variant_exact_count": int(np.count_nonzero(parent_is_variant & direct_equal)),
            "active_recall_fraction": _active_recall_fraction(runtime, child_rows),
            "unique_structure_count": len(set(child_fingerprints)),
            "structure_sha256": _structure_sha(child_arrays),
            "active_ports": active_ports,
            "active_gate_min": float(min(active_gates)) if active_gates else 0.0,
            "active_gate_max": float(max(active_gates)) if active_gates else 0.0,
            "route_target_unique_count": len(set(route_targets)),
            "expression": expression,
            "accounting_delta": delta,
        })
        total_births += p.lineages
        runtime.release_deaths(parent_rows, entity_ids, subject_ids)
        entity_ids[parent_rows] = 0
        subject_ids[parent_rows] = 0
        parent_rows, child_rows = child_rows, parent_rows
        parent_arrays = child_arrays
        parent_fingerprints = child_fingerprints

    final_arrays = _structure_arrays(runtime, parent_rows)
    snapshot = runtime.snapshot_state()
    assert snapshot is not None
    clone = runtime.clone()
    clone_arrays = _structure_arrays(clone, parent_rows)
    alive = entity_ids != 0
    restored = SubjectVMRuntime.restore(
        cfg.subject_vm,
        entity_capacity=capacity,
        payload=snapshot,
        alive=alive,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    restored_arrays = _structure_arrays(restored, parent_rows)
    final_fingerprints = _row_fingerprints(final_arrays)
    return {
        "arm": arm,
        "config_sha256": config_sha256(cfg),
        "total_births": total_births,
        "replacement_generations": p.replacement_generations,
        "stable_population_size": p.lineages,
        "generation_records": generation_records,
        "final_unique_structure_count": len(set(final_fingerprints)),
        "final_founder_exact_fraction": float(np.mean(np.asarray(final_fingerprints) == np.asarray(founder_fingerprints))),
        "retained_variant_eligible": retained_variant_eligible,
        "retained_variant_exact": retained_variant_exact,
        "retained_variant_exact_fraction": (
            float(retained_variant_exact / retained_variant_eligible)
            if retained_variant_eligible else 1.0
        ),
        "final_active_recall_fraction": _active_recall_fraction(runtime, parent_rows),
        "clone_exact": all(np.array_equal(final_arrays[k], clone_arrays[k]) for k in final_arrays),
        "checkpoint_exact": all(np.array_equal(final_arrays[k], restored_arrays[k]) for k in final_arrays),
        "recall_accounting": asdict(runtime.thought_event_recall_accounting),
        "final_structure_sha256": _structure_sha(final_arrays),
    }


def _seed_record(base: Any, *, seed: int, root: Path, p: ThoughtEventT10Parameters) -> dict[str, Any]:
    arms = {
        arm: _seed_arm(base, seed=seed, arm=arm, enabled=enabled, mutate=mutate, p=p)
        for arm, enabled, mutate in (
            ("disabled-neutral-control", False, False),
            ("enabled-zero-mutation-control", True, False),
            ("bounded-hereditary-variation", True, True),
        )
    }
    record: dict[str, Any] = {
        "schema": T10_RECORD_SCHEMA,
        "project_version": __version__,
        "seed": int(seed),
        "arms": arms,
        "source_contract": {
            "controlled_population_not_fitness": True,
            "full_replacement_each_generation": True,
            "birth_lifecycle_hook_used": True,
            "death_lifecycle_hook_used": True,
            "selection_enabled": False,
            "simulation_rng_consumed_by_recall_mutation": False,
        },
        "maximum_simultaneous_recall_paths": 1,
        "multi_head_enabled": False,
        "retention_policy_change": False,
        "language_change": False,
    }
    record["record_sha256"] = _canonical_sha256(record)
    _write_json(root / f"seed_{seed}" / "seed_record.json", record)
    return record


def run_t10_study(config_path: str | Path, *, output_dir: str | Path, parameters: ThoughtEventT10Parameters, overwrite: bool = False) -> dict[str, Any]:
    parameters.validate()
    config_source = Path(config_path).expanduser().resolve()
    root = Path(output_dir).expanduser().resolve()
    _prepare_output(root, overwrite=overwrite)
    base = load_config(config_source)
    records = [_seed_record(base, seed=int(seed), root=root, p=parameters) for seed in parameters.seeds]
    report: dict[str, Any] = {
        "schema": T10_STUDY_SCHEMA,
        "project_version": __version__,
        "config": config_source.name,
        "config_file_sha256": _sha256_file(config_source),
        "parameters": asdict(parameters),
        "seed_records": records,
        "interpretation_boundary": {
            "controlled_source_population": True,
            "ecological_fitness_or_selection_test": False,
            "hereditary_persistence_and_health_only": True,
        },
    }
    report["study_sha256"] = _canonical_sha256(report)
    _write_json(root / "study_report.json", report)
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/mvp_short_subject_vm_thought_event_t10_source_health.json")
    parser.add_argument("--output", required=True)
    parser.add_argument("--seeds", default="13301,13302,13303,13304,13305,13306,13307,13308,13309")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    seeds = tuple(int(v.strip()) for v in args.seeds.split(",") if v.strip())
    report = run_t10_study(args.config, output_dir=args.output, parameters=ThoughtEventT10Parameters(seeds=seeds), overwrite=args.overwrite)
    print(json.dumps({"study_sha256": report["study_sha256"], "seeds": list(seeds)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
