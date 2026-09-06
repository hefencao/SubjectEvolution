from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np

from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from se.policy import Action
from se.runtime.state import EntityState
from studies.knowledge_first_newborn_lifecycle_funnel_observer_preflight_v1.preflight import (
    alive_ids,
    cfg_for,
)

ARM = "intact-lifetime-plasticity"
HORIZON = 192
REPRODUCTION_ENERGY_REQUIREMENT = 1.8
BASE_MAINTENANCE_PER_TICK = 0.012
FLOW_ESTIMANDS = (
    "harvest_attempt_any",
    "harvest_success_any",
    "energy_channel0_acquired_any",
    "nonenergy_harvest_success_without_energy_channel",
    "realized_harvested_energy_any",
    "shared_energy_received_any",
    "tracked_positive_income_any",
    "energy_channel_acquired_but_no_realized_energy",
    "positive_income_but_energy_not_ready",
)


def _row_for(sim, entity_id: int) -> int | None:
    rows = np.flatnonzero(
        sim.entities.alive & (sim.entities.entity_id == np.uint64(entity_id))
    )
    if rows.size > 1:
        raise RuntimeError("stable source identity duplicated")
    return None if not rows.size else int(rows[0])


def _snap_entity(ent: EntityState, row: int) -> dict[str, Any]:
    return {
        "energy": float(ent.energy[row]),
        "harvested_energy_total": float(ent.harvested_energy_total[row]),
        "shared_energy_received_total": float(ent.shared_energy_received_total[row]),
        "resource_store": [float(x) for x in ent.resource_store[row].tolist()],
    }


def _snap(sim, row: int) -> dict[str, Any]:
    return _snap_entity(sim.entities, row)


def source_absent_payload(*, seed: int, phase_step_calls: int, ordinary_birth_count: int) -> dict[str, Any]:
    """Typed source-absent result: absence is retained, never imputed as flow-negative."""
    payload: dict[str, Any] = {
        "seed": int(seed),
        "phase_step_calls": int(phase_step_calls),
        "source_available": False,
        "source_entity_id": None,
        "source_phase": None,
        "ordinary_birth_count": int(ordinary_birth_count),
        "direct_birth_count": 0,
        "source_policy_tick_count": 0,
        "birth_energy": None,
        "birth_harvested_energy_total": None,
        "birth_shared_energy_received_total": None,
        "harvest_attempt_count": None,
        "harvest_success_count": None,
        "harvest_resource_delta_sum": None,
        "realized_harvested_energy": None,
        "shared_energy_received": None,
        "tracked_positive_energy_income": None,
        "max_resource_store": None,
        "terminal_resource_store": None,
        "terminal_energy": None,
        "max_policy_energy": None,
        "base_maintenance_lower_bound": None,
        "tracked_income_retention_residual": None,
        "death_phase": None,
        "death_cause": None,
        "action_counts": None,
        "observer_only": True,
        "shared_runtime_change": False,
    }
    return _derive_estimands(payload)


def _derive_estimands(raw: dict[str, Any]) -> dict[str, Any]:
    if not raw["source_available"]:
        derived = {name: None for name in FLOW_ESTIMANDS}
    else:
        channel0 = float(raw["harvest_resource_delta_sum"][0])
        harvested = float(raw["realized_harvested_energy"])
        shared = float(raw["shared_energy_received"])
        income = float(raw["tracked_positive_energy_income"])
        attempts = int(raw["harvest_attempt_count"])
        successes = int(raw["harvest_success_count"])
        max_energy = float(raw["max_policy_energy"])
        derived = {
            "harvest_attempt_any": attempts > 0,
            "harvest_success_any": successes > 0,
            "energy_channel0_acquired_any": channel0 > 0.0,
            "nonenergy_harvest_success_without_energy_channel": successes > 0 and channel0 <= 0.0,
            "realized_harvested_energy_any": harvested > 0.0,
            "shared_energy_received_any": shared > 0.0,
            "tracked_positive_income_any": income > 0.0,
            "energy_channel_acquired_but_no_realized_energy": channel0 > 0.0 and harvested <= 0.0,
            "positive_income_but_energy_not_ready": income > 0.0 and max_energy < REPRODUCTION_ENERGY_REQUIREMENT,
        }
    return {
        **raw,
        **derived,
        "reproduction_energy_requirement": REPRODUCTION_ENERGY_REQUIREMENT,
        "formal_authority_nonexclusive_energy_flow": True,
        "source_absent_not_flow_negative": True,
        "tracked_residual_component_exact": False,
    }


def execute_seed(seed: int, output_root: Path) -> dict[str, Any]:
    """Exact192 first-newborn energy-flow observer with typed source absence."""
    p = f1.Parameters()
    original_cfg = f1._formal_cfg
    original_step = f1.Simulation.step
    original_death = EntityState.commit_deaths
    phase = 0
    source: int | None = None
    source_phase: int | None = None
    birth_snapshot: dict[str, Any] | None = None
    death_snapshot: dict[str, Any] | None = None
    death_phase: int | None = None
    death_cause: int | None = None
    actions: Counter[str] = Counter()
    harvest_attempts = 0
    harvest_successes = 0
    harvest_delta = np.zeros(4, dtype=np.float64)
    max_store = np.zeros(4, dtype=np.float64)
    latest: dict[str, Any] | None = None
    births = 0
    direct = 0
    policy_ticks = 0
    max_policy_energy: float | None = None

    def commit_deaths(self: EntityState, plan):
        nonlocal death_snapshot, death_phase, death_cause
        if source is not None and death_snapshot is None:
            ids = np.asarray(plan.entity_ids, dtype=np.uint64)
            found = np.flatnonzero(ids == np.uint64(source))
            if found.size:
                if found.size != 1:
                    raise RuntimeError("source duplicated in death plan")
                j = int(found[0])
                row = int(np.asarray(plan.entity_indices, dtype=np.int32)[j])
                death_snapshot = _snap_entity(self, row)
                death_snapshot["final_energy"] = float(
                    np.asarray(plan.final_energy, dtype=np.float32)[j]
                )
                death_snapshot["final_integrity"] = float(
                    np.asarray(plan.final_integrity, dtype=np.float32)[j]
                )
                death_phase = phase + 1
                death_cause = int(np.asarray(plan.cause_code, dtype=np.uint8)[j])
        return original_death(self, plan)

    def step(sim, *args, **kwargs):
        nonlocal phase, source, source_phase, birth_snapshot, death_snapshot
        nonlocal harvest_attempts, harvest_successes, harvest_delta, max_store, latest
        nonlocal births, direct, policy_ticks, max_policy_energy
        before = alive_ids(sim)
        before_births = int(sim.total_births)
        out = original_step(sim, *args, **kwargs)
        phase += 1

        if source is not None:
            intents, resolutions, decision = (
                sim.last_intents,
                sim.last_resolutions,
                sim.last_policy_decision,
            )
            if intents is not None and resolutions is not None and decision is not None:
                ids = np.asarray(intents.carrier_id, dtype=np.uint64)
                found = np.flatnonzero(ids == np.uint64(source))
                if found.size:
                    if found.size != 1:
                        raise RuntimeError("source carrier duplicated")
                    i = int(found[0])
                    policy_ticks += 1
                    features = np.asarray(decision.features, dtype=np.float64)
                    energy = float(features[i, 1]) * float(sim.cfg.entities.max_energy)
                    max_policy_energy = (
                        energy if max_policy_energy is None else max(max_policy_energy, energy)
                    )
                    action = int(np.asarray(intents.action, dtype=np.int16)[i])
                    actions[Action(action).name] += 1
                    if action == int(Action.HARVEST):
                        harvest_attempts += 1
                        success = bool(np.asarray(resolutions.success, dtype=bool)[i])
                        harvest_successes += int(success)
                        harvest_delta += np.asarray(
                            resolutions.resource_delta, dtype=np.float64
                        )[i]
            plan = sim.last_birth_allocation
            for parent_id in np.asarray(
                plan.requests.parent_entity_ids, dtype=np.uint64
            ).tolist():
                direct += int(int(parent_id) == source)
            row = _row_for(sim, source)
            if row is not None:
                latest = _snap(sim, row)
                max_store = np.maximum(
                    max_store, np.asarray(latest["resource_store"], dtype=np.float64)
                )
            elif death_snapshot is not None:
                latest = dict(death_snapshot)
                max_store = np.maximum(
                    max_store,
                    np.asarray(death_snapshot["resource_store"], dtype=np.float64),
                )

        newborn_rows = [
            int(row)
            for row in np.flatnonzero(sim.entities.alive).tolist()
            if int(sim.entities.entity_id[row]) not in before
        ]
        if int(sim.total_births) - before_births != len(newborn_rows):
            raise RuntimeError("birth/newborn accounting mismatch")
        births += len(newborn_rows)
        if source is None and newborn_rows:
            row = min(newborn_rows, key=lambda x: int(sim.entities.entity_id[x]))
            source = int(sim.entities.entity_id[row])
            source_phase = phase
            birth_snapshot = _snap(sim, row)
            latest = dict(birth_snapshot)
            max_store = np.maximum(
                max_store, np.asarray(birth_snapshot["resource_store"], dtype=np.float64)
            )
        return out

    f1._formal_cfg = cfg_for
    f1.Simulation.step = step
    EntityState.commit_deaths = commit_deaths
    try:
        f1._run_arm(seed=int(seed), arm=ARM, output_root=Path(output_root), p=p)
    finally:
        f1._formal_cfg = original_cfg
        f1.Simulation.step = original_step
        EntityState.commit_deaths = original_death

    if phase != HORIZON:
        raise RuntimeError(f"exact F1 horizon drift: {phase} != {HORIZON}")
    if source is None:
        return source_absent_payload(
            seed=int(seed), phase_step_calls=phase, ordinary_birth_count=births
        )
    if birth_snapshot is None or latest is None or max_policy_energy is None:
        raise RuntimeError("source-present energy-flow observer incomplete")

    harvested = max(
        0.0,
        float(latest["harvested_energy_total"])
        - float(birth_snapshot["harvested_energy_total"]),
    )
    shared = max(
        0.0,
        float(latest["shared_energy_received_total"])
        - float(birth_snapshot["shared_energy_received_total"]),
    )
    income = harvested + shared
    terminal = float(latest.get("final_energy", latest["energy"]))
    residual = float(birth_snapshot["energy"]) + income - terminal
    raw = {
        "seed": int(seed),
        "phase_step_calls": int(phase),
        "source_available": True,
        "source_entity_id": int(source),
        "source_phase": int(source_phase),
        "ordinary_birth_count": int(births),
        "direct_birth_count": int(direct),
        "source_policy_tick_count": int(policy_ticks),
        "birth_energy": float(birth_snapshot["energy"]),
        "birth_harvested_energy_total": float(birth_snapshot["harvested_energy_total"]),
        "birth_shared_energy_received_total": float(
            birth_snapshot["shared_energy_received_total"]
        ),
        "harvest_attempt_count": int(harvest_attempts),
        "harvest_success_count": int(harvest_successes),
        "harvest_resource_delta_sum": [float(x) for x in harvest_delta.tolist()],
        "realized_harvested_energy": float(harvested),
        "shared_energy_received": float(shared),
        "tracked_positive_energy_income": float(income),
        "max_resource_store": [float(x) for x in max_store.tolist()],
        "terminal_resource_store": [float(x) for x in latest["resource_store"]],
        "terminal_energy": float(terminal),
        "max_policy_energy": float(max_policy_energy),
        "base_maintenance_lower_bound": BASE_MAINTENANCE_PER_TICK * policy_ticks,
        "tracked_income_retention_residual": float(residual),
        "death_phase": death_phase,
        "death_cause": death_cause,
        "action_counts": dict(actions),
        "observer_only": True,
        "shared_runtime_change": False,
    }
    return _derive_estimands(raw)
