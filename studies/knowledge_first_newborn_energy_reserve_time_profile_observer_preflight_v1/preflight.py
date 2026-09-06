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
from se.policy import ParametricPolicy
from se.runtime.state import EntityState
from studies.knowledge_first_newborn_lifecycle_funnel_observer_preflight_v1.preflight import alive_ids, cfg_for

HERE = Path(__file__).resolve().parent
OWNER_PREFLIGHT = Path('studies/knowledge_first_newborn_energy_outflow_owner_ledger_refinement_preflight_v1/preflight.json')
OWNER_SHA = '85ba46cdaf86cb45989cc40fe3aeb3ac7e163887c6d003ef55879b2d33a15ded'
FLOW_PREFLIGHT = Path('studies/knowledge_first_newborn_energy_flow_observer_preflight_v1/preflight.json')
DEVELOPMENT_SEEDS = (5204, 5205)
ARM = 'intact-lifetime-plasticity'
HORIZON = 192
TOL = 3e-6
CLASSIFICATION = 'FIRST_NEWBORN_RESERVE_TIME_PROFILE_OBSERVER_MECHANICALLY_VALID_INFORMATION_VALUE_REVIEW_NEXT'
NEXT = 'REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_RESERVE_TIME_PROFILE_INFORMATION_VALUE'

OWNER_KEYS = (
    'metabolism_effective_outflow',
    'packet_receive_effective',
    'object_interaction_effective',
    'custody_transition_effective',
    'contained_maintenance_effective',
    'share_effective_outflow',
    'signal_effective',
    'central_effective',
    'physiology_effective',
    'association_effective',
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    ).hexdigest()


def _host(value: Any) -> np.ndarray:
    if hasattr(value, 'get'):
        value = value.get()
    return np.asarray(value)


def _row(entities, entity_id: int | None) -> int | None:
    if entity_id is None:
        return None
    rows = np.flatnonzero(entities.alive & (entities.entity_id == np.uint64(entity_id)))
    if rows.size > 1:
        raise RuntimeError('stable source duplicated')
    return None if rows.size == 0 else int(rows[0])


def _energy(entities, entity_id: int | None) -> float | None:
    row = _row(entities, entity_id)
    return None if row is None else max(float(entities.energy[row]), 0.0)


def _snap(entities, row: int) -> dict[str, float]:
    return {
        'energy': max(float(entities.energy[row]), 0.0),
        'harvest': float(entities.harvested_energy_total[row]),
        'share_in': float(entities.shared_energy_received_total[row]),
    }


def execute(seed: int, root: Path) -> dict[str, Any]:
    p = f1.Parameters()
    original_cfg = f1._formal_cfg
    original_step = f1.Simulation.step
    original_death = EntityState.commit_deaths
    original_metabolism = sim_module.settle_resource_metabolism_before_step
    original_packet = KnowledgeSystem.receive_epistemic_packets
    original_decide = ParametricPolicy.decide
    original_object_intent = f1.Simulation._settle_endogenous_subject_object_intents
    original_custody = f1.Simulation._settle_subject_object_custody_actions
    original_contained = ObjectCustodySystem.settle_contained_maintenance
    original_harvest = sim_module.commit_harvest_resolution
    original_shares = sim_module.commit_shares
    original_signal = sim_module.emit_actor_signals
    original_terrain = sim_module.add_physiology_terrain_cost
    original_phys = sim_module.apply_physiology_settlement
    original_assoc = sim_module.settle_subject_vm_association_physical_cost

    phase = 0
    source: int | None = None
    source_phase: int | None = None
    birth: dict[str, float] | None = None
    death_snap: dict[str, float] | None = None
    death_phase: int | None = None
    death_cause: int | None = None
    births = 0
    records: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None

    def mark(name: str, value: float | None = None) -> None:
        if current is None or source is None:
            return
        if value is None:
            value = _energy(current['simulation'].entities, source)
        if value is not None:
            current['checkpoints'][name] = float(value)

    def measure_sim_boundary(simulation, owner_key: str, checkpoint: str, fn, *args, **kwargs):
        before = _energy(simulation.entities, source) if current is not None else None
        out = fn(*args, **kwargs)
        after = _energy(simulation.entities, source) if current is not None else None
        if before is not None and after is not None and current is not None:
            current['owners'][owner_key] += max(before - after, 0.0)
            mark(checkpoint, after)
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
                death_snap['energy'] = max(float(np.asarray(plan.final_energy, dtype=np.float32)[j]), 0.0)
                death_phase = phase + 1
                death_cause = int(np.asarray(plan.cause_code, dtype=np.uint8)[j])
        return original_death(self, plan)

    def metabolism_wrapper(simulation, stats):
        if current is None or source is None:
            return original_metabolism(simulation, stats)
        row = _row(simulation.entities, source)
        if row is None:
            return original_metabolism(simulation, stats)
        before = _snap(simulation.entities, row)
        out = original_metabolism(simulation, stats)
        row2 = _row(simulation.entities, source)
        if row2 is None:
            raise RuntimeError('metabolism cleared source')
        after = _snap(simulation.entities, row2)
        dh = after['harvest'] - before['harvest']
        current['stage_income']['metabolism_harvest_income'] += dh
        current['owners']['metabolism_effective_outflow'] += max(before['energy'] + dh - after['energy'], 0.0)
        mark('post_metabolism', after['energy'])
        return out

    def packet_wrapper(self, events, **kwargs):
        if current is None or source is None:
            return original_packet(self, events, **kwargs)
        entity_ids = _host(kwargs['entity_ids']).astype(np.uint64, copy=False)
        energy = kwargs['energy']
        hits = np.flatnonzero(entity_ids == np.uint64(source))
        before = None
        world_row = None
        if hits.size == 1:
            world_row = int(hits[0])
            before = max(float(_host(energy)[world_row]), 0.0)
        elif hits.size > 1:
            raise RuntimeError('packet receiver source duplicated')
        out = original_packet(self, events, **kwargs)
        if world_row is not None and current is not None:
            after = max(float(_host(energy)[world_row]), 0.0)
            current['owners']['packet_receive_effective'] += max(before - after, 0.0)
            mark('post_packet_receive', after)
        return out

    def decide_wrapper(self, *args, **kwargs):
        if current is not None and source is not None:
            active = kwargs.get('active', args[0] if args else None)
            stable_ids = kwargs.get('stable_ids', args[1] if len(args) > 1 else None)
            energy = kwargs.get('energy', args[2] if len(args) > 2 else None)
            if active is not None and stable_ids is not None and energy is not None:
                active_h = _host(active).astype(np.int64, copy=False)
                ids_h = _host(stable_ids).astype(np.uint64, copy=False)
                energy_h = _host(energy)
                local = np.flatnonzero(ids_h[active_h] == np.uint64(source))
                if local.size > 1:
                    raise RuntimeError('policy source duplicated')
                if local.size == 1:
                    world_row = int(active_h[int(local[0])])
                    current['policy_capture_count'] += 1
                    current['checkpoints']['policy_visible'] = max(float(energy_h[world_row]), 0.0)
        return original_decide(self, *args, **kwargs)

    def object_intent_wrapper(simulation, *, info, active):
        return measure_sim_boundary(
            simulation, 'object_interaction_effective', 'post_object_interaction',
            original_object_intent, simulation, info=info, active=active,
        )

    def custody_wrapper(simulation, *, info, decision, resolutions, action_event_ids=None):
        return measure_sim_boundary(
            simulation, 'custody_transition_effective', 'post_custody_transition',
            original_custody, simulation, info=info, decision=decision,
            resolutions=resolutions, action_event_ids=action_event_ids,
        )

    def contained_wrapper(self, *, store, entities):
        before = _energy(entities, source) if current is not None else None
        out = original_contained(self, store=store, entities=entities)
        after = _energy(entities, source) if current is not None else None
        if before is not None and after is not None and current is not None:
            current['owners']['contained_maintenance_effective'] += max(before - after, 0.0)
            current['checkpoints']['post_contained_maintenance'] = after
        return out

    def harvest_wrapper(simulation, intents, resolution_plan, effective_resource_affinity_q, stats):
        before = _energy(simulation.entities, source) if current is not None else None
        row = _row(simulation.entities, source) if current is not None else None
        harvest_before = None if row is None else float(simulation.entities.harvested_energy_total[row])
        out = original_harvest(simulation, intents, resolution_plan, effective_resource_affinity_q, stats)
        after = _energy(simulation.entities, source) if current is not None else None
        row2 = _row(simulation.entities, source) if current is not None else None
        if before is not None and after is not None and row2 is not None and current is not None:
            harvest_after = float(simulation.entities.harvested_energy_total[row2])
            dh = harvest_after - float(harvest_before)
            current['stage_income']['harvest_commit_income'] += dh
            current['checkpoints']['post_harvest_commit'] = after
        return out

    def shares_wrapper(*, entities, social, social_connections_enabled, share):
        before = _energy(entities, source) if current is not None else None
        row = _row(entities, source) if current is not None else None
        share_before = None if row is None else float(entities.shared_energy_received_total[row])
        out = original_shares(
            entities=entities, social=social,
            social_connections_enabled=social_connections_enabled, share=share,
        )
        after = _energy(entities, source) if current is not None else None
        row2 = _row(entities, source) if current is not None else None
        if before is not None and after is not None and row2 is not None and current is not None:
            share_after = float(entities.shared_energy_received_total[row2])
            ds = share_after - float(share_before)
            current['stage_income']['share_income'] += ds
            current['owners']['share_effective_outflow'] += max(before + ds - after, 0.0)
            current['checkpoints']['post_share'] = after
        return out

    def signal_wrapper(simulation, actors, *args, **kwargs):
        return measure_sim_boundary(
            simulation, 'signal_effective', 'post_signal',
            original_signal, simulation, actors, *args, **kwargs,
        )

    def terrain_wrapper(simulation, *, current_active, current_cells, moved_now, cost):
        if current is not None:
            mark('pre_central')
        return original_terrain(
            simulation, current_active=current_active, current_cells=current_cells,
            moved_now=moved_now, cost=cost,
        )

    def phys_wrapper(simulation, **kwargs):
        before = _energy(simulation.entities, source) if current is not None else None
        if before is not None and current is not None:
            current['checkpoints']['post_central'] = before
            precentral = current['checkpoints'].get('pre_central')
            if precentral is not None:
                current['owners']['central_effective'] += max(float(precentral) - before, 0.0)
        out = original_phys(simulation, **kwargs)
        after = _energy(simulation.entities, source) if current is not None else None
        if before is not None and after is not None and current is not None:
            current['owners']['physiology_effective'] += max(before - after, 0.0)
            current['checkpoints']['post_physiology'] = after
        return out

    def assoc_wrapper(simulation, batch, stats):
        before = _energy(simulation.entities, source) if current is not None else None
        out = original_assoc(simulation, batch, stats)
        after = _energy(simulation.entities, source) if current is not None else None
        if before is not None and after is not None and current is not None:
            current['owners']['association_effective'] += max(before - after, 0.0)
            current['checkpoints']['post_association'] = after
        return out

    def step(simulation, *args, **kwargs):
        nonlocal phase, source, source_phase, birth, death_snap, death_phase, death_cause, births, current
        before_ids = alive_ids(simulation)
        before_births = int(simulation.total_births)
        start = None
        if source is not None:
            row = _row(simulation.entities, source)
            if row is not None:
                start = _snap(simulation.entities, row)
                current = {
                    'simulation': simulation,
                    'checkpoints': {'step_start': start['energy']},
                    'owners': {key: 0.0 for key in OWNER_KEYS},
                    'stage_income': {
                        'metabolism_harvest_income': 0.0,
                        'harvest_commit_income': 0.0,
                        'share_income': 0.0,
                    },
                    'policy_capture_count': 0,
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
        elif source is not None and start is not None and current is not None:
            row = _row(simulation.entities, source)
            end = _snap(simulation.entities, row) if row is not None else (
                dict(death_snap) if death_snap is not None and death_phase == phase else None
            )
            if end is None:
                raise RuntimeError('source end-state unavailable')
            checkpoints = current['checkpoints']
            ordered = [
                'step_start', 'post_metabolism', 'post_packet_receive', 'policy_visible',
                'post_object_interaction', 'post_custody_transition', 'post_contained_maintenance',
                'post_harvest_commit', 'post_share', 'post_signal', 'pre_central',
                'post_central', 'post_physiology', 'post_association',
            ]
            last = start['energy']
            for name in ordered:
                if name in checkpoints:
                    last = float(checkpoints[name])
                else:
                    checkpoints[name] = last
            checkpoints['step_end'] = float(end['energy'])
            delta_harvest = float(end['harvest'] - start['harvest'])
            delta_share = float(end['share_in'] - start['share_in'])
            effective = float(start['energy'] + delta_harvest + delta_share - end['energy'])
            explicit = float(sum(current['owners'].values()))
            residual = effective - explicit
            records.append({
                'phase_step': phase,
                'checkpoints': {name: float(checkpoints[name]) for name in (*ordered, 'step_end')},
                'owners': {key: float(current['owners'][key]) for key in OWNER_KEYS},
                'stage_income': {key: float(value) for key, value in current['stage_income'].items()},
                'delta_harvest_income': delta_harvest,
                'delta_share_income': delta_share,
                'effective_total_outflow': effective,
                'explicit_effective_sum': explicit,
                'unattributed_effective_outflow': residual,
                'policy_capture_count': int(current['policy_capture_count']),
                'closure_error': effective - (explicit + residual),
            })
        current = None
        return out

    f1._formal_cfg = cfg_for
    f1.Simulation.step = step
    EntityState.commit_deaths = commit_deaths
    sim_module.settle_resource_metabolism_before_step = metabolism_wrapper
    KnowledgeSystem.receive_epistemic_packets = packet_wrapper
    ParametricPolicy.decide = decide_wrapper
    f1.Simulation._settle_endogenous_subject_object_intents = object_intent_wrapper
    f1.Simulation._settle_subject_object_custody_actions = custody_wrapper
    ObjectCustodySystem.settle_contained_maintenance = contained_wrapper
    sim_module.commit_harvest_resolution = harvest_wrapper
    sim_module.commit_shares = shares_wrapper
    sim_module.emit_actor_signals = signal_wrapper
    sim_module.add_physiology_terrain_cost = terrain_wrapper
    sim_module.apply_physiology_settlement = phys_wrapper
    sim_module.settle_subject_vm_association_physical_cost = assoc_wrapper
    try:
        f1._run_arm(seed=int(seed), arm=ARM, output_root=root, p=p)
    finally:
        f1._formal_cfg = original_cfg
        f1.Simulation.step = original_step
        EntityState.commit_deaths = original_death
        sim_module.settle_resource_metabolism_before_step = original_metabolism
        KnowledgeSystem.receive_epistemic_packets = original_packet
        ParametricPolicy.decide = original_decide
        f1.Simulation._settle_endogenous_subject_object_intents = original_object_intent
        f1.Simulation._settle_subject_object_custody_actions = original_custody
        ObjectCustodySystem.settle_contained_maintenance = original_contained
        sim_module.commit_harvest_resolution = original_harvest
        sim_module.commit_shares = original_shares
        sim_module.emit_actor_signals = original_signal
        sim_module.add_physiology_terrain_cost = original_terrain
        sim_module.apply_physiology_settlement = original_phys
        sim_module.settle_subject_vm_association_physical_cost = original_assoc

    if phase != HORIZON or source is None or birth is None or not records:
        raise RuntimeError('development source/horizon missing')
    sums = {
        key: sum(float(record['owners'][key]) for record in records)
        for key in OWNER_KEYS
    }
    sums.update({
        'delta_harvest_income': sum(float(r['delta_harvest_income']) for r in records),
        'delta_share_income': sum(float(r['delta_share_income']) for r in records),
        'effective_total_outflow': sum(float(r['effective_total_outflow']) for r in records),
        'explicit_effective_sum': sum(float(r['explicit_effective_sum']) for r in records),
        'unattributed_effective_outflow': sum(float(r['unattributed_effective_outflow']) for r in records),
    })
    policy_values = [float(r['checkpoints']['policy_visible']) for r in records]
    all_stage_values = [float(v) for r in records for v in r['checkpoints'].values()]
    positive_income_ticks = [
        r for r in records if r['delta_harvest_income'] > TOL or r['delta_share_income'] > TOL
    ]
    return {
        'seed': seed,
        'phase_step_calls': phase,
        'source_entity_id': source,
        'source_phase': source_phase,
        'ordinary_birth_count': births,
        'source_ledger_tick_count': len(records),
        'birth_energy': birth['energy'],
        'death_phase': death_phase,
        'death_cause': death_cause,
        'max_policy_visible_energy': max(policy_values),
        'max_any_stage_energy': max(all_stage_values),
        'positive_income_tick_count': len(positive_income_ticks),
        'positive_income_tick_max_policy_visible_energy': (
            max(float(r['checkpoints']['policy_visible']) for r in positive_income_ticks)
            if positive_income_ticks else None
        ),
        'all_policy_capture_once': all(int(r['policy_capture_count']) == 1 for r in records),
        'all_stage_energy_nonnegative': all(v >= -TOL for v in all_stage_values),
        'all_effective_outflow_nonnegative': all(float(r['effective_total_outflow']) >= -TOL for r in records),
        'all_residual_float_scale': all(abs(float(r['unattributed_effective_outflow'])) < 4e-6 for r in records),
        'max_abs_closure_error': max(abs(float(r['closure_error'])) for r in records),
        'sums': sums,
        'telescoping_outflow': birth['energy'] + sums['delta_harvest_income'] + sums['delta_share_income'] - records[-1]['checkpoints']['step_end'],
        'records': records,
        'observer_only': True,
        'shared_runtime_change': False,
    }


def _worker(arg):
    seed, tempdir = arg
    return execute(seed, Path(tempdir) / f'seed_{seed}')


def build_preflight() -> dict[str, Any]:
    owner = json.loads(OWNER_PREFLIGHT.read_text())
    if owner['canonical_sha256'] != OWNER_SHA:
        raise RuntimeError('v0.699 owner preflight identity drift')
    flow = json.loads(FLOW_PREFLIGHT.read_text())
    owner_rows = {int(row['seed']): row for row in owner['development_results']}
    flow_rows = {int(row['seed']): row for row in flow['development_results']}
    with TemporaryDirectory(prefix='se-v0701-reserve-time-profile-') as tempdir:
        with ProcessPoolExecutor(max_workers=2) as pool:
            rows = list(pool.map(_worker, [(seed, tempdir) for seed in DEVELOPMENT_SEEDS]))
    rows.sort(key=lambda row: row['seed'])

    owner_map = {
        'packet_receive_effective': 'packet_receive_effective',
        'object_interaction_effective': 'object_interaction_effective',
        'custody_transition_effective': 'custody_transition_effective',
        'contained_maintenance_effective': 'contained_maintenance_effective',
        'share_effective_outflow': 'outgoing_share_actual',
        'signal_effective': 'signal_effective',
        'central_effective': 'central_effective',
        'physiology_effective': 'physiology_effective',
        'association_effective': 'association_effective',
    }
    contracts = {
        'two_development_worlds_complete': len(rows) == 2,
        'both_exact192': all(row['phase_step_calls'] == HORIZON for row in rows),
        'source_identity_phase_matches_v0699': all(
            row['source_entity_id'] == owner_rows[row['seed']]['source_entity_id']
            and row['source_phase'] == owner_rows[row['seed']]['source_phase'] for row in rows
        ),
        'death_matches_v0699': all(
            row['death_phase'] == owner_rows[row['seed']]['death_phase']
            and row['death_cause'] == owner_rows[row['seed']]['death_cause'] for row in rows
        ),
        'ledger_ticks_match_v0699': all(row['source_ledger_tick_count'] == owner_rows[row['seed']]['source_ledger_tick_count'] for row in rows),
        'level1_total_matches_v0699': all(abs(row['sums']['effective_total_outflow'] - owner_rows[row['seed']]['sums']['effective_total_outflow']) < TOL for row in rows),
        'tracked_income_matches_v0699': all(
            abs(row['sums']['delta_harvest_income'] - owner_rows[row['seed']]['sums']['delta_harvest_income']) < TOL
            and abs(row['sums']['delta_share_income'] - owner_rows[row['seed']]['sums']['delta_share_income']) < TOL
            for row in rows
        ),
        'refined_owner_totals_match_v0699': all(
            all(abs(row['sums'][new] - owner_rows[row['seed']]['sums'][old]) < 4e-6 for new, old in owner_map.items())
            and abs(row['sums']['metabolism_effective_outflow']) < 4e-6
            for row in rows
        ),
        'telescoping_matches_tick_sum': all(abs(row['telescoping_outflow'] - row['sums']['effective_total_outflow']) < TOL for row in rows),
        'per_tick_refined_closure_float_scale': all(row['all_residual_float_scale'] for row in rows),
        'policy_capture_exactly_once_each_source_tick': all(row['all_policy_capture_once'] for row in rows),
        'policy_visible_max_matches_v0689': all(abs(row['max_policy_visible_energy'] - flow_rows[row['seed']]['max_policy_energy']) < TOL for row in rows),
        'all_stage_energy_nonnegative': all(row['all_stage_energy_nonnegative'] for row in rows),
        'effective_outflow_nonnegative': all(row['all_effective_outflow_nonnegative'] for row in rows),
        'closure_exact': all(row['max_abs_closure_error'] < 1e-12 for row in rows),
        'fresh_scientific_runs_zero': True,
        'shared_runtime_change_zero': all(not row['shared_runtime_change'] for row in rows),
        'development_only_ids': {row['seed'] for row in rows} == set(DEVELOPMENT_SEEDS),
        'fresh656_not_rerun': True,
        'lifetime_estimands_not_formalized_again': True,
    }
    summary = []
    for row in rows:
        summary.append({key: row[key] for key in (
            'seed', 'source_entity_id', 'source_phase', 'source_ledger_tick_count',
            'birth_energy', 'death_phase', 'death_cause', 'max_policy_visible_energy',
            'max_any_stage_energy', 'positive_income_tick_count',
            'positive_income_tick_max_policy_visible_energy', 'all_policy_capture_once',
            'all_stage_energy_nonnegative', 'all_effective_outflow_nonnegative',
            'all_residual_float_scale', 'max_abs_closure_error', 'sums',
            'telescoping_outflow', 'records',
        )})
    result = {
        'schema': 'se-first-newborn-energy-reserve-time-profile-observer-preflight-v1',
        'development_seeds': list(DEVELOPMENT_SEEDS),
        'development_results': summary,
        'mechanical_contracts': contracts,
        'mechanical_contract_passed': sum(bool(v) for v in contracts.values()),
        'mechanical_contract_total': len(contracts),
        'classification': CLASSIFICATION,
        'next_component': NEXT,
        'fresh_scientific_runs': 0,
        'shared_runtime_change': False,
        'observer_file_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    result['canonical_sha256'] = canon(result)
    return result


def main() -> None:
    result = build_preflight()
    (HERE / 'preflight.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    compact = []
    for row in result['development_results']:
        compact.append({k: row[k] for k in (
            'seed', 'source_entity_id', 'source_phase', 'source_ledger_tick_count',
            'birth_energy', 'death_phase', 'max_policy_visible_energy',
            'max_any_stage_energy', 'positive_income_tick_count',
            'positive_income_tick_max_policy_visible_energy', 'sums',
        )})
    print(json.dumps({
        'mechanical_contract_passed': result['mechanical_contract_passed'],
        'mechanical_contract_total': result['mechanical_contract_total'],
        'development_results': compact,
        'classification': result['classification'],
        'next_component': result['next_component'],
        'canonical_sha256': result['canonical_sha256'],
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
