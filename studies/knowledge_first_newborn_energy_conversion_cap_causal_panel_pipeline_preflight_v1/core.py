from __future__ import annotations

import copy
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from se.differentiation.physiology import physiology_phenotype
from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from se.runtime.sim import Simulation
from studies.heredity_joint_reproduction_descendant_ancestry_fitness_v2 import runner_core as RC
from studies.knowledge_first_newborn_energy_conversion_cap_expression_cut_common_prehistory_preflight_v1 import preflight as v0720
from studies.knowledge_first_newborn_lifecycle_funnel_observer_preflight_v1.preflight import cfg_for

TOL = 3.0e-6
PRE_SOURCE_SEARCH = 64
POST_BIRTH_EXPOSURE_SEARCH = 64
FOLLOWUP = 24
ARM = 'intact-lifetime-plasticity'


def close_sim(sim: Simulation) -> None:
    sim.metrics.close()
    sim.evolution_progress.close()
    sim.knowledge.close()


def continuation_state(sim: Simulation) -> dict[str, Any]:
    state = sim._full_checkpoint_state()
    accounting = state['environment'].object_observation_system.accounting
    accounting.batches = 0
    accounting.subject_rows = 0
    accounting.candidate_objects = 0
    accounting.observed_objects = 0
    return state


def semantic_exact(left: Simulation, right: Simulation) -> dict[str, Any]:
    return RC.semantic_leaf_exact_report(continuation_state(left), continuation_state(right))


def alive_ids(sim: Simulation) -> set[int]:
    rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
    return {int(x) for x in np.asarray(sim.entities.entity_id[rows], dtype=np.uint64).tolist()}


def row_for_source(sim: Simulation, source_entity_id: int) -> int | None:
    rows = np.flatnonzero(
        sim.entities.alive & (sim.entities.entity_id == np.uint64(source_entity_id))
    )
    if rows.size > 1:
        raise RuntimeError('source stable identity duplicated')
    return None if rows.size == 0 else int(rows[0])


def static_source(sim: Simulation, row: int) -> dict[str, Any]:
    phenotype = physiology_phenotype(
        sim.entities.genotype[row : row + 1],
        sim.cfg,
        gene_start=sim.policy.physiology_gene_start(sim.cfg),
    )
    return {
        'resource_store_capacity': [float(x) for x in phenotype.resource_store_capacity[0]],
        'resource_conversion_capacity': [float(x) for x in phenotype.resource_conversion_capacity[0]],
        'birth_energy': float(sim.entities.energy[row]),
        'birth_store': [float(x) for x in sim.entities.resource_store[row]],
    }


@dataclass
class PhaseDriver:
    cycle: int = -1
    responders: tuple[int, ...] = ()
    requesters: tuple[int, ...] = ()

    def snapshot(self) -> dict[str, Any]:
        return {
            'cycle': int(self.cycle),
            'responders': [int(x) for x in self.responders],
            'requesters': [int(x) for x in self.requesters],
        }

    @classmethod
    def from_snapshot(cls, payload: dict[str, Any]) -> 'PhaseDriver':
        return cls(
            cycle=int(payload['cycle']),
            responders=tuple(int(x) for x in payload['responders']),
            requesters=tuple(int(x) for x in payload['requesters']),
        )

    def stage(self, sim: Simulation, *, seed: int, p: f1.Parameters) -> dict[str, Any]:
        tick = int(sim.tick)
        cycle = tick // 3
        phase = tick % 3
        store = sim.environment.object_store
        custody = sim.environment.object_custody_system

        if phase == 0:
            responders, requesters = f1._role_ids(
                sim, seed=int(seed), cycle=int(cycle), count=p.objects_per_cycle
            )
            self.cycle = int(cycle)
            self.responders = tuple(int(x) for x in responders)
            self.requesters = tuple(int(x) for x in requesters)
        elif self.cycle != cycle:
            raise RuntimeError(
                f'phase continuation missing frozen role sidecar: have {self.cycle}, need {cycle}'
            )

        responders = self.responders
        requesters = self.requesters
        if phase == 0:
            f1._stage_far(sim)
            f1._refill_once(sim, p)
            for index in range(store.count):
                object_id = int(store.object_id[index])
                if int(store.carrier_entity_id[index]) != 0:
                    custody.stage_release(store, object_id=object_id)
                x, y = f1._object_position(index, store.count)
                store.x[index] = np.float32(x)
                store.y[index] = np.float32(y)
            for index, entity_id in enumerate(responders):
                row = f1._row_for_id(sim, int(entity_id))
                if row is not None:
                    x, y = f1._object_position(index, store.count)
                    sim.entities.x[row] = np.float32(x)
                    sim.entities.y[row] = np.float32(y)
        elif phase == 1:
            f1._stage_far(sim)
            f1._refill_once(sim, p)
            for index, entity_id in enumerate(requesters):
                if index >= store.count:
                    continue
                x = float(store.x[index])
                y = float(store.y[index])
                carrier_id = int(store.carrier_entity_id[index])
                carrier_row = f1._row_for_id(sim, carrier_id) if carrier_id else None
                if carrier_row is not None:
                    sim.entities.x[carrier_row] = np.float32(x)
                    sim.entities.y[carrier_row] = np.float32(y)
                if not f1._contest_slot(int(seed), int(cycle), int(index), p):
                    continue
                row = f1._row_for_id(sim, int(entity_id))
                if row is not None:
                    sim.entities.x[row] = np.float32(x)
                    sim.entities.y[row] = np.float32(y)
            sim.environment.sync_object_custody(sim.entities)
        else:
            f1._stage_far(sim)
            f1._refill_once(sim, p)
            for index, _responder_id in enumerate(responders):
                if index >= store.count:
                    continue
                carrier_id = int(store.carrier_entity_id[index])
                carrier_row = f1._row_for_id(sim, carrier_id) if carrier_id else None
                if carrier_row is None:
                    continue
                sim.entities.x[carrier_row] = np.float32(float(store.x[index]))
                sim.entities.y[carrier_row] = np.float32(float(store.y[index]))
            sim.environment.sync_object_custody(sim.entities)

        return {
            'tick': tick,
            'cycle': int(cycle),
            'phase': int(phase),
            'driver_sidecar': self.snapshot(),
        }


def initialize_world(seed: int, output_root: Path) -> tuple[Simulation, PhaseDriver, f1.Parameters]:
    p = f1.Parameters()
    cfg = cfg_for(int(seed), p)
    sim = Simulation(cfg, output_root, backend=f1._backend_for_founders(p.founders))
    initial = np.flatnonzero(sim.entities.alive).astype(np.int32)
    sim.entities.genotype[initial, 0] = np.float32(1.0)
    sim.entities.information_store[initial] = np.float32(1.0)
    f1._neutralize_inherited_strategy_shortcut(sim, initial)
    f1._prime_learning_standing_variation(sim, initial, seed=int(seed), p=p)
    return sim, PhaseDriver(), p


def detect_newborn(
    sim: Simulation, *, before_ids: set[int], before_births: int
) -> tuple[int | None, int]:
    newborn_rows = [
        int(row)
        for row in np.flatnonzero(sim.entities.alive).tolist()
        if int(sim.entities.entity_id[row]) not in before_ids
    ]
    delta_births = int(sim.total_births) - int(before_births)
    if delta_births != len(newborn_rows):
        raise RuntimeError('birth/newborn accounting mismatch')
    if not newborn_rows:
        return None, delta_births
    row = min(newborn_rows, key=lambda item: int(sim.entities.entity_id[item]))
    return int(sim.entities.entity_id[row]), delta_births


def source_policy_energy(sim: Simulation, source_entity_id: int) -> float | None:
    intents = sim.last_intents
    decision = sim.last_policy_decision
    if intents is None or decision is None or decision.features is None:
        return None
    ids = np.asarray(intents.carrier_id, dtype=np.uint64)
    found = np.flatnonzero(ids == np.uint64(source_entity_id))
    if found.size > 1:
        raise RuntimeError('source duplicated in policy batch')
    if found.size == 0:
        return None
    index = int(found[0])
    features = np.asarray(decision.features, dtype=np.float64)
    return float(features[index, 1]) * float(sim.cfg.entities.max_energy)


def death_event_for_source(sim: Simulation, source_entity_id: int) -> dict[str, Any] | None:
    event = sim.last_death_events
    ids = np.asarray(event.entity_ids, dtype=np.uint64)
    found = np.flatnonzero(ids == np.uint64(source_entity_id))
    if found.size > 1:
        raise RuntimeError('source duplicated in death event')
    if found.size == 0:
        return None
    index = int(found[0])
    return {
        'entity_id': int(source_entity_id),
        'cause': int(np.asarray(event.cause_code, dtype=np.uint8)[index]),
        'final_energy': max(float(np.asarray(event.final_energy, dtype=np.float32)[index]), 0.0),
        'final_integrity': max(float(np.asarray(event.final_integrity, dtype=np.float32)[index]), 0.0),
    }


def fixture_store_to_capacity(sim: Simulation, source_entity_id: int) -> dict[str, Any]:
    row = row_for_source(sim, source_entity_id)
    if row is None:
        raise RuntimeError('fixture source absent')
    static = static_source(sim, row)
    cap0 = float(static['resource_conversion_capacity'][0])
    storage0 = float(static['resource_store_capacity'][0])
    if storage0 <= cap0 + TOL:
        raise RuntimeError('fixture source lacks conversion headroom')
    before = float(sim.entities.resource_store[row, 0])
    sim.entities.resource_store[row, 0] = np.float32(storage0)
    return {
        'source_entity_id': int(source_entity_id),
        'world_row': int(row),
        'before_store0': before,
        'fixture_store0': float(sim.entities.resource_store[row, 0]),
        'inherited_conversion_capacity0': cap0,
        'inherited_store_capacity0': storage0,
        'outcome_or_requirement_read': False,
        'natural_support_claim': False,
    }


def exposure_fact(sim: Simulation, source_entity_id: int) -> dict[str, Any]:
    row = row_for_source(sim, source_entity_id)
    if row is None:
        return {'source_alive': False, 'saturated': False}
    static = static_source(sim, row)
    store0 = float(sim.entities.resource_store[row, 0])
    cap0 = float(static['resource_conversion_capacity'][0])
    return {
        'source_alive': True,
        'world_row': int(row),
        'store0': store0,
        'inherited_conversion_capacity0': cap0,
        'margin': store0 - cap0,
        'saturated': bool(store0 > cap0 + TOL),
    }


def _source_row_snapshot(sim: Simulation, source_entity_id: int) -> dict[str, float] | None:
    row = row_for_source(sim, source_entity_id)
    if row is None:
        return None
    return {
        'row': float(row),
        'energy': float(sim.entities.energy[row]),
        'harvest': float(sim.entities.harvested_energy_total[row]),
        'share_in': float(sim.entities.shared_energy_received_total[row]),
    }


def run_branch_step(
    sim: Simulation, *, source_entity_id: int, treatment: bool
) -> dict[str, Any]:
    before = _source_row_snapshot(sim, source_entity_id)
    if before is None:
        Simulation.step(sim)
        return {
            'source_alive_at_step_start': False,
            'cut_exercised': False,
            'policy_visible_energy': None,
            'converted0': 0.0,
            'income': 0.0,
            'effective_outflow': 0.0,
            'death': None,
        }
    row = int(before['row'])
    _, metabolism, cut = v0720._run_one_step(
        sim,
        source_entity_id=int(source_entity_id),
        original_step=Simulation.step,
        treatment=bool(treatment),
    )
    policy = source_policy_energy(sim, source_entity_id)
    death = death_event_for_source(sim, source_entity_id)
    if death is not None:
        end_energy = float(death['final_energy'])
        after_harvest = float(sim.entities.harvested_energy_total[row])
        after_share = float(sim.entities.shared_energy_received_total[row])
    else:
        row_after = row_for_source(sim, source_entity_id)
        if row_after is None:
            raise RuntimeError('source disappeared without death event')
        if row_after != row:
            raise RuntimeError('source row changed within one step')
        end_energy = float(sim.entities.energy[row_after])
        after_harvest = float(sim.entities.harvested_energy_total[row_after])
        after_share = float(sim.entities.shared_energy_received_total[row_after])
    income = (after_harvest - before['harvest']) + (after_share - before['share_in'])
    effective_outflow = float(before['energy'] + income - end_energy)
    return {
        'source_alive_at_step_start': True,
        'cut_exercised': True,
        'policy_visible_energy': policy,
        'converted0': float(metabolism['source_converted'][0]),
        'income': float(income),
        'effective_outflow': effective_outflow,
        'death': death,
        'cut_audit': cut,
    }


def run_followup_arm(
    checkpoint: Path,
    *,
    output_root: Path,
    seed: int,
    source_entity_id: int,
    driver_sidecar: dict[str, Any],
    treatment: bool,
    followup: int = FOLLOWUP,
) -> dict[str, Any]:
    sim = Simulation.from_checkpoint(checkpoint, output_root, backend='cpu')
    driver = PhaseDriver.from_snapshot(driver_sidecar)
    records: list[dict[str, Any]] = []
    policy_values: list[float] = []
    converted0_total = 0.0
    income_total = 0.0
    outflow_total = 0.0
    death_relative: int | None = None
    death_cause: int | None = None
    try:
        for relative in range(1, int(followup) + 1):
            # The checkpoint is captured after helper staging for relative=1.
            if relative > 1:
                driver.stage(sim, seed=int(seed), p=f1.Parameters())
            record = run_branch_step(
                sim,
                source_entity_id=int(source_entity_id),
                treatment=bool(treatment),
            )
            record['relative_step'] = int(relative)
            record['world_tick_after_step'] = int(sim.tick)
            policy = record['policy_visible_energy']
            if policy is not None:
                policy_values.append(float(policy))
            converted0_total += float(record['converted0'])
            income_total += float(record['income'])
            outflow_total += float(record['effective_outflow'])
            if record['death'] is not None and death_relative is None:
                death_relative = int(relative)
                death_cause = int(record['death']['cause'])
            records.append(record)
        row = row_for_source(sim, int(source_entity_id))
        endpoint_alive = row is not None
        endpoint_energy = float(sim.entities.energy[row]) if row is not None else 0.0
        return {
            'treatment': bool(treatment),
            'followup_steps': int(followup),
            'final_tick': int(sim.tick),
            'source_alive_at_endpoint': bool(endpoint_alive),
            'endpoint_energy': endpoint_energy,
            'death_relative_step': death_relative,
            'death_cause': death_cause,
            'max_policy_visible_energy': max(policy_values) if policy_values else 0.0,
            'policy_requirement_crossing_any': any(
                value + TOL >= float(sim.cfg.entities.reproduction_threshold)
                for value in policy_values
            ),
            'policy_visible_tick_count': len(policy_values),
            'converted0_total': float(converted0_total),
            'tracked_positive_energy_income': float(income_total),
            'effective_total_outflow': float(outflow_total),
            'records': records,
            'driver_sidecar_final': driver.snapshot(),
        }
    finally:
        close_sim(sim)


def paired_followup(
    checkpoint: Path,
    *,
    root: Path,
    seed: int,
    source_entity_id: int,
    driver_sidecar: dict[str, Any],
) -> dict[str, Any]:
    control = run_followup_arm(
        checkpoint,
        output_root=root / 'C',
        seed=int(seed),
        source_entity_id=int(source_entity_id),
        driver_sidecar=driver_sidecar,
        treatment=False,
    )
    treatment = run_followup_arm(
        checkpoint,
        output_root=root / 'T',
        seed=int(seed),
        source_entity_id=int(source_entity_id),
        driver_sidecar=driver_sidecar,
        treatment=True,
    )
    return {
        'C': control,
        'T': treatment,
        'delta_max_policy_visible_energy': float(
            treatment['max_policy_visible_energy'] - control['max_policy_visible_energy']
        ),
        'delta_endpoint_energy': float(treatment['endpoint_energy'] - control['endpoint_energy']),
        'delta_converted0_total': float(
            treatment['converted0_total'] - control['converted0_total']
        ),
        'delta_effective_total_outflow': float(
            treatment['effective_total_outflow'] - control['effective_total_outflow']
        ),
    }


def atomic_write_seed(root: Path, seed: int, payload: dict[str, Any]) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    final = root / f'seed_{int(seed)}'
    partial = root / f'_partial_seed_{int(seed)}'
    if final.exists() or partial.exists():
        raise FileExistsError('seed output exists; no rerun/resume')
    partial.mkdir()
    try:
        (partial / 'result.json').write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + '\n', encoding='utf-8'
        )
        os.replace(partial, final)
    except Exception:
        # Fail closed: a partial directory is evidence that the attempt occurred.
        raise
    return final
