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
NATAL_OBSERVER_DIR = PROJECT / 'studies/heredity_natal_dispersal_common_prehistory_causal_panel_v2'
sys.path[:0] = [str(PROJECT), str(PROJECT / 'src'), str(STUDY), str(CORE), str(NATAL_OBSERVER_DIR)]

from contract import (
    ENABLED_MOVEMENT_SCHEMA, ENABLED_NATAL_SCHEMA, EXECUTION_SCHEMA, EXPOSURE_WINDOW_STEPS,
    MAXIMUM_TOTAL_WORLD_STEPS, NATAL_ENERGY_PER_DISTANCE, NATAL_MAX_DISTANCE,
    OBSERVER_CHECKPOINTS, POST_LANDMARK_FOLLOWUP_STEPS, PRIMARY_CONTACT_FOLLOWUP_STEPS,
    PRIMARY_ENDPOINT, RESULT_ROOT, LOG_ROOT, SEEDS, SEED_RESULT_SCHEMA, TRANSACTION_SCHEMA,
    canonical_sha256, verify_target,
)
import runner_core as RC
import cut as CUT
import observer as OBS
from observer import cross_structural_two_parent_birth_count, spatial_snapshot, structural_signature_by_entity
from se.cfg import validate_config
from se.checkpointing import read_checkpoint_bundle
from se.runtime.sim import Simulation

ARM_T = 'T'
ARM_C = 'C'


def _close(sim: Simulation) -> None:
    sim.metrics.close(); sim.evolution_progress.close(); sim.knowledge.close()


def expected_replay_config(source_cfg, *, final_tick: int):
    return replace(source_cfg, run=replace(source_cfg.run, ticks=int(final_tick)))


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
        policy=replace(
            base.policy,
            subject_entity_targeted_movement_mediation_schema=ENABLED_MOVEMENT_SCHEMA,
        ),
    )
    validate_config(cfg)
    if cfg.entities.reproduction_transaction_schema != TRANSACTION_SCHEMA:
        raise ValueError('joint transaction schema drift')
    if cfg.policy.subject_entity_targeted_movement_mediation_schema != ENABLED_MOVEMENT_SCHEMA:
        raise ValueError('entity-targeted movement schema drift')
    return cfg


def _audit_identity(audit: CUT.BearingAudit) -> dict[str, Any]:
    return {
        'requested_rows': int(audit.requested_rows),
        'current_observed_rows': int(audit.current_observed_rows),
        'valid_target_rows': int(audit.valid_target_rows),
        'would_be_applied_rows': int(audit.would_be_applied_rows),
        'steering_changed_rows': int(audit.steering_changed_rows),
        'invalid_target_rows': int(audit.invalid_target_rows),
        'changed_records': copy.deepcopy(audit.changed_records),
    }


def _landmark_pairs(audit: CUT.BearingAudit) -> tuple[tuple[int, int], ...]:
    pairs = sorted({(int(row['carrier_entity_id']), int(row['target_entity_id'])) for row in audit.changed_records})
    if len(pairs) != len(audit.changed_records) or not pairs:
        raise RuntimeError('anchor changed-record identity is empty or duplicate')
    return tuple(pairs)


def _intent_non_direction_exact(t: Any, c: Any) -> dict[str, Any]:
    masked = replace(c, direction_x=np.asarray(t.direction_x).copy(), direction_y=np.asarray(t.direction_y).copy())
    return RC.semantic_leaf_exact_report(t, masked)


def _step(sim: Simulation, *, treatment: bool):
    pre_struct = structural_signature_by_entity(sim)
    context = CUT.recording_bearing_expression() if treatment else CUT.bearing_expression_cut()
    with context as audit:
        stats = sim.step()
    allocation = sim.last_birth_allocation
    total_two, cross_two = cross_structural_two_parent_birth_count(allocation, pre_struct)
    return stats, audit, int(total_two), int(cross_two)


def _pair_counts(values: list[bool]) -> int:
    return int(sum(bool(v) for v in values))


def _branch_followup(
    sim: Simulation,
    pairs: tuple[tuple[int, int], ...],
    *,
    treatment: bool,
    landmark_stats: Any,
    landmark_audit: CUT.BearingAudit,
    landmark_two_parent: int,
    landmark_cross_two_parent: int,
    anchor_structural: dict[str, Any],
) -> dict[str, Any]:
    pair_count = len(pairs)
    if pair_count <= 0:
        raise RuntimeError('landmark pair cohort cannot be empty')
    contact_pair_ticks = 0
    detected_pair_ticks = 0
    repeated_steering_events = 0
    coeligible_pair_ticks = 0
    proposal_both_pair_ticks = 0
    accepted_both_pair_ticks = 0
    joint_pair_realizations = 0
    births = int(landmark_stats.births)
    deaths = int(landmark_stats.deaths)
    reproduction_accepted = int(landmark_stats.reproduction_accepted)
    harvested_energy = float(landmark_stats.harvested_energy)
    two_parent = int(landmark_two_parent)
    cross_two_parent = int(landmark_cross_two_parent)
    support = {
        'requested': int(landmark_audit.requested_rows),
        'current_observed': int(landmark_audit.current_observed_rows),
        'valid_target': int(landmark_audit.valid_target_rows),
        'would_be_applied': int(landmark_audit.would_be_applied_rows),
        'steering_changed': int(landmark_audit.steering_changed_rows),
        'physical_expression_rows': int(landmark_audit.steering_changed_rows if treatment else 0),
    }
    checkpoints: dict[str, Any] = {}

    for relative in range(1, POST_LANDMARK_FOLLOWUP_STEPS + 1):
        eligibility = OBS.pre_step_reproduction_eligibility(sim, pairs)
        stats, audit, step_two, step_cross = _step(sim, treatment=treatment)
        post = OBS.landmark_pair_poststep(sim, pairs)
        detected = OBS.landmark_pair_detected(sim, pairs)
        reproduction = OBS.post_step_reproduction(sim, pairs)
        support['requested'] += int(audit.requested_rows)
        support['current_observed'] += int(audit.current_observed_rows)
        support['valid_target'] += int(audit.valid_target_rows)
        support['would_be_applied'] += int(audit.would_be_applied_rows)
        support['steering_changed'] += int(audit.steering_changed_rows)
        if treatment:
            support['physical_expression_rows'] += int(audit.steering_changed_rows)
        births += int(stats.births); deaths += int(stats.deaths)
        reproduction_accepted += int(stats.reproduction_accepted); harvested_energy += float(stats.harvested_energy)
        two_parent += int(step_two); cross_two_parent += int(step_cross)

        if relative <= PRIMARY_CONTACT_FOLLOWUP_STEPS:
            contact_pair_ticks += _pair_counts(post['one_cell_contact'])
            detected_pair_ticks += _pair_counts(detected)
        repeated_steering_events += sum(
            1 for row in audit.changed_records
            if (int(row['carrier_entity_id']), int(row['target_entity_id'])) in pairs
        )
        coeligible_pair_ticks += sum(bool(v[0] and v[1]) for v in eligibility)
        proposal_both_pair_ticks += _pair_counts(reproduction['proposal_both'])
        accepted_both_pair_ticks += _pair_counts(reproduction['accepted_both'])
        joint_pair_realizations += _pair_counts(reproduction['joint_realized'])

        if relative in OBSERVER_CHECKPOINTS:
            spatial = spatial_snapshot(sim, {})
            alive_rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
            checkpoints[str(relative)] = {
                'landmark_pair': post,
                'landmark_pair_detected': detected,
                'spatial': spatial,
                'alive': int(alive_rows.size),
                'mean_alive_energy': float(np.mean(sim.entities.energy[alive_rows], dtype=np.float64)) if alive_rows.size else 0.0,
                'mean_alive_integrity': float(np.mean(sim.entities.integrity[alive_rows], dtype=np.float64)) if alive_rows.size else 0.0,
            }

    denominator = float(pair_count * PRIMARY_CONTACT_FOLLOWUP_STEPS)
    primary = float(contact_pair_ticks / denominator)
    detected_fraction = float(detected_pair_ticks / denominator)
    final_rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
    return {
        'landmark_pair_count': pair_count,
        'anchor_structural_strata': anchor_structural,
        PRIMARY_ENDPOINT: primary,
        'landmark_target_pair_detected_fraction_followup_1_256': detected_fraction,
        'landmark_target_pair_one_cell_contact_pair_ticks_followup_1_256': int(contact_pair_ticks),
        'landmark_target_pair_detected_pair_ticks_followup_1_256': int(detected_pair_ticks),
        'repeated_landmark_pair_targeted_steering_events_followup_1_1024': int(repeated_steering_events),
        'landmark_pair_coeligible_pair_ticks_followup_1_1024': int(coeligible_pair_ticks),
        'landmark_pair_reproduce_proposal_both_pair_ticks_followup_1_1024': int(proposal_both_pair_ticks),
        'landmark_pair_accepted_reproduce_both_pair_ticks_followup_1_1024': int(accepted_both_pair_ticks),
        'landmark_pair_joint_realization_count_followup_1_1024': int(joint_pair_realizations),
        'support_expression': support,
        'observer_checkpoints': checkpoints,
        'final_alive': int(final_rows.size),
        'births_from_landmark': int(births), 'deaths_from_landmark': int(deaths),
        'reproduction_accepted_from_landmark': int(reproduction_accepted),
        'harvested_energy_from_landmark': float(harvested_energy),
        'two_parent_birth_count_from_landmark': int(two_parent),
        'cross_structural_two_parent_birth_count_from_landmark': int(cross_two_parent),
        'final_mean_alive_energy': float(np.mean(sim.entities.energy[final_rows], dtype=np.float64)) if final_rows.size else 0.0,
        'final_mean_alive_integrity': float(np.mean(sim.entities.integrity[final_rows], dtype=np.float64)) if final_rows.size else 0.0,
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
            with CUT.bearing_expression_cut() as audit:
                source.step()
            if audit.steering_changed_rows > 0:
                exposure = {
                    'tick': tick,
                    'audit': _audit_identity(audit),
                    'pairs': _landmark_pairs(audit),
                    'scout_semantic_state': copy.deepcopy(source._full_checkpoint_state()),
                }
                break
        common_steps = int(source.tick)
    finally:
        _close(source)

    if exposure is None:
        record = {
            'schema': SEED_RESULT_SCHEMA, 'target_sha256': info['target_sha256'], 'seed': seed,
            'graph_initializer_sha256': graph_sha, 'effective_steering_exposure': False,
            'common_steps_executed': common_steps, 'first_effective_exposure_tick': None,
            'landmark_pair_count': 0, 'primary_delta': 0.0,
            'deltas': {'D_contact256': 0.0}, 'arms': None,
            'validity': {
                'same_enabled_common_prehistory': True,
                'no_effective_steering_by_fixed_window': common_steps == EXPOSURE_WINDOW_STEPS,
                'all_source_zero_rule_applied': True, 'seed_replacement_used': False,
                'window_extension_used': False, 'hidden_state_used_for_anchor': False,
            },
            'world_steps': common_steps, 'scientific_assessment_performed': False,
            'selection_qualification': False, 'V7_authorized': False,
        }
    else:
        metadata, checkpoint_record = read_checkpoint_bundle(rolling)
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
            pairs = tuple(tuple(int(x) for x in pair) for pair in exposure['pairs'])
            anchor_structural = OBS.anchor_structural_strata(t, pairs)
            t_stats, t_audit, t_two, t_cross = _step(t, treatment=True)
            c_stats, c_audit, c_two, c_cross = _step(c, treatment=False)
            if _audit_identity(t_audit) != exposure['audit'] or _audit_identity(c_audit) != exposure['audit']:
                raise RuntimeError('landmark natural candidate/action/target/current-detection audit drift')
            if _landmark_pairs(t_audit) != pairs or _landmark_pairs(c_audit) != pairs:
                raise RuntimeError('landmark stable target-pair identity drift')
            res_exact = RC.semantic_leaf_exact_report(t.last_resolutions, c.last_resolutions)
            if res_exact.get('passed') is not True:
                raise RuntimeError(f'landmark resolution drift: {res_exact}')
            intent_exact = _intent_non_direction_exact(t.last_intents, c.last_intents)
            if intent_exact.get('passed') is not True:
                raise RuntimeError(f'landmark non-direction intent drift: {intent_exact}')
            scout_exact = RC.semantic_leaf_exact_report(exposure['scout_semantic_state'], c._full_checkpoint_state())
            if scout_exact.get('passed') is not True:
                raise RuntimeError(f'control landmark failed exact scout replay: {scout_exact}')
            if t_two != c_two or t_cross != c_cross or int(t_stats.births) != int(c_stats.births):
                raise RuntimeError('landmark reproduction observer drift before causal downstream')

            mt = _branch_followup(
                t, pairs, treatment=True, landmark_stats=t_stats, landmark_audit=t_audit,
                landmark_two_parent=t_two, landmark_cross_two_parent=t_cross, anchor_structural=anchor_structural,
            )
            mc = _branch_followup(
                c, pairs, treatment=False, landmark_stats=c_stats, landmark_audit=c_audit,
                landmark_two_parent=c_two, landmark_cross_two_parent=c_cross, anchor_structural=anchor_structural,
            )
            primary = float(mt[PRIMARY_ENDPOINT]) - float(mc[PRIMARY_ENDPOINT])
            record = {
                'schema': SEED_RESULT_SCHEMA, 'target_sha256': info['target_sha256'], 'seed': seed,
                'graph_initializer_sha256': graph_sha, 'effective_steering_exposure': True,
                'common_steps_executed': common_steps, 'first_effective_exposure_tick': int(exposure['tick']),
                'landmark_pair_count': len(pairs), 'landmark_pairs': [list(x) for x in pairs],
                'landmark_anchor_audit': exposure['audit'], 'primary_delta': primary,
                'deltas': {
                    'D_contact256': primary,
                    'detected_contact_fraction_1_256': float(mt['landmark_target_pair_detected_fraction_followup_1_256'] - mc['landmark_target_pair_detected_fraction_followup_1_256']),
                    'repeated_targeted_steering_events': float(mt['repeated_landmark_pair_targeted_steering_events_followup_1_1024'] - mc['repeated_landmark_pair_targeted_steering_events_followup_1_1024']),
                    'coeligible_pair_ticks': float(mt['landmark_pair_coeligible_pair_ticks_followup_1_1024'] - mc['landmark_pair_coeligible_pair_ticks_followup_1_1024']),
                    'accepted_reproduce_both_pair_ticks': float(mt['landmark_pair_accepted_reproduce_both_pair_ticks_followup_1_1024'] - mc['landmark_pair_accepted_reproduce_both_pair_ticks_followup_1_1024']),
                    'joint_pair_realizations': float(mt['landmark_pair_joint_realization_count_followup_1_1024'] - mc['landmark_pair_joint_realization_count_followup_1_1024']),
                    'final_alive': float(mt['final_alive'] - mc['final_alive']),
                    'births_from_landmark': float(mt['births_from_landmark'] - mc['births_from_landmark']),
                    'deaths_from_landmark': float(mt['deaths_from_landmark'] - mc['deaths_from_landmark']),
                    'reproduction_accepted_from_landmark': float(mt['reproduction_accepted_from_landmark'] - mc['reproduction_accepted_from_landmark']),
                    'two_parent_birth_count_from_landmark': float(mt['two_parent_birth_count_from_landmark'] - mc['two_parent_birth_count_from_landmark']),
                    'cross_structural_two_parent_birth_count_from_landmark': float(mt['cross_structural_two_parent_birth_count_from_landmark'] - mc['cross_structural_two_parent_birth_count_from_landmark']),
                },
                'arms': {ARM_T: mt, ARM_C: mc},
                'validity': {
                    'same_enabled_common_prehistory': True, 'rolling_tick_start_checkpoint_exact': True,
                    'same_enabled_branch_config': True, 'branch_configs_equal_expected_replay_config': True,
                    'branch_prestate_semantic_exact': True, 'anchor_audit_exact_source_T_C': True,
                    'landmark_non_direction_intents_exact': True, 'landmark_resolutions_exact': True,
                    'control_landmark_exact_to_discarded_common_scout': True,
                    'structural_class_used_only_as_secondary_observer': True,
                    'hidden_state_used_for_anchor': False, 'post_treatment_survival_used_as_primary_conditioner': False,
                    'seed_replacement_used': False, 'window_extension_used': False,
                },
                'world_steps': common_steps + 2 * (1 + POST_LANDMARK_FOLLOWUP_STEPS),
                'scientific_assessment_performed': False, 'selection_qualification': False, 'V7_authorized': False,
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
    if result_root.resolve() != RESULT_ROOT.resolve() or log_dir.resolve() != LOG_ROOT.resolve():
        raise ValueError('run-panel requires frozen result/log roots')
    if max_workers not in (0, 16):
        raise ValueError('max-workers must be 0 or 16')
    if result_root.exists() or log_dir.exists():
        raise FileExistsError('formal result/log root exists; no rerun')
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
            if rc is None: continue
            out.close(); err.close(); active.pop(seed)
            if rc != 0 and failure is None: failure = (seed, int(rc))
            elif rc == 0: completed.append(seed)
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
        if pending or active: time.sleep(0.2)
    finals = [result_root / f'seed_{seed}' / 'seed_result.json' for seed in SEEDS]
    partials = list(result_root.glob('_partial_seed_*'))
    if len(completed) != len(SEEDS) or partials or not all(path.is_file() for path in finals):
        raise RuntimeError('panel completeness failed')
    world_steps = sum(int(json.loads(path.read_text())['world_steps']) for path in finals)
    if world_steps > MAXIMUM_TOTAL_WORLD_STEPS:
        raise RuntimeError('panel world-step budget exceeded')
    execution = {
        'schema': EXECUTION_SCHEMA, 'target_sha256': info['target_sha256'],
        'requested_max_workers': max_workers, 'resolved_max_workers': workers,
        'completed_source_count': len(completed), 'expected_source_count': len(SEEDS),
        'partial_source_count': 0, 'world_steps_observed': world_steps,
        'world_step_budget': MAXIMUM_TOTAL_WORLD_STEPS, 'scientific_assessment_performed': False,
        'automatic_resume_rerun_overwrite': False,
    }
    (result_root / 'execution.json').write_text(json.dumps(execution, ensure_ascii=False, indent=2) + '\n')
    return execution


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('run-seed'); s.add_argument('--target', required=True, type=Path); s.add_argument('--result-root', required=True, type=Path); s.add_argument('--seed', required=True, type=int)
    p = sub.add_parser('run-panel'); p.add_argument('--target', required=True, type=Path); p.add_argument('--result-root', type=Path, default=RESULT_ROOT); p.add_argument('--log-dir', type=Path, default=LOG_ROOT); p.add_argument('--max-workers', required=True, type=int, choices=(0,16))
    args = ap.parse_args()
    if args.cmd == 'run-seed':
        result = run_seed(target=args.target.resolve(), result_root=args.result_root.resolve(), seed=args.seed)
        print(json.dumps({'seed': args.seed, 'record_sha256': result['record_sha256']}))
    else:
        print(json.dumps(_launch_panel(target=args.target.resolve(), result_root=args.result_root.resolve(), log_dir=args.log_dir.resolve(), max_workers=args.max_workers)))


if __name__ == '__main__':
    main()
