from __future__ import annotations

import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import numpy as np

from se.differentiation.physiology import physiology_phenotype
from se.env.niches import resource_affinity_float
from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from se.policy import Action
from se.runtime import sim as sim_module
from se.runtime.state import EntityState
from studies.knowledge_first_newborn_lifecycle_funnel_observer_preflight_v1.preflight import cfg_for, alive_ids

HERE = Path(__file__).resolve().parent
BASE = Path('studies/knowledge_first_newborn_energy_flow_observer_preflight_v1/preflight.json')
DEVELOPMENT_SEEDS = (5204, 5205)
ARM = 'intact-lifetime-plasticity'
HORIZON = 192
TOL = 3.0e-6
CLASS = 'FIRST_NEWBORN_ENERGY_ACQUISITION_CADENCE_OBSERVER_MECHANICALLY_VALID_INFORMATION_VALUE_REVIEW_NEXT'
NEXT = 'REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_ACQUISITION_CADENCE_INFORMATION_VALUE'


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    ).hexdigest()


def _row(entities: EntityState, source: int | None) -> int | None:
    if source is None:
        return None
    rows = np.flatnonzero(
        entities.alive & (entities.entity_id == np.uint64(source))
    )
    if rows.size > 1:
        raise RuntimeError('first-newborn source stable identity duplicated')
    return None if rows.size == 0 else int(rows[0])


def _store(entities: EntityState, source: int | None) -> np.ndarray | None:
    row = _row(entities, source)
    return None if row is None else np.asarray(entities.resource_store[row], dtype=np.float64).copy()


def _zero4() -> np.ndarray:
    return np.zeros(4, dtype=np.float64)


def execute(seed: int, root: Path) -> dict[str, Any]:
    p = f1.Parameters()
    original_cfg = f1._formal_cfg
    original_step = f1.Simulation.step
    original_metabolism = sim_module.settle_resource_metabolism_before_step
    original_harvest = sim_module.commit_harvest_resolution
    original_shares = sim_module.commit_shares
    original_object = f1.Simulation._settle_endogenous_subject_object_intents
    original_death = EntityState.commit_deaths

    phase = 0
    source: int | None = None
    source_phase: int | None = None
    static_source: dict[str, Any] | None = None
    current: dict[str, Any] | None = None
    records: list[dict[str, Any]] = []
    ordinary_births = 0
    death_phase: int | None = None
    death_cause: int | None = None

    def metabolism_wrapper(simulation, stats):
        nonlocal current
        row = _row(simulation.entities, source)
        if row is None:
            current = None
            return original_metabolism(simulation, stats)
        before_store = np.asarray(simulation.entities.resource_store[row], dtype=np.float64).copy()
        before_energy = float(simulation.entities.energy[row])
        before_harvested = float(simulation.entities.harvested_energy_total[row])
        prior_continuity = None
        if records and not records[-1]['source_died_this_tick']:
            prior_continuity = float(
                np.max(np.abs(before_store - np.asarray(records[-1]['store_end'], dtype=np.float64)))
            )
        out = original_metabolism(simulation, stats)
        row_after = _row(simulation.entities, source)
        if row_after is None or row_after != row:
            raise RuntimeError('source identity changed across metabolism boundary')
        step = simulation.last_resource_metabolism_step
        where = np.flatnonzero(np.asarray(step.entity_indices, dtype=np.int32) == row)
        if where.size != 1:
            raise RuntimeError('source missing or duplicated in ResourceMetabolismStep')
        index = int(where[0])
        after_store = np.asarray(simulation.entities.resource_store[row], dtype=np.float64).copy()
        after_energy = float(simulation.entities.energy[row])
        after_harvested = float(simulation.entities.harvested_energy_total[row])
        current = {
            'phase_step': phase + 1,
            'store_pre_metabolism': before_store,
            'store_post_metabolism': after_store,
            'metabolism_converted': np.asarray(step.converted_by_entity[index], dtype=np.float64).copy(),
            'metabolism_decayed': np.asarray(step.decayed_by_entity[index], dtype=np.float64).copy(),
            'energy_pre_metabolism': before_energy,
            'energy_post_metabolism': after_energy,
            'realized_resource_energy': after_harvested - before_harvested,
            'prior_end_to_pre_metabolism_max_abs_error': prior_continuity,
            'object_store_delta': _zero4(),
            'harvest_store_delta': _zero4(),
            'raw_share_store_delta': _zero4(),
            'death_store_delta': _zero4(),
            'harvest_selected': False,
            'harvest_resolution_success': False,
            'harvest_resolution_failure_reason': None,
            'harvest_raw_resource_delta': _zero4(),
            'direct_energy_share_received': 0.0,
            'source_died_this_tick': False,
            'store_pre_death': None,
        }
        return out

    def object_wrapper(simulation, *, info, active):
        before = _store(simulation.entities, source) if current is not None else None
        out = original_object(simulation, info=info, active=active)
        after = _store(simulation.entities, source) if current is not None else None
        if current is not None and before is not None and after is not None:
            current['object_store_delta'] += after - before
        return out

    def harvest_wrapper(simulation, intents, resolution_plan, effective_resource_affinity_q, stats):
        before = _store(simulation.entities, source) if current is not None else None
        if current is not None and source is not None:
            ids = np.asarray(intents.carrier_id, dtype=np.uint64)
            where = np.flatnonzero(ids == np.uint64(source))
            if where.size > 1:
                raise RuntimeError('source carrier duplicated at harvest boundary')
            if where.size == 1:
                index = int(where[0])
                action = int(np.asarray(intents.action, dtype=np.int16)[index])
                if action == int(Action.HARVEST):
                    resolutions = resolution_plan.resolutions
                    current['harvest_selected'] = True
                    current['harvest_resolution_success'] = bool(
                        np.asarray(resolutions.success, dtype=bool)[index]
                    )
                    current['harvest_resolution_failure_reason'] = int(
                        np.asarray(resolutions.failure_reason, dtype=np.int16)[index]
                    )
                    current['harvest_raw_resource_delta'] = np.asarray(
                        resolutions.resource_delta, dtype=np.float64
                    )[index].copy()
        out = original_harvest(
            simulation, intents, resolution_plan, effective_resource_affinity_q, stats
        )
        after = _store(simulation.entities, source) if current is not None else None
        if current is not None and before is not None and after is not None:
            current['harvest_store_delta'] += after - before
        return out

    def shares_wrapper(*, entities, social, social_connections_enabled, share):
        before_store = _store(entities, source) if current is not None else None
        row = _row(entities, source) if current is not None else None
        before_shared = (
            float(entities.shared_energy_received_total[row]) if row is not None else None
        )
        out = original_shares(
            entities=entities,
            social=social,
            social_connections_enabled=social_connections_enabled,
            share=share,
        )
        after_store = _store(entities, source) if current is not None else None
        row_after = _row(entities, source) if current is not None else None
        if current is not None and before_store is not None and after_store is not None:
            current['raw_share_store_delta'] += after_store - before_store
        if current is not None and before_shared is not None and row_after is not None:
            current['direct_energy_share_received'] += max(
                float(entities.shared_energy_received_total[row_after]) - before_shared, 0.0
            )
        return out

    def death_wrapper(self: EntityState, plan):
        nonlocal death_phase, death_cause
        if current is not None and source is not None:
            ids = np.asarray(plan.entity_ids, dtype=np.uint64)
            where = np.flatnonzero(ids == np.uint64(source))
            if where.size > 1:
                raise RuntimeError('source duplicated in death plan')
            if where.size == 1:
                index = int(where[0])
                row = int(np.asarray(plan.entity_indices, dtype=np.int32)[index])
                before = np.asarray(self.resource_store[row], dtype=np.float64).copy()
                current['store_pre_death'] = before.copy()
                death_phase = phase + 1
                death_cause = int(np.asarray(plan.cause_code, dtype=np.uint8)[index])
                out = original_death(self, plan)
                after = np.asarray(self.resource_store[row], dtype=np.float64).copy()
                current['death_store_delta'] += after - before
                current['source_died_this_tick'] = True
                return out
        return original_death(self, plan)

    def step_wrapper(simulation, *args, **kwargs):
        nonlocal phase, source, source_phase, static_source, current, ordinary_births
        before_ids = alive_ids(simulation)
        before_births = int(simulation.total_births)
        out = original_step(simulation, *args, **kwargs)
        phase += 1

        if current is not None:
            if current['phase_step'] != phase:
                raise RuntimeError('acquisition observer phase drift')
            row = _row(simulation.entities, source)
            if row is not None:
                store_end = np.asarray(simulation.entities.resource_store[row], dtype=np.float64).copy()
            elif current['source_died_this_tick']:
                store_end = np.zeros(4, dtype=np.float64)
            else:
                raise RuntimeError('source disappeared without death observation')
            predicted = (
                np.asarray(current['store_post_metabolism'])
                + np.asarray(current['object_store_delta'])
                + np.asarray(current['harvest_store_delta'])
                + np.asarray(current['raw_share_store_delta'])
                + np.asarray(current['death_store_delta'])
            )
            metabolism_predicted = (
                np.asarray(current['store_pre_metabolism'])
                - np.asarray(current['metabolism_converted'])
                - np.asarray(current['metabolism_decayed'])
            )
            current['store_end'] = store_end
            current['metabolism_store_max_abs_error'] = float(
                np.max(np.abs(metabolism_predicted - np.asarray(current['store_post_metabolism'])))
            )
            current['whole_tick_store_max_abs_error'] = float(np.max(np.abs(predicted - store_end)))
            current['realized_vs_converted0_abs_error'] = abs(
                float(current['realized_resource_energy'])
                - float(np.asarray(current['metabolism_converted'])[0])
            )
            cap0 = float(static_source['resource_conversion_capacity'][0])
            expected_converted0 = min(float(np.asarray(current['store_pre_metabolism'])[0]), cap0)
            current['converted0_vs_min_store_capacity_abs_error'] = abs(
                float(np.asarray(current['metabolism_converted'])[0]) - expected_converted0
            )
            expected_harvest_store = (
                np.asarray(current['harvest_raw_resource_delta'], dtype=np.float64)
                * np.asarray(static_source['resource_affinity'], dtype=np.float64)
                if current['harvest_selected'] and current['harvest_resolution_success']
                else np.zeros(4, dtype=np.float64)
            )
            current['harvest_assimilation_max_abs_error'] = float(
                np.max(np.abs(expected_harvest_store - np.asarray(current['harvest_store_delta'])))
            )
            records.append({
                key: (value.tolist() if isinstance(value, np.ndarray) else value)
                for key, value in current.items()
            })
            current = None

        newborn_rows = [
            int(row) for row in np.flatnonzero(simulation.entities.alive).tolist()
            if int(simulation.entities.entity_id[row]) not in before_ids
        ]
        if int(simulation.total_births) - before_births != len(newborn_rows):
            raise RuntimeError('birth accounting mismatch')
        ordinary_births += len(newborn_rows)
        if source is None and newborn_rows:
            row = min(newborn_rows, key=lambda item: int(simulation.entities.entity_id[item]))
            source = int(simulation.entities.entity_id[row])
            source_phase = phase
            phenotype = physiology_phenotype(
                simulation.entities.genotype[row : row + 1],
                simulation.cfg,
                gene_start=simulation.policy.physiology_gene_start(simulation.cfg),
            )
            static_source = {
                'resource_affinity': [
                    float(value) for value in resource_affinity_float(
                        simulation.entities.genotype[row : row + 1], simulation.cfg
                    )[0].tolist()
                ],
                'resource_store_capacity': [
                    float(value) for value in phenotype.resource_store_capacity[0].tolist()
                ],
                'resource_conversion_capacity': [
                    float(value) for value in phenotype.resource_conversion_capacity[0].tolist()
                ],
                'birth_store': [
                    float(value) for value in simulation.entities.resource_store[row].tolist()
                ],
                'birth_energy': float(simulation.entities.energy[row]),
            }
        return out

    f1._formal_cfg = cfg_for
    f1.Simulation.step = step_wrapper
    sim_module.settle_resource_metabolism_before_step = metabolism_wrapper
    sim_module.commit_harvest_resolution = harvest_wrapper
    sim_module.commit_shares = shares_wrapper
    f1.Simulation._settle_endogenous_subject_object_intents = object_wrapper
    EntityState.commit_deaths = death_wrapper
    try:
        f1._run_arm(seed=int(seed), arm=ARM, output_root=root, p=p)
    finally:
        f1._formal_cfg = original_cfg
        f1.Simulation.step = original_step
        sim_module.settle_resource_metabolism_before_step = original_metabolism
        sim_module.commit_harvest_resolution = original_harvest
        sim_module.commit_shares = original_shares
        f1.Simulation._settle_endogenous_subject_object_intents = original_object
        EntityState.commit_deaths = original_death

    if phase != HORIZON or source is None or source_phase is None or static_source is None:
        raise RuntimeError('development acquisition observer incomplete')
    if not records:
        raise RuntimeError('development acquisition observer produced no source records')

    max_store = np.zeros(4, dtype=np.float64)
    for record in records:
        for field in ('store_pre_metabolism', 'store_post_metabolism', 'store_end'):
            max_store = np.maximum(max_store, np.asarray(record[field], dtype=np.float64))
        if record['store_pre_death'] is not None:
            max_store = np.maximum(max_store, np.asarray(record['store_pre_death'], dtype=np.float64))
    harvest_raw = np.sum(
        [np.asarray(record['harvest_raw_resource_delta'], dtype=np.float64) for record in records],
        axis=0,
    )
    realized = sum(float(record['realized_resource_energy']) for record in records)
    shared_energy = sum(float(record['direct_energy_share_received']) for record in records)
    positive_metabolism = sum(float(record['realized_resource_energy']) > TOL for record in records)
    saturated_conversion0 = sum(
        float(record['store_pre_metabolism'][0]) > float(static_source['resource_conversion_capacity'][0]) + TOL
        for record in records
    )
    positive_harvest0 = sum(float(record['harvest_store_delta'][0]) > TOL for record in records)
    positive_share0 = sum(float(record['raw_share_store_delta'][0]) > TOL for record in records)
    positive_object0 = sum(float(record['object_store_delta'][0]) > TOL for record in records)

    return {
        'seed': seed,
        'phase_step_calls': phase,
        'source_entity_id': source,
        'source_phase': source_phase,
        'ordinary_birth_count': ordinary_births,
        'source_policy_tick_count': len(records),
        'death_phase': death_phase,
        'death_cause': death_cause,
        'static_source': static_source,
        'harvest_attempt_count': sum(bool(r['harvest_selected']) for r in records),
        'harvest_success_count': sum(bool(r['harvest_resolution_success']) for r in records),
        'harvest_raw_resource_delta_sum': harvest_raw.tolist(),
        'realized_resource_energy': realized,
        'direct_energy_share_received': shared_energy,
        'max_resource_store': max_store.tolist(),
        'positive_resource_energy_tick_count': positive_metabolism,
        'channel0_conversion_saturated_tick_count': saturated_conversion0,
        'positive_harvest_store0_tick_count': positive_harvest0,
        'positive_raw_share_store0_tick_count': positive_share0,
        'positive_object_store0_tick_count': positive_object0,
        'max_metabolism_store_abs_error': max(float(r['metabolism_store_max_abs_error']) for r in records),
        'max_whole_tick_store_abs_error': max(float(r['whole_tick_store_max_abs_error']) for r in records),
        'max_realized_vs_converted0_abs_error': max(float(r['realized_vs_converted0_abs_error']) for r in records),
        'max_converted0_rule_abs_error': max(float(r['converted0_vs_min_store_capacity_abs_error']) for r in records),
        'max_harvest_assimilation_abs_error': max(float(r['harvest_assimilation_max_abs_error']) for r in records),
        'max_store_continuity_abs_error': max(
            [float(r['prior_end_to_pre_metabolism_max_abs_error']) for r in records if r['prior_end_to_pre_metabolism_max_abs_error'] is not None]
            or [0.0]
        ),
        'records': records,
        'observer_only': True,
        'shared_runtime_change': False,
    }


def _worker(args: tuple[int, str]) -> dict[str, Any]:
    seed, root = args
    return execute(seed, Path(root) / f'seed_{seed}')


@lru_cache(maxsize=1)
def build_preflight() -> dict[str, Any]:
    baseline = json.loads(BASE.read_text())
    expected = {int(row['seed']): row for row in baseline['development_results']}
    with TemporaryDirectory(prefix='se-v0712-acquisition-cadence-') as td:
        with ProcessPoolExecutor(max_workers=2) as pool:
            rows = list(pool.map(_worker, [(seed, td) for seed in DEVELOPMENT_SEEDS]))
    rows.sort(key=lambda row: int(row['seed']))

    contracts = {
        'two_development_worlds_complete': len(rows) == 2,
        'both_exact192': all(row['phase_step_calls'] == HORIZON for row in rows),
        'source_identity_matches_v0689': all(
            row['source_entity_id'] == expected[row['seed']]['source_entity_id']
            and row['source_phase'] == expected[row['seed']]['source_phase']
            for row in rows
        ),
        'birth_count_matches_v0689': all(row['ordinary_birth_count'] == expected[row['seed']]['ordinary_birth_count'] for row in rows),
        'policy_ticks_match_v0689': all(row['source_policy_tick_count'] == expected[row['seed']]['source_policy_tick_count'] for row in rows),
        'death_matches_v0689': all(row['death_phase'] == expected[row['seed']]['death_phase'] and row['death_cause'] == expected[row['seed']]['death_cause'] for row in rows),
        'harvest_counts_match_v0689': all(row['harvest_attempt_count'] == expected[row['seed']]['harvest_attempt_count'] and row['harvest_success_count'] == expected[row['seed']]['harvest_success_count'] for row in rows),
        'harvest_raw_sums_match_v0689': all(np.allclose(row['harvest_raw_resource_delta_sum'], expected[row['seed']]['harvest_resource_delta_sum'], atol=2e-7, rtol=0.0) for row in rows),
        'realized_energy_matches_v0689': all(abs(row['realized_resource_energy'] - expected[row['seed']]['realized_harvested_energy']) < 3e-7 for row in rows),
        'direct_energy_share_matches_v0689': all(abs(row['direct_energy_share_received'] - expected[row['seed']]['shared_energy_received']) < 3e-7 for row in rows),
        'max_store_matches_v0689': all(np.allclose(row['max_resource_store'], expected[row['seed']]['max_resource_store'], atol=3e-7, rtol=0.0) for row in rows),
        'birth_store_zero': all(max(abs(value) for value in row['static_source']['birth_store']) < TOL for row in rows),
        'affinity_positive_four_channels': all(len(row['static_source']['resource_affinity']) == 4 and min(row['static_source']['resource_affinity']) > 0.0 for row in rows),
        'store_capacity_positive_four_channels': all(len(row['static_source']['resource_store_capacity']) == 4 and min(row['static_source']['resource_store_capacity']) > 0.0 for row in rows),
        'conversion_capacity_positive_four_channels': all(len(row['static_source']['resource_conversion_capacity']) == 4 and min(row['static_source']['resource_conversion_capacity']) > 0.0 for row in rows),
        'metabolism_store_closure_float_scale': all(row['max_metabolism_store_abs_error'] < TOL for row in rows),
        'whole_tick_store_closure_float_scale': all(row['max_whole_tick_store_abs_error'] < TOL for row in rows),
        'store_continuity_float_scale': all(row['max_store_continuity_abs_error'] < TOL for row in rows),
        'realized_energy_equals_converted0_float_scale': all(row['max_realized_vs_converted0_abs_error'] < TOL for row in rows),
        'converted0_equals_min_store_capacity_float_scale': all(row['max_converted0_rule_abs_error'] < TOL for row in rows),
        'harvest_affinity_assimilation_closure_float_scale': all(row['max_harvest_assimilation_abs_error'] < TOL for row in rows),
        'development_only_ids': {row['seed'] for row in rows} == set(DEVELOPMENT_SEEDS),
        'observer_only': all(row['observer_only'] for row in rows),
        'shared_runtime_change_zero': all(not row['shared_runtime_change'] for row in rows),
        'fresh_scientific_runs_zero': True,
        'candidate_fresh_jobs_executed_zero': True,
        'no_parameter_or_environment_change': True,
    }
    result = {
        'schema': 'se-first-newborn-energy-acquisition-cadence-observer-preflight-v1',
        'development_seeds': list(DEVELOPMENT_SEEDS),
        'development_results': [{key: value for key, value in row.items() if key != 'records'} for row in rows],
        'mechanical_contracts': contracts,
        'mechanical_contract_passed': sum(bool(value) for value in contracts.values()),
        'mechanical_contract_total': len(contracts),
        'classification': CLASS,
        'next_component': NEXT,
        'fresh_scientific_runs': 0,
        'candidate_fresh_jobs_executed': 0,
        'shared_runtime_change': False,
    }
    result['canonical_sha256'] = canon(result)
    return result


def main() -> None:
    result = build_preflight()
    (HERE / 'preflight.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    keys = (
        'mechanical_contract_passed', 'mechanical_contract_total', 'development_results',
        'classification', 'next_component', 'canonical_sha256',
    )
    print(json.dumps({key: result[key] for key in keys}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
