"""T11 shared-source neutral drift versus downstream selection separation.

A single bounded-variation Subject VM source snapshot is constructed per seed,
then restored into four branches with mutation disabled after branching:

* neutral drift: one deterministic identity-independent winner per pair;
* maintenance-cost conditioned replacement: lower count-only structure cost wins;
* downstream-expression conditioned replacement: larger readout-only recall effect wins;
* permuted-expression control: the same score distribution is assigned to the
  wrong lineage before parent choice.

Every pair produces exactly two offspring and every generation fully replaces
all 16 parents.  The harness therefore separates experimental parent-choice
responses from neutral drift while preserving population size, pair support,
birth/death counts and standing variation.  It is not a natural-selection,
fitness, value or chain-of-thought experiment.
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
    SubjectVMRuntime,
    execute_activation,
)
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_event_t4_delayed_utility import _prepare_output
from .subject_vm_thought_event_t9_evolvable_recall_structure import (
    ThoughtEventT9Parameters,
    _prime_parent_structure,
    _structure_arrays,
    _structure_sha,
)
from .subject_vm_thought_event_t10_source_health import (
    ThoughtEventT10Parameters,
    _run_config as _t10_run_config,
    _row_fingerprints,
)

T11_STUDY_SCHEMA = "se-subject-vm-thought-event-t11-selection-separation-study-v1"
T11_RECORD_SCHEMA = "se-subject-vm-thought-event-t11-selection-separation-seed-record-v1"

_ARMS = (
    "neutral-drift",
    "maintenance-cost-conditioned",
    "downstream-expression-conditioned",
    "permuted-expression-control",
)


@dataclass(frozen=True)
class ThoughtEventT11Parameters:
    seeds: tuple[int, ...]
    lineages: int = 16
    branch_generations: int = 4
    source_mutation_probability: float = 0.65
    source_field_mutation_probability: float = 0.55
    gate_mutation_std: float = 0.25
    gate_min: float = -1.5
    gate_max: float = 1.5

    def validate(self) -> None:
        if len(self.seeds) < 3 or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("T11 requires at least three unique seeds")
        if self.lineages != 16 or self.branch_generations != 4:
            raise ValueError("T11 population/generation contract changed")
        if not 0.0 < self.source_mutation_probability < 1.0:
            raise ValueError("T11 source mutation probability must be interior")
        if not 0.0 < self.source_field_mutation_probability < 1.0:
            raise ValueError("T11 field mutation probability must be interior")
        if (self.gate_min, self.gate_max, self.gate_mutation_std) != (-1.5, 1.5, 0.25):
            raise ValueError("T11 gate bounds changed")


def _t10_parameters(seed: int, p: ThoughtEventT11Parameters, *, mutate: bool) -> ThoughtEventT10Parameters:
    return ThoughtEventT10Parameters(
        seeds=(seed, seed + 1, seed + 2),
        lineages=p.lineages,
        replacement_generations=p.branch_generations,
        mutation_probability=p.source_mutation_probability if mutate else 0.0,
        field_mutation_probability=p.source_field_mutation_probability if mutate else 0.0,
        gate_mutation_std=p.gate_mutation_std,
        gate_min=p.gate_min,
        gate_max=p.gate_max,
    )


def _payload_sha256(value: Any) -> str:
    h = hashlib.sha256()

    def update(item: Any) -> None:
        if isinstance(item, dict):
            h.update(b"d")
            for key in sorted(item):
                update(str(key))
                update(item[key])
        elif isinstance(item, (list, tuple)):
            h.update(b"l")
            h.update(np.asarray([len(item)], dtype=np.int64).tobytes())
            for child in item:
                update(child)
        elif isinstance(item, np.ndarray):
            array = np.ascontiguousarray(item)
            h.update(b"a")
            h.update(str(array.dtype).encode("ascii"))
            h.update(np.asarray(array.shape, dtype=np.int64).tobytes())
            h.update(array.tobytes())
        elif isinstance(item, (np.integer, int)):
            h.update(b"i")
            h.update(str(int(item)).encode("ascii"))
        elif isinstance(item, (np.floating, float)):
            h.update(b"f")
            h.update(np.float64(item).tobytes())
        elif isinstance(item, (np.bool_, bool)):
            h.update(b"b1" if bool(item) else b"b0")
        elif item is None:
            h.update(b"n")
        else:
            data = str(item).encode("utf-8")
            h.update(b"s")
            h.update(np.asarray([len(data)], dtype=np.int64).tobytes())
            h.update(data)

    update(value)
    return h.hexdigest()


def _row_expression_scores(runtime: SubjectVMRuntime, rows: np.ndarray, seed: int) -> np.ndarray:
    storage = runtime.storage
    if storage is None:
        raise ValueError("T11 requires Subject VM storage")
    width = int(runtime.cfg.trace.token_width)
    token = np.linspace(-0.95, 0.95, width, dtype=np.float32)
    tokens = np.tile(token[None, :], (rows.size, 1))
    ids = np.arange(1, rows.size + 1, dtype=np.uint64) + np.uint64(seed * 10000)
    ticks = np.zeros(rows.size, dtype=np.int64)
    inputs = np.zeros((rows.size, 16), dtype=np.float32)
    identity = execute_activation(
        storage.clone(), rows=rows, input_values=inputs, tick=1, output_width=8,
        recalled_tokens=tokens, recalled_event_ids=ids, recalled_event_ticks=ticks,
        recall_content_mode="identity",
    )
    zero = execute_activation(
        storage.clone(), rows=rows, input_values=inputs, tick=1, output_width=8,
        recalled_tokens=np.zeros_like(tokens), recalled_event_ids=ids,
        recalled_event_ticks=ticks, recall_content_mode="zero-content-control",
    )
    assert identity.thought_tokens is not None and zero.thought_tokens is not None
    delta = identity.thought_tokens.tokens.astype(np.float64) - zero.thought_tokens.tokens.astype(np.float64)
    return np.sqrt(np.sum(delta * delta, axis=1, dtype=np.float64))


def _row_maintenance_costs(runtime: SubjectVMRuntime, rows: np.ndarray) -> np.ndarray:
    storage = runtime.storage
    if storage is None:
        raise ValueError("T11 requires Subject VM storage")
    cfg = runtime.cfg.thought_event.recall.structure_evolution
    result = np.zeros(rows.size, dtype=np.int64)
    for index, row in enumerate(rows.tolist()):
        active_nodes = np.flatnonzero(
            storage.node_expressed[row] & (storage.node_recall_port[row] >= 0)
        )
        routed = 0
        if active_nodes.size:
            routed = int(np.count_nonzero(
                storage.edge_expressed[row]
                & np.isin(storage.edge_source[row], active_nodes)
            ))
        result[index] = (
            int(active_nodes.size) * int(cfg.maintenance_per_active_path_tick_cost_units)
            + routed * int(cfg.maintenance_per_routed_edge_tick_cost_units)
        )
    return result


def _stable_u64(*parts: int) -> int:
    h = hashlib.sha256()
    for part in parts:
        h.update(int(part).to_bytes(16, "little", signed=True))
    return int.from_bytes(h.digest()[:8], "little")


def _pairs(seed: int, generation: int, size: int) -> list[tuple[int, int, int]]:
    order = sorted(range(size), key=lambda slot: _stable_u64(seed, generation, slot, 11))
    return [
        (pair_index, int(order[2 * pair_index]), int(order[2 * pair_index + 1]))
        for pair_index in range(size // 2)
    ]


def _neutral_pick(seed: int, generation: int, pair_index: int, left: int, right: int) -> int:
    return left if (_stable_u64(seed, generation, pair_index, 29) & 1) == 0 else right


def _choose_parent_slots(
    *,
    arm: str,
    seed: int,
    generation: int,
    expression: np.ndarray,
    maintenance: np.ndarray,
) -> tuple[np.ndarray, list[dict[str, Any]]]:
    selected: list[int] = []
    records: list[dict[str, Any]] = []
    size = int(expression.size)
    permutation = np.roll(expression, 1)
    for pair_index, left, right in _pairs(seed, generation, size):
        neutral = _neutral_pick(seed, generation, pair_index, left, right)
        if arm == "neutral-drift":
            winner = neutral
            criterion_left = criterion_right = 0.0
        elif arm == "maintenance-cost-conditioned":
            criterion_left = float(maintenance[left])
            criterion_right = float(maintenance[right])
            winner = left if criterion_left < criterion_right else right if criterion_right < criterion_left else neutral
        elif arm == "downstream-expression-conditioned":
            criterion_left = float(expression[left])
            criterion_right = float(expression[right])
            winner = left if criterion_left > criterion_right else right if criterion_right > criterion_left else neutral
        elif arm == "permuted-expression-control":
            criterion_left = float(permutation[left])
            criterion_right = float(permutation[right])
            winner = left if criterion_left > criterion_right else right if criterion_right > criterion_left else neutral
        else:
            raise ValueError(f"unsupported T11 arm: {arm}")
        selected.extend((winner, winner))
        records.append({
            "pair_index": pair_index,
            "left_slot": left,
            "right_slot": right,
            "neutral_winner_slot": neutral,
            "selected_winner_slot": winner,
            "criterion_left": criterion_left,
            "criterion_right": criterion_right,
            "winner_expression_score": float(expression[winner]),
            "winner_maintenance_cost": int(maintenance[winner]),
        })
    return np.asarray(selected, dtype=np.int32), records


def _source_checkpoint(base: Any, *, seed: int, p: ThoughtEventT11Parameters) -> dict[str, Any]:
    source_cfg = _t10_run_config(
        base,
        seed=seed,
        enabled=True,
        mutate=True,
        p=_t10_parameters(seed, p, mutate=True),
    )
    capacity = p.lineages * 2
    founder_rows = np.arange(p.lineages, dtype=np.int32)
    source_rows = np.arange(p.lineages, capacity, dtype=np.int32)
    entity_ids = np.zeros(capacity, dtype=np.uint64)
    subject_ids = np.zeros(capacity, dtype=np.uint64)
    entity_ids[founder_rows] = np.arange(1, p.lineages + 1, dtype=np.uint64) + np.uint64(seed * 100000)
    subject_ids[founder_rows] = np.arange(1, p.lineages + 1, dtype=np.uint64) + np.uint64(seed * 1000000)
    runtime = SubjectVMRuntime.initialize(
        source_cfg.subject_vm,
        entity_capacity=capacity,
        active_rows=founder_rows,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    t9p = ThoughtEventT9Parameters(seeds=(seed, seed + 1, seed + 2))
    _prime_parent_structure(runtime, founder_rows, t9p)
    entity_ids[source_rows] = np.arange(1, p.lineages + 1, dtype=np.uint64) + np.uint64(seed * 100000 + 5000)
    subject_ids[source_rows] = np.arange(1, p.lineages + 1, dtype=np.uint64) + np.uint64(seed * 1000000 + 5000)
    runtime.inherit_births(founder_rows, source_rows, entity_ids, subject_ids)
    runtime.release_deaths(founder_rows, entity_ids, subject_ids)
    entity_ids[founder_rows] = 0
    subject_ids[founder_rows] = 0
    snapshot = runtime.snapshot_state()
    if snapshot is None:
        raise ValueError("T11 source checkpoint is missing")
    arrays = _structure_arrays(runtime, source_rows)
    expression = _row_expression_scores(runtime, source_rows, seed + 50)
    maintenance = _row_maintenance_costs(runtime, source_rows)
    fingerprints = _row_fingerprints(arrays)
    if len(set(fingerprints)) < 2:
        raise ValueError("T11 source has no standing recall-structure variation")
    if float(np.max(expression) - np.min(expression)) <= 1e-8:
        raise ValueError("T11 source has no downstream-expression variation")
    alive = entity_ids != 0
    return {
        "source_cfg": source_cfg,
        "capacity": capacity,
        "source_rows": source_rows,
        "free_rows": founder_rows,
        "entity_ids": entity_ids,
        "subject_ids": subject_ids,
        "alive": alive,
        "snapshot": snapshot,
        "checkpoint_sha256": _payload_sha256(snapshot),
        "structure_sha256": _structure_sha(arrays),
        "unique_structure_count": len(set(fingerprints)),
        "expression_range": [float(np.min(expression)), float(np.max(expression))],
        "maintenance_range": [int(np.min(maintenance)), int(np.max(maintenance))],
        "source_origins": np.arange(p.lineages, dtype=np.int32),
    }


def _restore_arm(base: Any, source: dict[str, Any], *, seed: int, p: ThoughtEventT11Parameters) -> tuple[SubjectVMRuntime, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    branch_cfg = _t10_run_config(
        base,
        seed=seed,
        enabled=True,
        mutate=False,
        p=_t10_parameters(seed, p, mutate=False),
    )
    entity_ids = np.asarray(source["entity_ids"], dtype=np.uint64).copy()
    subject_ids = np.asarray(source["subject_ids"], dtype=np.uint64).copy()
    runtime = SubjectVMRuntime.restore(
        branch_cfg.subject_vm,
        entity_capacity=int(source["capacity"]),
        payload=source["snapshot"],
        alive=np.asarray(source["alive"], dtype=bool),
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    return (
        runtime,
        np.asarray(source["source_rows"], dtype=np.int32).copy(),
        np.asarray(source["free_rows"], dtype=np.int32).copy(),
        entity_ids,
        subject_ids,
    )


def _effective_count(origins: np.ndarray) -> float:
    _, counts = np.unique(origins, return_counts=True)
    p = counts.astype(np.float64) / float(np.sum(counts))
    return float(1.0 / np.sum(p * p))


def _run_arm(
    base: Any,
    *,
    source: dict[str, Any],
    seed: int,
    arm: str,
    p: ThoughtEventT11Parameters,
) -> dict[str, Any]:
    runtime, parent_rows, child_rows, entity_ids, subject_ids = _restore_arm(base, source, seed=seed, p=p)
    source_arrays = _structure_arrays(runtime, parent_rows)
    initial_exact = _structure_sha(source_arrays) == str(source["structure_sha256"])
    origins = np.asarray(source["source_origins"], dtype=np.int32).copy()
    generation_records: list[dict[str, Any]] = []
    total_births = 0

    for generation in range(1, p.branch_generations + 1):
        expression = _row_expression_scores(runtime, parent_rows, seed + generation * 100)
        maintenance = _row_maintenance_costs(runtime, parent_rows)
        winner_slots, pair_records = _choose_parent_slots(
            arm=arm,
            seed=seed,
            generation=generation,
            expression=expression,
            maintenance=maintenance,
        )
        selected_expression = expression[winner_slots]
        selected_maintenance = maintenance[winner_slots]
        selected_origins = origins[winner_slots]
        before = asdict(runtime.thought_event_recall_accounting)
        for child_slot, winner_slot in enumerate(winner_slots.tolist()):
            child = int(child_rows[child_slot])
            parent = int(parent_rows[winner_slot])
            entity_ids[child] = np.uint64(seed * 100000 + 10000 + generation * 1000 + child_slot + 1)
            subject_ids[child] = np.uint64(seed * 1000000 + 10000 + generation * 1000 + child_slot + 1)
            runtime.inherit_births(
                np.asarray([parent], dtype=np.int32),
                np.asarray([child], dtype=np.int32),
                entity_ids,
                subject_ids,
            )
        child_arrays = _structure_arrays(runtime, child_rows)
        child_expression = _row_expression_scores(runtime, child_rows, seed + generation * 100 + 1)
        child_maintenance = _row_maintenance_costs(runtime, child_rows)
        after = asdict(runtime.thought_event_recall_accounting)
        accounting_delta = {key: int(after[key]) - int(before[key]) for key in after}
        direct_inheritance = all(
            np.array_equal(child_arrays[name], source_values[winner_slots])
            for name, source_values in _structure_arrays(runtime, parent_rows).items()
        )
        _, origin_counts = np.unique(selected_origins, return_counts=True)
        generation_records.append({
            "generation": generation,
            "population_before": p.lineages,
            "births": p.lineages,
            "deaths": p.lineages,
            "population_after": p.lineages,
            "pair_count": p.lineages // 2,
            "parent_choice_rule": arm,
            "pair_records": pair_records,
            "parent_population_expression_mean": float(np.mean(expression)),
            "selected_parent_expression_mean": float(np.mean(selected_expression)),
            "offspring_expression_mean": float(np.mean(child_expression)),
            "expression_selection_differential": float(np.mean(selected_expression) - np.mean(expression)),
            "parent_population_maintenance_mean": float(np.mean(maintenance)),
            "selected_parent_maintenance_mean": float(np.mean(selected_maintenance)),
            "offspring_maintenance_mean": float(np.mean(child_maintenance)),
            "maintenance_selection_differential": float(np.mean(selected_maintenance) - np.mean(maintenance)),
            "exact_structural_inheritance": bool(direct_inheritance),
            "unique_structure_count": len(set(_row_fingerprints(child_arrays))),
            "effective_source_origin_count": _effective_count(selected_origins),
            "dominant_source_origin_fraction": float(np.max(origin_counts) / p.lineages),
            "active_recall_fraction": float(np.mean(child_maintenance > 0)),
            "accounting_delta": accounting_delta,
        })
        total_births += p.lineages
        runtime.release_deaths(parent_rows, entity_ids, subject_ids)
        entity_ids[parent_rows] = 0
        subject_ids[parent_rows] = 0
        parent_rows, child_rows = child_rows, parent_rows
        origins = selected_origins.copy()

    final_expression = _row_expression_scores(runtime, parent_rows, seed + 999)
    final_maintenance = _row_maintenance_costs(runtime, parent_rows)
    final_arrays = _structure_arrays(runtime, parent_rows)
    clone = runtime.clone()
    clone_arrays = _structure_arrays(clone, parent_rows)
    snapshot = runtime.snapshot_state()
    assert snapshot is not None
    restored = SubjectVMRuntime.restore(
        runtime.cfg,
        entity_capacity=int(source["capacity"]),
        payload=snapshot,
        alive=entity_ids != 0,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    restored_arrays = _structure_arrays(restored, parent_rows)
    _, final_origin_counts = np.unique(origins, return_counts=True)
    return {
        "arm": arm,
        "config_sha256": config_sha256(replace(base, run=replace(base.run, seed=seed), subject_vm=runtime.cfg)),
        "shared_source_checkpoint_sha256": str(source["checkpoint_sha256"]),
        "shared_source_structure_sha256": str(source["structure_sha256"]),
        "initial_source_exact": bool(initial_exact),
        "branch_mutation_enabled": False,
        "total_births": total_births,
        "generation_records": generation_records,
        "final_expression_mean": float(np.mean(final_expression)),
        "final_expression_max": float(np.max(final_expression)),
        "final_maintenance_mean": float(np.mean(final_maintenance)),
        "final_unique_structure_count": len(set(_row_fingerprints(final_arrays))),
        "final_effective_source_origin_count": _effective_count(origins),
        "final_dominant_source_origin_fraction": float(np.max(final_origin_counts) / p.lineages),
        "final_active_recall_fraction": float(np.mean(final_maintenance > 0)),
        "clone_exact": all(np.array_equal(final_arrays[k], clone_arrays[k]) for k in final_arrays),
        "checkpoint_exact": all(np.array_equal(final_arrays[k], restored_arrays[k]) for k in final_arrays),
        "recall_accounting": asdict(runtime.thought_event_recall_accounting),
        "final_structure_sha256": _structure_sha(final_arrays),
    }


def _seed_record(base: Any, *, seed: int, root: Path, p: ThoughtEventT11Parameters) -> dict[str, Any]:
    source = _source_checkpoint(base, seed=seed, p=p)
    arms = {
        arm: _run_arm(base, source=source, seed=seed, arm=arm, p=p)
        for arm in _ARMS
    }
    source_public = {
        key: value
        for key, value in source.items()
        if key not in {"source_cfg", "snapshot", "entity_ids", "subject_ids", "alive", "source_rows", "free_rows", "source_origins"}
    }
    record: dict[str, Any] = {
        "schema": T11_RECORD_SCHEMA,
        "project_version": __version__,
        "seed": int(seed),
        "shared_source": source_public,
        "arms": arms,
        "pairing_contract": {
            "same_pair_generator_across_arms": True,
            "two_offspring_per_selected_pair_winner": True,
            "fixed_population_size": p.lineages,
            "new_mutation_after_branching": False,
            "neutral_winner_is_structure_independent": True,
            "permuted_control_preserves_score_distribution": True,
        },
        "interpretation_boundary": {
            "experimental_parent_choice": True,
            "natural_selection_or_ecological_fitness": False,
            "downstream_expression_is_observer_probe_not_reward": True,
            "maintenance_cost_is_count_only_not_energy": True,
        },
        "maximum_simultaneous_recall_paths": 1,
        "multi_head_enabled": False,
        "retention_policy_change": False,
        "language_change": False,
    }
    record["record_sha256"] = _canonical_sha256(record)
    _write_json(root / f"seed_{seed}" / "seed_record.json", record)
    return record


def run_t11_study(
    config_path: str | Path,
    *,
    output_dir: str | Path,
    parameters: ThoughtEventT11Parameters,
    overwrite: bool = False,
) -> dict[str, Any]:
    parameters.validate()
    config_source = Path(config_path).expanduser().resolve()
    root = Path(output_dir).expanduser().resolve()
    _prepare_output(root, overwrite=overwrite)
    base = load_config(config_source)
    records = [
        _seed_record(base, seed=int(seed), root=root, p=parameters)
        for seed in parameters.seeds
    ]
    report: dict[str, Any] = {
        "schema": T11_STUDY_SCHEMA,
        "project_version": __version__,
        "config": config_source.name,
        "config_file_sha256": _sha256_file(config_source),
        "parameters": asdict(parameters),
        "seed_records": records,
        "shared_source_contract": {
            "one_source_snapshot_per_seed": True,
            "all_arms_restore_exact_same_snapshot": True,
            "standing_variation_generated_before_branching": True,
            "branch_mutation_disabled": True,
            "same_population_pairing_and_replacement_budget": True,
        },
        "selection_contract": {
            "neutral_drift_control": True,
            "maintenance_cost_conditioned_parent_choice": True,
            "downstream_expression_conditioned_parent_choice": True,
            "permuted_expression_control": True,
            "runtime_reward_or_value_added": False,
            "natural_selection_claim_authorized": False,
        },
    }
    report["study_sha256"] = _canonical_sha256(report)
    _write_json(root / "study_report.json", report)
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/mvp_short_subject_vm_thought_event_t11_selection_separation.json")
    parser.add_argument("--output", required=True)
    parser.add_argument("--seeds", default="13401,13402,13403,13404,13405,13406,13407,13408,13409")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    seeds = tuple(int(value.strip()) for value in args.seeds.split(",") if value.strip())
    report = run_t11_study(
        args.config,
        output_dir=args.output,
        parameters=ThoughtEventT11Parameters(seeds=seeds),
        overwrite=args.overwrite,
    )
    print(json.dumps({"study_sha256": report["study_sha256"], "seeds": list(seeds)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
