"""T27 bounded REPRODUCE-row intervention bridged into world trajectories.

The study preserves the six frozen T23--T26 sources and the replicated safe
physical recall-cost scale.  For each source, the T26 source×phenotype group
with the larger frozen REPRODUCE-row response is selected before T27 runs.
A single founder lineage and a same-phenotype donor lineage are inherited from
the frozen T26 registry.

Four branches share one source checkpoint:

* no-intervention,
* sham-zero-dose,
* donor-direction bounded REPRODUCE-row intervention,
* equal-L2 deterministic orthogonal REPRODUCE-row intervention.

The row perturbation is transient at policy time for the selected lineage and
its descendants during branch ticks 1--120.  It changes the actual categorical
action and therefore can change the world trajectory, but it is restored before
lifecycle inheritance; genotype, Subject VM, reward/value and action semantics
are not modified.  Branch ticks 121--240 form a washout/follow-up window.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path
from types import MethodType
from typing import Any

import numpy as np

from .. import __version__
from ..policy import Action, ParametricPolicy
from ..runtime.sim import Simulation
from .subject_vm_eligible_policy_mediation import _softmax_probabilities
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_event_t4_delayed_utility import _prepare_output
from .subject_vm_thought_event_t14_turnover import (
    ThoughtEventT14Parameters,
    _apply_arm,
    _merge_turnover_subject_vm,
    _metrics,
    _state_sha,
)
from .subject_vm_thought_event_t19_lineage_frequency import (
    SAFE_SCALE,
    ThoughtEventT19Parameters,
    _prepare_source,
)
from .subject_vm_thought_event_t23_exposure_normalized_hazards import (
    T21_PANEL,
    T22_PANEL,
    T23_SEEDS,
)

T27_STUDY_SCHEMA = "se-subject-vm-thought-event-t27-bounded-strategy-world-bridge-study-v1"
T27_RECORD_SCHEMA = "se-subject-vm-thought-event-t27-bounded-strategy-world-bridge-seed-record-v1"
T27_TARGET_SCHEMA = "se-subject-vm-thought-event-t27-bounded-strategy-bridge-targets-v1"

ARMS = (
    "no-intervention",
    "sham-zero-dose",
    "bounded-donor-direction",
    "equal-dose-orthogonal-control",
)
OBSERVATION_TICKS = (30, 60, 90, 120, 150, 180, 210, 240)
HEALTH_CHECKPOINTS = (120, 240)
DOSE_L2_UPPER_BOUND = 0.08
INTERVENTION_TICKS = 120


@dataclass(frozen=True)
class ThoughtEventT27Parameters:
    seeds: tuple[int, ...] = T23_SEEDS
    source_ticks: int = 1
    branch_ticks: int = 240
    intervention_ticks: int = INTERVENTION_TICKS
    observation_ticks: tuple[int, ...] = OBSERVATION_TICKS
    health_checkpoints: tuple[int, ...] = HEALTH_CHECKPOINTS
    initial_population: int = 128
    energy_per_cost_unit: float = SAFE_SCALE
    dose_l2_upper_bound: float = DOSE_L2_UPPER_BOUND

    def validate(self) -> None:
        if self.seeds != T23_SEEDS:
            raise ValueError("T27 must preserve all six frozen source seeds")
        if (self.source_ticks, self.branch_ticks, self.intervention_ticks) != (1, 240, 120):
            raise ValueError("T27 source/intervention/follow-up horizon changed")
        if self.observation_ticks != OBSERVATION_TICKS:
            raise ValueError("T27 observation schedule changed")
        if self.health_checkpoints != HEALTH_CHECKPOINTS:
            raise ValueError("T27 health checkpoint schedule changed")
        if self.initial_population != 128:
            raise ValueError("T27 initial population must remain 128")
        if float(self.energy_per_cost_unit) != SAFE_SCALE:
            raise ValueError("T27 must preserve the replicated safe physical scale")
        if float(self.dose_l2_upper_bound) != DOSE_L2_UPPER_BOUND:
            raise ValueError("T27 bounded row dose changed")


def _t19_parameters(p: ThoughtEventT27Parameters) -> ThoughtEventT19Parameters:
    return ThoughtEventT19Parameters(
        seeds=p.seeds,
        source_ticks=p.source_ticks,
        branch_ticks=480,
        checkpoints=(120, 240, 360, 480),
        initial_population=p.initial_population,
        energy_per_cost_unit=p.energy_per_cost_unit,
    )


def _t14_parameters(p: ThoughtEventT27Parameters) -> ThoughtEventT14Parameters:
    return ThoughtEventT14Parameters(
        seeds=p.seeds[:3],
        source_ticks=p.source_ticks,
        branch_ticks=p.branch_ticks,
        checkpoints=p.health_checkpoints,
        initial_population=p.initial_population,
        energy_per_cost_unit=p.energy_per_cost_unit,
    )


def _load_registry(path: str | Path) -> dict[str, Any]:
    source = Path(path).expanduser().resolve()
    value = json.loads(source.read_text(encoding="utf-8"))
    if value.get("schema") != T27_TARGET_SCHEMA:
        raise ValueError("unsupported T27 target registry schema")
    unsigned = dict(value)
    expected = unsigned.pop("registry_sha256")
    actual = hashlib.sha256(
        json.dumps(unsigned, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    if expected != actual:
        raise ValueError("T27 target registry checksum mismatch")
    if value["target_selection_uses_t27_outcomes"]:
        raise ValueError("T27 target registry may not use T27 outcomes")
    return value


def _target_by_seed(registry: dict[str, Any]) -> dict[int, dict[str, Any]]:
    result = {int(item["seed"]): dict(item) for item in registry["targets"]}
    if tuple(sorted(result)) != T23_SEEDS:
        raise ValueError("T27 target registry seed panel mismatch")
    return result


def _lineage_founder_row(sim: Simulation, lineage_id: int) -> int:
    rows = np.flatnonzero(
        sim.entities.alive & (sim.entities.lineage_id == np.uint64(lineage_id))
    ).astype(np.int32)
    founders = rows[sim.entities.generation[rows] == 0]
    if founders.size != 1:
        raise ValueError(f"T27 expected one living founder for lineage {lineage_id}")
    return int(founders[0])


def _row_hash(row: np.ndarray) -> str:
    value = np.ascontiguousarray(np.asarray(row, dtype=np.float32))
    return hashlib.sha256(value.tobytes()).hexdigest()


def _positive_bound(base: np.ndarray, direction: np.ndarray) -> float:
    limits: list[float] = []
    for value, delta in zip(base.tolist(), direction.tolist(), strict=True):
        if delta > 0.0:
            limits.append((0.8 - float(value)) / float(delta))
        elif delta < 0.0:
            limits.append((-0.8 - float(value)) / float(delta))
    return min(limits) if limits else float("inf")


def _orthogonal_direction(unit: np.ndarray, *, seed: int, group: str) -> np.ndarray:
    width = unit.size
    digest = hashlib.sha256(f"{seed}:{group}:T27-orthogonal".encode()).digest()
    start = int.from_bytes(digest[:4], "little") % width
    for offset in range(width):
        basis = np.zeros(width, dtype=np.float64)
        basis[(start + offset) % width] = 1.0
        candidate = basis - float(np.dot(basis, unit)) * unit
        norm = float(np.linalg.norm(candidate))
        if norm > 1e-10:
            candidate /= norm
            first = int(np.flatnonzero(np.abs(candidate) > 1e-12)[0])
            if candidate[first] < 0.0:
                candidate = -candidate
            return candidate
    raise ValueError("T27 could not construct an orthogonal equal-dose direction")


def _intervention_vectors(
    anchor_row: np.ndarray,
    donor_row: np.ndarray,
    *,
    seed: int,
    group: str,
    dose_upper_bound: float,
) -> dict[str, Any]:
    anchor = np.asarray(anchor_row, dtype=np.float64)
    donor = np.asarray(donor_row, dtype=np.float64)
    raw = donor - anchor
    raw_norm = float(np.linalg.norm(raw))
    if raw_norm <= 1e-10:
        raise ValueError("T27 donor REPRODUCE row does not differ from anchor")
    donor_unit = raw / raw_norm
    orthogonal_unit = _orthogonal_direction(donor_unit, seed=seed, group=group)
    shared_bound = min(
        float(dose_upper_bound),
        0.999 * _positive_bound(anchor, donor_unit),
        0.999 * _positive_bound(anchor, orthogonal_unit),
    )
    if not np.isfinite(shared_bound) or shared_bound <= 1e-8:
        raise ValueError("T27 bounded dose is not feasible within strategy gene bounds")
    donor_delta = np.asarray(shared_bound * donor_unit, dtype=np.float32)
    orthogonal_delta = np.asarray(shared_bound * orthogonal_unit, dtype=np.float32)
    if abs(float(np.linalg.norm(donor_delta)) - float(np.linalg.norm(orthogonal_delta))) > 1e-7:
        raise ValueError("T27 equal-dose vectors are not L2 matched")
    return {
        "donor_delta": donor_delta,
        "orthogonal_delta": orthogonal_delta,
        "realized_dose_l2": float(np.linalg.norm(donor_delta.astype(np.float64))),
        "raw_donor_distance_l2": raw_norm,
        "donor_direction_cosine_with_equal_dose": float(
            np.dot(donor_delta.astype(np.float64), orthogonal_delta.astype(np.float64))
            / max(
                float(np.linalg.norm(donor_delta.astype(np.float64)))
                * float(np.linalg.norm(orthogonal_delta.astype(np.float64))),
                1e-30,
            )
        ),
    }


def _probabilities(decision: Any, temperature: float) -> np.ndarray:
    return _softmax_probabilities(
        np.asarray(decision.logits, dtype=np.float64),
        np.asarray(decision.action_mask, dtype=bool),
        float(temperature),
    )


def _install_policy_bridge(
    sim: Simulation,
    *,
    anchor_lineage_id: int,
    anchor_row: np.ndarray,
    delta: np.ndarray,
    source_tick: int,
    intervention_ticks: int,
    family: str,
) -> dict[str, Any]:
    original = sim.policy.decide
    reproduce = int(Action.REPRODUCE)
    row_start = ParametricPolicy.STRATEGY_START + reproduce * ParametricPolicy.STRATEGY_FEATURES
    row_stop = row_start + ParametricPolicy.STRATEGY_FEATURES
    expected = np.asarray(anchor_row, dtype=np.float32)
    perturbation = np.asarray(delta, dtype=np.float32)
    audit: dict[str, Any] = {
        "family": family,
        "configured_delta_l2": float(np.linalg.norm(perturbation.astype(np.float64))),
        "policy_calls_in_window": 0,
        "target_lineage_entity_exposures": 0,
        "target_reproduction_eligible_exposures": 0,
        "probability_shift_sum": 0.0,
        "probability_shift_absolute_sum": 0.0,
        "probability_shift_minimum": None,
        "probability_shift_maximum": None,
        "same_state_action_change_count": 0,
        "same_state_to_reproduce_count": 0,
        "same_state_from_reproduce_count": 0,
        "baseline_reproduce_action_count": 0,
        "intervened_reproduce_action_count": 0,
        "maximum_non_target_logit_error": 0.0,
        "maximum_non_target_action_difference": 0,
        "maximum_row_restore_error": 0.0,
        "only_reproduce_row_touched": True,
    }

    def decide_with_bridge(self: Any, **kwargs: Any) -> Any:
        tick = int(kwargs["tick"])
        branch_step = tick - int(source_tick) + 1
        active = np.asarray(kwargs["active"], dtype=np.int32)
        target_positions = np.flatnonzero(
            sim.entities.lineage_id[active] == np.uint64(anchor_lineage_id)
        ).astype(np.int32)
        if not (1 <= branch_step <= int(intervention_ticks)) or target_positions.size == 0:
            return original(**kwargs)

        audit["policy_calls_in_window"] += 1
        audit["target_lineage_entity_exposures"] += int(target_positions.size)
        baseline = original(**kwargs)
        genotype = kwargs["genotype"]
        world_rows = active[target_positions]
        existing = np.asarray(genotype[world_rows, row_start:row_stop], dtype=np.float32)
        if not np.allclose(existing, expected[None, :], rtol=0.0, atol=1e-7):
            raise ValueError("T27 target lineage REPRODUCE row changed despite mutation freeze")
        saved = existing.copy()
        genotype[world_rows, row_start:row_stop] = saved + perturbation[None, :]
        try:
            intervened = original(**kwargs)
        finally:
            genotype[world_rows, row_start:row_stop] = saved
        restore_error = float(
            np.max(
                np.abs(
                    np.asarray(genotype[world_rows, row_start:row_stop], dtype=np.float32)
                    - saved
                ),
                initial=0.0,
            )
        )
        audit["maximum_row_restore_error"] = max(
            float(audit["maximum_row_restore_error"]), restore_error
        )
        if not np.array_equal(
            np.asarray(baseline.action_mask, dtype=bool),
            np.asarray(intervened.action_mask, dtype=bool),
        ):
            raise ValueError("T27 strategy-row bridge changed physical action mask")
        non_target = np.ones(active.size, dtype=bool)
        non_target[target_positions] = False
        if np.any(non_target):
            logit_error = float(
                np.max(
                    np.abs(
                        np.asarray(baseline.logits, dtype=np.float64)[non_target]
                        - np.asarray(intervened.logits, dtype=np.float64)[non_target]
                    ),
                    initial=0.0,
                )
            )
            action_difference = int(
                np.count_nonzero(
                    np.asarray(baseline.action, dtype=np.int32)[non_target]
                    != np.asarray(intervened.action, dtype=np.int32)[non_target]
                )
            )
            audit["maximum_non_target_logit_error"] = max(
                float(audit["maximum_non_target_logit_error"]), logit_error
            )
            audit["maximum_non_target_action_difference"] = max(
                int(audit["maximum_non_target_action_difference"]), action_difference
            )
        base_probability = _probabilities(baseline, sim.cfg.policy.temperature)
        changed_probability = _probabilities(intervened, sim.cfg.policy.temperature)
        eligible = np.asarray(baseline.action_mask, dtype=bool)[target_positions, reproduce]
        eligible_positions = target_positions[eligible]
        audit["target_reproduction_eligible_exposures"] += int(eligible_positions.size)
        if eligible_positions.size:
            shifts = (
                changed_probability[eligible_positions, reproduce]
                - base_probability[eligible_positions, reproduce]
            )
            audit["probability_shift_sum"] += float(np.sum(shifts, dtype=np.float64))
            audit["probability_shift_absolute_sum"] += float(
                np.sum(np.abs(shifts), dtype=np.float64)
            )
            minimum = float(np.min(shifts))
            maximum = float(np.max(shifts))
            audit["probability_shift_minimum"] = (
                minimum
                if audit["probability_shift_minimum"] is None
                else min(float(audit["probability_shift_minimum"]), minimum)
            )
            audit["probability_shift_maximum"] = (
                maximum
                if audit["probability_shift_maximum"] is None
                else max(float(audit["probability_shift_maximum"]), maximum)
            )
            base_action = np.asarray(baseline.action, dtype=np.int32)[eligible_positions]
            changed_action = np.asarray(intervened.action, dtype=np.int32)[eligible_positions]
            action_changed = base_action != changed_action
            audit["same_state_action_change_count"] += int(np.count_nonzero(action_changed))
            audit["same_state_to_reproduce_count"] += int(
                np.count_nonzero((base_action != reproduce) & (changed_action == reproduce))
            )
            audit["same_state_from_reproduce_count"] += int(
                np.count_nonzero((base_action == reproduce) & (changed_action != reproduce))
            )
            audit["baseline_reproduce_action_count"] += int(
                np.count_nonzero(base_action == reproduce)
            )
            audit["intervened_reproduce_action_count"] += int(
                np.count_nonzero(changed_action == reproduce)
            )
        return intervened

    sim.policy.decide = MethodType(decide_with_bridge, sim.policy)
    return audit


def _finalize_audit(audit: dict[str, Any]) -> dict[str, Any]:
    value = dict(audit)
    eligible = int(value["target_reproduction_eligible_exposures"])
    value["mean_probability_shift"] = (
        float(value["probability_shift_sum"]) / eligible if eligible else 0.0
    )
    value["mean_absolute_probability_shift"] = (
        float(value["probability_shift_absolute_sum"]) / eligible if eligible else 0.0
    )
    value["probability_shift_minimum"] = float(
        0.0 if value["probability_shift_minimum"] is None else value["probability_shift_minimum"]
    )
    value["probability_shift_maximum"] = float(
        0.0 if value["probability_shift_maximum"] is None else value["probability_shift_maximum"]
    )
    value["row_restored_exactly"] = float(value["maximum_row_restore_error"]) == 0.0
    value["non_target_policy_exact"] = (
        float(value["maximum_non_target_logit_error"]) == 0.0
        and int(value["maximum_non_target_action_difference"]) == 0
    )
    return value


def _target_lineage_metrics(sim: Simulation, lineage_id: int) -> dict[str, Any]:
    rows = np.flatnonzero(
        sim.entities.alive & (sim.entities.lineage_id == np.uint64(lineage_id))
    ).astype(np.int32)
    return {
        "alive": int(rows.size),
        "founders": int(np.count_nonzero(sim.entities.generation[rows] == 0)),
        "descendants": int(np.count_nonzero(sim.entities.generation[rows] > 0)),
        "mean_energy": float(np.mean(sim.entities.energy[rows])) if rows.size else 0.0,
        "maximum_generation": int(np.max(sim.entities.generation[rows])) if rows.size else 0,
    }


def _run_arm(
    checkpoint: Path,
    *,
    arm: str,
    output: Path,
    p: ThoughtEventT27Parameters,
    target: dict[str, Any],
) -> dict[str, Any]:
    sim = Simulation.from_checkpoint(
        checkpoint,
        output,
        backend="cpu",
        until_tick=p.source_ticks + p.branch_ticks,
    )
    sim.freeze_genotype = True
    _apply_arm(sim, "physical-identity", _t14_parameters(p))
    anchor_lineage_id = int(target["anchor_lineage_id"])
    donor_lineage_id = int(target["strategy_donor_lineage_id"])
    anchor_founder = _lineage_founder_row(sim, anchor_lineage_id)
    donor_founder = _lineage_founder_row(sim, donor_lineage_id)
    reproduce = int(Action.REPRODUCE)
    matrix = sim.entities.genotype[:, ParametricPolicy.STRATEGY_START:ParametricPolicy.STRATEGY_STOP].reshape(
        sim.entities.alive.size,
        len(Action),
        ParametricPolicy.STRATEGY_FEATURES,
    )
    anchor_row = np.asarray(matrix[anchor_founder, reproduce], dtype=np.float32).copy()
    donor_row = np.asarray(matrix[donor_founder, reproduce], dtype=np.float32).copy()
    vectors = _intervention_vectors(
        anchor_row,
        donor_row,
        seed=int(target["seed"]),
        group=str(target["selected_group"]),
        dose_upper_bound=p.dose_l2_upper_bound,
    )
    if arm == "no-intervention":
        delta = None
        intervention_audit = {
            "family": arm,
            "configured_delta_l2": 0.0,
            "policy_calls_in_window": 0,
            "target_lineage_entity_exposures": 0,
            "target_reproduction_eligible_exposures": 0,
            "probability_shift_sum": 0.0,
            "probability_shift_absolute_sum": 0.0,
            "probability_shift_minimum": 0.0,
            "probability_shift_maximum": 0.0,
            "same_state_action_change_count": 0,
            "same_state_to_reproduce_count": 0,
            "same_state_from_reproduce_count": 0,
            "baseline_reproduce_action_count": 0,
            "intervened_reproduce_action_count": 0,
            "maximum_non_target_logit_error": 0.0,
            "maximum_non_target_action_difference": 0,
            "maximum_row_restore_error": 0.0,
            "only_reproduce_row_touched": True,
            "mean_probability_shift": 0.0,
            "mean_absolute_probability_shift": 0.0,
            "row_restored_exactly": True,
            "non_target_policy_exact": True,
        }
    elif arm == "sham-zero-dose":
        delta = np.zeros(ParametricPolicy.STRATEGY_FEATURES, dtype=np.float32)
        intervention_audit = _install_policy_bridge(
            sim,
            anchor_lineage_id=anchor_lineage_id,
            anchor_row=anchor_row,
            delta=delta,
            source_tick=p.source_ticks,
            intervention_ticks=p.intervention_ticks,
            family=arm,
        )
    elif arm == "bounded-donor-direction":
        delta = vectors["donor_delta"]
        intervention_audit = _install_policy_bridge(
            sim,
            anchor_lineage_id=anchor_lineage_id,
            anchor_row=anchor_row,
            delta=delta,
            source_tick=p.source_ticks,
            intervention_ticks=p.intervention_ticks,
            family=arm,
        )
    elif arm == "equal-dose-orthogonal-control":
        delta = vectors["orthogonal_delta"]
        intervention_audit = _install_policy_bridge(
            sim,
            anchor_lineage_id=anchor_lineage_id,
            anchor_row=anchor_row,
            delta=delta,
            source_tick=p.source_ticks,
            intervention_ticks=p.intervention_ticks,
            family=arm,
        )
    else:
        raise ValueError(f"unsupported T27 arm: {arm}")

    initial_alive = int(np.count_nonzero(sim.entities.alive))
    start_births = int(sim.total_births)
    start_deaths = int(sim.total_deaths)
    start_action_counts = sim.action_counts.astype(np.int64).copy()
    observations: list[dict[str, Any]] = []
    physical_units = 0
    physical_energy = 0.0
    observation_set = set(p.observation_ticks)
    health_set = set(p.health_checkpoints)
    while sim.tick < p.source_ticks + p.branch_ticks:
        stats = sim.step()
        physical_units += int(stats.subject_vm_recall_physical_cost_units)
        physical_energy += float(stats.subject_vm_recall_physical_energy)
        branch_tick = int(sim.tick - p.source_ticks)
        if branch_tick in observation_set:
            metric = _metrics(
                sim,
                start_births=start_births,
                start_deaths=start_deaths,
                initial_alive=initial_alive,
            )
            metric["branch_tick"] = branch_tick
            metric["world_state_sha256"] = _state_sha(sim)
            metric["action_counts_since_branch"] = (
                sim.action_counts.astype(np.int64) - start_action_counts
            ).astype(int).tolist()
            metric["target_lineage"] = _target_lineage_metrics(sim, anchor_lineage_id)
            metric["health_checkpoint"] = branch_tick in health_set
            observations.append(metric)
    final_audit = (
        intervention_audit
        if arm == "no-intervention"
        else _finalize_audit(intervention_audit)
    )
    final_genotype = np.asarray(
        sim.entities.genotype[:, ParametricPolicy.STRATEGY_START:ParametricPolicy.STRATEGY_STOP],
        dtype=np.float32,
    )
    return {
        "arm": arm,
        "initial_alive": initial_alive,
        "target": dict(target),
        "strategy_component": "reproduce-action-row",
        "anchor_reproduce_row_sha256": _row_hash(anchor_row),
        "donor_reproduce_row_sha256": _row_hash(donor_row),
        "raw_donor_distance_l2": vectors["raw_donor_distance_l2"],
        "realized_dose_l2": vectors["realized_dose_l2"],
        "donor_equal_dose_cosine": vectors["donor_direction_cosine_with_equal_dose"],
        "intervention_window": [1, p.intervention_ticks],
        "followup_window": [p.intervention_ticks + 1, p.branch_ticks],
        "intervention_audit": final_audit,
        "observations": observations,
        "checkpoint_records": [
            item for item in observations if item["health_checkpoint"]
        ],
        "final_metrics": observations[-1],
        "physical_cost_units_total": int(physical_units),
        "physical_energy_total": float(physical_energy),
        "state_sha256": _state_sha(sim),
        "action_counts": sim.action_counts.astype(int).tolist(),
        "strategy_genome_sha256": hashlib.sha256(
            np.ascontiguousarray(final_genotype).tobytes()
        ).hexdigest(),
        "freeze_genotype": bool(sim.freeze_genotype),
        "transient_policy_time_only": True,
    }


def _run_arm_task(
    source: dict[str, Any],
    root_path: str,
    p: ThoughtEventT27Parameters,
    target: dict[str, Any],
    arm: str,
) -> dict[str, Any]:
    root = Path(root_path)
    seed = int(source["seed"])
    return _run_arm(
        Path(source["checkpoint"]),
        arm=arm,
        output=root / f"seed_{seed}" / arm,
        p=p,
        target=target,
    )


def _write_seed_record(
    source: dict[str, Any],
    root_path: str,
    target: dict[str, Any],
    arms: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    root = Path(root_path)
    seed = int(source["seed"])
    record: dict[str, Any] = {
        "schema": T27_RECORD_SCHEMA,
        "project_version": __version__,
        "seed": seed,
        "source_panel": "t21-reference" if seed in T21_PANEL else "t22-independent",
        "shared_checkpoint": source["checkpoint_relative"],
        "shared_checkpoint_sha256": source["checkpoint_sha256"],
        "shared_source_tick": source["shared_source_tick"],
        "shared_source_alive": source["shared_source_alive"],
        "source_profile": source["source_profile"],
        "target": target,
        "arms": arms,
    }
    record["record_sha256"] = _canonical_sha256(record)
    _write_json(root / f"seed_{seed}" / "seed_record.json", record)
    return record


def run_t27_study(
    turnover_config: str | Path,
    subject_vm_config: str | Path,
    target_registry: str | Path,
    *,
    output_dir: str | Path,
    parameters: ThoughtEventT27Parameters = ThoughtEventT27Parameters(),
    max_workers: int = 6,
    overwrite: bool = False,
) -> dict[str, Any]:
    parameters.validate()
    if not 1 <= int(max_workers) <= 6:
        raise ValueError("T27 max_workers must be in [1, 6]")
    registry = _load_registry(target_registry)
    targets = _target_by_seed(registry)
    root = Path(output_dir).expanduser().resolve()
    _prepare_output(root, overwrite=overwrite)
    turnover_path = Path(turnover_config).expanduser().resolve()
    subject_vm_path = Path(subject_vm_config).expanduser().resolve()
    target_path = Path(target_registry).expanduser().resolve()
    merged_path = _merge_turnover_subject_vm(
        turnover_path,
        subject_vm_path,
        root / "merged_source_config.json",
    )
    t19p = _t19_parameters(parameters)
    with ProcessPoolExecutor(max_workers=min(int(max_workers), len(parameters.seeds))) as executor:
        futures = {
            int(seed): executor.submit(
                _prepare_source,
                str(merged_path),
                str(root),
                int(seed),
                t19p,
            )
            for seed in parameters.seeds
        }
        sources = {int(seed): futures[int(seed)].result() for seed in parameters.seeds}

    arm_results: dict[int, dict[str, dict[str, Any]]] = {
        int(seed): {} for seed in parameters.seeds
    }
    tasks = [
        (int(seed), arm)
        for seed in parameters.seeds
        for arm in ARMS
    ]
    with ProcessPoolExecutor(max_workers=int(max_workers)) as executor:
        futures = {
            (seed, arm): executor.submit(
                _run_arm_task,
                sources[seed],
                str(root),
                parameters,
                targets[seed],
                arm,
            )
            for seed, arm in tasks
        }
        for (seed, arm), future in futures.items():
            arm_results[seed][arm] = future.result()

    seed_records = [
        _write_seed_record(
            sources[int(seed)],
            str(root),
            targets[int(seed)],
            arm_results[int(seed)],
        )
        for seed in parameters.seeds
    ]
    report: dict[str, Any] = {
        "schema": T27_STUDY_SCHEMA,
        "project_version": __version__,
        "turnover_config": turnover_path.name,
        "turnover_config_sha256": _sha256_file(turnover_path),
        "subject_vm_config": subject_vm_path.name,
        "subject_vm_config_sha256": _sha256_file(subject_vm_path),
        "merged_config_sha256": _sha256_file(merged_path),
        "target_registry": target_path.name,
        "target_registry_sha256": _sha256_file(target_path),
        "target_registry_identity_sha256": registry["registry_sha256"],
        "parameters": asdict(parameters),
        "source_panels": {
            "t21-reference": list(T21_PANEL),
            "t22-independent": list(T22_PANEL),
        },
        "arms": list(ARMS),
        "strategy_component": "reproduce-action-row",
        "target_selection_uses_t27_outcomes": False,
        "transient_policy_time_only": True,
        "genotype_writeback": False,
        "offspring_inheritance": False,
        "shared_source_checkpoint_per_seed": True,
        "physical_recall_cost_scale": SAFE_SCALE,
        "sham_and_equal_l2_controls": True,
        "qualification_thresholds": {
            "required_control_exact_seed_count": 6,
            "required_reachable_seed_count": 6,
            "required_same_state_action_change_seed_count": 4,
            "required_world_trajectory_divergence_seed_count": 4,
            "required_donor_direction_probability_dominance_seed_count": 4,
        },
        "long_horizon_demographic_claim_authorized": False,
        "natural_selection_claim_authorized": False,
        "ecological_fitness_claim_authorized": False,
        "cognitive_intent_claim_authorized": False,
        "seed_records": seed_records,
    }
    report["study_sha256"] = _canonical_sha256(report)
    _write_json(root / "study_report.json", report)
    return report


def _parse_seeds(raw: str) -> tuple[int, ...]:
    return tuple(int(value.strip()) for value in raw.split(",") if value.strip())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--turnover-config", required=True)
    parser.add_argument("--subject-vm-config", required=True)
    parser.add_argument("--target-registry", required=True)
    parser.add_argument("--seeds", default=",".join(str(value) for value in T23_SEEDS))
    parser.add_argument("--max-workers", type=int, default=6)
    parser.add_argument("--output", required=True)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    report = run_t27_study(
        args.turnover_config,
        args.subject_vm_config,
        args.target_registry,
        output_dir=args.output,
        parameters=ThoughtEventT27Parameters(seeds=_parse_seeds(args.seeds)),
        max_workers=args.max_workers,
        overwrite=args.overwrite,
    )
    print(json.dumps({"study_sha256": report["study_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
