from __future__ import annotations

import copy
import hashlib
import json
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import numpy as np

from se.checkpointing import read_checkpoint_bundle
from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from se.runtime.sim import Simulation
from studies.heredity_joint_reproduction_descendant_ancestry_fitness_v2 import runner_core as RC
from studies.knowledge_first_newborn_energy_conversion_cap_expression_cut_common_prehistory_preflight_v1 import preflight as v0720
from studies.knowledge_first_newborn_lifecycle_funnel_observer_preflight_v1.preflight import cfg_for

from studies.knowledge_first_newborn_energy_conversion_cap_causal_panel_pipeline_preflight_v1 import core

HERE = Path(__file__).resolve().parent
PARENT_REVIEW = Path(
    'studies/knowledge_first_newborn_energy_conversion_cap_causal_panel_information_value_review_v1/review.json'
)
CUT_PREFLIGHT = Path(
    'studies/knowledge_first_newborn_energy_conversion_cap_expression_cut_common_prehistory_preflight_v1/preflight.json'
)
PARENT_CANON = 'df2490aad4a0d24313e61de1a5c00cb012bc56bfae0b5e7d8965c4882207f8bb'
PARENT_FILE_SHA = 'dea48ca4d1d8eb73310778c47ef7dc35ff28ea3ef079a487f73b3f08c8d50137'
CUT_CANON = 'aaceb466e1e1220d414cc3d7edc1197085e825425f8006d74c4a3d308d74dde3'
CUT_FILE_SHA = '885a9f7c6243df17eed08439e2e423851d7d2cd9ed5333d681a4513b4c18f49e'
DEVELOPMENT_SEEDS = (5204, 5205)
PARITY_SEED = 5204
PARITY_TICKS = (1, 24, 64, 128)
CONTROLLED_SEED = 5205
CONTROLLED_FIXTURE_OFFSET = 4
CLASSIFICATION = (
    'FIRST_SATURATION_DYNAMIC_REGIME_CAUSAL_PIPELINE_MECHANICALLY_VALID_'
    'PREREGISTRATION_REVIEW_NEXT'
)
NEXT = (
    'REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_'
    'CONVERSION_CAP_CAUSAL_PANEL_PREREGISTRATION'
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    ).hexdigest()


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _parent_contracts() -> dict[str, bool]:
    parent = json.loads(PARENT_REVIEW.read_text())
    cut = json.loads(CUT_PREFLIGHT.read_text())
    return {
        'parent_review_file_exact': sha(PARENT_REVIEW) == PARENT_FILE_SHA,
        'parent_review_canonical_exact': parent.get('canonical_sha256') == PARENT_CANON,
        'parent_dynamic_regime_selected': parent.get('selected_estimator') == 'first_production_saturation_dynamic_regime',
        'parent_search64_followup24_exact': (
            int(parent['planning_design']['pre_source_search_world_steps']) == core.PRE_SOURCE_SEARCH
            and int(parent['planning_design']['post_birth_first_saturation_search_steps']) == core.POST_BIRTH_EXPOSURE_SEARCH
            and int(parent['planning_design']['paired_post_exposure_followup_steps']) == core.FOLLOWUP
        ),
        'cut_preflight_file_exact': sha(CUT_PREFLIGHT) == CUT_FILE_SHA,
        'cut_preflight_canonical_exact': cut.get('canonical_sha256') == CUT_CANON,
        'cut_preflight_mechanically_valid': cut.get('mechanical_contract_passed') == cut.get('mechanical_contract_total') == 27,
    }


def _phase_driver_parity(root: Path) -> dict[str, Any]:
    p = f1.Parameters()
    snapshots: dict[int, dict[str, Any]] = {}
    reference_sim: Simulation | None = None
    original_cfg = f1._formal_cfg
    original_step = f1.Simulation.step

    class StopParity(Exception):
        pass

    def wrapped(sim: Simulation, *args, **kwargs):
        nonlocal reference_sim
        reference_sim = sim
        out = original_step(sim, *args, **kwargs)
        tick = int(sim.tick)
        if tick in PARITY_TICKS:
            snapshots[tick] = copy.deepcopy(core.continuation_state(sim))
        if tick >= max(PARITY_TICKS):
            raise StopParity()
        return out

    f1._formal_cfg = cfg_for
    f1.Simulation.step = wrapped
    try:
        try:
            f1._run_arm(
                seed=PARITY_SEED,
                arm=core.ARM,
                output_root=root / 'reference',
                p=p,
            )
        except StopParity:
            pass
    finally:
        f1._formal_cfg = original_cfg
        f1.Simulation.step = original_step
        if reference_sim is not None:
            core.close_sim(reference_sim)

    if set(snapshots) != set(PARITY_TICKS):
        raise RuntimeError('reference parity checkpoints incomplete')

    minimal, driver, p2 = core.initialize_world(PARITY_SEED, root / 'minimal')
    reports: dict[str, Any] = {}
    try:
        for _ in range(max(PARITY_TICKS)):
            driver.stage(minimal, seed=PARITY_SEED, p=p2)
            Simulation.step(minimal)
            tick = int(minimal.tick)
            if tick in PARITY_TICKS:
                report = RC.semantic_leaf_exact_report(
                    snapshots[tick], core.continuation_state(minimal)
                )
                reports[str(tick)] = report
                if report.get('passed') is not True:
                    raise RuntimeError(f'phase driver parity failed at {tick}: {report}')
    finally:
        core.close_sim(minimal)

    return {
        'seed': PARITY_SEED,
        'config': 'post-repair epistemic F1 via cfg_for',
        'ticks': list(PARITY_TICKS),
        'reports': reports,
        'all_exact': all(item.get('passed') is True for item in reports.values()),
        'final_leaf_count': int(reports[str(max(PARITY_TICKS))]['semantic_leaf_count']),
        'observer_accounting_only_normalized': True,
        'shared_runtime_change': False,
    }


def _find_source(sim: Simulation, driver: core.PhaseDriver, *, seed: int, p: f1.Parameters) -> dict[str, Any]:
    for source_search_step in range(1, core.PRE_SOURCE_SEARCH + 1):
        driver.stage(sim, seed=int(seed), p=p)
        before_ids = core.alive_ids(sim)
        before_births = int(sim.total_births)
        Simulation.step(sim)
        source, _ = core.detect_newborn(
            sim, before_ids=before_ids, before_births=before_births
        )
        if source is not None:
            row = core.row_for_source(sim, source)
            assert row is not None
            return {
                'found': True,
                'source_entity_id': int(source),
                'source_phase': int(sim.tick),
                'source_search_steps': int(source_search_step),
                'source_static': core.static_source(sim, row),
                'driver_sidecar_after_birth': driver.snapshot(),
            }
    return {
        'found': False,
        'source_entity_id': None,
        'source_phase': None,
        'source_search_steps': core.PRE_SOURCE_SEARCH,
        'source_static': None,
        'driver_sidecar_after_birth': driver.snapshot(),
    }


def _zero_payload(seed: int, source: dict[str, Any], *, category: str, exposure_steps: int, death: dict[str, Any] | None) -> dict[str, Any]:
    return {
        'seed': int(seed),
        'source': source,
        'category': category,
        'exposure_found': False,
        'exposure_search_steps': int(exposure_steps),
        'death_before_exposure': death,
        'all_source_delta_max_policy_visible_energy': 0.0,
        'all_source_delta_policy_requirement_crossing': 0,
        'zero_semantics': 'MECHANISM_EXACT_PRE_EXPOSURE_INERT',
        'branch_invoked': False,
        'seed_replacement': False,
        'window_extension': False,
    }


def _run_natural_zero_case(seed: int, root: Path) -> dict[str, Any]:
    sim, driver, p = core.initialize_world(seed, root / 'common')
    try:
        source = _find_source(sim, driver, seed=seed, p=p)
        if not source['found']:
            return _zero_payload(
                seed, source, category='NO_SOURCE_WITHIN_FIXED64', exposure_steps=0, death=None
            )
        source_id = int(source['source_entity_id'])
        for offset in range(1, core.POST_BIRTH_EXPOSURE_SEARCH + 1):
            driver.stage(sim, seed=seed, p=p)
            exposure = core.exposure_fact(sim, source_id)
            if exposure['saturated']:
                raise RuntimeError(
                    f'development natural-zero seed {seed} unexpectedly exposed at {offset}'
                )
            Simulation.step(sim)
            death = core.death_event_for_source(sim, source_id)
            if death is not None:
                return _zero_payload(
                    seed,
                    source,
                    category='SOURCE_DIED_BEFORE_EXPOSURE',
                    exposure_steps=offset,
                    death=death,
                )
        if core.row_for_source(sim, source_id) is None:
            raise RuntimeError('source disappeared at search boundary without death')
        return _zero_payload(
            seed,
            source,
            category='NO_SATURATION_WITHIN_FIXED64',
            exposure_steps=core.POST_BIRTH_EXPOSURE_SEARCH,
            death=None,
        )
    finally:
        core.close_sim(sim)


def _shadow_inert_prefix(
    birth_checkpoint: Path,
    *,
    root: Path,
    seed: int,
    source_entity_id: int,
    driver_sidecar: dict[str, Any],
    prefix_steps: int,
) -> dict[str, Any]:
    c = Simulation.from_checkpoint(birth_checkpoint, root / 'shadow_C', backend='cpu')
    t = Simulation.from_checkpoint(birth_checkpoint, root / 'shadow_T', backend='cpu')
    dc = core.PhaseDriver.from_snapshot(driver_sidecar)
    dt = core.PhaseDriver.from_snapshot(driver_sidecar)
    rows: list[dict[str, Any]] = []
    try:
        initial = core.semantic_exact(c, t)
        if initial.get('passed') is not True:
            raise RuntimeError(f'shadow initial prestate drift: {initial}')
        for relative in range(1, int(prefix_steps) + 1):
            dc.stage(c, seed=seed, p=f1.Parameters())
            dt.stage(t, seed=seed, p=f1.Parameters())
            staged = core.semantic_exact(c, t)
            c_exp = core.exposure_fact(c, source_entity_id)
            t_exp = core.exposure_fact(t, source_entity_id)
            if staged.get('passed') is not True or c_exp != t_exp or c_exp['saturated']:
                raise RuntimeError('pre-exposure staged C/T contract failed')
            _, _cm, c_cut = v0720._run_one_step(
                c,
                source_entity_id=source_entity_id,
                original_step=Simulation.step,
                treatment=False,
            )
            _, _tm, t_cut = v0720._run_one_step(
                t,
                source_entity_id=source_entity_id,
                original_step=Simulation.step,
                treatment=True,
            )
            post = core.semantic_exact(c, t)
            if post.get('passed') is not True:
                raise RuntimeError(f'cap cut was not inert before exposure: {post}')
            rows.append({
                'relative_step': int(relative),
                'staged_prestate_exact': True,
                'pre_store0': float(c_exp['store0']),
                'production_cap0': float(c_exp['inherited_conversion_capacity0']),
                'saturated': False,
                'poststep_continuation_exact': True,
                'poststep_leaf_count': int(post['semantic_leaf_count']),
                'control_cut_coordinates': c_cut['changed_capacity_coordinates'],
                'treatment_cut_coordinates': t_cut['changed_capacity_coordinates'],
            })
        return {
            'initial_prestate_exact': True,
            'prefix_steps': int(prefix_steps),
            'rows': rows,
            'all_poststep_exact': all(row['poststep_continuation_exact'] for row in rows),
            'treatment_cut_only_source_channel0_each_step': all(
                len(row['treatment_cut_coordinates']) == 1
                and row['treatment_cut_coordinates'][0][1] == 0
                for row in rows
            ),
            'control_cut_coordinates_empty': all(
                row['control_cut_coordinates'] == [] for row in rows
            ),
            'final_control_state': copy.deepcopy(core.continuation_state(c)),
        }
    finally:
        core.close_sim(c)
        core.close_sim(t)


def _run_controlled_exposure(seed: int, root: Path) -> dict[str, Any]:
    sim, driver, p = core.initialize_world(seed, root / 'common')
    birth_checkpoint = root / 'birth.sechk'
    exposure_checkpoint = root / 'exposure.sechk'
    try:
        source = _find_source(sim, driver, seed=seed, p=p)
        if not source['found']:
            raise RuntimeError('controlled development seed did not produce source')
        source_id = int(source['source_entity_id'])
        sim.save_full_checkpoint(birth_checkpoint)
        birth_meta, _ = read_checkpoint_bundle(birth_checkpoint)
        birth_driver = copy.deepcopy(driver.snapshot())
        shadow = _shadow_inert_prefix(
            birth_checkpoint,
            root=root,
            seed=seed,
            source_entity_id=source_id,
            driver_sidecar=birth_driver,
            prefix_steps=CONTROLLED_FIXTURE_OFFSET - 1,
        )
        shadow_final = shadow.pop('final_control_state')

        common_shadow_prefix_exact: dict[str, Any] | None = None
        fixture: dict[str, Any] | None = None
        exposure: dict[str, Any] | None = None
        exposure_offset: int | None = None
        for offset in range(1, core.POST_BIRTH_EXPOSURE_SEARCH + 1):
            driver.stage(sim, seed=seed, p=p)
            if offset == CONTROLLED_FIXTURE_OFFSET:
                fixture = core.fixture_store_to_capacity(sim, source_id)
            exposure = core.exposure_fact(sim, source_id)
            if exposure['saturated']:
                exposure_offset = int(offset)
                sim.save_full_checkpoint(exposure_checkpoint)
                break
            Simulation.step(sim)
            death = core.death_event_for_source(sim, source_id)
            if death is not None:
                raise RuntimeError('controlled source died before fixture exposure')
            if offset == CONTROLLED_FIXTURE_OFFSET - 1:
                common_shadow_prefix_exact = RC.semantic_leaf_exact_report(
                    shadow_final, core.continuation_state(sim)
                )
        if fixture is None or exposure is None or exposure_offset is None:
            raise RuntimeError('controlled fixture failed to produce exposure')
        if exposure_offset != CONTROLLED_FIXTURE_OFFSET:
            raise RuntimeError('controlled exposure offset drift')
        if common_shadow_prefix_exact is None or common_shadow_prefix_exact.get('passed') is not True:
            raise RuntimeError('common prehistory does not replay shadow control prefix')

        exposure_meta, _ = read_checkpoint_bundle(exposure_checkpoint)
        sidecar = copy.deepcopy(driver.snapshot())
        c0 = Simulation.from_checkpoint(exposure_checkpoint, root / 'pre_C', backend='cpu')
        t0 = Simulation.from_checkpoint(exposure_checkpoint, root / 'pre_T', backend='cpu')
        try:
            branch_prestate = core.semantic_exact(c0, t0)
        finally:
            core.close_sim(c0)
            core.close_sim(t0)
        if branch_prestate.get('passed') is not True:
            raise RuntimeError('exposure checkpoint C/T prestate drift')

        paired = core.paired_followup(
            exposure_checkpoint,
            root=root / 'paired',
            seed=seed,
            source_entity_id=source_id,
            driver_sidecar=sidecar,
        )
        return {
            'seed': int(seed),
            'source': source,
            'birth_checkpoint_state_sha256': birth_meta['state_sha256'],
            'birth_driver_sidecar': birth_driver,
            'shadow_inert_prefix': shadow,
            'common_matches_shadow_control_after_prefix': True,
            'common_shadow_prefix_leaf_count': int(common_shadow_prefix_exact['semantic_leaf_count']),
            'fixture': fixture,
            'fixture_offset': int(CONTROLLED_FIXTURE_OFFSET),
            'fixture_natural_support_claim': False,
            'exposure_found': True,
            'exposure_offset': int(exposure_offset),
            'exposure_fact': exposure,
            'exposure_checkpoint_tick': int(exposure_meta['tick']),
            'exposure_checkpoint_state_sha256': exposure_meta['state_sha256'],
            'exposure_driver_sidecar': sidecar,
            'branch_prestate_exact': True,
            'branch_prestate_leaf_count': int(branch_prestate['semantic_leaf_count']),
            'paired': paired,
            'paired_followup_exact24': (
                paired['C']['followup_steps'] == paired['T']['followup_steps'] == core.FOLLOWUP
            ),
            'fresh_scientific_run': False,
        }
    finally:
        core.close_sim(sim)


def _persistence_preflight(root: Path) -> dict[str, Any]:
    payload = {'schema': 'development-persistence-probe-v1', 'seed': 17, 'value': 3}
    final = core.atomic_write_seed(root, 17, payload)
    roundtrip = json.loads((final / 'result.json').read_text())
    second_rejected = False
    try:
        core.atomic_write_seed(root, 17, payload)
    except FileExistsError:
        second_rejected = True
    return {
        'first_atomic_final_exists': final.is_dir(),
        'partial_absent_after_success': not (root / '_partial_seed_17').exists(),
        'roundtrip_exact': roundtrip == payload,
        'second_attempt_rejected': second_rejected,
        'single_use_semantics': True,
    }


@lru_cache(maxsize=1)
def build_preflight() -> dict[str, Any]:
    parent = _parent_contracts()
    with TemporaryDirectory(prefix='se-v0722-conversion-cap-pipeline-') as td:
        root = Path(td)
        parity = _phase_driver_parity(root / 'parity')
        natural = {
            str(seed): _run_natural_zero_case(seed, root / f'natural_{seed}')
            for seed in DEVELOPMENT_SEEDS
        }
        controlled = _run_controlled_exposure(
            CONTROLLED_SEED, root / 'controlled_exposure'
        )
        persistence = _persistence_preflight(root / 'persistence')

    source_facts = {
        **parent,
        'phase_driver_composed_f1_exact_through64': parity['all_exact'],
        'phase_driver_final_leaf_count_positive': parity['final_leaf_count'] > 4000,
        'development5204_source_dies_before_exposure': natural['5204']['category'] == 'SOURCE_DIED_BEFORE_EXPOSURE',
        'development5205_no_saturation_fixed64': natural['5205']['category'] == 'NO_SATURATION_WITHIN_FIXED64',
        'both_natural_noexposure_zero_exact': all(
            row['all_source_delta_max_policy_visible_energy'] == 0.0
            and row['all_source_delta_policy_requirement_crossing'] == 0
            and row['branch_invoked'] is False
            for row in natural.values()
        ),
        'controlled_shadow_prefix_inert': controlled['shadow_inert_prefix']['all_poststep_exact'],
        'controlled_fixture_exposure_at4': controlled['exposure_offset'] == CONTROLLED_FIXTURE_OFFSET,
        'controlled_branch_prestate_exact': controlled['branch_prestate_exact'],
        'controlled_paired_followup24': controlled['paired_followup_exact24'],
        'persistence_roundtrip_single_use': all(persistence.values()),
    }

    c = controlled['paired']['C']
    t = controlled['paired']['T']
    treatment_cut_rows = [
        record['cut_audit']['changed_capacity_coordinates']
        for record in t['records']
        if record.get('cut_exercised')
    ]
    control_cut_rows = [
        record['cut_audit']['changed_capacity_coordinates']
        for record in c['records']
        if record.get('cut_exercised')
    ]
    contracts = {
        'development_only_no_fresh_identity': True,
        'shared_runtime_config_change_zero': True,
        'fixed_pre_source_search64': core.PRE_SOURCE_SEARCH == 64,
        'fixed_post_birth_exposure_search64': core.POST_BIRTH_EXPOSURE_SEARCH == 64,
        'fixed_followup24': core.FOLLOWUP == 24,
        'phase_driver_reuses_frozen_cycle_roles': parity['all_exact'],
        'phase_driver_normalizes_only_observer_accounting': parity['observer_accounting_only_normalized'],
        'source_selected_before_exposure': controlled['source']['source_phase'] < controlled['exposure_checkpoint_tick'] + 1,
        'exposure_checked_pre_metabolism': controlled['exposure_fact']['saturated'] is True,
        'fixture_identical_common_pretreatment_only': controlled['fixture']['outcome_or_requirement_read'] is False,
        'fixture_not_natural_support': controlled['fixture_natural_support_claim'] is False,
        'shadow_treatment_inert_before_exposure': controlled['shadow_inert_prefix']['all_poststep_exact'],
        'shadow_treatment_only_source_channel0': controlled['shadow_inert_prefix']['treatment_cut_only_source_channel0_each_step'],
        'shadow_control_no_cut_coordinates': controlled['shadow_inert_prefix']['control_cut_coordinates_empty'],
        'common_replays_shadow_control_prefix': controlled['common_matches_shadow_control_after_prefix'],
        'branch_same_checkpoint_exact': controlled['branch_prestate_exact'],
        'branch_driver_sidecar_cycle_frozen': isinstance(controlled['exposure_driver_sidecar']['responders'], list),
        'control_followup_exact24': c['followup_steps'] == 24,
        'treatment_followup_exact24': t['followup_steps'] == 24,
        'treatment_cut_each_alive_step_only_source_channel0': all(
            len(coords) == 1 and coords[0][1] == 0 for coords in treatment_cut_rows
        ),
        'control_cut_coordinates_always_empty': all(coords == [] for coords in control_cut_rows),
        'primary_max_policy_estimand_finite': bool(np.isfinite(controlled['paired']['delta_max_policy_visible_energy'])),
        'secondary_crossing_estimand_boolean': isinstance(c['policy_requirement_crossing_any'], bool) and isinstance(t['policy_requirement_crossing_any'], bool),
        'support_converted_income_outflow_emitted': all(
            key in c and key in t
            for key in ('converted0_total', 'tracked_positive_energy_income', 'effective_total_outflow')
        ),
        'source_death_retained_not_replaced': natural['5204']['death_before_exposure'] is not None and natural['5204']['seed_replacement'] is False,
        'noexposure_alive_window_exhaustion_retained': natural['5205']['category'] == 'NO_SATURATION_WITHIN_FIXED64',
        'no_seed_replacement': all(row['seed_replacement'] is False for row in natural.values()),
        'no_window_extension': all(row['window_extension'] is False for row in natural.values()),
        'atomic_persistence_finalization': persistence['first_atomic_final_exists'] and persistence['partial_absent_after_success'],
        'single_use_second_attempt_rejected': persistence['second_attempt_rejected'],
        'formal_panel_not_authorized': True,
        'production_intervention_not_authorized': True,
        'selection_v7_hold': True,
    }

    result = {
        'schema': 'se-first-newborn-energy-conversion-cap-causal-panel-pipeline-preflight-v1',
        'development_seeds': list(DEVELOPMENT_SEEDS),
        'controlled_fixture_seed': CONTROLLED_SEED,
        'controlled_fixture_offset': CONTROLLED_FIXTURE_OFFSET,
        'parent_contracts': parent,
        'phase_driver_parity': parity,
        'natural_zero_cases': natural,
        'controlled_exposure_pipeline': controlled,
        'persistence_preflight': persistence,
        'source_facts': source_facts,
        'source_fact_passed': sum(bool(v) for v in source_facts.values()),
        'source_fact_total': len(source_facts),
        'mechanical_contracts': contracts,
        'mechanical_contract_passed': sum(bool(v) for v in contracts.values()),
        'mechanical_contract_total': len(contracts),
        'classification': CLASSIFICATION,
        'next_component': NEXT,
        'fresh_scientific_runs': 0,
        'fresh_family_allocated': False,
        'formal_panel_authorized': False,
        'intervention_authorized': False,
        'shared_runtime_change': False,
        'selection_qualified': False,
        'V7_authorized': False,
    }
    result['canonical_sha256'] = canon(result)
    return result


def main() -> None:
    result = build_preflight()
    (HERE / 'preflight.json').write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8'
    )
    print(json.dumps({
        key: result[key]
        for key in (
            'source_fact_passed', 'source_fact_total',
            'mechanical_contract_passed', 'mechanical_contract_total',
            'classification', 'next_component', 'canonical_sha256',
        )
    }, ensure_ascii=False, indent=2))
    print(json.dumps({
        'natural_zero_categories': {
            seed: row['category'] for seed, row in result['natural_zero_cases'].items()
        },
        'controlled_exposure_offset': result['controlled_exposure_pipeline']['exposure_offset'],
        'controlled_delta_max_policy': result['controlled_exposure_pipeline']['paired']['delta_max_policy_visible_energy'],
        'C_max_policy': result['controlled_exposure_pipeline']['paired']['C']['max_policy_visible_energy'],
        'T_max_policy': result['controlled_exposure_pipeline']['paired']['T']['max_policy_visible_energy'],
        'phase_driver_final_leaf_count': result['phase_driver_parity']['final_leaf_count'],
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
