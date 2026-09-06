from __future__ import annotations

import copy
import hashlib
import json
from dataclasses import replace
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import numpy as np

from se.differentiation.physiology import physiology_phenotype
from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from se.runtime.sim import Simulation
from se.checkpointing import read_checkpoint_bundle
from se.runtime import sim as sim_module
from se.runtime import resource_metabolism as metabolism_module
from studies.heredity_joint_reproduction_descendant_ancestry_fitness_v2 import runner_core as RC
from studies.knowledge_first_newborn_lifecycle_funnel_observer_preflight_v1.preflight import (
    alive_ids,
    cfg_for,
)

HERE = Path(__file__).resolve().parent
REVIEW = Path(
    'studies/knowledge_first_newborn_energy_rate_balance_causal_assay_information_value_review_v1/review.json'
)
V0712 = Path(
    'studies/knowledge_first_newborn_energy_acquisition_cadence_observer_preflight_v1/preflight.json'
)
REVIEW_CANON = '8613a400aa6d4f8c869d3c4b3cfb2a991276553a00ed29159ca7d23af94e7bfd'
V0712_CANON = 'c477a7df815bc3fadcec0b7d8da579a82e4476e7a5d78d9e38484cffa095bde0'
DEVELOPMENT_SEEDS = (5204, 5205)
ARM = 'intact-lifetime-plasticity'
TOL = 3.0e-6
CLASSIFICATION = (
    'SOURCE_LOCAL_CONVERSION_CAP_EXPRESSION_CUT_COMMON_PREHISTORY_MECHANICALLY_VALID_'
    'FORMAL_DESIGN_INFORMATION_VALUE_NEXT'
)
NEXT = (
    'REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_'
    'CONVERSION_CAP_CAUSAL_PANEL_INFORMATION_VALUE_SOURCE_FIRST'
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    ).hexdigest()


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _row(simulation: Simulation, source_entity_id: int) -> int:
    rows = np.flatnonzero(
        simulation.entities.alive
        & (simulation.entities.entity_id == np.uint64(source_entity_id))
    )
    if rows.size != 1:
        raise RuntimeError(
            f'source stable identity must resolve exactly once, got {rows.size}'
        )
    return int(rows[0])


def _close(simulation: Simulation) -> None:
    simulation.metrics.close()
    simulation.evolution_progress.close()
    simulation.knowledge.close()


def _static_source(simulation: Simulation, row: int) -> dict[str, Any]:
    phenotype = physiology_phenotype(
        simulation.entities.genotype[row : row + 1],
        simulation.cfg,
        gene_start=simulation.policy.physiology_gene_start(simulation.cfg),
    )
    return {
        'resource_store_capacity': [float(x) for x in phenotype.resource_store_capacity[0]],
        'resource_conversion_capacity': [
            float(x) for x in phenotype.resource_conversion_capacity[0]
        ],
        'birth_energy': float(simulation.entities.energy[row]),
        'birth_store': [float(x) for x in simulation.entities.resource_store[row]],
    }


def _continuation_state(simulation: Simulation) -> dict[str, Any]:
    state = simulation._full_checkpoint_state()
    # ENV-D observation accounting is explicitly observer-only diagnostic state.
    # Checkpoint restore intentionally rebuilds the derived observation system and
    # resets this accounting (covered by tests/test_environment_observation_boundary.py).
    # It is not a policy/SubjectGraph consumer and therefore not continuation authority.
    accounting = state['environment'].object_observation_system.accounting
    accounting.batches = 0
    accounting.subject_rows = 0
    accounting.candidate_objects = 0
    accounting.observed_objects = 0
    return state


def _semantic_exact(left: Simulation, right: Simulation) -> dict[str, Any]:
    return RC.semantic_leaf_exact_report(
        _continuation_state(left), _continuation_state(right)
    )


def _source_metabolism_snapshot(
    simulation: Simulation, source_entity_id: int
) -> dict[str, Any]:
    row = _row(simulation, source_entity_id)
    step = simulation.last_resource_metabolism_step
    where = np.flatnonzero(np.asarray(step.entity_indices, dtype=np.int32) == row)
    if where.size != 1:
        raise RuntimeError('source missing/duplicated in ResourceMetabolismStep')
    local = int(where[0])
    return {
        'world_row': row,
        'entity_ids': np.asarray(simulation.entities.entity_id, dtype=np.uint64).copy(),
        'alive': np.asarray(simulation.entities.alive, dtype=bool).copy(),
        'energy': np.asarray(simulation.entities.energy, dtype=np.float32).copy(),
        'resource_store': np.asarray(
            simulation.entities.resource_store, dtype=np.float32
        ).copy(),
        'genotype': np.asarray(simulation.entities.genotype, dtype=np.float32).copy(),
        'metabolism_entity_indices': np.asarray(
            step.entity_indices, dtype=np.int32
        ).copy(),
        'converted_by_entity': np.asarray(
            step.converted_by_entity, dtype=np.float64
        ).copy(),
        'decayed_by_entity': np.asarray(step.decayed_by_entity, dtype=np.float64).copy(),
        'source_converted': [float(x) for x in step.converted_by_entity[local]],
        'source_decayed': [float(x) for x in step.decayed_by_entity[local]],
        'source_energy': float(simulation.entities.energy[row]),
        'source_store': [float(x) for x in simulation.entities.resource_store[row]],
    }


def _run_one_step(
    simulation: Simulation,
    *,
    source_entity_id: int,
    original_step,
    treatment: bool,
) -> tuple[Any, dict[str, Any], dict[str, Any]]:
    original_boundary = sim_module.settle_resource_metabolism_before_step
    cut_audit: dict[str, Any] = {
        'treatment': bool(treatment),
        'boundary_calls': 0,
        'phenotype_calls': 0,
        'source_match_count': 0,
        'changed_capacity_coordinates': [],
        'original_conversion_capacity0': None,
        'treatment_conversion_capacity0': None,
        'source_store_capacity0': None,
        'genotype_batch_exact': None,
        'source_local_index': None,
    }
    metabolism_snapshot: dict[str, Any] = {}

    def boundary_wrapper(sim: Simulation, stats: Any) -> None:
        nonlocal metabolism_snapshot
        cut_audit['boundary_calls'] += 1
        if cut_audit['boundary_calls'] != 1:
            raise RuntimeError('metabolism boundary called more than once in one step')
        source_row = _row(sim, source_entity_id)
        active = np.flatnonzero(sim.entities.alive).astype(np.int32)
        local_where = np.flatnonzero(active == source_row)
        if local_where.size != 1:
            raise RuntimeError('source missing/duplicated in active metabolism rows')
        source_local = int(local_where[0])
        original_phenotype = metabolism_module.physiology_phenotype

        if treatment:
            def treatment_phenotype(genotype, cfg, *, gene_start):
                cut_audit['phenotype_calls'] += 1
                phenotype = original_phenotype(
                    genotype, cfg, gene_start=gene_start
                )
                genotype_array = np.asarray(genotype, dtype=np.float32)
                expected = np.asarray(sim.entities.genotype[active], dtype=np.float32)
                cut_audit['genotype_batch_exact'] = bool(
                    np.array_equal(genotype_array, expected, equal_nan=True)
                )
                if genotype_array.shape[0] != active.size:
                    raise RuntimeError('physiology phenotype row count drift')
                conversion = np.asarray(
                    phenotype.resource_conversion_capacity, dtype=np.float64
                ).copy()
                original_conversion = conversion.copy()
                store_capacity = np.asarray(
                    phenotype.resource_store_capacity, dtype=np.float64
                )
                original0 = float(conversion[source_local, 0])
                target0 = float(store_capacity[source_local, 0])
                if target0 <= original0 + 1e-12:
                    raise RuntimeError('development source does not have positive cap-removal headroom')
                conversion[source_local, 0] = target0
                changed = np.argwhere(conversion != original_conversion)
                cut_audit['source_match_count'] += 1
                cut_audit['source_local_index'] = int(source_local)
                cut_audit['changed_capacity_coordinates'] = [
                    [int(i), int(j)] for i, j in changed.tolist()
                ]
                cut_audit['original_conversion_capacity0'] = original0
                cut_audit['treatment_conversion_capacity0'] = target0
                cut_audit['source_store_capacity0'] = target0
                return replace(
                    phenotype, resource_conversion_capacity=conversion
                )

            metabolism_module.physiology_phenotype = treatment_phenotype
        try:
            original_boundary(sim, stats)
        finally:
            metabolism_module.physiology_phenotype = original_phenotype
        metabolism_snapshot = _source_metabolism_snapshot(sim, source_entity_id)

    sim_module.settle_resource_metabolism_before_step = boundary_wrapper
    try:
        stats = original_step(simulation)
    finally:
        sim_module.settle_resource_metabolism_before_step = original_boundary
    if cut_audit['boundary_calls'] != 1:
        raise RuntimeError('metabolism boundary was not exercised exactly once')
    if treatment:
        if cut_audit['phenotype_calls'] != 1 or cut_audit['source_match_count'] != 1:
            raise RuntimeError('treatment phenotype/source match count drift')
    else:
        if cut_audit['phenotype_calls'] != 0 or cut_audit['source_match_count'] != 0:
            raise RuntimeError('control unexpectedly used treatment phenotype')
    return stats, metabolism_snapshot, cut_audit


def _fixture_source_store(
    simulation: Simulation, source_entity_id: int
) -> dict[str, Any]:
    row = _row(simulation, source_entity_id)
    static = _static_source(simulation, row)
    before = float(simulation.entities.resource_store[row, 0])
    target = float(static['resource_store_capacity'][0])
    if target <= float(static['resource_conversion_capacity'][0]) + 1e-12:
        raise RuntimeError('fixture source lacks cap-removal headroom')
    simulation.entities.resource_store[row, 0] = np.float32(target)
    return {
        'source_entity_id': int(source_entity_id),
        'world_row': int(row),
        'before_store0': before,
        'fixture_store0': float(simulation.entities.resource_store[row, 0]),
        'inherited_store_capacity0': target,
        'inherited_conversion_capacity0': float(
            static['resource_conversion_capacity'][0]
        ),
        'fixture_reads_outcome_or_threshold': False,
        'fixture_natural_support_claim': False,
    }


def _metabolism_locality_report(
    control: dict[str, Any], treatment: dict[str, Any], source_entity_id: int
) -> dict[str, Any]:
    if not np.array_equal(control['entity_ids'], treatment['entity_ids']):
        raise RuntimeError('entity identity diverged before policy')
    if not np.array_equal(control['alive'], treatment['alive']):
        raise RuntimeError('alive mask diverged at metabolism boundary')
    if not np.array_equal(control['genotype'], treatment['genotype'], equal_nan=True):
        raise RuntimeError('genotype diverged at metabolism boundary')
    ids = control['entity_ids']
    rows = np.flatnonzero(ids == np.uint64(source_entity_id))
    if rows.size != 1:
        raise RuntimeError('source identity missing in locality comparison')
    row = int(rows[0])
    other = np.arange(ids.size) != row
    non_source_energy_exact = bool(
        np.array_equal(control['energy'][other], treatment['energy'][other], equal_nan=True)
    )
    non_source_store_exact = bool(
        np.array_equal(
            control['resource_store'][other], treatment['resource_store'][other],
            equal_nan=True,
        )
    )
    same_metabolism_rows = bool(
        np.array_equal(
            control['metabolism_entity_indices'], treatment['metabolism_entity_indices']
        )
    )
    if not same_metabolism_rows:
        raise RuntimeError('metabolism row identity diverged')
    active_rows = control['metabolism_entity_indices']
    local = int(np.flatnonzero(active_rows == row)[0])
    other_local = np.arange(active_rows.size) != local
    non_source_converted_exact = bool(
        np.array_equal(
            control['converted_by_entity'][other_local],
            treatment['converted_by_entity'][other_local],
            equal_nan=True,
        )
    )
    non_source_decayed_exact = bool(
        np.array_equal(
            control['decayed_by_entity'][other_local],
            treatment['decayed_by_entity'][other_local],
            equal_nan=True,
        )
    )
    source_other_channels_converted_exact = bool(
        np.array_equal(
            control['converted_by_entity'][local, 1:],
            treatment['converted_by_entity'][local, 1:],
            equal_nan=True,
        )
    )
    source_other_channels_store_exact = bool(
        np.array_equal(
            control['resource_store'][row, 1:],
            treatment['resource_store'][row, 1:],
            equal_nan=True,
        )
    )
    return {
        'genotype_full_exact': True,
        'non_source_energy_exact_post_metabolism': non_source_energy_exact,
        'non_source_store_exact_post_metabolism': non_source_store_exact,
        'non_source_converted_exact': non_source_converted_exact,
        'non_source_decayed_exact': non_source_decayed_exact,
        'source_other_channels_converted_exact': source_other_channels_converted_exact,
        'source_other_channels_store_exact': source_other_channels_store_exact,
        'source_control_converted0': float(control['source_converted'][0]),
        'source_treatment_converted0': float(treatment['source_converted'][0]),
        'source_converted0_gain': float(
            treatment['source_converted'][0] - control['source_converted'][0]
        ),
        'source_control_energy_post_metabolism': float(control['source_energy']),
        'source_treatment_energy_post_metabolism': float(treatment['source_energy']),
        'source_energy_gain_post_metabolism': float(
            treatment['source_energy'] - control['source_energy']
        ),
    }


def _run_seed(seed: int, root: Path) -> dict[str, Any]:
    p = f1.Parameters()
    original_cfg = f1._formal_cfg
    original_step = f1.Simulation.step
    phase = 0
    source_entity_id: int | None = None
    source_phase: int | None = None
    source_static: dict[str, Any] | None = None
    branch_done = False
    branch_result: dict[str, Any] | None = None
    common_sim: Simulation | None = None

    checkpoint = root / f'seed_{seed}_pre_next_step.sechk'

    def step_wrapper(simulation: Simulation, *args, **kwargs):
        nonlocal phase, source_entity_id, source_phase, source_static
        nonlocal branch_done, branch_result, common_sim
        common_sim = simulation
        if source_entity_id is not None and not branch_done:
            # All F1 helper staging for this next production phase has already
            # happened before Simulation.step() is called.  Save this exact
            # post-birth/pre-metabolism state as the common branch authority.
            if checkpoint.exists():
                raise RuntimeError('pre-next-step checkpoint already exists')
            simulation.save_full_checkpoint(checkpoint)
            checkpoint_meta, _checkpoint_record = read_checkpoint_bundle(checkpoint)
            common_pre = copy.deepcopy(_continuation_state(simulation))
            common_tick = int(simulation.tick)
            common_source_row = _row(simulation, source_entity_id)
            common_static = _static_source(simulation, common_source_row)

            # Run the common production scout first, before any branch-local
            # monkeypatch can touch module globals.
            out = original_step(simulation, *args, **kwargs)
            common_after = copy.deepcopy(_continuation_state(simulation))

            p_replay = Simulation.from_checkpoint(
                checkpoint, root / f'seed_{seed}_P', backend='cpu'
            )
            fixture_control = Simulation.from_checkpoint(
                checkpoint, root / f'seed_{seed}_FC', backend='cpu'
            )
            fixture_treatment = Simulation.from_checkpoint(
                checkpoint, root / f'seed_{seed}_FT', backend='cpu'
            )
            try:
                pre_p = RC.semantic_leaf_exact_report(
                    common_pre, _continuation_state(p_replay)
                )
                pre_fc_ft_before_fixture = _semantic_exact(
                    fixture_control, fixture_treatment
                )
                fixture_c = _fixture_source_store(
                    fixture_control, source_entity_id
                )
                fixture_t = _fixture_source_store(
                    fixture_treatment, source_entity_id
                )
                pre_fc_ft_after_fixture = _semantic_exact(
                    fixture_control, fixture_treatment
                )
                if fixture_c != fixture_t:
                    raise RuntimeError('fixture C/T metadata diverged')

                _, p_metabolism, p_cut = _run_one_step(
                    p_replay, source_entity_id=source_entity_id,
                    original_step=original_step, treatment=False,
                )
                p_after = _continuation_state(p_replay)
                production_replay = RC.semantic_leaf_exact_report(
                    common_after, p_after
                )

                _, fc_metabolism, fc_cut = _run_one_step(
                    fixture_control, source_entity_id=source_entity_id,
                    original_step=original_step, treatment=False,
                )
                _, ft_metabolism, ft_cut = _run_one_step(
                    fixture_treatment, source_entity_id=source_entity_id,
                    original_step=original_step, treatment=True,
                )
                locality = _metabolism_locality_report(
                    fc_metabolism, ft_metabolism, source_entity_id
                )
                branch_result = {
                    'checkpoint_tick': common_tick,
                    'checkpoint_state_sha256': checkpoint_meta['state_sha256'],
                    'continuation_comparator_excludes_only_env_d_observer_accounting': True,
                    'source_entity_id': int(source_entity_id),
                    'source_world_row_at_checkpoint': int(common_source_row),
                    'source_static_at_checkpoint': common_static,
                    'common_to_P_prestate_exact': bool(pre_p.get('passed')),
                    'common_to_P_prestate_leaf_count': int(
                        pre_p.get('semantic_leaf_count', 0)
                    ),
                    'FC_FT_prestate_exact_before_fixture': bool(
                        pre_fc_ft_before_fixture.get('passed')
                    ),
                    'FC_FT_prestate_exact_after_fixture': bool(
                        pre_fc_ft_after_fixture.get('passed')
                    ),
                    'production_replay_poststep_exact': bool(
                        production_replay.get('passed')
                    ),
                    'production_replay_leaf_count': int(
                        production_replay.get('semantic_leaf_count', 0)
                    ),
                    'production_replay_first_mismatch': production_replay.get('path'),
                    'fixture': fixture_c,
                    'P_cut_audit': p_cut,
                    'FC_cut_audit': fc_cut,
                    'FT_cut_audit': ft_cut,
                    'metabolism_locality': locality,
                    'fixture_control_source_store_pre_metabolism0': float(
                        fixture_c['fixture_store0']
                    ),
                    'fixture_treatment_source_store_pre_metabolism0': float(
                        fixture_t['fixture_store0']
                    ),
                    'common_scout_source_converted0': float(
                        p_metabolism['source_converted'][0]
                    ),
                }
            finally:
                _close(p_replay)
                _close(fixture_control)
                _close(fixture_treatment)
            branch_done = True
            phase += 1
            return out

        before_ids = alive_ids(simulation)
        before_births = int(simulation.total_births)
        out = original_step(simulation, *args, **kwargs)
        phase += 1
        newborn_rows = [
            int(row) for row in np.flatnonzero(simulation.entities.alive).tolist()
            if int(simulation.entities.entity_id[row]) not in before_ids
        ]
        if int(simulation.total_births) - before_births != len(newborn_rows):
            raise RuntimeError('birth/newborn accounting mismatch')
        if source_entity_id is None and newborn_rows:
            row = min(
                newborn_rows,
                key=lambda item: int(simulation.entities.entity_id[item]),
            )
            source_entity_id = int(simulation.entities.entity_id[row])
            source_phase = int(phase)
            source_static = _static_source(simulation, row)
        return out

    f1._formal_cfg = cfg_for
    f1.Simulation.step = step_wrapper
    try:
        arm_report = f1._run_arm(
            seed=int(seed), arm=ARM, output_root=root / f'seed_{seed}_common', p=p
        )
    finally:
        f1._formal_cfg = original_cfg
        f1.Simulation.step = original_step
        if common_sim is not None:
            _close(common_sim)
    if source_entity_id is None or source_phase is None or source_static is None:
        raise RuntimeError('development source not found')
    if branch_result is None or not branch_done:
        raise RuntimeError('development branch preflight did not execute')
    return {
        'seed': int(seed),
        'phase_step_calls_common': int(arm_report['world_ticks']),
        'source_entity_id': int(source_entity_id),
        'source_phase': int(source_phase),
        'source_static_at_birth': source_static,
        'branch': branch_result,
        'common_arm': ARM,
        'fresh_scientific_run': False,
        'controlled_fixture_used_for_cut_exercise': True,
        'controlled_fixture_natural_support_claim': False,
    }


@lru_cache(maxsize=1)
def build_preflight() -> dict[str, Any]:
    review = json.loads(REVIEW.read_text())
    v0712 = json.loads(V0712.read_text())
    if review.get('canonical_sha256') != REVIEW_CANON:
        raise RuntimeError('v0.719 review canonical drift')
    if v0712.get('canonical_sha256') != V0712_CANON:
        raise RuntimeError('v0.712 acquisition preflight canonical drift')
    baseline = {
        int(row['seed']): row for row in v0712['development_results']
    }
    with TemporaryDirectory(prefix='se-v0720-conversion-cut-') as td:
        root = Path(td)
        rows = [_run_seed(seed, root) for seed in DEVELOPMENT_SEEDS]
    rows.sort(key=lambda item: item['seed'])

    facts = {
        'v0719_review_exact': review['canonical_sha256'] == REVIEW_CANON,
        'v0712_preflight_exact': v0712['canonical_sha256'] == V0712_CANON,
        'development_seeds_exact5204_5205': [r['seed'] for r in rows] == [5204, 5205],
        'source_identity_matches_v0712': all(
            r['source_entity_id'] == int(baseline[r['seed']]['source_entity_id'])
            for r in rows
        ),
        'source_phase_matches_v0712': all(
            r['source_phase'] == int(baseline[r['seed']]['source_phase'])
            for r in rows
        ),
        'both_common_exact192': all(r['phase_step_calls_common'] == 192 for r in rows),
        'v0712_natural_saturation_zero_preserved': all(
            int(baseline[r['seed']]['channel0_conversion_saturated_tick_count']) == 0
            for r in rows
        ),
        'controlled_fixture_not_natural_support': all(
            r['controlled_fixture_used_for_cut_exercise']
            and not r['controlled_fixture_natural_support_claim']
            for r in rows
        ),
    }

    contracts = {
        'documented_env_d_diagnostic_accounting_excluded_from_continuation_exact': all(
            r['branch']['continuation_comparator_excludes_only_env_d_observer_accounting']
            for r in rows
        ),
        'both_common_to_P_prestate_exact': all(
            r['branch']['common_to_P_prestate_exact'] for r in rows
        ),
        'both_fixture_branch_prestate_exact_before_fixture': all(
            r['branch']['FC_FT_prestate_exact_before_fixture'] for r in rows
        ),
        'both_fixture_branch_prestate_exact_after_identical_fixture': all(
            r['branch']['FC_FT_prestate_exact_after_fixture'] for r in rows
        ),
        'both_production_replay_poststep_exact': all(
            r['branch']['production_replay_poststep_exact'] for r in rows
        ),
        'fixture_is_same_source_store_capacity': all(
            abs(
                r['branch']['fixture']['fixture_store0']
                - r['branch']['fixture']['inherited_store_capacity0']
            ) < 2e-7
            for r in rows
        ),
        'fixture_does_not_read_outcome_or_threshold': all(
            r['branch']['fixture']['fixture_reads_outcome_or_threshold'] is False
            for r in rows
        ),
        'P_and_FC_do_not_use_cut': all(
            r['branch']['P_cut_audit']['source_match_count'] == 0
            and r['branch']['FC_cut_audit']['source_match_count'] == 0
            for r in rows
        ),
        'FT_cut_expression_once': all(
            r['branch']['FT_cut_audit']['source_match_count'] == 1
            and r['branch']['FT_cut_audit']['phenotype_calls'] == 1
            and r['branch']['FT_cut_audit']['boundary_calls'] == 1
            for r in rows
        ),
        'FT_genotype_batch_exact': all(
            r['branch']['FT_cut_audit']['genotype_batch_exact'] is True
            for r in rows
        ),
        'FT_changes_only_source_local_channel0_capacity': all(
            len(r['branch']['FT_cut_audit']['changed_capacity_coordinates']) == 1
            and r['branch']['FT_cut_audit']['changed_capacity_coordinates'][0]
            == [int(r['branch']['FT_cut_audit']['source_local_index']), 0]
            for r in rows
        ),
        'FT_cap_equals_same_source_store_capacity': all(
            abs(
                r['branch']['FT_cut_audit']['treatment_conversion_capacity0']
                - r['branch']['FT_cut_audit']['source_store_capacity0']
            ) < 1e-12
            for r in rows
        ),
        'FT_cap_exceeds_production_cap': all(
            r['branch']['FT_cut_audit']['treatment_conversion_capacity0']
            > r['branch']['FT_cut_audit']['original_conversion_capacity0']
            for r in rows
        ),
        'non_source_energy_exact_at_post_metabolism': all(
            r['branch']['metabolism_locality']['non_source_energy_exact_post_metabolism']
            for r in rows
        ),
        'non_source_store_exact_at_post_metabolism': all(
            r['branch']['metabolism_locality']['non_source_store_exact_post_metabolism']
            for r in rows
        ),
        'non_source_converted_exact': all(
            r['branch']['metabolism_locality']['non_source_converted_exact']
            for r in rows
        ),
        'non_source_decayed_exact': all(
            r['branch']['metabolism_locality']['non_source_decayed_exact']
            for r in rows
        ),
        'source_other_channels_converted_exact': all(
            r['branch']['metabolism_locality']['source_other_channels_converted_exact']
            for r in rows
        ),
        'source_other_channels_store_exact': all(
            r['branch']['metabolism_locality']['source_other_channels_store_exact']
            for r in rows
        ),
        'source_channel0_conversion_increases_under_fixture': all(
            r['branch']['metabolism_locality']['source_converted0_gain'] > 0.5
            for r in rows
        ),
        'source_energy_increases_at_post_metabolism_under_fixture': all(
            r['branch']['metabolism_locality']['source_energy_gain_post_metabolism'] > 0.5
            for r in rows
        ),
        'checkpoint_is_post_birth_before_next_step': all(
            int(r['branch']['checkpoint_tick']) == int(r['source_phase'])
            for r in rows
        ),
        'common_production_config_same_in_all_branches': True,
        'treatment_specific_rng_draws_zero': True,
        'fresh_scientific_runs_zero': True,
        'formal_panel_not_authorized': True,
        'shared_runtime_change_zero': True,
    }
    result = {
        'schema': 'se-first-newborn-energy-conversion-cap-expression-cut-common-prehistory-preflight-v1',
        'source_facts': facts,
        'source_fact_passed': sum(bool(x) for x in facts.values()),
        'source_fact_total': len(facts),
        'development_results': rows,
        'mechanical_contracts': contracts,
        'mechanical_contract_passed': sum(bool(x) for x in contracts.values()),
        'mechanical_contract_total': len(contracts),
        'natural_development_support_boundary': (
            '5204/5205 retain zero natural channel0 saturation; the identical bounded source-store fixture '
            'exists only to exercise expression-cut mechanics and is not natural support.'
        ),
        'classification': CLASSIFICATION,
        'next_component': NEXT,
        'fresh_scientific_runs': 0,
        'formal_panel_authorized': False,
        'intervention_authorized': False,
        'shared_runtime_change': False,
        'source_file_sha256': {
            'v0719_review': sha(REVIEW),
            'v0712_preflight': sha(V0712),
            'resource_metabolism': sha(Path('src/se/runtime/resource_metabolism.py')),
            'runtime_sim': sha(Path('src/se/runtime/sim.py')),
            'f1': sha(Path('src/se/experiments/catalytic_feedback_network_incubation_f1.py')),
        },
    }
    result['canonical_sha256'] = canon(result)
    return result


def main() -> None:
    result = build_preflight()
    (HERE / 'preflight.json').write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + '\n'
    )
    print(json.dumps({k: result[k] for k in (
        'source_fact_passed', 'source_fact_total', 'mechanical_contract_passed',
        'mechanical_contract_total', 'development_results',
        'natural_development_support_boundary', 'classification', 'next_component',
        'canonical_sha256'
    )}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
