"""FB-I2 controlled hereditary-variation and physical-cost source-health audit.

The harness performs four complete replacements of a stable 16-lineage
population without fitness selection.  It qualifies only that role-neutral
feedback ingress structure can inherit, mutate within frozen bounds, persist
across generations, and pay content-independent active-path physical cost.
It does not test ecological advantage, reinforcement learning, or natural
selection for feedback use.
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
    OP_LINEAR,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_FEEDBACK_EVENT_WIDTH,
    SUBJECT_VM_FEEDBACK_INGRESS_EVOLUTION_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_PHYSICAL_COST_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE2_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMFeedbackIngressConfig,
    SubjectVMFeedbackIngressEvolutionConfig,
    SubjectVMFeedbackIngressPhysicalCostConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    build_feedback_physical_cost_batch,
    validate_subject_vm_config,
)
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_event_t4_delayed_utility import _prepare_output

STUDY_SCHEMA = "se-subject-vm-feedback-ingress-fbi2-source-health-study-v1"
RECORD_SCHEMA = "se-subject-vm-feedback-ingress-fbi2-source-health-seed-record-v1"
SEEDS = (17321, 17322, 17323)
SAFE_ENERGY_PER_COST_UNIT = 0.0000078125


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = SEEDS
    lineages: int = 16
    replacement_generations: int = 4
    expressed_nodes_per_subject: int = 8
    founder_active_paths: int = 2
    max_ingress_paths: int = 4
    mutation_probability: float = 0.55
    field_mutation_probability: float = 0.50
    gate_mutation_std: float = 0.25
    gate_min: float = -1.5
    gate_max: float = 1.5
    active_path_cost_units: int = 2
    energy_per_cost_unit: float = SAFE_ENERGY_PER_COST_UNIT

    def validate(self) -> None:
        if self.seeds != SEEDS:
            raise ValueError("FB-I2 frozen seed panel changed")
        if (self.lineages, self.replacement_generations) != (16, 4):
            raise ValueError("FB-I2 controlled replacement contract changed")
        if (self.expressed_nodes_per_subject, self.founder_active_paths, self.max_ingress_paths) != (8, 2, 4):
            raise ValueError("FB-I2 feedback path geometry changed")
        if (self.mutation_probability, self.field_mutation_probability) != (0.55, 0.50):
            raise ValueError("FB-I2 mutation probabilities changed")
        if (self.gate_mutation_std, self.gate_min, self.gate_max) != (0.25, -1.5, 1.5):
            raise ValueError("FB-I2 gate mutation bounds changed")
        if self.active_path_cost_units != 2 or self.energy_per_cost_unit != SAFE_ENERGY_PER_COST_UNIT:
            raise ValueError("FB-I2 physical cost scale changed")


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=2, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _subject_vm_config(p: Parameters, *, mutate: bool) -> SubjectVMConfig:
    probability = p.mutation_probability if mutate else 0.0
    field = p.field_mutation_probability if mutate else 0.0
    cfg = SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE2_SCHEMA,
        node_state_width=3,
        regions=_regions(),
        activation=SubjectVMActivationConfig(
            schema=SUBJECT_VM_ACTIVATION_SCHEMA,
            input_port_schema=SUBJECT_VM_INPUT_PORT_SCHEMA,
            output_port_schema=SUBJECT_VM_OUTPUT_PORT_SCHEMA,
            activation_clip=8.0,
            output_clip=8.0,
        ),
        feedback_ingress=SubjectVMFeedbackIngressConfig(
            schema=SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
            enabled=True,
            fact_clip=4.0,
            max_ingress_paths=p.max_ingress_paths,
            evolution=SubjectVMFeedbackIngressEvolutionConfig(
                schema=SUBJECT_VM_FEEDBACK_INGRESS_EVOLUTION_SCHEMA,
                enabled=True,
                mutation_probability=probability,
                port_mutation_probability=field,
                gate_mutation_probability=field,
                gate_mutation_std=p.gate_mutation_std,
                gate_min=p.gate_min,
                gate_max=p.gate_max,
            ),
            physical_cost=SubjectVMFeedbackIngressPhysicalCostConfig(
                schema=SUBJECT_VM_FEEDBACK_INGRESS_PHYSICAL_COST_SCHEMA,
                enabled=True,
                active_path_cost_units=p.active_path_cost_units,
                energy_per_cost_unit=p.energy_per_cost_unit,
            ),
        ),
    )
    validate_subject_vm_config(cfg)
    return cfg


def _effective_config(base: Any, *, seed: int, mutate: bool, p: Parameters) -> Any:
    return replace(
        base,
        run=replace(base.run, seed=int(seed)),
        subject_vm=_subject_vm_config(p, mutate=mutate),
    )


def _feedback_arrays(runtime: SubjectVMRuntime, rows: np.ndarray) -> dict[str, np.ndarray]:
    storage = runtime.storage
    assert storage is not None
    return {
        "port": storage.node_feedback_port[rows].copy(),
        "gate": storage.node_feedback_gate[rows].copy(),
    }


def _row_fingerprints(arrays: dict[str, np.ndarray]) -> list[str]:
    count = next(iter(arrays.values())).shape[0]
    result: list[str] = []
    for row in range(count):
        digest = hashlib.sha256()
        for name in sorted(arrays):
            value = np.ascontiguousarray(arrays[name][row])
            digest.update(name.encode("utf-8"))
            digest.update(str(value.dtype).encode("ascii"))
            digest.update(np.asarray(value.shape, dtype=np.int64).tobytes())
            digest.update(value.tobytes())
        result.append(digest.hexdigest())
    return result


def _rows_equal(a: dict[str, np.ndarray], b: dict[str, np.ndarray]) -> np.ndarray:
    count = next(iter(a.values())).shape[0]
    equal = np.ones(count, dtype=bool)
    for key in a:
        equal &= np.all(a[key] == b[key], axis=tuple(range(1, a[key].ndim)))
    return equal


def _prime_founders(runtime: SubjectVMRuntime, rows: np.ndarray, p: Parameters) -> None:
    storage = runtime.storage
    assert storage is not None
    storage.node_expressed[rows] = False
    storage.node_feedback_port[rows] = np.int16(-1)
    storage.node_feedback_gate[rows] = np.float32(0.0)
    for node in range(p.expressed_nodes_per_subject):
        storage.node_expressed[rows, node] = True
        storage.node_operator_id[rows, node] = OP_LINEAR
        storage.node_activation_phase[rows, node] = 0
        storage.node_output_port[rows, node] = np.int16(node % 8)
        storage.node_output_gate[rows, node] = np.float32(1.0)
    storage.node_feedback_port[rows, 0] = np.int16(0)
    storage.node_feedback_gate[rows, 0] = np.float32(0.75)
    storage.node_feedback_port[rows, 1] = np.int16(8)
    storage.node_feedback_gate[rows, 1] = np.float32(-0.50)
    storage.validate_internal()


def _active_path_counts(runtime: SubjectVMRuntime, rows: np.ndarray) -> np.ndarray:
    storage = runtime.storage
    assert storage is not None
    return np.sum(
        storage.node_expressed[rows] & (storage.node_feedback_port[rows] >= 0),
        axis=1,
        dtype=np.int64,
    )


def _cost_invariance_probe(runtime: SubjectVMRuntime, rows: np.ndarray, *, tick: int) -> dict[str, Any]:
    first = runtime.feedback_physical_cost_for_rows(rows, tick=tick)
    clone = runtime.clone()
    storage = clone.storage
    assert storage is not None
    active = storage.node_expressed[rows] & (storage.node_feedback_port[rows] >= 0)
    for row_index, row in enumerate(rows.tolist()):
        nodes = np.flatnonzero(active[row_index])
        for offset, node in enumerate(nodes.tolist()):
            current = int(storage.node_feedback_port[row, node])
            storage.node_feedback_port[row, node] = np.int16((current + 7 + offset) % SUBJECT_VM_FEEDBACK_EVENT_WIDTH)
            gate = float(storage.node_feedback_gate[row, node])
            replacement = -gate if abs(gate) > 1.0e-7 else 0.25
            storage.node_feedback_gate[row, node] = np.float32(replacement)
    storage.validate_internal()
    second = clone.feedback_physical_cost_for_rows(rows, tick=tick + 1)
    return {
        "active_path_count_equal": bool(np.array_equal(first.active_path_count, second.active_path_count)),
        "counted_cost_units_equal": bool(np.array_equal(first.counted_cost_units, second.counted_cost_units)),
        "energy_cost_equal": bool(np.array_equal(first.energy_cost, second.energy_cost)),
        "expected_units_exact": bool(
            np.array_equal(
                first.counted_cost_units,
                first.active_path_count.astype(np.int64) * int(runtime.cfg.feedback_ingress.physical_cost.active_path_cost_units),
            )
        ),
        "expected_energy_exact": bool(
            np.allclose(
                first.energy_cost,
                first.counted_cost_units.astype(np.float64) * float(runtime.cfg.feedback_ingress.physical_cost.energy_per_cost_unit),
                rtol=0.0,
                atol=1.0e-15,
            )
        ),
    }


def _seed_arm(base: Any, *, seed: int, arm: str, mutate: bool, p: Parameters) -> dict[str, Any]:
    cfg = _effective_config(base, seed=seed, mutate=mutate, p=p)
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
    _prime_founders(runtime, block_a, p)
    founder = _feedback_arrays(runtime, block_a)
    founder_fingerprints = _row_fingerprints(founder)
    parent_rows = block_a
    child_rows = block_b
    parent_arrays = founder
    parent_fingerprints = list(founder_fingerprints)
    generation_records: list[dict[str, Any]] = []
    retained_variant_eligible = 0
    retained_variant_exact = 0
    total_births = 0
    max_observed_paths = 0

    cost_invariance = _cost_invariance_probe(runtime, parent_rows, tick=1)

    for generation in range(1, p.replacement_generations + 1):
        entity_ids[child_rows] = (
            np.arange(1, p.lineages + 1, dtype=np.uint64)
            + np.uint64(seed * 100000 + generation * 1000)
        )
        subject_ids[child_rows] = (
            np.arange(1, p.lineages + 1, dtype=np.uint64)
            + np.uint64(seed * 1000000 + generation * 1000)
        )
        before = asdict(runtime.feedback_ingress_accounting)
        runtime.inherit_births(parent_rows, child_rows, entity_ids, subject_ids)
        child_arrays = _feedback_arrays(runtime, child_rows)
        child_fingerprints = _row_fingerprints(child_arrays)
        direct_equal = _rows_equal(parent_arrays, child_arrays)
        founder_equal = np.asarray(
            [child_fingerprints[i] == founder_fingerprints[i] for i in range(p.lineages)],
            dtype=bool,
        )
        parent_is_variant = np.asarray(
            [parent_fingerprints[i] != founder_fingerprints[i] for i in range(p.lineages)],
            dtype=bool,
        )
        retained_variant_eligible += int(np.count_nonzero(parent_is_variant))
        retained_variant_exact += int(np.count_nonzero(parent_is_variant & direct_equal))
        path_counts = _active_path_counts(runtime, child_rows)
        max_observed_paths = max(max_observed_paths, int(np.max(path_counts, initial=0)))
        cost = build_feedback_physical_cost_batch(runtime.storage, rows=child_rows, tick=generation)
        after = asdict(runtime.feedback_ingress_accounting)
        delta = {
            key: (float(after[key]) - float(before[key]) if isinstance(after[key], float) else int(after[key]) - int(before[key]))
            for key in after
        }
        storage = runtime.storage
        assert storage is not None
        active_mask = storage.node_expressed[child_rows] & (storage.node_feedback_port[child_rows] >= 0)
        active_gates = storage.node_feedback_gate[child_rows][active_mask].astype(float)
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
            "unique_structure_count": len(set(child_fingerprints)),
            "active_path_min": int(np.min(path_counts, initial=0)),
            "active_path_max": int(np.max(path_counts, initial=0)),
            "active_gate_min": float(np.min(active_gates, initial=0.0)),
            "active_gate_max": float(np.max(active_gates, initial=0.0)),
            "physical_active_paths": int(cost.total_active_paths),
            "physical_counted_cost_units": int(cost.total_counted_cost_units),
            "physical_energy": float(cost.total_physical_energy),
            "lifetime_feedback_reset": bool(not np.any(storage.feedback_valid[child_rows])),
            "accounting_delta": delta,
        })
        total_births += p.lineages
        runtime.release_deaths(parent_rows, entity_ids, subject_ids)
        entity_ids[parent_rows] = 0
        subject_ids[parent_rows] = 0
        parent_rows, child_rows = child_rows, parent_rows
        parent_arrays = child_arrays
        parent_fingerprints = child_fingerprints

    final_arrays = _feedback_arrays(runtime, parent_rows)
    final_fingerprints = _row_fingerprints(final_arrays)
    snapshot = runtime.snapshot_state()
    assert snapshot is not None
    clone = runtime.clone()
    clone_arrays = _feedback_arrays(clone, parent_rows)
    alive = entity_ids != 0
    restored = SubjectVMRuntime.restore(
        cfg.subject_vm,
        entity_capacity=capacity,
        payload=snapshot,
        alive=alive,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    restored_arrays = _feedback_arrays(restored, parent_rows)
    return {
        "arm": arm,
        "config_sha256": config_sha256(cfg),
        "total_births": total_births,
        "replacement_generations": p.replacement_generations,
        "stable_population_size": p.lineages,
        "generation_records": generation_records,
        "final_unique_structure_count": len(set(final_fingerprints)),
        "final_founder_exact_fraction": float(
            np.mean(np.asarray(final_fingerprints) == np.asarray(founder_fingerprints))
        ),
        "retained_variant_eligible": retained_variant_eligible,
        "retained_variant_exact": retained_variant_exact,
        "retained_variant_exact_fraction": (
            float(retained_variant_exact / retained_variant_eligible)
            if retained_variant_eligible else 1.0
        ),
        "max_observed_active_paths": max_observed_paths,
        "clone_exact": all(np.array_equal(final_arrays[k], clone_arrays[k]) for k in final_arrays),
        "checkpoint_exact": all(np.array_equal(final_arrays[k], restored_arrays[k]) for k in final_arrays),
        "cost_invariance": cost_invariance,
        "feedback_accounting": asdict(runtime.feedback_ingress_accounting),
    }


def _seed_record(base: Any, *, seed: int, root: Path, p: Parameters) -> dict[str, Any]:
    arms = {
        "enabled-zero-mutation-control": _seed_arm(
            base, seed=seed, arm="enabled-zero-mutation-control", mutate=False, p=p
        ),
        "bounded-hereditary-variation": _seed_arm(
            base, seed=seed, arm="bounded-hereditary-variation", mutate=True, p=p
        ),
    }
    control = arms["enabled-zero-mutation-control"]
    variation = arms["bounded-hereditary-variation"]
    gates = {
        "zero_mutation_exact_inheritance": bool(
            control["final_founder_exact_fraction"] == 1.0
            and all(r["direct_parent_exact_fraction"] == 1.0 for r in control["generation_records"])
            and int(control["feedback_accounting"]["mutated_births"]) == 0
        ),
        "mutation_exposed": bool(
            int(variation["feedback_accounting"]["mutated_births"]) > 0
            and int(variation["feedback_accounting"]["port_mutations"]) > 0
            and int(variation["feedback_accounting"]["gate_mutations"]) > 0
            and variation["final_unique_structure_count"] > 1
        ),
        "variant_persistence_observed": bool(
            int(variation["retained_variant_eligible"]) > 0
            and int(variation["retained_variant_exact"]) > 0
        ),
        "path_bound_respected": bool(
            int(variation["max_observed_active_paths"]) <= p.max_ingress_paths
        ),
        "lifetime_feedback_never_inherited": bool(
            all(r["lifetime_feedback_reset"] for arm in arms.values() for r in arm["generation_records"])
        ),
        "physical_cost_content_invariant": bool(
            all(all(arm["cost_invariance"].values()) for arm in arms.values())
        ),
        "clone_checkpoint_exact": bool(
            all(bool(arm["clone_exact"] and arm["checkpoint_exact"]) for arm in arms.values())
        ),
    }
    record: dict[str, Any] = {
        "schema": RECORD_SCHEMA,
        "project_version": __version__,
        "seed": int(seed),
        "arms": arms,
        "qualification_gates": gates,
        "seed_qualified": bool(all(gates.values())),
        "source_contract": {
            "controlled_population_not_fitness": True,
            "full_replacement_each_generation": True,
            "selection_enabled": False,
            "simulation_rng_consumed_by_feedback_mutation": False,
            "feedback_content_used_by_physical_cost": False,
            "actual_action_or_outcome_semantics_used_by_mutation": False,
        },
    }
    record["record_sha256"] = _canonical_sha256(record)
    _write_json(root / f"seed_{seed}" / "seed_record.json", record)
    return record


def run_study(
    config_path: str | Path,
    *,
    output_dir: str | Path,
    parameters: Parameters = Parameters(),
    overwrite: bool = False,
) -> dict[str, Any]:
    parameters.validate()
    source = Path(config_path).expanduser().resolve()
    root = Path(output_dir).expanduser().resolve()
    _prepare_output(root, overwrite=overwrite)
    base = load_config(source)
    records = [_seed_record(base, seed=seed, root=root, p=parameters) for seed in parameters.seeds]
    report: dict[str, Any] = {
        "schema": STUDY_SCHEMA,
        "project_version": __version__,
        "config": source.name,
        "config_file_sha256": _sha256_file(source),
        "parameters": asdict(parameters),
        "seed_records": records,
        "qualified_seed_count": int(sum(bool(r["seed_qualified"]) for r in records)),
        "panel_qualified": bool(all(bool(r["seed_qualified"]) for r in records)),
        "interpretation_boundary": {
            "feedback_mutation_and_cost_substrate_only": True,
            "ecological_turnover_test": False,
            "fitness_or_selection_test": False,
            "reinforcement_learning_claim": False,
            "sg11_reopened": False,
        },
    }
    report["study_sha256"] = _canonical_sha256(report)
    _write_json(root / "study_report.json", report)
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/mvp_small.json")
    parser.add_argument("--output", required=True)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    report = run_study(args.config, output_dir=args.output, overwrite=args.overwrite)
    print(
        json.dumps(
            {
                "study_sha256": report["study_sha256"],
                "qualified_seed_count": report["qualified_seed_count"],
                "panel_qualified": report["panel_qualified"],
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
