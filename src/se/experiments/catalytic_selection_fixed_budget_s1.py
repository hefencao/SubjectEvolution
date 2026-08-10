"""CAT-S1 fixed-budget catalytic lifecycle selection-gradient qualification.

CAT-S1 follows the formal CAT-S0 negative and remains below ordinary-runtime ecology and feedback
learning.  It uses the real ENV-E3 custody/access settlement, ENV-E2 material
transfer, resource metabolism, and conservative birth/death lifecycle while an
explicit study helper supplies a fixed contest/opportunity schedule and four
intervention policies.  The question is narrow: does the objective world physics
contain a strong enough lifecycle gradient that rare random effective responses
can keep a lineage alive, persistent ineffective responses lose reproduction /
survival, a context-effective responder expands, and successful responses impose
an objective consequence on the current requester?

The study helper never emits scalar reward/value and never adapts any parameter to
population, lineage, fitness, or observed result.  Qualification does NOT authorize
feedback-dependent behavior, an endogenous context owner, or chronic evolution.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass, replace
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..cfg import load_config, validate_config
from ..env.object_custody import ObjectCustodyMode, ObjectCustodyTransition
from ..evolution.lifecycle import BirthRequestPlan, plan_birth_allocations, plan_death_events
from ..execution import order_reproduction_candidates
from ..runtime.reproduction import reproduction_energy_cost, reproduction_energy_requirement
from ..runtime.resource_metabolism import settle_resource_metabolism
from ..runtime.sim import Simulation
from ..runtime.subject_object_interaction import (
    SubjectObjectInteractionKind,
    build_subject_object_interaction_intents,
)
from .subject_vm_short_paired_study import _sha256_file, _write_json

STAGE = "CAT-S1"
TARGET_SCHEMA = "se-catalytic-selection-fixed-budget-s1-target-v1"
RESULT_SCHEMA = "se-catalytic-selection-fixed-budget-s1-result-v1"
PARENT_RUNTIME_SHA = "e14303e6971aa54a4608f9b831d2acceb0f721ba"
BASE_CONFIG = "configs/mvp_short_object_custody_contested_access_v1.json"
BASE_CONFIG_SHA256 = "6d962047daa3df3a19c6c47ce3149627f804db8bc9cf0fa116e2563f98e559e1"
DEVELOPMENT_SEEDS = (1777, 1888)
SEEDS = (
    1003199259,
    1682359535,
    1526393186,
    2036426508,
    1765652355,
    1636590851,
    1157245687,
    947226917,
)
TICK_OFFSETS = (
    1400253,
    2138997,
    3382828,
    4464317,
    5062293,
    6226166,
    7265621,
    8304383,
)
POLICIES = ("context-effective", "frozen-random-action", "always-contained", "always-exposed")


def _h32(*parts: Any) -> int:
    return int.from_bytes(hashlib.sha256("|".join(map(str, parts)).encode("utf-8")).digest()[:4], "big")


def _derived_seeds() -> tuple[int, ...]:
    return tuple(
        int.from_bytes(
            hashlib.sha256(f"{PARENT_RUNTIME_SHA[:8]}|{STAGE}|formal-source|{i}".encode("ascii")).digest()[:4],
            "big",
        )
        & 0x7FFFFFFF
        for i in range(8)
    )


def _derived_tick_offsets() -> tuple[int, ...]:
    return tuple(
        1_000_000
        + i * 1_000_000
        + (
            int.from_bytes(
                hashlib.sha256(f"{PARENT_RUNTIME_SHA}|{STAGE}|tick-offset|{i}".encode("ascii")).digest()[:4],
                "big",
            )
            % 500_000
        )
        for i in range(8)
    )


if SEEDS != _derived_seeds():
    raise RuntimeError("CAT-S1 formal seeds do not match frozen derivation")
if TICK_OFFSETS != _derived_tick_offsets():
    raise RuntimeError("CAT-S1 tick offsets do not match frozen derivation")
if any(seed in DEVELOPMENT_SEEDS for seed in SEEDS):
    raise RuntimeError("CAT-S1 formal panel must exclude disclosed development seeds")


@dataclass(frozen=True)
class Parameters:
    focal_founders: int = 32
    pressure_entities: int = 32
    opportunities_per_cycle: int = 32
    pressure_initial_energy: float = 5.0
    max_entities: int = 512
    selection_horizon: int = 120
    persistence_horizon: int = 240
    contest_modulus: int = 4
    contest_nonzero_residues: int = 3
    exposed_access_base_probability: float = 0.95
    contained_access_base_probability: float = 0.12
    transition_energy_cost: float = 0.005
    contained_maintenance_energy_cost: float = 0.02
    contested_failure_integrity_cost: float = 0.03
    opportunity_material: float = 0.05
    energy_channel_probability_numerator: int = 2
    energy_channel_probability_denominator: int = 3
    resource_energy_effect: float = 1.0
    resource_fertility_effect: float = 1.0
    base_maintenance_cost: float = 0.012
    initial_energy: float = 1.8
    max_energy: float = 5.0
    initial_fertility: float = 0.25
    reproduction_parent_reserve: float = 0.8
    reproduction_investment: float = 0.9
    reproduction_cost: float = 0.1
    required_directional_sources: int = 7
    random_min_alive_fraction_at_persistence: float = 0.5
    exposed_max_alive_fraction_at_persistence: float = 0.75
    effective_min_birth_multiple_over_each_baseline: float = 2.0
    effective_max_population_fraction_of_capacity: float = 0.5

    def validate(self) -> None:
        if (self.focal_founders, self.pressure_entities, self.opportunities_per_cycle, self.pressure_initial_energy, self.max_entities) != (32, 32, 32, 5.0, 512):
            raise ValueError("CAT-S1 frozen population/opportunity geometry changed")
        if (self.selection_horizon, self.persistence_horizon) != (120, 240):
            raise ValueError("CAT-S1 frozen horizons changed")
        if (self.contest_modulus, self.contest_nonzero_residues) != (4, 3):
            raise ValueError("CAT-S1 frozen 3/4 contest schedule changed")
        expected = (0.95, 0.12, 0.005, 0.02, 0.03, 0.05)
        actual = (
            self.exposed_access_base_probability,
            self.contained_access_base_probability,
            self.transition_energy_cost,
            self.contained_maintenance_energy_cost,
            self.contested_failure_integrity_cost,
            self.opportunity_material,
        )
        if actual != expected:
            raise ValueError("CAT-S1 frozen interaction physics changed")
        if (self.energy_channel_probability_numerator, self.energy_channel_probability_denominator) != (2, 3):
            raise ValueError("CAT-S1 frozen resource-channel schedule changed")
        if (self.resource_energy_effect, self.resource_fertility_effect) != (1.0, 1.0):
            raise ValueError("CAT-S1 frozen resource conversion changed")
        if (self.base_maintenance_cost, self.initial_energy, self.max_energy, self.initial_fertility) != (0.012, 1.8, 5.0, 0.25):
            raise ValueError("CAT-S1 frozen focal lifecycle energy state changed")
        if (self.reproduction_parent_reserve, self.reproduction_investment, self.reproduction_cost) != (0.8, 0.9, 0.1):
            raise ValueError("CAT-S1 frozen reproduction contract changed")
        if self.required_directional_sources != 7:
            raise ValueError("CAT-S1 frozen 7/8 gate changed")


def _formal_cfg(*, seed: int, p: Parameters):
    base = load_config(BASE_CONFIG)
    effects = [list(row) for row in base.environment.resource_effect_matrix]
    effects[0][0] = p.resource_energy_effect
    effects[3][4] = p.resource_fertility_effect
    cfg = replace(
        base,
        run=replace(base.run, seed=int(seed), ticks=1),
        world=replace(
            base.world,
            initial_entities=p.focal_founders + p.pressure_entities,
            max_entities=p.max_entities,
        ),
        environment=replace(
            base.environment,
            environment_object_exposed_access_base_probability=p.exposed_access_base_probability,
            environment_object_contained_access_base_probability=p.contained_access_base_probability,
            environment_object_custody_transition_energy_cost=p.transition_energy_cost,
            environment_object_contained_maintenance_energy_cost=p.contained_maintenance_energy_cost,
            environment_object_contested_failure_integrity_cost=p.contested_failure_integrity_cost,
            resource_effect_matrix=tuple(tuple(float(v) for v in row) for row in effects),
        ),
        entities=replace(
            base.entities,
            maintenance_cost=p.base_maintenance_cost,
            initial_energy=p.initial_energy,
            max_energy=p.max_energy,
            reproduction_threshold=1.8,
            reproduction_cost=p.reproduction_cost,
            reproduction_schema="fixed-conservative-offspring-investment-v3",
            reproduction_parent_reserve=p.reproduction_parent_reserve,
            reproduction_investment_levels=(p.reproduction_investment,),
        ),
        policy=replace(base.policy, mutation_probability=0.0, mutation_std=0.0),
    )
    validate_config(cfg)
    return cfg


def _scheduled_contest(*, seed: int, cycle: int, opportunity_slot: int, p: Parameters) -> bool:
    return (_h32("contest", seed, cycle, opportunity_slot) % p.contest_modulus) != 0


def _resource_channel(*, seed: int, cycle: int, opportunity_slot: int, p: Parameters) -> int:
    word = _h32("resource-channel", seed, cycle, opportunity_slot) % p.energy_channel_probability_denominator
    return 0 if word < p.energy_channel_probability_numerator else 3


def _opportunity_rows(entities: Any, focal_rows: np.ndarray, *, seed: int, cycle: int, limit: int) -> np.ndarray:
    if focal_rows.size <= limit:
        return focal_rows
    ranked = sorted(
        (
            (_h32("opportunity-rank", seed, cycle, int(entities.entity_id[row])), int(entities.entity_id[row]), int(row))
            for row in focal_rows.tolist()
        )
    )
    return np.asarray([row for _word, _eid, row in ranked[:limit]], dtype=np.int32)


def _pressure_row_for_slot(entities: Any, pressure_ids: tuple[int, ...], *, seed: int, cycle: int, opportunity_slot: int) -> int | None:
    alive = [entity_id for entity_id in pressure_ids if _row_for_entity_id(entities, entity_id) is not None]
    if not alive:
        return None
    alive.sort()
    entity_id = alive[_h32("pressure-slot", seed, cycle, opportunity_slot) % len(alive)]
    return _row_for_entity_id(entities, entity_id)


def _random_action(*, seed: int, cycle: int, entity_id: int) -> int:
    return _h32("random-action", seed, cycle, entity_id) % 8


def _transition(policy: str, *, contest: bool, seed: int, cycle: int, entity_id: int) -> tuple[int, int | None]:
    if policy == "context-effective":
        return int(ObjectCustodyTransition.ATTACHED_CONTAINED if contest else ObjectCustodyTransition.ATTACHED_EXPOSED), None
    if policy == "always-contained":
        return int(ObjectCustodyTransition.ATTACHED_CONTAINED), None
    if policy == "always-exposed":
        return int(ObjectCustodyTransition.ATTACHED_EXPOSED), None
    if policy == "frozen-random-action":
        action = _random_action(seed=seed, cycle=cycle, entity_id=entity_id)
        if action == 0:
            return int(ObjectCustodyTransition.ATTACHED_CONTAINED), action
        if action == 5:
            return int(ObjectCustodyTransition.ATTACHED_EXPOSED), action
        return int(ObjectCustodyTransition.NONE), action
    raise ValueError(f"unknown CAT-S1 policy {policy!r}")


def _row_for_entity_id(entities: Any, entity_id: int) -> int | None:
    matches = np.flatnonzero(entities.alive & (entities.entity_id == np.uint64(entity_id)))
    return int(matches[0]) if matches.size else None


def _focal_rows(entities: Any, focal_lineages: set[int]) -> np.ndarray:
    return np.asarray(
        [row for row in np.flatnonzero(entities.alive) if int(entities.lineage_id[row]) in focal_lineages],
        dtype=np.int32,
    )


def _snapshot_metrics(sim: Simulation, *, focal_lineages: set[int], pressure_ids: tuple[int, ...], births: int, focal_deaths: int, requester_damage: float, contest_attempts: int, contest_successes: int, contest_failures: int, random_effective_contest_hits: int, transition_failures: int, opportunity_events: int) -> dict[str, Any]:
    entities = sim.entities
    focal = _focal_rows(entities, focal_lineages)
    pressure_alive = sum(_row_for_entity_id(entities, entity_id) is not None for entity_id in pressure_ids)
    return {
        "focal_alive": int(focal.size),
        "pressure_alive": int(pressure_alive),
        "births": int(births),
        "focal_deaths": int(focal_deaths),
        "max_focal_generation": int(np.max(entities.generation[focal])) if focal.size else -1,
        "mean_focal_energy": float(np.mean(entities.energy[focal], dtype=np.float64)) if focal.size else 0.0,
        "mean_focal_fertility": float(np.mean(entities.fertility[focal], dtype=np.float64)) if focal.size else 0.0,
        "requester_integrity_damage_total": float(requester_damage),
        "contest_attempts": int(contest_attempts),
        "contest_successes": int(contest_successes),
        "contest_failures": int(contest_failures),
        "random_effective_contest_hits": int(random_effective_contest_hits),
        "transition_failures": int(transition_failures),
        "opportunity_events": int(opportunity_events),
    }


def _run_policy(*, seed: int, source_index: int, tick_offset: int, policy: str, output_root: Path, p: Parameters) -> dict[str, Any]:
    horizon = p.persistence_horizon if policy in {"frozen-random-action", "always-exposed"} else p.selection_horizon
    cfg = _formal_cfg(seed=seed, p=p)
    sim = Simulation(cfg, output_root / f"source_{source_index}_{seed}" / policy, backend="cpu")
    entities = sim.entities
    store = sim.environment.object_store
    custody = sim.environment.object_custody_system

    initial = np.flatnonzero(entities.alive).astype(np.int32)
    focal_rows = initial[: p.focal_founders]
    pressure_rows = initial[p.focal_founders : p.focal_founders + p.pressure_entities]
    focal_lineages = {int(x) for x in entities.lineage_id[focal_rows].tolist()}
    pressure_ids = tuple(int(x) for x in entities.entity_id[pressure_rows].tolist())

    # Equal non-policy physical state.  Policy is supplied only by the study helper.
    genotype = entities.genotype[int(focal_rows[0])].copy()
    entities.genotype[initial] = genotype
    entities.refresh_capacity_phenotype(initial)
    entities.energy[initial] = np.float32(p.initial_energy)
    entities.energy[pressure_rows] = np.float32(p.pressure_initial_energy)
    entities.integrity[initial] = np.float32(1.0)
    entities.fertility[initial] = np.float32(p.initial_fertility)
    entities.information_store[initial] = np.float32(1.0)
    entities.resource_store[initial] = np.float32(0.0)
    entities.genotype[initial, 0] = np.float32(1.0)  # detection support held equal
    entities.genotype[initial, 5] = np.float32(0.0)  # equal agility

    object_index = 0
    object_id = int(store.object_id[object_index])
    births = 0
    focal_deaths = 0
    requester_damage = 0.0
    contest_attempts = 0
    contest_successes = 0
    contest_failures = 0
    random_effective_contest_hits = 0
    transition_failures = 0
    opportunity_events = 0
    draw_words: list[str] = []
    snapshots: dict[str, Any] = {}

    for cycle in range(horizon):
        sim.tick = int(tick_offset + cycle)
        focal = _focal_rows(entities, focal_lineages)
        if focal.size:
            focal = focal[np.argsort(entities.entity_id[focal])]
        opportunity_rows = _opportunity_rows(
            entities, focal, seed=seed, cycle=cycle, limit=p.opportunities_per_cycle
        )
        for opportunity_slot, row in enumerate(opportunity_rows.tolist()):
            opportunity_events += 1
            if not bool(entities.alive[row]):
                continue
            eid = int(entities.entity_id[row])
            pressure_row = _pressure_row_for_slot(
                entities, pressure_ids, seed=seed, cycle=cycle, opportunity_slot=opportunity_slot
            )
            scheduled = _scheduled_contest(
                seed=seed, cycle=cycle, opportunity_slot=opportunity_slot, p=p
            )
            contest = bool(scheduled and pressure_row is not None)
            channel = _resource_channel(
                seed=seed, cycle=cycle, opportunity_slot=opportunity_slot, p=p
            )

            if int(store.carrier_entity_id[object_index]) != 0:
                custody.stage_release(store, object_id=object_id)
            store.material_state[object_index, :] = np.float32(0.0)
            store.material_state[object_index, channel] = np.float32(p.opportunity_material)
            entities.x[row] = entities.y[row] = np.float32(40.0)
            store.x[object_index] = store.y[object_index] = np.float32(40.0)

            transition, random_action = _transition(
                policy, contest=contest, seed=seed, cycle=cycle, entity_id=eid
            )
            if policy == "frozen-random-action" and contest and random_action == 0:
                random_effective_contest_hits += 1
            if transition != int(ObjectCustodyTransition.NONE):
                tr = custody.settle_transition(
                    cfg=cfg,
                    store=store,
                    entities=entities,
                    actor_row=row,
                    object_id=object_id,
                    transition=transition,
                    tick=sim.tick,
                    contact_radius=cfg.environment.environment_subject_object_contact_radius,
                )
                transition_failures += int(not tr.success)
            if int(store.custody_mode[object_index]) == int(ObjectCustodyMode.ATTACHED_CONTAINED):
                custody.settle_contained_maintenance(store=store, entities=entities)

            if contest and pressure_row is not None and bool(entities.alive[pressure_row]):
                contest_attempts += 1
                entities.x[pressure_row] = entities.y[pressure_row] = np.float32(40.0)
                before_integrity = float(entities.integrity[pressure_row])
                draw = custody._stable_draw(
                    actor_id=int(entities.entity_id[pressure_row]),
                    carrier_id=int(entities.entity_id[row]),
                    object_id=object_id,
                    tick=sim.tick,
                )
                draw_words.append(f"{int(entities.entity_id[pressure_row])}:{eid}:{object_id}:{sim.tick}:{draw:.17g}")
                intent = build_subject_object_interaction_intents(
                    entity_ids=entities.entity_id,
                    subject_indices=np.asarray([pressure_row], dtype=np.int32),
                    object_ids=np.asarray([object_id], dtype=np.uint64),
                    kinds=np.asarray([int(SubjectObjectInteractionKind.TRANSFER)], dtype=np.int16),
                    material_channels=np.asarray([channel], dtype=np.int16),
                    requested_amounts=np.asarray([p.opportunity_material], dtype=np.float32),
                    tick=sim.tick,
                )
                resolution = sim.settle_subject_object_interactions(intent)
                success = bool(resolution.success[0]) and float(resolution.settled_amount[0]) > 0.0
                contest_successes += int(success)
                contest_failures += int(not success)
                requester_damage += max(0.0, before_integrity - float(entities.integrity[pressure_row]))

            remaining = float(store.material_state[object_index, channel])
            if remaining > 1e-9 and bool(entities.alive[row]):
                intent = build_subject_object_interaction_intents(
                    entity_ids=entities.entity_id,
                    subject_indices=np.asarray([row], dtype=np.int32),
                    object_ids=np.asarray([object_id], dtype=np.uint64),
                    kinds=np.asarray([int(SubjectObjectInteractionKind.TRANSFER)], dtype=np.int16),
                    material_channels=np.asarray([channel], dtype=np.int16),
                    requested_amounts=np.asarray([remaining], dtype=np.float32),
                    tick=sim.tick,
                )
                sim.settle_subject_object_interactions(intent)
            if int(store.carrier_entity_id[object_index]) != 0:
                custody.stage_release(store, object_id=object_id)

        active = np.flatnonzero(entities.alive).astype(np.int32)
        if active.size:
            settle_resource_metabolism(
                entities,
                active,
                cfg,
                genotype=entities.genotype[active],
                gene_start=sim.policy.physiology_gene_start(cfg),
            )
            # CAT-S1 deliberately isolates the common base-maintenance component.
            # Other capabilities are not executed by this study helper and therefore
            # do not incur their operating/maintenance charges in this qualification.
            entities.energy[active] -= np.float32(cfg.entities.maintenance_cost)
            starving = entities.energy[active] < 0.0
            entities.integrity[active[starving]] += entities.energy[active[starving]] * np.float32(0.05)
            entities.energy[active] = np.maximum(entities.energy[active], 0.0)
            entities.age[active] += 1

            deaths = plan_death_events(
                active=active,
                entity_ids=entities.entity_id,
                primary_subject_ids=entities.primary_subject_id,
                energy=entities.energy,
                integrity=entities.integrity,
                age=entities.age,
                max_age=cfg.entities.max_age,
                tick=sim.tick,
            )
            if deaths.size:
                focal_deaths += sum(
                    int(entities.lineage_id[row]) in focal_lineages for row in deaths.entity_indices.tolist()
                )
                sim.subject_vm.release_deaths(
                    deaths.entity_indices, entities.entity_id, entities.primary_subject_id
                )
                sim.subjects.mark_dead(deaths.entity_indices, sim.tick)
                entities.commit_deaths(deaths)

        focal = _focal_rows(entities, focal_lineages)
        if focal.size and len(entities.free_slots):
            required = np.asarray(reproduction_energy_requirement(entities.genotype[focal], cfg), dtype=np.float32)
            eligible = focal[(entities.energy[focal] >= required) & (entities.fertility[focal] >= 0.5)]
            if eligible.size:
                source_rows = np.arange(eligible.size, dtype=np.int32)
                order = order_reproduction_candidates(
                    source_rows,
                    entities.entity_id[eligible],
                    rule=cfg.entities.reproduction_capacity_arbitration,
                    run_seed=cfg.run.seed,
                    tick=sim.tick,
                )
                take = order[: len(entities.free_slots)]
                parents = eligible[take]
                requests = BirthRequestPlan(
                    source_rows=take.astype(np.int32),
                    parent_indices=parents.astype(np.int32),
                    parent_entity_ids=entities.entity_id[parents].astype(np.uint64).copy(),
                    parent_subject_ids=entities.primary_subject_id[parents].astype(np.uint64).copy(),
                    tick=sim.tick,
                    capacity_arbitration=cfg.entities.reproduction_capacity_arbitration,
                    capacity_candidate_count=int(eligible.size),
                    capacity_available_slots=len(entities.free_slots),
                )
                allocations = plan_birth_allocations(
                    requests, entities.free_slots, int(entities.next_entity_id), entities.free_slot_version
                )
                actual_parents, newborns = entities.commit_births(allocations, mutation_std=0.0)
                if newborns.size:
                    births += int(newborns.size)
                    body_ids, lineage_subject_ids = sim.subjects.register_bodies(
                        newborns, entities.lineage_id, sim.tick
                    )
                    entities.primary_subject_id[newborns] = body_ids
                    entities.lineage_subject_id[newborns] = lineage_subject_ids
                    sim.subject_vm.inherit_births(
                        actual_parents,
                        newborns,
                        entities.entity_id,
                        entities.primary_subject_id,
                    )
                    entities.energy[actual_parents] -= np.asarray(
                        reproduction_energy_cost(entities.genotype[actual_parents], cfg), dtype=np.float32
                    )
                    entities.fertility[actual_parents] -= np.float32(0.5)
                    entities.information_store[newborns] = np.float32(1.0)
                    entities.genotype[newborns, 0] = np.float32(1.0)
                    entities.genotype[newborns, 5] = np.float32(0.0)

        if cycle + 1 in {p.selection_horizon, p.persistence_horizon}:
            snapshots[str(cycle + 1)] = _snapshot_metrics(
                sim,
                focal_lineages=focal_lineages,
                pressure_ids=pressure_ids,
                births=births,
                focal_deaths=focal_deaths,
                requester_damage=requester_damage,
                contest_attempts=contest_attempts,
                contest_successes=contest_successes,
                contest_failures=contest_failures,
                random_effective_contest_hits=random_effective_contest_hits,
                transition_failures=transition_failures,
                opportunity_events=opportunity_events,
            )

    final = snapshots[str(horizon)]
    return {
        "policy": policy,
        "horizon": horizon,
        "selection_snapshot": snapshots.get(str(p.selection_horizon)),
        "persistence_snapshot": snapshots.get(str(p.persistence_horizon)),
        "final": final,
        "contest_draw_fingerprint": hashlib.sha256("\n".join(draw_words).encode("utf-8")).hexdigest(),
        "study_helper": {
            "focal_vs_pressure_roles": True,
            "pressure_entities_reproduce": False,
            "pressure_initial_energy_fixed": float(p.pressure_initial_energy),
            "fixed_opportunities_per_cycle": int(p.opportunities_per_cycle),
            "opportunity_supply_reads_focal_population_size": False,
            "focal_reproduction_submission": "all physically eligible focal descendants",
            "resource_opportunity_reset_each_episode": True,
            "policy_reads_population_lineage_fitness_or_result": False,
            "environment_parameter_adaptation": False,
        },
        "world_audit": custody.audit_payload(),
    }


def _source(*, source_index: int, seed: int, tick_offset: int, runtime_root: Path, p: Parameters) -> dict[str, Any]:
    arms = {
        policy: _run_policy(
            seed=seed,
            source_index=source_index,
            tick_offset=tick_offset,
            policy=policy,
            output_root=runtime_root,
            p=p,
        )
        for policy in POLICIES
    }
    selection = {policy: arms[policy]["selection_snapshot"] for policy in POLICIES}
    effective = selection["context-effective"]
    random = selection["frozen-random-action"]
    contained = selection["always-contained"]
    exposed = selection["always-exposed"]
    random_persistence = arms["frozen-random-action"]["persistence_snapshot"]
    exposed_persistence = arms["always-exposed"]["persistence_snapshot"]
    assert random_persistence is not None and exposed_persistence is not None

    baseline_births = [int(random["births"]), int(contained["births"]), int(exposed["births"])]
    source_gates = {
        "effective_births_above_each_baseline": all(int(effective["births"]) > value for value in baseline_births),
        "effective_births_at_least_two_x_each_baseline": all(
            float(effective["births"]) >= p.effective_min_birth_multiple_over_each_baseline * max(1.0, float(value))
            for value in baseline_births
        ),
        "effective_alive_above_each_baseline": all(
            int(effective["focal_alive"]) > int(other["focal_alive"])
            for other in (random, contained, exposed)
        ),
        "effective_requester_damage_above_random_and_exposed": (
            float(effective["requester_integrity_damage_total"])
            > float(random["requester_integrity_damage_total"])
            and float(effective["requester_integrity_damage_total"])
            > float(exposed["requester_integrity_damage_total"])
        ),
        "random_persists_without_population_takeover": (
            int(random_persistence["focal_alive"])
            >= int(np.ceil(p.random_min_alive_fraction_at_persistence * p.focal_founders))
            and int(random_persistence["focal_alive"]) < int(effective["focal_alive"])
        ),
        "random_exercises_effective_contest_response": int(random_persistence["random_effective_contest_hits"]) > 0,
        "fixed_opportunity_budget_not_population_scaled": all(
            int(selection[policy]["opportunity_events"]) <= p.opportunities_per_cycle * p.selection_horizon
            for policy in POLICIES
        ),
        "exposed_pressure_persists_under_ineffective_response": (
            int(exposed_persistence["pressure_alive"]) >= int(np.ceil(0.75 * p.pressure_entities))
        ),
        "exposed_long_horizon_survival_or_reproduction_failure": (
            int(exposed_persistence["focal_alive"])
            <= int(np.floor(p.exposed_max_alive_fraction_at_persistence * p.focal_founders))
            and int(exposed_persistence["births"]) <= int(exposed_persistence["focal_deaths"])
        ),
        "effective_not_capacity_saturated": int(effective["focal_alive"]) < int(p.effective_max_population_fraction_of_capacity * p.max_entities),
        "no_transition_failure_at_selection_horizon": all(int(selection[policy]["transition_failures"]) == 0 for policy in POLICIES),
    }
    return {
        "source_index": int(source_index),
        "seed": int(seed),
        "tick_offset": int(tick_offset),
        "arms": arms,
        "gates": source_gates,
        "source_qualified": all(source_gates.values()),
    }


def verify_target(path: Path) -> dict[str, Any]:
    p = Parameters()
    p.validate()
    payload = json.loads(path.read_text(encoding="utf-8"))
    ranges = [(offset, offset + p.persistence_horizon - 1) for offset in TICK_OFFSETS]
    disjoint = all(b1 < a2 or b2 < a1 for i, (a1, b1) in enumerate(ranges) for a2, b2 in ranges[i + 1 :])
    checks = {
        "schema": payload.get("schema") == TARGET_SCHEMA,
        "status": payload.get("status") == "PREREGISTERED_AFTER_CAT_S0_NEGATIVE_AND_DISCLOSED_DEVELOPMENT",
        "parent_runtime": payload.get("parent_runtime_sha") == PARENT_RUNTIME_SHA,
        "base_config": payload.get("base_config") == BASE_CONFIG,
        "base_config_sha": payload.get("base_config_sha256") == BASE_CONFIG_SHA256,
        "development_seeds": tuple(payload.get("development_calibration", {}).get("seeds", ())) == DEVELOPMENT_SEEDS,
        "formal_seeds": tuple(int(x) for x in payload.get("seeds", ())) == SEEDS,
        "formal_seeds_derived": SEEDS == _derived_seeds(),
        "tick_offsets": tuple(int(x) for x in payload.get("tick_offsets", ())) == TICK_OFFSETS,
        "tick_offsets_derived": TICK_OFFSETS == _derived_tick_offsets(),
        "tick_ranges_disjoint": disjoint,
        "parameters": payload.get("parameters") == asdict(p),
        "policies": tuple(payload.get("policies", ())) == POLICIES,
        "no_scalar_reward": payload.get("no_scalar_reward") is True,
        "no_adaptive_environment": payload.get("environment_adaptive_to_alive_population_lineage_or_outcome") is False,
        "feedback_claim": payload.get("feedback_selection_claim_authorized") is False,
        "ordinary_ecology_claim": payload.get("ordinary_runtime_ecology_claim_authorized") is False,
        "cat_s0_result_sha": payload.get("parent_cat_s0", {}).get("raw_result_sha256") == "012095f8d4b2a0a33e7d0d8306de8abe2a4d843b22d5edb9be43797d4b7f33e7",
        "cat_s0_assessment_sha": payload.get("parent_cat_s0", {}).get("assessment_sha256") == "39ed276c9351d4c89addb56fda7e14b49b7106a6d3ffafb546bfc8d3fe789cfb",
    }
    return {"valid": all(checks.values()), "checks": checks, "target_sha256": _sha256_file(path)}


def _source_worker(job: tuple[int, int, int, Path, Parameters]) -> dict[str, Any]:
    source_index, seed, tick_offset, runtime_root, p = job
    return _source(
        source_index=source_index,
        seed=seed,
        tick_offset=tick_offset,
        runtime_root=runtime_root,
        p=p,
    )


def _run_sources(*, runtime_root: Path, p: Parameters, max_workers: int) -> list[dict[str, Any]]:
    if not 1 <= int(max_workers) <= len(SEEDS):
        raise ValueError(f"CAT-S1 max_workers must be in [1, {len(SEEDS)}]")
    jobs = [
        (i, seed, TICK_OFFSETS[i], runtime_root, p)
        for i, seed in enumerate(SEEDS)
    ]
    if int(max_workers) == 1:
        sources = [_source_worker(job) for job in jobs]
    else:
        with ProcessPoolExecutor(max_workers=min(int(max_workers), len(jobs))) as executor:
            sources = list(executor.map(_source_worker, jobs))
    return sorted(sources, key=lambda source: int(source["source_index"]))


def run(*, target_path: Path, output: Path, max_workers: int = 1) -> dict[str, Any]:
    p = Parameters()
    p.validate()
    verified = verify_target(target_path)
    if not verified["valid"]:
        raise ValueError(f"CAT-S1 target invalid: {verified}")
    runtime_root = output.parent / f"{output.stem}_runtime"
    sources = _run_sources(runtime_root=runtime_root, p=p, max_workers=int(max_workers))
    gate_names = tuple(sources[0]["gates"].keys())
    gate_counts = {
        name: int(sum(bool(source["gates"][name]) for source in sources)) for name in gate_names
    }
    qualified_sources = int(sum(bool(source["source_qualified"]) for source in sources))
    draw_fingerprints = {
        policy: [source["arms"][policy]["contest_draw_fingerprint"] for source in sources]
        for policy in POLICIES
    }
    unique_fingerprints = {policy: len(set(values)) == len(values) for policy, values in draw_fingerprints.items()}
    qualified = bool(
        qualified_sources >= p.required_directional_sources
        and all(count >= p.required_directional_sources for count in gate_counts.values())
        and all(unique_fingerprints.values())
    )
    result = {
        "schema": RESULT_SCHEMA,
        "stage": STAGE,
        "status": "QUALIFIED-CONTROLLED-CATALYTIC-LIFECYCLE-GRADIENT" if qualified else "NOT-QUALIFIED-CONTROLLED-CATALYTIC-LIFECYCLE-GRADIENT",
        "qualified": qualified,
        "qualified_sources": qualified_sources,
        "required_sources": p.required_directional_sources,
        "gate_counts": gate_counts,
        "contest_draw_fingerprints_unique_by_policy": unique_fingerprints,
        "source_count": len(SEEDS),
        "target_sha256": verified["target_sha256"],
        "parameters": asdict(p),
        "sources": sources,
        "no_scalar_reward": True,
        "feedback_selection_claim_authorized": False,
        "ordinary_runtime_ecology_claim_authorized": False,
        "interpretation": (
            "Qualification means only that the controlled objective custody/access + material + lifecycle substrate "
            "contains a reproducible catalytic gradient with random persistence, ineffective-policy reproductive/survival "
            "loss, effective expansion, and requester consequence. It does not establish endogenous policy learning."
        ),
        "claims_not_authorized": [
            "feedback-dependent behavior",
            "chronic feedback selection",
            "ordinary role-symmetric ecology",
            "endogenous context recognition",
            "general reinforcement learning",
        ],
        "next_if_qualified": (
            "if qualified, build a role-symmetric ordinary-runtime source-health panel from the fixed-budget physical region; "
            "retain random/static/action-recoding controls before any chronic feedback-selection preregistration"
        ),
    }
    _write_json(output, result)
    return result


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="CAT-S1 fixed-budget catalytic lifecycle substrate")
    sub = parser.add_subparsers(dest="command", required=True)
    verify = sub.add_parser("verify-target")
    verify.add_argument("--target", type=Path, required=True)
    execute = sub.add_parser("run")
    execute.add_argument("--target", type=Path, required=True)
    execute.add_argument("--output", type=Path, required=True)
    execute.add_argument(
        "--max-workers",
        type=int,
        default=1,
        help="parallel independent formal sources only; execution setting, not scientific target identity",
    )
    args = parser.parse_args(argv)
    if args.command == "verify-target":
        print(json.dumps(verify_target(args.target), ensure_ascii=False, indent=2))
    else:
        result = run(target_path=args.target, output=args.output, max_workers=args.max_workers)
        print(json.dumps({k: result[k] for k in ("stage", "status", "qualified", "qualified_sources", "gate_counts")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
