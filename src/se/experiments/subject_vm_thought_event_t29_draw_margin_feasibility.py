"""T29 exact categorical draw-margin and bounded crossing feasibility audit.

The study preserves the six frozen T28 sources, target lineages, donor
REPRODUCE-row directions, deterministic orthogonal controls and 120-tick
window.  It performs no intervention.  A plain physical branch is paired with
an observation-only traced branch from the same source checkpoint.

For every reproduction-eligible target-lineage exposure, the exact policy
uniform draw, masked logits, categorical CDF and sampled action are read from
the already-qualified categorical sampling trace.  Because only one action row
would be perturbed, the REPRODUCE logit changes linearly with L2 dose.  The
first categorical-boundary crossing along the frozen donor and orthogonal unit
directions is solved in closed form and compared with the source-specific
strategy-gene bound.  The frozen T28 dose panel is evaluated read-only as an
integrity check; no new dose or world intervention is introduced.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass
import hashlib
import json
import math
from pathlib import Path
from types import MethodType
from typing import Any

import numpy as np

from .. import __version__
from ..policy import Action, ParametricPolicy
from ..runtime.sim import Simulation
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
from .subject_vm_thought_event_t27_bounded_strategy_world_bridge import (
    _lineage_founder_row,
    _orthogonal_direction,
    _positive_bound,
    _row_hash,
    _target_lineage_metrics,
)
from .subject_vm_thought_event_t28_dose_exposure_panel import (
    DOSE_PANEL,
    T28_TARGET_SCHEMA,
)

T29_STUDY_SCHEMA = "se-subject-vm-thought-event-t29-draw-margin-feasibility-study-v1"
T29_RECORD_SCHEMA = "se-subject-vm-thought-event-t29-draw-margin-feasibility-seed-record-v1"
OBSERVATION_TICKS = (120,)
HEALTH_CHECKPOINTS = (120,)
BOUND_SAFETY_FACTOR = 0.999


@dataclass(frozen=True)
class ThoughtEventT29Parameters:
    seeds: tuple[int, ...] = T23_SEEDS
    source_ticks: int = 1
    branch_ticks: int = 120
    observation_ticks: tuple[int, ...] = OBSERVATION_TICKS
    health_checkpoints: tuple[int, ...] = HEALTH_CHECKPOINTS
    initial_population: int = 128
    energy_per_cost_unit: float = SAFE_SCALE
    frozen_dose_panel: tuple[float, ...] = DOSE_PANEL

    def validate(self) -> None:
        if self.seeds != T23_SEEDS:
            raise ValueError("T29 must preserve all six frozen T28 source seeds")
        if (self.source_ticks, self.branch_ticks) != (1, 120):
            raise ValueError("T29 source/horizon contract changed")
        if self.observation_ticks != OBSERVATION_TICKS:
            raise ValueError("T29 observation schedule changed")
        if self.health_checkpoints != HEALTH_CHECKPOINTS:
            raise ValueError("T29 health checkpoint schedule changed")
        if self.initial_population != 128:
            raise ValueError("T29 initial population must remain 128")
        if float(self.energy_per_cost_unit) != SAFE_SCALE:
            raise ValueError("T29 must preserve the safe physical scale")
        if self.frozen_dose_panel != DOSE_PANEL:
            raise ValueError("T29 may not change the frozen T28 dose panel")


def _t19_parameters(p: ThoughtEventT29Parameters) -> ThoughtEventT19Parameters:
    return ThoughtEventT19Parameters(
        seeds=p.seeds,
        source_ticks=p.source_ticks,
        branch_ticks=480,
        checkpoints=(120, 240, 360, 480),
        initial_population=p.initial_population,
        energy_per_cost_unit=p.energy_per_cost_unit,
    )


def _t14_parameters(p: ThoughtEventT29Parameters) -> ThoughtEventT14Parameters:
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
    if value.get("schema") != T28_TARGET_SCHEMA:
        raise ValueError("unsupported T29/T28 target registry schema")
    unsigned = dict(value)
    expected = unsigned.pop("registry_sha256")
    actual = hashlib.sha256(
        json.dumps(unsigned, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    if expected != actual:
        raise ValueError("T29 target registry checksum mismatch")
    if value["target_selection_uses_t28_outcomes"]:
        raise ValueError("T29 target selection may not use T28 outcomes")
    if tuple(float(v) for v in value["dose_panel_l2"]) != DOSE_PANEL:
        raise ValueError("T29 frozen T28 dose panel mismatch")
    return value


def _target_by_seed(registry: dict[str, Any]) -> dict[int, dict[str, Any]]:
    result = {int(item["seed"]): dict(item) for item in registry["targets"]}
    if tuple(sorted(result)) != T23_SEEDS:
        raise ValueError("T29 target registry source panel mismatch")
    return result


def _unit_directions(
    anchor_row: np.ndarray,
    donor_row: np.ndarray,
    *,
    seed: int,
    group: str,
) -> dict[str, Any]:
    anchor = np.asarray(anchor_row, dtype=np.float64)
    donor = np.asarray(donor_row, dtype=np.float64)
    raw = donor - anchor
    distance = float(np.linalg.norm(raw))
    if distance <= 1e-12:
        raise ValueError("T29 donor row equals anchor row")
    donor_unit = raw / distance
    orthogonal_unit = _orthogonal_direction(donor_unit, seed=seed, group=group)
    donor_bound = BOUND_SAFETY_FACTOR * _positive_bound(anchor, donor_unit)
    orthogonal_bound = BOUND_SAFETY_FACTOR * _positive_bound(anchor, orthogonal_unit)
    if not np.isfinite(donor_bound) or donor_bound <= 0.0:
        raise ValueError("T29 donor direction has no positive gene-bound dose")
    if not np.isfinite(orthogonal_bound) or orthogonal_bound <= 0.0:
        raise ValueError("T29 orthogonal direction has no positive gene-bound dose")
    return {
        "donor_unit": np.asarray(donor_unit, dtype=np.float64),
        "orthogonal_unit": np.asarray(orthogonal_unit, dtype=np.float64),
        "donor_bound_l2": float(donor_bound),
        "orthogonal_bound_l2": float(orthogonal_bound),
        "shared_bound_l2": float(min(donor_bound, orthogonal_bound)),
        "raw_donor_distance_l2": distance,
        "direction_cosine": float(np.dot(donor_unit, orthogonal_unit)),
    }


def _action_at_dose(
    masked_logits: np.ndarray,
    mask: np.ndarray,
    *,
    draw: float,
    temperature: float,
    reproduce_logit_slope: float,
    dose: float,
) -> int:
    logits = np.asarray(masked_logits, dtype=np.float64).copy()
    valid = np.asarray(mask, dtype=bool)
    reproduce = int(Action.REPRODUCE)
    if not valid[reproduce]:
        raise ValueError("T29 action-at-dose requires a reproduction-eligible state")
    logits[reproduce] += float(reproduce_logit_slope) * float(dose)
    values = logits / float(temperature)
    values[~valid] = -np.inf
    maximum = float(np.max(values[valid]))
    weights = np.zeros_like(values)
    weights[valid] = np.exp(values[valid] - maximum)
    probabilities = weights / float(np.sum(weights))
    cdf = np.cumsum(probabilities)
    return int(np.count_nonzero(cdf < float(draw)))


def _candidate_boundary_dose(
    masked_logits: np.ndarray,
    mask: np.ndarray,
    *,
    draw: float,
    action: int,
    temperature: float,
    reproduce_logit_slope: float,
) -> float | None:
    """Closed-form infimum for first action change with one changing logit."""
    valid = np.asarray(mask, dtype=bool)
    reproduce = int(Action.REPRODUCE)
    if not valid[reproduce]:
        return None
    slope = float(reproduce_logit_slope)
    if abs(slope) <= 1e-15:
        return None
    logits = np.asarray(masked_logits, dtype=np.float64)
    values = logits / float(temperature)
    maximum = float(np.max(values[valid]))
    weights = np.zeros_like(values)
    weights[valid] = np.exp(values[valid] - maximum)
    b0 = float(weights[reproduce])
    outside = float(np.sum(weights) - b0)
    q = slope / float(temperature)
    u = float(draw)
    candidates: list[float] = []

    def add_target(target_b: float) -> None:
        if target_b <= 0.0 or not np.isfinite(target_b):
            return
        dose = math.log(target_b / b0) / q
        if np.isfinite(dose) and dose > 0.0:
            candidates.append(float(dose))

    if action < reproduce:
        if q > 0.0 and u > 0.0:
            add_target(float(np.sum(weights[: action + 1])) / u - outside)
        elif q < 0.0 and action > 0 and u > 0.0:
            add_target(float(np.sum(weights[:action])) / u - outside)
    elif action == reproduce:
        if q < 0.0:
            if u > 0.0:
                add_target(float(np.sum(weights[:reproduce])) / u - outside)
            if u < 1.0:
                add_target(float(np.sum(weights[reproduce + 1 :])) / (1.0 - u) - outside)
    else:
        if q > 0.0 and u < 1.0:
            add_target(float(np.sum(weights[action:])) / (1.0 - u) - outside)
        elif q < 0.0 and action < len(weights) - 1 and u < 1.0:
            add_target(float(np.sum(weights[action + 1 :])) / (1.0 - u) - outside)
    return min(candidates) if candidates else None


def _crossing_result(
    masked_logits: np.ndarray,
    mask: np.ndarray,
    *,
    draw: float,
    action: int,
    temperature: float,
    slope: float,
    bound: float,
) -> dict[str, Any]:
    root = _candidate_boundary_dose(
        masked_logits,
        mask,
        draw=draw,
        action=action,
        temperature=temperature,
        reproduce_logit_slope=slope,
    )
    action_at_bound = _action_at_dose(
        masked_logits,
        mask,
        draw=draw,
        temperature=temperature,
        reproduce_logit_slope=slope,
        dose=bound,
    )
    feasible = action_at_bound != int(action)
    reason = "crossing-feasible-within-gene-bound" if feasible else "gene-bound-no-crossing"
    if root is None:
        if abs(float(slope)) <= 1e-15:
            reason = "zero-reproduce-logit-slope"
        elif int(action) == int(Action.REPRODUCE) and slope > 0.0:
            reason = "selected-reproduce-interval-expands"
        else:
            reason = "no-positive-categorical-boundary-solution"
    elif root > bound and not feasible:
        reason = "required-dose-exceeds-gene-bound"
    if feasible and root is None:
        raise ValueError("T29 bound crossing lacks a closed-form boundary root")
    destination = None
    if feasible and root is not None:
        probe = min(float(bound), float(root) + max(1e-11, abs(float(root)) * 1e-9))
        destination = _action_at_dose(
            masked_logits,
            mask,
            draw=draw,
            temperature=temperature,
            reproduce_logit_slope=slope,
            dose=probe,
        )
        if destination == int(action):
            destination = action_at_bound
    return {
        "reproduce_logit_slope_per_l2": float(slope),
        "gene_bound_l2": float(bound),
        "minimum_crossing_l2_infimum": (None if root is None else float(root)),
        "crossing_feasible_within_gene_bound": bool(feasible),
        "action_at_gene_bound": int(action_at_bound),
        "first_destination_action": (None if destination is None else int(destination)),
        "classification": reason,
    }


def _install_margin_observer(
    sim: Simulation,
    *,
    source_tick: int,
    anchor_lineage_id: int,
    anchor_row: np.ndarray,
    directions: dict[str, Any],
) -> dict[str, Any]:
    original = sim.policy.decide
    expected = np.asarray(anchor_row, dtype=np.float32)
    reproduce = int(Action.REPRODUCE)
    row_start = ParametricPolicy.STRATEGY_START + reproduce * ParametricPolicy.STRATEGY_FEATURES
    row_stop = row_start + ParametricPolicy.STRATEGY_FEATURES
    events: list[dict[str, Any]] = []
    audit: dict[str, Any] = {
        "observer_policy_calls": 0,
        "target_lineage_entity_exposures": 0,
        "target_reproduction_eligible_exposures": 0,
        "maximum_anchor_row_error": 0.0,
        "maximum_action_reconstruction_error": 0,
        "events": events,
    }

    def decide_with_margin(self: Any, **kwargs: Any) -> Any:
        decision = original(**kwargs)
        if not bool(kwargs.get("capture_categorical_sampling_trace", False)):
            return decision
        trace = decision.categorical_sampling_trace
        if trace is None:
            raise ValueError("T29 traced policy call lacks categorical sampling trace")
        audit["observer_policy_calls"] += 1
        active = np.asarray(kwargs["active"], dtype=np.int32)
        positions = np.flatnonzero(
            sim.entities.lineage_id[active] == np.uint64(anchor_lineage_id)
        ).astype(np.int32)
        audit["target_lineage_entity_exposures"] += int(positions.size)
        if positions.size == 0:
            return decision
        world_rows = active[positions]
        existing = np.asarray(
            kwargs["genotype"][world_rows, row_start:row_stop], dtype=np.float32
        )
        error = float(np.max(np.abs(existing - expected[None, :]), initial=0.0))
        audit["maximum_anchor_row_error"] = max(
            float(audit["maximum_anchor_row_error"]), error
        )
        if error > 1e-7:
            raise ValueError("T29 target lineage REPRODUCE row changed despite mutation freeze")

        mask = np.asarray(decision.action_mask, dtype=bool)
        eligible_positions = positions[mask[positions, reproduce]]
        audit["target_reproduction_eligible_exposures"] += int(eligible_positions.size)
        if eligible_positions.size == 0:
            return decision
        features = np.asarray(decision.features, dtype=np.float64)
        actions = np.asarray(decision.action, dtype=np.int32)
        masked_logits = np.asarray(trace.masked_logits, dtype=np.float64)
        probabilities = np.asarray(trace.probabilities, dtype=np.float64)
        cdf = np.asarray(trace.cumulative_probabilities, dtype=np.float64)
        draws = np.asarray(trace.uniform_draw, dtype=np.float64)
        lower = np.asarray(trace.cdf_lower, dtype=np.float64)
        upper = np.asarray(trace.cdf_upper, dtype=np.float64)
        reconstructed = (cdf < draws[:, None]).sum(axis=1).astype(np.int32)
        mismatch = int(np.count_nonzero(reconstructed != actions))
        audit["maximum_action_reconstruction_error"] = max(
            int(audit["maximum_action_reconstruction_error"]), mismatch
        )
        if mismatch:
            raise ValueError("T29 categorical trace does not reconstruct sampled action")

        for position in eligible_positions.tolist():
            action = int(actions[position])
            draw = float(draws[position])
            row_mask = mask[position]
            row_logits = masked_logits[position]
            row_cdf = cdf[position]
            reproduce_lower = float(row_cdf[reproduce - 1])
            reproduce_upper = float(row_cdf[reproduce])
            donor_slope = float(np.dot(directions["donor_unit"], features[position]))
            orthogonal_slope = float(
                np.dot(directions["orthogonal_unit"], features[position])
            )
            donor = _crossing_result(
                row_logits,
                row_mask,
                draw=draw,
                action=action,
                temperature=float(trace.temperature),
                slope=donor_slope,
                bound=float(directions["donor_bound_l2"]),
            )
            orthogonal = _crossing_result(
                row_logits,
                row_mask,
                draw=draw,
                action=action,
                temperature=float(trace.temperature),
                slope=orthogonal_slope,
                bound=float(directions["orthogonal_bound_l2"]),
            )
            dose_crossings = {
                f"{dose:.2f}": {
                    "donor": _action_at_dose(
                        row_logits,
                        row_mask,
                        draw=draw,
                        temperature=float(trace.temperature),
                        reproduce_logit_slope=donor_slope,
                        dose=float(dose),
                    )
                    != action,
                    "orthogonal": _action_at_dose(
                        row_logits,
                        row_mask,
                        draw=draw,
                        temperature=float(trace.temperature),
                        reproduce_logit_slope=orthogonal_slope,
                        dose=float(dose),
                    )
                    != action,
                }
                for dose in DOSE_PANEL
            }
            events.append({
                "branch_tick": int(kwargs["tick"]) - int(source_tick) + 1,
                "entity_id": int(sim.entities.entity_id[active[position]]),
                "generation": int(sim.entities.generation[active[position]]),
                "baseline_action": action,
                "baseline_action_name": Action(action).name,
                "baseline_reproduce_probability": float(probabilities[position, reproduce]),
                "uniform_draw": draw,
                "selected_cdf_lower": float(lower[position]),
                "selected_cdf_upper": float(upper[position]),
                "selected_boundary_margin": float(
                    min(draw - float(lower[position]), float(upper[position]) - draw)
                ),
                "reproduce_cdf_lower": reproduce_lower,
                "reproduce_cdf_upper": reproduce_upper,
                "distance_to_reproduce_interval": float(
                    reproduce_lower - draw
                    if draw < reproduce_lower
                    else draw - reproduce_upper
                    if draw >= reproduce_upper
                    else 0.0
                ),
                "donor": donor,
                "orthogonal": orthogonal,
                "frozen_dose_crossings": dose_crossings,
            })
        return decision

    sim.policy.decide = MethodType(decide_with_margin, sim.policy)
    return audit


def _run_branch(
    checkpoint: Path,
    *,
    output: Path,
    p: ThoughtEventT29Parameters,
    target: dict[str, Any],
    traced: bool,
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
    directions = _unit_directions(
        anchor_row,
        donor_row,
        seed=int(target["seed"]),
        group=str(target["selected_group"]),
    )
    margin_audit = None
    if traced:
        sim.enable_categorical_sampling_trace(
            metadata={"study": "T29", "read_only_margin_observer": True},
            subject_ids=(),
        )
        margin_audit = _install_margin_observer(
            sim,
            source_tick=p.source_ticks,
            anchor_lineage_id=anchor_lineage_id,
            anchor_row=anchor_row,
            directions=directions,
        )

    initial_alive = int(np.count_nonzero(sim.entities.alive))
    start_births = int(sim.total_births)
    start_deaths = int(sim.total_deaths)
    start_action_counts = sim.action_counts.astype(np.int64).copy()
    physical_units = 0
    physical_energy = 0.0

    def observe(_sim: Simulation, stats: Any | None) -> None:
        nonlocal physical_units, physical_energy
        if stats is None:
            return
        physical_units += int(stats.subject_vm_recall_physical_cost_units)
        physical_energy += float(stats.subject_vm_recall_physical_energy)

    sim.run(until_tick=p.source_ticks + p.branch_ticks, tick_observer=observe)
    final = _metrics(
        sim,
        start_births=start_births,
        start_deaths=start_deaths,
        initial_alive=initial_alive,
    )
    final["branch_tick"] = p.branch_ticks
    final["world_state_sha256"] = _state_sha(sim)
    final["action_counts_since_branch"] = (
        sim.action_counts.astype(np.int64) - start_action_counts
    ).astype(int).tolist()
    final["target_lineage"] = _target_lineage_metrics(sim, anchor_lineage_id)
    final["health_checkpoint"] = True
    result: dict[str, Any] = {
        "arm": "traced-margin-observer" if traced else "plain-physical-baseline",
        "initial_alive": initial_alive,
        "target": dict(target),
        "anchor_reproduce_row_sha256": _row_hash(anchor_row),
        "donor_reproduce_row_sha256": _row_hash(donor_row),
        "raw_donor_distance_l2": directions["raw_donor_distance_l2"],
        "donor_bound_l2": directions["donor_bound_l2"],
        "orthogonal_bound_l2": directions["orthogonal_bound_l2"],
        "shared_bound_l2": directions["shared_bound_l2"],
        "donor_orthogonal_cosine": directions["direction_cosine"],
        "checkpoint_records": [final],
        "final_metrics": final,
        "physical_cost_units_total": int(physical_units),
        "physical_energy_total": float(physical_energy),
        "state_sha256": _state_sha(sim),
        "action_counts": sim.action_counts.astype(int).tolist(),
        "freeze_genotype": bool(sim.freeze_genotype),
        "read_only": True,
    }
    if margin_audit is not None:
        result["margin_audit"] = margin_audit
    return result


def _run_task(
    source: dict[str, Any],
    root_path: str,
    p: ThoughtEventT29Parameters,
    target: dict[str, Any],
    traced: bool,
) -> dict[str, Any]:
    seed = int(source["seed"])
    key = "traced-margin-observer" if traced else "plain-physical-baseline"
    return _run_branch(
        Path(source["checkpoint"]),
        output=Path(root_path) / f"seed_{seed}" / key,
        p=p,
        target=target,
        traced=traced,
    )


def _write_seed_record(
    source: dict[str, Any],
    root_path: str,
    target: dict[str, Any],
    plain: dict[str, Any],
    traced: dict[str, Any],
) -> dict[str, Any]:
    root = Path(root_path)
    seed = int(source["seed"])
    record: dict[str, Any] = {
        "schema": T29_RECORD_SCHEMA,
        "project_version": __version__,
        "seed": seed,
        "source_panel": "t21-reference" if seed in T21_PANEL else "t22-independent",
        "shared_checkpoint": source["checkpoint_relative"],
        "shared_checkpoint_sha256": source["checkpoint_sha256"],
        "shared_source_tick": source["shared_source_tick"],
        "shared_source_alive": source["shared_source_alive"],
        "source_profile": source["source_profile"],
        "target": target,
        "plain": plain,
        "traced": traced,
    }
    record["record_sha256"] = _canonical_sha256(record)
    _write_json(root / f"seed_{seed}" / "seed_record.json", record)
    return record


def run_t29_study(
    turnover_config: str | Path,
    subject_vm_config: str | Path,
    target_registry: str | Path,
    *,
    output_dir: str | Path,
    parameters: ThoughtEventT29Parameters = ThoughtEventT29Parameters(),
    max_workers: int = 6,
    overwrite: bool = False,
) -> dict[str, Any]:
    parameters.validate()
    if not 1 <= int(max_workers) <= 6:
        raise ValueError("T29 max_workers must be in [1, 6]")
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

    results: dict[int, dict[str, dict[str, Any]]] = {
        int(seed): {} for seed in parameters.seeds
    }
    tasks = [
        (int(seed), traced)
        for seed in parameters.seeds
        for traced in (False, True)
    ]
    with ProcessPoolExecutor(max_workers=int(max_workers)) as executor:
        futures = {
            (seed, traced): executor.submit(
                _run_task,
                sources[seed],
                str(root),
                parameters,
                targets[seed],
                traced,
            )
            for seed, traced in tasks
        }
        for (seed, traced), future in futures.items():
            results[seed]["traced" if traced else "plain"] = future.result()

    seed_records = [
        _write_seed_record(
            sources[int(seed)],
            str(root),
            targets[int(seed)],
            results[int(seed)]["plain"],
            results[int(seed)]["traced"],
        )
        for seed in parameters.seeds
    ]
    report: dict[str, Any] = {
        "schema": T29_STUDY_SCHEMA,
        "project_version": __version__,
        "turnover_config": turnover_path.name,
        "turnover_config_sha256": _sha256_file(turnover_path),
        "subject_vm_config": subject_vm_path.name,
        "subject_vm_config_sha256": _sha256_file(subject_vm_path),
        "merged_config_sha256": _sha256_file(merged_path),
        "target_registry": target_path.name,
        "target_registry_sha256": _sha256_file(target_path),
        "parameters": asdict(parameters),
        "source_panels": {
            "t21-reference": list(T21_PANEL),
            "t22-independent": list(T22_PANEL),
        },
        "solver": "closed-form-one-changing-softmax-logit-boundary-v1",
        "plain_traced_pair_per_source": True,
        "world_intervention": False,
        "frozen_t28_dose_panel_only": True,
        "dose_added_after_outcomes": False,
        "natural_selection_claim_authorized": False,
        "cognitive_intent_claim_authorized": False,
        "qualification_thresholds": {
            "required_observer_exact_seed_count": 6,
            "required_t28_crossing_reproduction_seed_count": 6,
            "required_bounded_donor_feasible_seed_count": 4,
            "required_donor_preferred_over_orthogonal_seed_count": 4,
        },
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
    parser.add_argument("--output", required=True)
    parser.add_argument("--max-workers", type=int, default=6)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    report = run_t29_study(
        args.turnover_config,
        args.subject_vm_config,
        args.target_registry,
        output_dir=args.output,
        parameters=ThoughtEventT29Parameters(seeds=_parse_seeds(args.seeds)),
        max_workers=args.max_workers,
        overwrite=args.overwrite,
    )
    print(json.dumps({"study_sha256": report["study_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
