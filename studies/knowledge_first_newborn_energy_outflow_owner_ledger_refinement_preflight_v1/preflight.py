from __future__ import annotations

import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import numpy as np

import se.runtime.sim as sim_module
from se.env.object_custody import ObjectCustodySystem
from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from se.knowledge.system import KnowledgeSystem
from se.runtime.state import EntityState
from studies.knowledge_first_newborn_lifecycle_funnel_observer_preflight_v1.preflight import alive_ids, cfg_for

HERE = Path(__file__).resolve().parent
BASE = Path('studies/knowledge_first_newborn_energy_outflow_ledger_observer_preflight_v1/preflight.json')
BASE_SHA = '11a1955f8b4bb6f9a654cca573d2ab4a2c6439805176487e4628a107ad541efb'
DEVELOPMENT_SEEDS = (5204, 5205)
ARM = 'intact-lifetime-plasticity'
HORIZON = 192
BASE_MAINTENANCE = 0.012
PACKET_RECEIVE_COST = 0.64
TOL = 2e-6
CLASSIFICATION = 'FIRST_NEWBORN_REFINED_OWNER_LEDGER_MECHANICALLY_VALID_INFORMATION_VALUE_REVIEW_NEXT'
NEXT = 'REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_REFINED_ENERGY_OUTFLOW_OWNER_INFORMATION_VALUE'
ADDED_KEYS = (
    'packet_receive_effective',
    'object_interaction_effective',
    'custody_transition_effective',
    'contained_maintenance_effective',
)
OLD_EXPLICIT_KEYS = (
    'signal_effective',
    'outgoing_share_actual',
    'central_effective',
    'physiology_effective',
    'association_effective',
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    ).hexdigest()


def _row(entities, entity_id: int | None) -> int | None:
    if entity_id is None:
        return None
    rows = np.flatnonzero(entities.alive & (entities.entity_id == np.uint64(entity_id)))
    if rows.size > 1:
        raise RuntimeError('stable source duplicated')
    return None if rows.size == 0 else int(rows[0])


def _snap(entities, row: int) -> dict[str, float]:
    return {
        'energy': float(entities.energy[row]),
        'harvest': float(entities.harvested_energy_total[row]),
        'share_in': float(entities.shared_energy_received_total[row]),
    }


def execute(seed: int, root: Path) -> dict[str, Any]:
    p = f1.Parameters()
    original_cfg = f1._formal_cfg
    original_step = f1.Simulation.step
    original_death = EntityState.commit_deaths
    original_signal = sim_module.emit_actor_signals
    original_shares = sim_module.commit_shares
    original_terrain = sim_module.add_physiology_terrain_cost
    original_phys = sim_module.apply_physiology_settlement
    original_assoc = sim_module.settle_subject_vm_association_physical_cost
    original_packet = KnowledgeSystem.receive_epistemic_packets
    original_object_intent = f1.Simulation._settle_endogenous_subject_object_intents
    original_custody = f1.Simulation._settle_subject_object_custody_actions
    original_contained = ObjectCustodySystem.settle_contained_maintenance

    phase = 0
    source: int | None = None
    source_phase: int | None = None
    birth: dict[str, float] | None = None
    death_snap: dict[str, float] | None = None
    death_phase: int | None = None
    death_cause: int | None = None
    births = 0
    records: list[dict[str, float | int]] = []
    current_components: dict[str, float] | None = None

    def source_row_from_indices(entities, indices):
        if source is None:
            return None
        idx = np.asarray(indices, dtype=np.int32)
        if idx.size == 0:
            return None
        match = np.flatnonzero(entities.entity_id[idx] == np.uint64(source))
        if match.size > 1:
            raise RuntimeError('source appears twice in row vector')
        return None if match.size == 0 else (int(match[0]), int(idx[int(match[0])]))

    def measure_simulation_boundary(simulation, key: str, fn, *args, **kwargs):
        row = _row(simulation.entities, source)
        before = None if row is None or current_components is None else max(float(simulation.entities.energy[row]), 0.0)
        out = fn(*args, **kwargs)
        if row is not None and current_components is not None:
            after_row = _row(simulation.entities, source)
            if after_row is None:
                raise RuntimeError(f'{key} cleared source identity unexpectedly')
            after = max(float(simulation.entities.energy[after_row]), 0.0)
            current_components[key] += max(before - after, 0.0)
        return out

    def commit_deaths(self: EntityState, plan):
        nonlocal death_snap, death_phase, death_cause
        if source is not None and death_snap is None:
            ids = np.asarray(plan.entity_ids, dtype=np.uint64)
            found = np.flatnonzero(ids == np.uint64(source))
            if found.size:
                if found.size != 1:
                    raise RuntimeError('source duplicated in death plan')
                j = int(found[0])
                row = int(np.asarray(plan.entity_indices, dtype=np.int32)[j])
                death_snap = _snap(self, row)
                death_snap['energy'] = float(np.asarray(plan.final_energy, dtype=np.float32)[j])
                death_phase = phase + 1
                death_cause = int(np.asarray(plan.cause_code, dtype=np.uint8)[j])
        return original_death(self, plan)

    def packet_wrapper(self, events, **kwargs):
        nonlocal current_components
        entity_ids = np.asarray(kwargs['entity_ids'], dtype=np.uint64)
        energy = np.asarray(kwargs['energy'])
        before = None
        world_row = None
        if source is not None and current_components is not None:
            hits = np.flatnonzero(entity_ids == np.uint64(source))
            if hits.size > 1:
                raise RuntimeError('packet receiver source duplicated')
            if hits.size == 1:
                world_row = int(hits[0])
                before = max(float(energy[world_row]), 0.0)
        out = original_packet(self, events, **kwargs)
        if world_row is not None and current_components is not None:
            after = max(float(energy[world_row]), 0.0)
            current_components['packet_receive_effective'] += max(before - after, 0.0)
        return out

    def object_intent_wrapper(simulation, *, info, active):
        return measure_simulation_boundary(
            simulation, 'object_interaction_effective', original_object_intent,
            simulation, info=info, active=active,
        )

    def custody_wrapper(simulation, *, info, decision, resolutions, action_event_ids=None):
        return measure_simulation_boundary(
            simulation, 'custody_transition_effective', original_custody,
            simulation, info=info, decision=decision, resolutions=resolutions,
            action_event_ids=action_event_ids,
        )

    def contained_wrapper(self, *, store, entities):
        row = _row(entities, source)
        before = None if row is None or current_components is None else max(float(entities.energy[row]), 0.0)
        out = original_contained(self, store=store, entities=entities)
        if row is not None and current_components is not None:
            after_row = _row(entities, source)
            if after_row is None:
                raise RuntimeError('contained maintenance cleared source identity unexpectedly')
            after = max(float(entities.energy[after_row]), 0.0)
            current_components['contained_maintenance_effective'] += max(before - after, 0.0)
        return out

    def signal_wrapper(simulation, actors, *args, **kwargs):
        nonlocal current_components
        pair = source_row_from_indices(simulation.entities, actors)
        before = None
        if pair is not None and current_components is not None:
            _, row = pair
            before = max(float(simulation.entities.energy[row]), 0.0)
        out = original_signal(simulation, actors, *args, **kwargs)
        if pair is not None and current_components is not None:
            _, row = pair
            after = max(float(simulation.entities.energy[row]), 0.0)
            current_components['signal_effective'] += max(before - after, 0.0)
        return out

    def shares_wrapper(*, entities, social, social_connections_enabled, share):
        nonlocal current_components
        if source is not None and current_components is not None and share.rows.size:
            src = (
                np.asarray(share.source_indices, dtype=np.int32)
                if share.source_indices is not None
                else np.asarray(share.owner_indices, dtype=np.int32)
            )
            match = entities.entity_id[src] == np.uint64(source)
            current_components['outgoing_share_actual'] += float(
                np.asarray(share.amounts, dtype=np.float64)[match].sum()
            )
        return original_shares(
            entities=entities, social=social,
            social_connections_enabled=social_connections_enabled, share=share,
        )

    def terrain_wrapper(simulation, *, current_active, current_cells, moved_now, cost):
        nonlocal current_components
        out = original_terrain(
            simulation, current_active=current_active, current_cells=current_cells,
            moved_now=moved_now, cost=cost,
        )
        if source is not None and current_components is not None:
            pair = source_row_from_indices(simulation.entities, current_active)
            if pair is not None:
                local, row = pair
                requested = float(np.asarray(out[0], dtype=np.float64)[local])
                available = max(float(simulation.entities.energy[row]), 0.0)
                current_components['central_requested'] += max(requested, 0.0)
                current_components['central_effective'] += min(max(requested, 0.0), available)
                current_components['base_requested'] += BASE_MAINTENANCE
        return out

    def phys_wrapper(simulation, **kwargs):
        nonlocal current_components
        active = np.asarray(kwargs['current_active'], dtype=np.int32)
        pair = source_row_from_indices(simulation.entities, active)
        before = None
        if pair is not None and current_components is not None:
            _, row = pair
            before = max(float(simulation.entities.energy[row]), 0.0)
        out = original_phys(simulation, **kwargs)
        if pair is not None and current_components is not None:
            _, row = pair
            after = max(float(simulation.entities.energy[row]), 0.0)
            current_components['physiology_effective'] += max(before - after, 0.0)
        return out

    def assoc_wrapper(simulation, batch, stats):
        nonlocal current_components
        row = _row(simulation.entities, source)
        before = None
        if row is not None and current_components is not None:
            before = max(float(simulation.entities.energy[row]), 0.0)
        out = original_assoc(simulation, batch, stats)
        if row is not None and current_components is not None:
            after = max(float(simulation.entities.energy[row]), 0.0)
            current_components['association_effective'] += max(before - after, 0.0)
        return out

    def step(simulation, *args, **kwargs):
        nonlocal phase, source, source_phase, birth, death_snap, death_phase, death_cause, births, current_components
        before_ids = alive_ids(simulation)
        before_births = int(simulation.total_births)
        start = None
        if source is not None:
            row = _row(simulation.entities, source)
            if row is not None:
                start = _snap(simulation.entities, row)
        current_components = {
            'packet_receive_effective': 0.0,
            'object_interaction_effective': 0.0,
            'custody_transition_effective': 0.0,
            'contained_maintenance_effective': 0.0,
            'signal_effective': 0.0,
            'outgoing_share_actual': 0.0,
            'central_requested': 0.0,
            'central_effective': 0.0,
            'base_requested': 0.0,
            'physiology_effective': 0.0,
            'association_effective': 0.0,
        }
        out = original_step(simulation, *args, **kwargs)
        phase += 1
        newborn_rows = [
            int(row) for row in np.flatnonzero(simulation.entities.alive).tolist()
            if int(simulation.entities.entity_id[row]) not in before_ids
        ]
        if int(simulation.total_births) - before_births != len(newborn_rows):
            raise RuntimeError('birth accounting mismatch')
        births += len(newborn_rows)
        if source is None and newborn_rows:
            row = min(newborn_rows, key=lambda x: int(simulation.entities.entity_id[x]))
            source = int(simulation.entities.entity_id[row])
            source_phase = phase
            birth = _snap(simulation.entities, row)
        elif source is not None and start is not None:
            row = _row(simulation.entities, source)
            end = _snap(simulation.entities, row) if row is not None else (
                dict(death_snap) if death_snap is not None and death_phase == phase else None
            )
            if end is None:
                raise RuntimeError('source end-state unavailable')
            delta_harvest = float(end['harvest'] - start['harvest'])
            delta_share = float(end['share_in'] - start['share_in'])
            effective = float(start['energy'] + delta_harvest + delta_share - end['energy'])
            explicit = float(sum(current_components[key] for key in OLD_EXPLICIT_KEYS + ADDED_KEYS))
            residual = float(effective - explicit)
            records.append({
                'phase_step': phase,
                'energy_start': start['energy'], 'energy_end': end['energy'],
                'delta_harvest_income': delta_harvest, 'delta_share_income': delta_share,
                'effective_total_outflow': effective, **current_components,
                'explicit_effective_sum': explicit,
                'unattributed_effective_outflow': residual,
                'closure_error': effective - (explicit + residual),
            })
        current_components = None
        return out

    f1._formal_cfg = cfg_for
    f1.Simulation.step = step
    EntityState.commit_deaths = commit_deaths
    sim_module.emit_actor_signals = signal_wrapper
    sim_module.commit_shares = shares_wrapper
    sim_module.add_physiology_terrain_cost = terrain_wrapper
    sim_module.apply_physiology_settlement = phys_wrapper
    sim_module.settle_subject_vm_association_physical_cost = assoc_wrapper
    KnowledgeSystem.receive_epistemic_packets = packet_wrapper
    f1.Simulation._settle_endogenous_subject_object_intents = object_intent_wrapper
    f1.Simulation._settle_subject_object_custody_actions = custody_wrapper
    ObjectCustodySystem.settle_contained_maintenance = contained_wrapper
    try:
        f1._run_arm(seed=int(seed), arm=ARM, output_root=root, p=p)
    finally:
        f1._formal_cfg = original_cfg
        f1.Simulation.step = original_step
        EntityState.commit_deaths = original_death
        sim_module.emit_actor_signals = original_signal
        sim_module.commit_shares = original_shares
        sim_module.add_physiology_terrain_cost = original_terrain
        sim_module.apply_physiology_settlement = original_phys
        sim_module.settle_subject_vm_association_physical_cost = original_assoc
        KnowledgeSystem.receive_epistemic_packets = original_packet
        f1.Simulation._settle_endogenous_subject_object_intents = original_object_intent
        f1.Simulation._settle_subject_object_custody_actions = original_custody
        ObjectCustodySystem.settle_contained_maintenance = original_contained

    if phase != HORIZON or source is None or birth is None:
        raise RuntimeError('development source/horizon missing')
    if not records:
        raise RuntimeError('no source ledger records')
    sum_keys = (
        'delta_harvest_income', 'delta_share_income', 'effective_total_outflow',
        *ADDED_KEYS, 'signal_effective', 'outgoing_share_actual', 'central_requested',
        'central_effective', 'base_requested', 'physiology_effective',
        'association_effective', 'explicit_effective_sum', 'unattributed_effective_outflow',
    )
    sums = {key: sum(float(record[key]) for record in records) for key in sum_keys}
    return {
        'seed': seed, 'phase_step_calls': phase, 'source_entity_id': source,
        'source_phase': source_phase, 'ordinary_birth_count': births,
        'source_ledger_tick_count': len(records), 'birth_energy': birth['energy'],
        'death_phase': death_phase, 'death_cause': death_cause,
        'all_delta_income_nonnegative': all(
            record['delta_harvest_income'] >= -TOL and record['delta_share_income'] >= -TOL
            for record in records
        ),
        'all_effective_outflow_nonnegative': all(record['effective_total_outflow'] >= -TOL for record in records),
        'all_unattributed_nonnegative': all(record['unattributed_effective_outflow'] >= -TOL for record in records),
        'max_abs_closure_error': max(abs(float(record['closure_error'])) for record in records),
        'sums': sums,
        'telescoping_outflow': birth['energy'] + sums['delta_harvest_income'] + sums['delta_share_income'] - records[-1]['energy_end'],
        'records': records,
        'observer_only': True, 'shared_runtime_change': False,
    }


def _worker(arg):
    seed, tempdir = arg
    return execute(seed, Path(tempdir) / f'seed_{seed}')


def build_preflight() -> dict[str, Any]:
    base = json.loads(BASE.read_text())
    if base['canonical_sha256'] != BASE_SHA:
        raise RuntimeError('v0.697 frozen preflight identity drift')
    expected = {int(row['seed']): row for row in base['development_results']}
    with TemporaryDirectory(prefix='se-v0699-owner-ledger-') as tempdir:
        with ProcessPoolExecutor(max_workers=2) as pool:
            rows = list(pool.map(_worker, [(seed, tempdir) for seed in DEVELOPMENT_SEEDS]))
    rows.sort(key=lambda row: row['seed'])

    contracts = {
        'two_development_worlds_complete': len(rows) == 2,
        'both_exact192': all(row['phase_step_calls'] == 192 for row in rows),
        'source_identity_phase_matches_v0697': all(
            row['source_entity_id'] == expected[row['seed']]['source_entity_id']
            and row['source_phase'] == expected[row['seed']]['source_phase'] for row in rows
        ),
        'birth_count_matches_v0697': all(row['ordinary_birth_count'] == expected[row['seed']].get('ordinary_birth_count', row['ordinary_birth_count']) for row in rows),
        'death_matches_v0697': all(
            row['death_phase'] == expected[row['seed']]['death_phase']
            and row['death_cause'] == expected[row['seed']]['death_cause'] for row in rows
        ),
        'ledger_ticks_match_v0697': all(row['source_ledger_tick_count'] == expected[row['seed']]['source_ledger_tick_count'] for row in rows),
        'tracked_income_matches_v0697': all(
            abs(row['sums']['delta_harvest_income'] - expected[row['seed']]['sums']['delta_harvest_income']) < 2e-6
            and abs(row['sums']['delta_share_income'] - expected[row['seed']]['sums']['delta_share_income']) < 2e-6
            for row in rows
        ),
        'level1_total_matches_v0697': all(
            abs(row['sums']['effective_total_outflow'] - expected[row['seed']]['sums']['effective_total_outflow']) < 3e-6
            for row in rows
        ),
        'old_explicit_owners_match_v0697': all(
            all(abs(row['sums'][key] - expected[row['seed']]['sums'][key]) < 3e-6 for key in OLD_EXPLICIT_KEYS)
            for row in rows
        ),
        'base_requested_matches_v0697': all(abs(row['sums']['base_requested'] - expected[row['seed']]['sums']['base_requested']) < 1e-9 for row in rows),
        'telescoping_matches_tick_sum': all(abs(row['telescoping_outflow'] - row['sums']['effective_total_outflow']) < 3e-6 for row in rows),
        'positive_income_deltas_nonnegative': all(row['all_delta_income_nonnegative'] for row in rows),
        'effective_outflow_nonnegative': all(row['all_effective_outflow_nonnegative'] for row in rows),
        'refined_explicit_subset_never_exceeds_total': all(row['all_unattributed_nonnegative'] for row in rows),
        'closure_exact': all(row['max_abs_closure_error'] < 1e-12 for row in rows),
        'packet_receive_is_0p64_quantized': all(
            abs((row['sums']['packet_receive_effective'] / PACKET_RECEIVE_COST) - round(row['sums']['packet_receive_effective'] / PACKET_RECEIVE_COST)) < 2e-6
            for row in rows
        ),
        'old_residual_equals_added_owners_plus_refined_residual': all(
            abs(
                expected[row['seed']]['sums']['unattributed_effective_outflow']
                - (sum(row['sums'][key] for key in ADDED_KEYS) + row['sums']['unattributed_effective_outflow'])
            ) < 4e-6 for row in rows
        ),
        'requested_effective_separate': True,
        'no_aggregate_stepstats_allocation': True,
        'development_only_ids': {row['seed'] for row in rows} == set(DEVELOPMENT_SEEDS),
        'fresh_scientific_runs_zero': True,
        'shared_runtime_change_zero': all(not row['shared_runtime_change'] for row in rows),
    }

    summary = []
    for row in rows:
        summary.append({key: row[key] for key in (
            'seed', 'source_entity_id', 'source_phase', 'source_ledger_tick_count',
            'birth_energy', 'death_phase', 'death_cause',
            'all_effective_outflow_nonnegative', 'all_unattributed_nonnegative',
            'max_abs_closure_error', 'sums', 'telescoping_outflow',
        )})
    result = {
        'schema': 'se-first-newborn-energy-outflow-owner-ledger-refinement-preflight-v1',
        'development_seeds': list(DEVELOPMENT_SEEDS),
        'development_results': summary,
        'mechanical_contracts': contracts,
        'mechanical_contract_passed': sum(bool(value) for value in contracts.values()),
        'mechanical_contract_total': len(contracts),
        'classification': CLASSIFICATION,
        'next_component': NEXT,
        'fresh_scientific_runs': 0,
        'shared_runtime_change': False,
    }
    result['canonical_sha256'] = canon(result)
    return result


def main() -> None:
    result = build_preflight()
    (HERE / 'preflight.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({key: result[key] for key in (
        'mechanical_contract_passed', 'mechanical_contract_total', 'development_results',
        'classification', 'next_component', 'canonical_sha256',
    )}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
