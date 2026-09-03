from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import sys
import tempfile
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
RUNNER = STUDY / 'run_panel.py'
REPAIR_PREFLIGHT = PROJECT / 'studies/heredity_natal_dispersal_common_prehistory_runner_horizon_repair_preflight_v1/report.json'
REPAIR_PREFLIGHT_CANONICAL = '683e7388f492c25acfbe2caae4cf43d8271ea20d097a8d96b7c6243dee341560'
REPAIR_PREFLIGHT_FILE_SHA = '5f207514e7fa7b82aa3cbc9fadce2737492575253c0cc65a6420fd33b679ab92'
MECHANICAL_SEED = 17
SCHEMA = 'subjectevolution-natal-dispersal-common-prehistory-v2-full-runner-preexec-v1'

for p in (PROJECT / 'src', STUDY):
    sys.path.insert(0, str(p))

from se.checkpointing import read_checkpoint_bundle
from se.runtime.sim import Simulation


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f'cannot load {path}')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _close(sim: Simulation) -> None:
    sim.metrics.close(); sim.evolution_progress.close(); sim.knowledge.close()


def _mask_newborn_rows_exact(t: Simulation, c: Simulation, rows: np.ndarray, formal) -> tuple[bool, int, str | None]:
    left = copy.deepcopy(t._full_checkpoint_state())
    right = copy.deepcopy(c._full_checkpoint_state())
    rows = np.asarray(rows, dtype=np.int32)
    capacity = int(t.entities.alive.size)
    le = left['entities']; re = right['entities']
    for name, value in vars(le).items():
        other = getattr(re, name, None)
        if isinstance(value, np.ndarray) and isinstance(other, np.ndarray) and value.ndim >= 1 and value.shape == other.shape and value.shape[0] == capacity:
            value[rows] = other[rows]
    report = formal.RC.semantic_leaf_exact_report(left, right)
    return bool(report.get('passed')), int(report.get('semantic_leaf_count', 0)), report.get('path') or report.get('reason')


def build_report() -> dict[str, Any]:
    if sha(REPAIR_PREFLIGHT) != REPAIR_PREFLIGHT_FILE_SHA or json.loads(REPAIR_PREFLIGHT.read_text()).get('report_canonical_sha256') != REPAIR_PREFLIGHT_CANONICAL:
        raise ValueError('v0.517 repair preflight identity drift')
    formal = _load('natal_v2_preexec_runner', RUNNER)
    if MECHANICAL_SEED in formal.SEEDS:
        raise AssertionError('mechanical seed overlaps v2 fresh panel')
    if formal.SEEDS != tuple(range(418101, 418133)):
        raise AssertionError('v2 seed family drift')
    source_ticks = int(formal.EXPOSURE_WINDOW_STEPS + formal.POST_LANDMARK_FOLLOWUP_STEPS + 1)
    cfg = formal.build_config(MECHANICAL_SEED, ticks=source_ticks)

    with tempfile.TemporaryDirectory(prefix='se-natal-v2-preexec-') as td:
        root = Path(td)
        source = Simulation(cfg, root / 'common_source', backend='cpu')
        formal.RC.assert_builtin_resolver(source)
        natural = formal.RC.natural_module()
        initial = np.flatnonzero(source.entities.alive).astype(np.int32)
        graph_sha = natural.randomize_graph_structure(source.subject_vm, initial, seed=MECHANICAL_SEED)
        rolling = root / 'tick_start.sechk'
        anchor = None
        common_steps = 0
        scout_state = None
        try:
            for _ in range(int(formal.EXPOSURE_WINDOW_STEPS)):
                tick = int(source.tick)
                source.save_full_checkpoint(rolling)
                with formal.CUT.natal_dispersal_expression_cut() as audit:
                    source.step()
                common_steps += 1
                if audit.rows != int(source.last_birth_allocation.size):
                    raise AssertionError('common cut rows disagree with births')
                if int(source.last_birth_allocation.size) > 0:
                    anchor = tick
                    scout_state = copy.deepcopy(source._full_checkpoint_state())
                    break
            if anchor is None or scout_state is None:
                raise AssertionError('v2 nonfresh preexec found no accepted birth')
        finally:
            _close(source)

        meta, record = read_checkpoint_bundle(rolling)
        source_cfg = record['config']
        if int(meta['tick']) != anchor or int(record['simulation']['tick']) != anchor or source_cfg != cfg:
            raise AssertionError('v2 rolling checkpoint/source config drift')
        final_tick = int(anchor) + 1 + int(formal.POST_LANDMARK_FOLLOWUP_STEPS)
        expected = formal.expected_replay_config(source_cfg, final_tick=final_tick)
        t = Simulation.from_checkpoint(rolling, root / 'T', backend='cpu', until_tick=final_tick)
        c = Simulation.from_checkpoint(rolling, root / 'C', backend='cpu', until_tick=final_tick)
        wrong = Simulation.from_checkpoint(rolling, root / 'wrong', backend='cpu', until_tick=final_tick + 1)
        try:
            formal.RC.assert_builtin_resolver(t); formal.RC.assert_builtin_resolver(c); formal.RC.assert_builtin_resolver(wrong)
            t_expected = t.cfg == expected
            c_expected = c.cfg == expected
            wrong_rejected = wrong.cfg != expected
            semantic_drift = replace(expected, entities=replace(expected.entities, natal_dispersal_max_distance=float(expected.entities.natal_dispersal_max_distance) + 0.25))
            semantic_rejected = t.cfg != semantic_drift
            if not (t.cfg == c.cfg and t_expected and c_expected and wrong_rejected and semantic_rejected and t.cfg != source_cfg):
                raise AssertionError('v2 expected replay config gate failed')

            pre = formal.RC.semantic_leaf_exact_report(t._full_checkpoint_state(), c._full_checkpoint_state())
            if pre.get('passed') is not True: raise AssertionError(f'branch prestate drift: {pre}')
            preexisting = np.flatnonzero(t.entities.alive).astype(np.int32)
            t_stats, _, _, t_two, t_cross = formal._step_treatment(t)
            c_stats, _, c_cut, c_two, c_cross = formal._step_control(c)
            alloc = formal.RC.semantic_leaf_exact_report(t.last_birth_allocation, c.last_birth_allocation)
            if alloc.get('passed') is not True: raise AssertionError(f'allocation drift: {alloc}')
            scout = formal.RC.semantic_leaf_exact_report(scout_state, c._full_checkpoint_state())
            if scout.get('passed') is not True: raise AssertionError(f'control scout replay drift: {scout}')
            slots_t = np.asarray(t.last_birth_allocation.slots, dtype=np.int32)
            slots_c = np.asarray(c.last_birth_allocation.slots, dtype=np.int32)
            slots_exact = np.array_equal(slots_t, slots_c)
            genotype_exact = slots_exact and np.array_equal(t.entities.genotype[slots_t], c.entities.genotype[slots_c], equal_nan=True)
            parentage_exact = np.array_equal(t.entities.genetic_parent_count, c.entities.genetic_parent_count) and np.array_equal(t.entities.genetic_parent_entity_ids, c.entities.genetic_parent_entity_ids) and np.array_equal(t.entities.genetic_parent_subject_ids, c.entities.genetic_parent_subject_ids)
            preexisting_exact = formal._preexisting_rows_exact(t, c, preexisting)
            masked_exact, masked_leaves, masked_first = _mask_newborn_rows_exact(t, c, slots_t, formal)
            observer_exact = (t_two == c_two and t_cross == c_cross)
            if not (slots_exact and genotype_exact and parentage_exact and preexisting_exact and masked_exact and observer_exact):
                raise AssertionError(f'v2 landmark identity failed: slots={slots_exact} genotype={genotype_exact} parentage={parentage_exact} preexisting={preexisting_exact} masked={masked_exact} observer={observer_exact} first={masked_first}')
            if int(c_cut.rows) != int(c.last_birth_allocation.size) or c_cut.calls <= 0 or int(t_stats.births) != int(c_stats.births):
                raise AssertionError('v2 cut/birth landmark accounting drift')

            unsigned = {
                'schema': SCHEMA,
                'status': 'PASS',
                'mechanical_seed': MECHANICAL_SEED,
                'mechanical_seed_is_panel_seed': False,
                'v2_seed_family': '418xxx',
                'source_config_ticks': int(source_cfg.run.ticks),
                'anchor_tick': int(anchor),
                'common_steps_executed': int(common_steps),
                'declared_final_tick': int(final_tick),
                'checkpoint_state_sha256': meta['state_sha256'],
                'graph_initializer_sha256': graph_sha,
                'same_enabled_config_both_branches': t.cfg == c.cfg,
                'T_equals_expected_replay_config': t_expected,
                'C_equals_expected_replay_config': c_expected,
                'raw_branch_equals_checkpoint_source_config': t.cfg == source_cfg,
                'wrong_horizon_actual_ticks': int(wrong.cfg.run.ticks),
                'wrong_horizon_rejected': wrong_rejected,
                'model_semantic_drift_rejected': semantic_rejected,
                'branch_prestate_semantic_exact': True,
                'branch_prestate_semantic_leaf_count': int(pre.get('semantic_leaf_count', 0)),
                'control_exact_common_scout_replay': True,
                'landmark_allocation_exact': True,
                'landmark_allocation_semantic_leaf_count': int(alloc.get('semantic_leaf_count', 0)),
                'landmark_genotype_full_exact': genotype_exact,
                'landmark_parentage_arrays_exact': parentage_exact,
                'preexisting_entity_rows_exact': preexisting_exact,
                'two_parent_observer_exact': observer_exact,
                'masked_newborn_rows_full_world_semantic_exact': masked_exact,
                'masked_newborn_rows_full_world_semantic_leaf_count': masked_leaves,
                'control_cut_calls': int(c_cut.calls),
                'control_cut_rows': int(c_cut.rows),
                'mechanical_simulation_instances': 4,
                'mechanical_world_step_calls': int(common_steps + 2),
                'fresh_scientific_runs': 0,
                'fresh_scientific_panel_steps': 0,
                'future_panel_seed_read': False,
                'D_mix_computed': False,
                'scientific_assessment_performed': False,
                'repair_preflight_canonical_sha256': REPAIR_PREFLIGHT_CANONICAL,
                'v2_runner_file_sha256': sha(RUNNER),
                'claim_boundary': 'Nonfresh v2 apparatus pre-execution validation only. It validates the repaired expected-replay-config gate and landmark identity without running 418xxx or computing D_mix.',
            }
            return {**unsigned, 'canonical_sha256': canonical(unsigned)}
        finally:
            _close(t); _close(c); _close(wrong)


def main() -> None:
    report = build_report()
    out = STUDY / 'preexec_integration.json'
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'status': report['status'], 'anchor_tick': report['anchor_tick'], 'config_exact': report['T_equals_expected_replay_config'], 'wrong_horizon_rejected': report['wrong_horizon_rejected'], 'masked_exact': report['masked_newborn_rows_full_world_semantic_exact'], 'mechanical_world_steps': report['mechanical_world_step_calls'], 'canonical_sha256': report['canonical_sha256']}))


if __name__ == '__main__':
    main()
