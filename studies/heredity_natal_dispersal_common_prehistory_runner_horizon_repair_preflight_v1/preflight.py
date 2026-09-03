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
FORMAL_DIR = PROJECT / 'studies/heredity_natal_dispersal_common_prehistory_causal_panel_v1'
FORMAL_RUNNER = FORMAL_DIR / 'run_panel.py'
FORMAL_TARGET = FORMAL_DIR / 'target.json'
OLD_PREEXEC = FORMAL_DIR / 'preexec_integration.py'
REVIEW = PROJECT / 'studies/heredity_natal_dispersal_common_prehistory_runner_horizon_repair_review_v1/review.json'
HALT = PROJECT / 'studies/heredity_natal_dispersal_common_prehistory_execution_halt_v1/report.json'
for p in (PROJECT / 'src', FORMAL_DIR):
    sys.path.insert(0, str(p))

from se.checkpointing import read_checkpoint_bundle
from se.runtime.sim import Simulation

SCHEMA = 'subjectevolution-natal-dispersal-common-prehistory-runner-horizon-repair-preflight-v1'
CLASSIFICATION = 'EXPECTED_REPLAY_CONFIG_FULL_RUNNER_MECHANICALLY_QUALIFIED_FRESH_REPLACEMENT_PREREGISTRATION_NEXT_NO_414_REUSE'
NEXT = 'PREREGISTER_INHERITED_NATAL_DISPERSAL_COMMON_PREHISTORY_CAUSAL_PANEL_V2'
MECHANICAL_SEED = 17
HALT_CANONICAL = 'adcd5d45608f3c218d0113242d117e39ee373ccdb8cea78c79394b6e40f10a24'
HALT_FILE_SHA = '86edba644f411ecdaa8e171593af3924d032ab59c581549030ce7a4cedc083ec'
REVIEW_CANONICAL = '065312dace35f3efff26e320da5155262e3506b4c9992aac5a9d0d41c7e080c1'
REVIEW_FILE_SHA = 'caf046d23dc9ca68dd74d431ae789cb1d9b2d97473105624cad05286b10257ea'
TARGET_CANONICAL = '9f9d71b3f220dafcaf8b85cbb47365b834d80783a775d307d60c26a1b98c9bea'
TARGET_FILE_SHA = '0c70a634ca62f35b7025fe8abb5414ce685007e1cd5b1950c2aba574eacd3cb7'
FORMAL_RUNNER_SHA = '6402aa91ff5c64d800db017fbb75ce3fa12b5709211230e5383b79072a0e89b5'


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


def expected_replay_config(source_cfg, *, until_tick: int):
    target = int(until_tick)
    return replace(source_cfg, run=replace(source_cfg.run, ticks=target))


def _mask_newborn_rows_exact(t: Simulation, c: Simulation, rows: np.ndarray, parity_module) -> tuple[bool, int, str | None]:
    left = copy.deepcopy(t._full_checkpoint_state())
    right = copy.deepcopy(c._full_checkpoint_state())
    rows = np.asarray(rows, dtype=np.int32)
    capacity = int(t.entities.alive.size)
    le = left['entities']; re = right['entities']
    for name, value in vars(le).items():
        other = getattr(re, name, None)
        if isinstance(value, np.ndarray) and isinstance(other, np.ndarray) and value.ndim >= 1 and value.shape == other.shape and value.shape[0] == capacity:
            value[rows] = other[rows]
    report = parity_module.RC.semantic_leaf_exact_report(left, right)
    return bool(report.get('passed')), int(report.get('semantic_leaf_count', 0)), report.get('path') or report.get('reason')


def build_report() -> dict[str, Any]:
    if sha(HALT) != HALT_FILE_SHA or sha(REVIEW) != REVIEW_FILE_SHA or sha(FORMAL_TARGET) != TARGET_FILE_SHA or sha(FORMAL_RUNNER) != FORMAL_RUNNER_SHA:
        raise ValueError('frozen repair authority identity drift')
    halt = json.loads(HALT.read_text()); review = json.loads(REVIEW.read_text()); target = json.loads(FORMAL_TARGET.read_text())
    if halt.get('audit_canonical_sha256') != HALT_CANONICAL or review.get('review_canonical_sha256') != REVIEW_CANONICAL or target.get('canonical_sha256') != TARGET_CANONICAL:
        raise ValueError('frozen repair authority canonical drift')
    if halt['scientific_boundary']['414xxx_rerun_authorized'] is not False:
        raise ValueError('414 reuse boundary drift')

    formal = _load('natal_horizon_repair_formal_frozen', FORMAL_RUNNER)
    source_ticks = int(formal.EXPOSURE_WINDOW_STEPS + formal.POST_LANDMARK_FOLLOWUP_STEPS + 1)
    cfg = formal.build_config(MECHANICAL_SEED, ticks=source_ticks)
    if int(cfg.run.seed) in formal.SEEDS:
        raise AssertionError('mechanical seed overlaps consumed panel')

    with tempfile.TemporaryDirectory(prefix='se-natal-horizon-repair-') as td:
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
        parent_ids: set[int] = set()
        try:
            for _ in range(int(formal.EXPOSURE_WINDOW_STEPS)):
                tick = int(source.tick)
                source.save_full_checkpoint(rolling)
                with formal.CUT.natal_dispersal_expression_cut() as cut_audit:
                    source.step()
                common_steps += 1
                if cut_audit.rows != int(source.last_birth_allocation.size):
                    raise AssertionError('common cut rows disagree with committed births')
                if int(source.last_birth_allocation.size) > 0:
                    anchor = tick
                    scout_state = copy.deepcopy(source._full_checkpoint_state())
                    parent_ids = set(int(v) for v in formal.acting_parent_entity_ids(source.last_birth_allocation))
                    break
            if anchor is None or scout_state is None or not parent_ids:
                raise AssertionError('nonfresh formal-config fixture found no accepted birth')
        finally:
            _close(source)

        meta, state = read_checkpoint_bundle(rolling)
        source_cfg = state['config']
        if int(meta['tick']) != anchor or int(state['simulation']['tick']) != anchor:
            raise AssertionError('rolling checkpoint not anchor tick-start')
        if source_cfg != cfg:
            raise AssertionError('checkpoint source config drift before replay')
        final_tick = int(anchor) + 1 + int(formal.POST_LANDMARK_FOLLOWUP_STEPS)
        expected = expected_replay_config(source_cfg, until_tick=final_tick)

        t = Simulation.from_checkpoint(rolling, root / 'T', backend='cpu', until_tick=final_tick)
        c = Simulation.from_checkpoint(rolling, root / 'C', backend='cpu', until_tick=final_tick)
        wrong = Simulation.from_checkpoint(rolling, root / 'wrong_horizon', backend='cpu', until_tick=final_tick + 1)
        try:
            formal.RC.assert_builtin_resolver(t); formal.RC.assert_builtin_resolver(c); formal.RC.assert_builtin_resolver(wrong)
            config_facts = {
                'T_equals_C': t.cfg == c.cfg,
                'T_equals_expected_replay_config': t.cfg == expected,
                'C_equals_expected_replay_config': c.cfg == expected,
                'T_raw_equals_checkpoint_source_config': t.cfg == source_cfg,
                'wrong_horizon_replay_rejected_by_expected_config': wrong.cfg != expected,
            }
            semantic_drift = replace(
                expected,
                entities=replace(expected.entities, natal_dispersal_max_distance=float(expected.entities.natal_dispersal_max_distance) + 0.25),
            )
            config_facts['model_semantic_drift_rejected_by_expected_config'] = semantic_drift != expected and t.cfg != semantic_drift
            expected_config_facts = {
                'T_equals_C': True,
                'T_equals_expected_replay_config': True,
                'C_equals_expected_replay_config': True,
                'T_raw_equals_checkpoint_source_config': False,
                'wrong_horizon_replay_rejected_by_expected_config': True,
                'model_semantic_drift_rejected_by_expected_config': True,
            }
            if config_facts != expected_config_facts:
                raise AssertionError(f'replay config qualification failed: {config_facts}')

            pre_exact = formal.RC.semantic_leaf_exact_report(t._full_checkpoint_state(), c._full_checkpoint_state())
            if pre_exact.get('passed') is not True:
                raise AssertionError(f'branch prestate drift: {pre_exact}')
            preexisting_rows = np.flatnonzero(t.entities.alive).astype(np.int32)

            t_stats, t_batches, t_audit, t_two, t_cross = formal._step_treatment(t)
            c_stats, c_batches, c_cut, c_two, c_cross = formal._step_control(c)
            alloc_exact = formal.RC.semantic_leaf_exact_report(t.last_birth_allocation, c.last_birth_allocation)
            if alloc_exact.get('passed') is not True:
                raise AssertionError(f'landmark allocation drift: {alloc_exact}')
            scout_exact = formal.RC.semantic_leaf_exact_report(scout_state, c._full_checkpoint_state())
            if scout_exact.get('passed') is not True:
                raise AssertionError(f'control failed exact common-scout replay: {scout_exact}')
            slots_t = np.asarray(t.last_birth_allocation.slots, dtype=np.int32)
            slots_c = np.asarray(c.last_birth_allocation.slots, dtype=np.int32)
            if not np.array_equal(slots_t, slots_c):
                raise AssertionError('newborn slot drift')
            if not np.array_equal(t.entities.genotype[slots_t], c.entities.genotype[slots_c], equal_nan=True):
                raise AssertionError('newborn genotype drift')
            parentage_exact = (
                np.array_equal(t.entities.genetic_parent_count, c.entities.genetic_parent_count)
                and np.array_equal(t.entities.genetic_parent_entity_ids, c.entities.genetic_parent_entity_ids)
                and np.array_equal(t.entities.genetic_parent_subject_ids, c.entities.genetic_parent_subject_ids)
            )
            if not parentage_exact:
                raise AssertionError('parentage drift')
            if not formal._preexisting_rows_exact(t, c, preexisting_rows):
                raise AssertionError('treatment leaked into preexisting entity rows')
            if t_two != c_two or t_cross != c_cross:
                raise AssertionError('two-parent observer drift')
            masked_ok, masked_leaves, masked_first = _mask_newborn_rows_exact(t, c, slots_t, formal)
            if not masked_ok:
                raise AssertionError(f'landmark difference leaked outside newborn rows: {masked_first}')
            if int(t_stats.births) != int(c_stats.births) or int(t_stats.births) != int(t.last_birth_allocation.size):
                raise AssertionError('birth stats drift')
            if int(c_cut.rows) != int(c.last_birth_allocation.size) or c_cut.calls <= 0:
                raise AssertionError('continued expression cut did not cover landmark births')

            allowed_newborn_diffs = {}
            for name in ('x', 'y', 'energy'):
                allowed_newborn_diffs[name] = int(np.count_nonzero(getattr(t.entities, name)[slots_t] != getattr(c.entities, name)[slots_c]))

            unsigned = {
                'schema': SCHEMA,
                'classification': CLASSIFICATION,
                'frozen_authority': {
                    'halt_canonical_sha256': HALT_CANONICAL,
                    'halt_file_sha256': HALT_FILE_SHA,
                    'review_canonical_sha256': REVIEW_CANONICAL,
                    'review_file_sha256': REVIEW_FILE_SHA,
                    'v0_514_target_canonical_sha256': TARGET_CANONICAL,
                    'v0_514_target_file_sha256': TARGET_FILE_SHA,
                    'v0_514_runner_file_sha256': FORMAL_RUNNER_SHA,
                    'v0_514_artifacts_modified': False,
                    '414xxx_rerun_resume_replacement': False,
                },
                'mechanical_fixture': {
                    'seed': MECHANICAL_SEED,
                    'seed_is_consumed_or_future_panel_seed': False,
                    'formal_config_surface_reused': True,
                    'source_config_ticks': int(source_cfg.run.ticks),
                    'anchor_tick': int(anchor),
                    'common_steps_executed': int(common_steps),
                    'declared_final_tick': int(final_tick),
                    'checkpoint_state_sha256': meta['state_sha256'],
                    'graph_initializer_sha256': graph_sha,
                    'simulation_instances': 4,
                    'world_step_calls': int(common_steps + 2),
                },
                'replay_config_contract': {
                    'allowed_override_set': ['run.ticks <- declared final_tick'],
                    **config_facts,
                    'wrong_horizon_actual_ticks': int(wrong.cfg.run.ticks),
                    'expected_replay_ticks': int(expected.run.ticks),
                    'all_other_config_fields_exact_by_full_dataclass_equality': True,
                },
                'full_runner_landmark_contract': {
                    'branch_prestate_semantic_exact': True,
                    'branch_prestate_semantic_leaf_count': int(pre_exact.get('semantic_leaf_count', 0)),
                    'control_exact_common_scout_replay': True,
                    'landmark_allocation_exact': True,
                    'landmark_allocation_semantic_leaf_count': int(alloc_exact.get('semantic_leaf_count', 0)),
                    'newborn_slots_exact': True,
                    'newborn_genotype_exact': True,
                    'parentage_exact': True,
                    'preexisting_entity_rows_exact': True,
                    'two_parent_observer_exact': True,
                    'cross_structural_two_parent_observer_exact': True,
                    'masked_newborn_rows_full_world_semantic_exact': True,
                    'masked_newborn_rows_full_world_semantic_leaf_count': masked_leaves,
                    'allowed_newborn_direct_difference_counts': allowed_newborn_diffs,
                    'control_cut_calls': int(c_cut.calls),
                    'control_cut_rows': int(c_cut.rows),
                },
                'execution_boundary': {
                    'fresh_scientific_runs': 0,
                    'fresh_scientific_panel_steps': 0,
                    'D_mix_computed': False,
                    'scientific_assessment_performed': False,
                    'future_seed_family_selected': False,
                    'Selection_authorized': False,
                    'V7_authorized': False,
                },
                'science_contract_unchanged': {
                    'max_distance_world_units': float(formal.NATAL_MAX_DISTANCE),
                    'energy_per_distance': float(formal.NATAL_ENERGY_PER_DISTANCE),
                    'exposure_window_steps': int(formal.EXPOSURE_WINDOW_STEPS),
                    'followup_steps': int(formal.POST_LANDMARK_FOLLOWUP_STEPS),
                    'primary_endpoint': str(formal.PRIMARY_ENDPOINT),
                    'scientific_parameter_changes': False,
                },
                'next_component': NEXT,
                'claim_boundary': 'Mechanical runner-repair qualification only. It proves the expected replay config validity contract and revalidates the landmark branch boundary under a nonfresh fixture. It does not rescue or rerun 414xxx and does not establish natal-dispersal scientific benefit. A new fresh replacement preregistration is required next.',
            }
            return {**unsigned, 'report_canonical_sha256': canonical(unsigned)}
        finally:
            _close(t); _close(c); _close(wrong)


def main() -> None:
    report = build_report()
    out = STUDY / 'report.json'
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({
        'classification': report['classification'],
        'anchor_tick': report['mechanical_fixture']['anchor_tick'],
        'world_steps': report['mechanical_fixture']['world_step_calls'],
        'config_exact': report['replay_config_contract']['T_equals_expected_replay_config'],
        'wrong_horizon_rejected': report['replay_config_contract']['wrong_horizon_replay_rejected_by_expected_config'],
        'masked_exact': report['full_runner_landmark_contract']['masked_newborn_rows_full_world_semantic_exact'],
        'canonical_sha256': report['report_canonical_sha256'],
    }))


if __name__ == '__main__':
    main()
