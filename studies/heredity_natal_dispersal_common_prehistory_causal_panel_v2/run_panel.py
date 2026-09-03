from __future__ import annotations

import argparse
import copy
import json
import os
import subprocess
import sys
import time
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
CORE = PROJECT / 'studies/heredity_joint_reproduction_descendant_ancestry_fitness_v2'
ENDPOINT = PROJECT / 'studies/heredity_joint_reproduction_ancestry_endpoint_scope_runner_v3'
CUT_DIR = PROJECT / 'studies/heredity_natal_dispersal_expression_cut_common_prehistory_preflight_v1'
for path in (PROJECT / 'src', STUDY, CORE, ENDPOINT, CUT_DIR):
    sys.path.insert(0, str(path))

from contract import (
    ENABLED_NATAL_SCHEMA, EXECUTION_SCHEMA, EXPOSURE_WINDOW_STEPS, MAXIMUM_TOTAL_WORLD_STEPS,
    NATAL_ENERGY_PER_DISTANCE, NATAL_MAX_DISTANCE, OBSERVER_CHECKPOINTS,
    POST_LANDMARK_FOLLOWUP_STEPS, PRIMARY_ENDPOINT, RESULT_ROOT, SEEDS, SEED_RESULT_SCHEMA,
    TRANSACTION_SCHEMA, canonical_sha256, verify_target,
)
import runner_core as RC
import endpoint_observer as EO
import cut as CUT
from observer import (
    NatalSettlementAudit, acting_parent_entity_ids, cross_structural_two_parent_birth_count,
    record_physical_parent_map, recording_natal_settlement, spatial_snapshot,
    structural_signature_by_entity,
)
from se.cfg import validate_config
from se.runtime.birth_ancestry import BirthAncestryEventBatch
from se.runtime.sim import Simulation

ARM_T = 'T'
ARM_C = 'C'


def expected_replay_config(source_cfg, *, final_tick: int):
    """Apply exactly the declared checkpoint replay horizon override."""
    return replace(source_cfg, run=replace(source_cfg.run, ticks=int(final_tick)))


def _close(sim: Simulation) -> None:
    sim.metrics.close(); sim.evolution_progress.close(); sim.knowledge.close()


def build_config(seed: int, *, ticks: int):
    base = RC.build_config(seed, ticks=ticks, transaction_schema=TRANSACTION_SCHEMA)
    cfg = replace(
        base,
        entities=replace(
            base.entities,
            natal_dispersal_schema=ENABLED_NATAL_SCHEMA,
            natal_dispersal_max_distance=NATAL_MAX_DISTANCE,
            natal_dispersal_energy_per_distance=NATAL_ENERGY_PER_DISTANCE,
        ),
    )
    validate_config(cfg)
    if cfg.entities.reproduction_transaction_schema != TRANSACTION_SCHEMA:
        raise ValueError('joint transaction schema drift')
    return cfg


def _initial_credit_map(sim: Simulation, parent_ids: set[int]) -> dict[int, float]:
    rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
    credits = {int(sim.entities.entity_id[row]): 0.0 for row in rows.tolist()}
    if not parent_ids.issubset(credits):
        raise RuntimeError('landmark acting parent missing at tick start')
    for eid in parent_ids:
        credits[eid] = 1.0
    return credits


def _apply_ancestry_events(credits: dict[int, float], event: BirthAncestryEventBatch) -> tuple[float, int]:
    weighted = 0.0
    pairs = 0
    for i in range(event.size):
        child = int(event.child_entity_ids[i])
        count = int(event.genetic_parent_count[i])
        parents = [int(v) for v in event.genetic_parent_entity_ids[i, :count].tolist()]
        if child in credits or count not in (1, 2) or any(parent not in credits for parent in parents):
            raise RuntimeError('invalid ancestry event identity')
        credit = credits[parents[0]] if count == 1 else 0.5 * (credits[parents[0]] + credits[parents[1]])
        credits[child] = float(credit)
        weighted += float(credit)
        pairs += int(count == 2)
    return weighted, pairs


def _living_descendant_mass(sim: Simulation, credits: dict[int, float], excluded: set[int]) -> float:
    rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
    ids = [int(sim.entities.entity_id[row]) for row in rows.tolist()]
    if any(eid not in credits for eid in ids):
        raise RuntimeError('living entity missing ancestry credit')
    return float(sum(credits[eid] for eid in ids if eid not in excluded))


def _event_mass(credits: dict[int, float], batches: list[dict[str, Any]]) -> tuple[float, int]:
    if not batches:
        return 0.0, 0
    if len(batches) != 1:
        raise RuntimeError('multiple birth ancestry batches in one step')
    return _apply_ancestry_events(credits, batches[0]['event'])


def _preexisting_rows_exact(t: Simulation, c: Simulation, rows: np.ndarray) -> bool:
    capacity = int(t.entities.alive.size)
    for name, left in vars(t.entities).items():
        right = getattr(c.entities, name, None)
        if not isinstance(left, np.ndarray) or not isinstance(right, np.ndarray):
            continue
        if left.ndim < 1 or left.shape[0] != capacity or right.shape != left.shape:
            continue
        if not np.array_equal(left[rows], right[rows], equal_nan=True):
            return False
    return True


def _step_treatment(sim: Simulation):
    pre_struct = structural_signature_by_entity(sim)
    with EO.birth_event_observer(sim) as batches:
        with recording_natal_settlement() as audit:
            stats = sim.step()
    allocation = sim.last_birth_allocation
    if audit.rows != int(stats.births) or audit.rows != int(allocation.size):
        raise RuntimeError('treatment settlement rows do not equal committed births')
    total_two, cross_two = cross_structural_two_parent_birth_count(allocation, pre_struct)
    return stats, batches, audit, total_two, cross_two


def _step_control(sim: Simulation):
    pre_struct = structural_signature_by_entity(sim)
    with EO.birth_event_observer(sim) as batches:
        with CUT.natal_dispersal_expression_cut() as audit:
            stats = sim.step()
    allocation = sim.last_birth_allocation
    if audit.rows != int(stats.births) or audit.rows != int(allocation.size):
        raise RuntimeError('control expression-cut rows do not equal committed births')
    total_two, cross_two = cross_structural_two_parent_birth_count(allocation, pre_struct)
    return stats, batches, audit, total_two, cross_two


def _branch_followup(
    sim: Simulation,
    credits: dict[int, float],
    landmark_parent_ids: set[int],
    *,
    treatment: bool,
    landmark_stats: Any,
    landmark_batches: list[dict[str, Any]],
    landmark_settlement: NatalSettlementAudit | None,
    landmark_cut_rows: int,
    landmark_two_parent: int,
    landmark_cross_structural_two_parent: int,
) -> dict[str, Any]:
    parent_count = len(landmark_parent_ids)
    if parent_count <= 0:
        raise RuntimeError('landmark parent cohort cannot be empty')
    weighted, ancestry_two_parent = _event_mass(credits, landmark_batches)
    if ancestry_two_parent != landmark_two_parent:
        raise RuntimeError('two-parent event observer disagrees with allocation')
    physical_parent_by_child: dict[int, int] = {}
    record_physical_parent_map(sim.last_birth_allocation, physical_parent_by_child)
    expression = NatalSettlementAudit()
    if landmark_settlement is not None:
        expression.add(landmark_settlement)
    cut_rows = int(landmark_cut_rows)
    births = int(landmark_stats.births)
    deaths = int(landmark_stats.deaths)
    reproduction_accepted = int(landmark_stats.reproduction_accepted)
    harvested_energy = float(landmark_stats.harvested_energy)
    two_parent = int(landmark_two_parent)
    cross_two_parent = int(landmark_cross_structural_two_parent)
    checkpoints: dict[str, Any] = {}

    for relative in range(1, POST_LANDMARK_FOLLOWUP_STEPS + 1):
        if treatment:
            stats, batches, step_audit, step_two, step_cross = _step_treatment(sim)
            expression.add(step_audit)
        else:
            stats, batches, step_cut, step_two, step_cross = _step_control(sim)
            cut_rows += int(step_cut.rows)
        births += int(stats.births)
        deaths += int(stats.deaths)
        reproduction_accepted += int(stats.reproduction_accepted)
        harvested_energy += float(stats.harvested_energy)
        two_parent += int(step_two)
        cross_two_parent += int(step_cross)
        record_physical_parent_map(sim.last_birth_allocation, physical_parent_by_child)
        mass, ancestry_pairs = _event_mass(credits, batches)
        weighted += mass
        if ancestry_pairs != step_two:
            raise RuntimeError('followup two-parent observer disagrees with allocation')
        if relative in OBSERVER_CHECKPOINTS:
            snapshot = spatial_snapshot(sim, physical_parent_by_child)
            checkpoints[str(relative)] = {
                'spatial': snapshot,
                'landmark_parent_living_descendant_ancestry_mass_per_parent': (
                    _living_descendant_mass(sim, credits, landmark_parent_ids) / parent_count
                ),
            }

    if str(POST_LANDMARK_FOLLOWUP_STEPS) not in checkpoints:
        raise RuntimeError('final spatial checkpoint missing')
    alive = np.flatnonzero(sim.entities.alive).astype(np.int32)
    final_spatial = checkpoints[str(POST_LANDMARK_FOLLOWUP_STEPS)]['spatial']
    return {
        'final_tick': int(sim.tick),
        'final_alive': int(alive.size),
        'mean_alive_energy': float(np.asarray(sim.entities.energy[alive], dtype=np.float64).mean()) if alive.size else 0.0,
        'mean_alive_integrity': float(np.asarray(sim.entities.integrity[alive], dtype=np.float64).mean()) if alive.size else 0.0,
        'births_from_landmark': births,
        'deaths_from_landmark': deaths,
        'reproduction_accepted_from_landmark': reproduction_accepted,
        'harvested_energy_from_landmark': harvested_energy,
        'two_parent_birth_count_from_landmark': two_parent,
        'two_parent_birth_count_with_structurally_different_parents_from_landmark': cross_two_parent,
        'cumulative_ancestry_weighted_descendant_birth_mass_per_landmark_acting_parent': weighted / parent_count,
        'landmark_parent_living_descendant_ancestry_mass_per_parent': _living_descendant_mass(sim, credits, landmark_parent_ids) / parent_count,
        'expression_support': expression.payload() if treatment else {
            'cut_rows': cut_rows,
            'production_settlement_calls': 0,
        },
        'observer_checkpoints': checkpoints,
        PRIMARY_ENDPOINT: float(final_spatial['alive_different_structural_class_neighbor_fraction_within_one_cell']),
    }


def run_seed(*, target: Path, result_root: Path, seed: int) -> dict[str, Any]:
    info = verify_target(target)
    if result_root.resolve() != RESULT_ROOT.resolve():
        raise ValueError('run-seed requires frozen result root')
    if seed not in SEEDS:
        raise ValueError('seed outside frozen panel')
    final = result_root / f'seed_{seed}'
    partial = result_root / f'_partial_seed_{seed}'
    if final.exists() or partial.exists():
        raise FileExistsError('seed output exists; no rerun')
    partial.mkdir(parents=True)
    cfg = build_config(seed, ticks=EXPOSURE_WINDOW_STEPS + POST_LANDMARK_FOLLOWUP_STEPS + 1)
    source = Simulation(cfg, partial / 'common_source', backend='cpu')
    RC.assert_builtin_resolver(source)
    natural = RC.natural_module()
    initial = np.flatnonzero(source.entities.alive).astype(np.int32)
    graph_sha = natural.randomize_graph_structure(source.subject_vm, initial, seed=seed)
    rolling = partial / 'tick_start.sechk'
    exposure: dict[str, Any] | None = None
    try:
        for _ in range(EXPOSURE_WINDOW_STEPS):
            tick = int(source.tick)
            source.save_full_checkpoint(rolling)
            with CUT.natal_dispersal_expression_cut() as cut_audit:
                source.step()
            if cut_audit.rows != int(source.last_birth_allocation.size):
                raise RuntimeError('common-prehistory cut rows disagree with births')
            if int(source.last_birth_allocation.size) > 0:
                exposure = {
                    'tick': tick,
                    'allocation': copy.deepcopy(source.last_birth_allocation),
                    'scout_semantic_state': copy.deepcopy(source._full_checkpoint_state()),
                    'landmark_parent_entity_ids': acting_parent_entity_ids(source.last_birth_allocation),
                }
                break
        common_steps = int(source.tick)
    finally:
        _close(source)

    if exposure is None:
        record = {
            'schema': SEED_RESULT_SCHEMA,
            'target_sha256': info['target_sha256'],
            'seed': seed,
            'graph_initializer_sha256': graph_sha,
            'effective_birth_exposure': False,
            'common_steps_executed': common_steps,
            'first_effective_exposure_tick': None,
            'landmark_acting_parent_count': 0,
            'primary_delta': 0.0,
            'deltas': {'D_mix': 0.0},
            'arms': None,
            'validity': {
                'same_enabled_common_prehistory': True,
                'no_effective_birth_by_fixed_window': common_steps == EXPOSURE_WINDOW_STEPS,
                'all_source_zero_rule_applied': True,
                'seed_replacement_used': False,
                'window_extension_used': False,
                'hidden_state_used_for_anchor': False,
            },
            'world_steps': common_steps,
            'scientific_assessment_performed': False,
            'selection_qualification': False,
            'V7_authorized': False,
        }
    else:
        metadata, checkpoint_record = RC.read_checkpoint_bundle(rolling)
        if int(metadata['tick']) != int(exposure['tick']):
            raise RuntimeError('rolling checkpoint not anchor tick-start')
        checkpoint_source_cfg = checkpoint_record['config']
        if checkpoint_source_cfg != cfg:
            raise RuntimeError('checkpoint source config drift before replay')
        final_tick = int(exposure['tick']) + 1 + POST_LANDMARK_FOLLOWUP_STEPS
        expected_cfg = expected_replay_config(checkpoint_source_cfg, final_tick=final_tick)
        t = Simulation.from_checkpoint(rolling, partial / 'T', backend='cpu', until_tick=final_tick)
        c = Simulation.from_checkpoint(rolling, partial / 'C', backend='cpu', until_tick=final_tick)
        try:
            RC.assert_builtin_resolver(t); RC.assert_builtin_resolver(c)
            if t.cfg != c.cfg or t.cfg != expected_cfg or c.cfg != expected_cfg:
                raise RuntimeError('same-enabled expected replay config drift')
            pre_exact = RC.semantic_leaf_exact_report(t._full_checkpoint_state(), c._full_checkpoint_state())
            if pre_exact.get('passed') is not True:
                raise RuntimeError(f'branch prestate drift: {pre_exact}')
            preexisting_rows = np.flatnonzero(t.entities.alive).astype(np.int32)
            parent_ids = set(int(v) for v in exposure['landmark_parent_entity_ids'])
            if not parent_ids:
                raise RuntimeError('landmark acting parent cohort empty')
            ct = _initial_credit_map(t, parent_ids)
            cc = _initial_credit_map(c, parent_ids)

            t_stats, t_batches, t_audit, t_two, t_cross = _step_treatment(t)
            c_stats, c_batches, c_cut, c_two, c_cross = _step_control(c)
            alloc_exact = RC.semantic_leaf_exact_report(t.last_birth_allocation, c.last_birth_allocation)
            if alloc_exact.get('passed') is not True:
                raise RuntimeError(f'landmark allocation drift: {alloc_exact}')
            scout_exact = RC.semantic_leaf_exact_report(exposure['scout_semantic_state'], c._full_checkpoint_state())
            if scout_exact.get('passed') is not True:
                raise RuntimeError(f'control landmark failed exact scout replay: {scout_exact}')
            slots_t = np.asarray(t.last_birth_allocation.slots, dtype=np.int32)
            slots_c = np.asarray(c.last_birth_allocation.slots, dtype=np.int32)
            if not np.array_equal(slots_t, slots_c):
                raise RuntimeError('landmark newborn slots drift')
            if not np.array_equal(t.entities.genotype[slots_t], c.entities.genotype[slots_c], equal_nan=True):
                raise RuntimeError('landmark newborn genotype drift')
            if not _preexisting_rows_exact(t, c, preexisting_rows):
                raise RuntimeError('landmark treatment leaked into pre-existing entity rows')
            if t_two != c_two or t_cross != c_cross:
                raise RuntimeError('landmark two-parent observer drift')

            mt = _branch_followup(
                t, ct, parent_ids, treatment=True,
                landmark_stats=t_stats, landmark_batches=t_batches,
                landmark_settlement=t_audit, landmark_cut_rows=0,
                landmark_two_parent=t_two, landmark_cross_structural_two_parent=t_cross,
            )
            mc = _branch_followup(
                c, cc, parent_ids, treatment=False,
                landmark_stats=c_stats, landmark_batches=c_batches,
                landmark_settlement=None, landmark_cut_rows=int(c_cut.rows),
                landmark_two_parent=c_two, landmark_cross_structural_two_parent=c_cross,
            )
            d_mix = float(mt[PRIMARY_ENDPOINT]) - float(mc[PRIMARY_ENDPOINT])
            record = {
                'schema': SEED_RESULT_SCHEMA,
                'target_sha256': info['target_sha256'],
                'seed': seed,
                'graph_initializer_sha256': graph_sha,
                'effective_birth_exposure': True,
                'common_steps_executed': common_steps,
                'first_effective_exposure_tick': int(exposure['tick']),
                'landmark_acting_parent_count': len(parent_ids),
                'landmark_acting_parent_entity_ids': sorted(parent_ids),
                'primary_delta': d_mix,
                'deltas': {
                    'D_mix': d_mix,
                    'final_alive': float(mt['final_alive'] - mc['final_alive']),
                    'births_from_landmark': float(mt['births_from_landmark'] - mc['births_from_landmark']),
                    'deaths_from_landmark': float(mt['deaths_from_landmark'] - mc['deaths_from_landmark']),
                    'reproduction_accepted_from_landmark': float(mt['reproduction_accepted_from_landmark'] - mc['reproduction_accepted_from_landmark']),
                    'harvested_energy_from_landmark': float(mt['harvested_energy_from_landmark'] - mc['harvested_energy_from_landmark']),
                    'two_parent_birth_count_from_landmark': float(mt['two_parent_birth_count_from_landmark'] - mc['two_parent_birth_count_from_landmark']),
                    'cross_structural_two_parent_birth_count_from_landmark': float(mt['two_parent_birth_count_with_structurally_different_parents_from_landmark'] - mc['two_parent_birth_count_with_structurally_different_parents_from_landmark']),
                    'landmark_parent_living_descendant_ancestry_mass_per_parent': float(mt['landmark_parent_living_descendant_ancestry_mass_per_parent'] - mc['landmark_parent_living_descendant_ancestry_mass_per_parent']),
                },
                'arms': {ARM_T: mt, ARM_C: mc},
                'validity': {
                    'same_enabled_common_prehistory': True,
                    'rolling_tick_start_checkpoint_exact': True,
                    'same_enabled_branch_config': True,
                    'branch_configs_equal_expected_replay_config': True,
                    'branch_prestate_semantic_exact': True,
                    'landmark_allocation_exact': True,
                    'control_landmark_exact_to_discarded_common_scout': True,
                    'landmark_newborn_genotype_exact': True,
                    'landmark_preexisting_entity_rows_exact': True,
                    'landmark_two_parent_observer_exact': True,
                    'hidden_state_used_for_anchor': False,
                    'structural_class_used_only_as_outcome_or_secondary_observer': True,
                    'post_treatment_realized_dispersal_used_as_censor_or_gate': False,
                    'seed_replacement_used': False,
                    'window_extension_used': False,
                },
                'world_steps': common_steps + 2 * (1 + POST_LANDMARK_FOLLOWUP_STEPS),
                'scientific_assessment_performed': False,
                'selection_qualification': False,
                'V7_authorized': False,
            }
        finally:
            _close(t); _close(c)
    if int(record['world_steps']) > 3074:
        raise RuntimeError('source world-step budget exceeded')
    unsigned = dict(record)
    record['record_sha256'] = canonical_sha256(unsigned)
    (partial / 'seed_result.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n')
    partial.rename(final)
    return record


def _launch_panel(*, target: Path, result_root: Path, log_dir: Path, max_workers: int) -> dict[str, Any]:
    info = verify_target(target)
    if result_root.resolve() != RESULT_ROOT.resolve():
        raise ValueError('run-panel requires frozen result root')
    if max_workers not in (0, 16):
        raise ValueError('max-workers must be 0 or 16')
    if result_root.exists():
        raise FileExistsError('formal result root exists; no rerun')
    if log_dir.exists():
        raise FileExistsError('execution log dir exists; no rerun')
    result_root.mkdir(parents=True); log_dir.mkdir(parents=True)
    workers = len(SEEDS) if max_workers == 0 else min(16, len(SEEDS))
    pending = list(SEEDS); active: dict[int, tuple[Any, Any, Any]] = {}; completed: list[int] = []; failure = None
    script = Path(__file__).resolve()
    while pending or active:
        while pending and len(active) < workers and failure is None:
            seed = pending.pop(0)
            out = (log_dir / f'seed_{seed}.stdout.log').open('w')
            err = (log_dir / f'seed_{seed}.stderr.log').open('w')
            proc = subprocess.Popen(
                [sys.executable, str(script), 'run-seed', '--target', str(target), '--result-root', str(result_root), '--seed', str(seed)],
                cwd=PROJECT, stdout=out, stderr=err, start_new_session=True,
            )
            active[seed] = (proc, out, err)
        for seed, (proc, out, err) in list(active.items()):
            rc = proc.poll()
            if rc is None:
                continue
            out.close(); err.close(); active.pop(seed)
            if rc != 0 and failure is None:
                failure = (seed, int(rc))
            elif rc == 0:
                completed.append(seed)
        if failure:
            for proc, out, err in active.values():
                if proc.poll() is None:
                    try: os.killpg(proc.pid, 15)
                    except ProcessLookupError: pass
            for proc, out, err in active.values():
                try: proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    if proc.poll() is None:
                        try: os.killpg(proc.pid, 9)
                        except ProcessLookupError: pass
                    proc.wait()
                if not out.closed: out.close()
                if not err.closed: err.close()
            raise RuntimeError(f'seed {failure[0]} failed rc={failure[1]}; panel halted; no automatic rerun')
        if pending or active:
            time.sleep(0.2)
    finals = [result_root / f'seed_{seed}' / 'seed_result.json' for seed in SEEDS]
    partials = list(result_root.glob('_partial_seed_*'))
    if len(completed) != len(SEEDS) or partials or not all(path.is_file() for path in finals):
        raise RuntimeError('panel completeness failed')
    world_steps = sum(int(json.loads(path.read_text())['world_steps']) for path in finals)
    if world_steps > MAXIMUM_TOTAL_WORLD_STEPS:
        raise RuntimeError('panel world-step budget exceeded')
    execution = {
        'schema': EXECUTION_SCHEMA,
        'target_sha256': info['target_sha256'],
        'requested_max_workers': max_workers,
        'resolved_max_workers': workers,
        'completed_source_count': len(completed),
        'expected_source_count': len(SEEDS),
        'partial_source_count': 0,
        'world_steps_observed': world_steps,
        'world_step_budget': MAXIMUM_TOTAL_WORLD_STEPS,
        'scientific_assessment_performed': False,
        'automatic_resume_rerun_overwrite': False,
    }
    (result_root / 'execution.json').write_text(json.dumps(execution, ensure_ascii=False, indent=2) + '\n')
    return execution


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('run-seed'); s.add_argument('--target', required=True, type=Path); s.add_argument('--result-root', required=True, type=Path); s.add_argument('--seed', required=True, type=int)
    p = sub.add_parser('run-panel'); p.add_argument('--target', required=True, type=Path); p.add_argument('--result-root', type=Path, default=RESULT_ROOT); p.add_argument('--log-dir', required=True, type=Path); p.add_argument('--max-workers', required=True, type=int, choices=(0,16))
    args = ap.parse_args()
    if args.cmd == 'run-seed':
        result = run_seed(target=args.target.resolve(), result_root=args.result_root.resolve(), seed=args.seed)
        print(json.dumps({'seed': args.seed, 'record_sha256': result['record_sha256']}))
    else:
        print(json.dumps(_launch_panel(target=args.target.resolve(), result_root=args.result_root.resolve(), log_dir=args.log_dir.resolve(), max_workers=args.max_workers)))


if __name__ == '__main__':
    main()
