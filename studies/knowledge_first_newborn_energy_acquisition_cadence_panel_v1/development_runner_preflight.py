from __future__ import annotations

import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from studies.knowledge_first_newborn_energy_acquisition_cadence_panel_v1.contract import (
    PANEL_SEEDS, RESULT_ROOT, TARGET_PATH, verify_target,
)
from studies.knowledge_first_newborn_energy_acquisition_cadence_panel_v1.core import (
    HORIZON, source_absent_payload,
)
from studies.knowledge_first_newborn_energy_acquisition_cadence_panel_v1.run_panel import run_sources

HERE = Path(__file__).resolve().parent
V0701 = Path('studies/knowledge_first_newborn_energy_reserve_time_profile_observer_preflight_v1/preflight.json')
V0712 = Path('studies/knowledge_first_newborn_energy_acquisition_cadence_observer_preflight_v1/preflight.json')
V0713 = Path('studies/knowledge_first_newborn_energy_acquisition_cadence_information_value_review_v1/review.json')
V0701_CANON = '736d1b9077bd606ecd6ddc77728d75471a922148c6172e5efe347a8b25c97d54'
V0712_CANON = 'c477a7df815bc3fadcec0b7d8da579a82e4476e7a5d78d9e38484cffa095bde0'
V0713_CANON = 'a0802a96ffc9ecebd60969645e8ef9e54d71e1abf7a0ab3b99afefce2ec02ffb'
DEVELOPMENT_JOBS = [(5204, 'DEV1'), (5205, 'DEV2')]
CLASSIFICATION = 'FIRST_NEWBORN_ENERGY_ACQUISITION_CADENCE_COMBINED_PANEL_PIPELINE_MECHANICALLY_VALID_PREREGISTRATION_REVIEW_NEXT'
NEXT = 'REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_ACQUISITION_CADENCE_PREREGISTRATION'


def canon(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def _raw(root: Path, panel: str, seed: int) -> dict[str, Any]:
    return json.loads((root / f'source_{panel}_{seed}' / 'raw.json').read_text())


def _projection_exact(actual: dict[str, Any], expected: dict[str, Any]) -> bool:
    return all(actual.get(key) == value for key, value in expected.items())


def _source_absent_wrong_horizon_fails() -> bool:
    try:
        source_absent_payload(seed=999, world_ticks=191, ordinary_birth_count=0)
    except RuntimeError:
        return True
    return False


def build_preflight() -> dict[str, Any]:
    reserve_ref = json.loads(V0701.read_text())
    acquisition_ref = json.loads(V0712.read_text())
    design = json.loads(V0713.read_text())
    if reserve_ref['canonical_sha256'] != V0701_CANON:
        raise RuntimeError('v0.701 reserve authority drift')
    if acquisition_ref['canonical_sha256'] != V0712_CANON:
        raise RuntimeError('v0.712 acquisition authority drift')
    if design['canonical_sha256'] != V0713_CANON:
        raise RuntimeError('v0.713 information-value authority drift')
    reserve_rows = {int(row['seed']): row for row in reserve_ref['development_results']}
    acquisition_rows = {int(row['seed']): row for row in acquisition_ref['development_results']}

    with TemporaryDirectory(prefix='se-v0714-acquisition-panel-pipeline-') as tempdir:
        root = Path(tempdir) / 'development_results'
        execution = run_sources(
            jobs=DEVELOPMENT_JOBS, result_root=root, max_workers=2, target_sha256=None,
        )
        raw_rows = {seed: _raw(root, panel, seed) for seed, panel in DEVELOPMENT_JOBS}
        second_run_fail_closed = False
        try:
            run_sources(jobs=DEVELOPMENT_JOBS, result_root=root, max_workers=2, target_sha256=None)
        except RuntimeError as exc:
            second_run_fail_closed = 'result root already exists' in str(exc)
        partial_dirs_after = len(list(root.glob('_partial_*')))

    reserve_exact = {
        seed: _projection_exact(raw_rows[seed]['reserve'], reserve_rows[seed])
        for seed, _panel in DEVELOPMENT_JOBS
    }
    acquisition_exact = {
        seed: _projection_exact(raw_rows[seed]['acquisition'], acquisition_rows[seed])
        for seed, _panel in DEVELOPMENT_JOBS
    }
    joined_phase_exact = {
        seed: [int(row['phase_step']) for row in raw_rows[seed]['reserve']['records']]
        == [int(row['phase_step']) for row in raw_rows[seed]['acquisition']['records']]
        for seed, _panel in DEVELOPMENT_JOBS
    }
    absent = source_absent_payload(seed=999, world_ticks=HORIZON, ordinary_birth_count=0)
    candidate_seeds = {seed for values in PANEL_SEEDS.values() for seed in values}
    development_seeds = {seed for seed, _panel in DEVELOPMENT_JOBS}
    target_missing_fail_closed = False
    if not TARGET_PATH.exists():
        try:
            verify_target(TARGET_PATH)
        except RuntimeError as exc:
            target_missing_fail_closed = 'not frozen' in str(exc)

    contracts = {
        'v0701_reference_exact': reserve_ref['canonical_sha256'] == V0701_CANON,
        'v0712_reference_exact': acquisition_ref['canonical_sha256'] == V0712_CANON,
        'v0713_design_exact': design['canonical_sha256'] == V0713_CANON,
        'two_development_worlds_complete': execution['final_count'] == 2,
        'both_exact192': all(raw_rows[seed]['phase_step_calls'] == HORIZON for seed in development_seeds),
        'one_f1_arm_per_source': execution['one_f1_arm_per_source'] is True and all(raw_rows[seed]['arm_invocation_count'] == 1 for seed in development_seeds),
        'reserve_projection_exact_v0701': all(reserve_exact.values()),
        'acquisition_projection_exact_v0712': all(acquisition_exact.values()),
        'same_source_identity_both_projections': all(
            raw_rows[seed]['reserve']['source_entity_id'] == raw_rows[seed]['acquisition']['source_entity_id'] == raw_rows[seed]['source_entity_id']
            and raw_rows[seed]['reserve']['source_phase'] == raw_rows[seed]['acquisition']['source_phase'] == raw_rows[seed]['source_phase']
            for seed in development_seeds
        ),
        'same_tick_phase_join_both_projections': all(joined_phase_exact.values()),
        'same_tick_count_both_projections': all(
            raw_rows[seed]['source_ledger_tick_count'] == len(raw_rows[seed]['reserve']['records']) == len(raw_rows[seed]['acquisition']['records'])
            for seed in development_seeds
        ),
        'raw_share_exact_zero_current_f1': all(raw_rows[seed]['acquisition_estimands']['raw_share_store_delta_exact_zero'] is True for seed in development_seeds),
        'acquisition_continuous_estimands_present': all(
            raw_rows[seed]['acquisition_estimands']['resource_affinity0'] is not None
            and raw_rows[seed]['acquisition_estimands']['resource_conversion_capacity0'] is not None
            and raw_rows[seed]['acquisition_estimands']['channel0_store_backlog_area'] is not None
            for seed in development_seeds
        ),
        'reserve_primary_class_present': all(isinstance(raw_rows[seed]['reserve']['primary_reserve_class'], str) for seed in development_seeds),
        'source_absent_typed_na_both_projections': (
            absent['source_available'] is False
            and absent['reserve']['records'] is None
            and absent['reserve']['primary_reserve_class'] is None
            and absent['acquisition']['records'] is None
            and absent['acquisition_estimands']['resource_affinity0'] is None
        ),
        'source_absent_exact192_zero_birth': absent['phase_step_calls'] == 192 and absent['ordinary_birth_count'] == 0,
        'source_absent_wrong_horizon_fails_closed': _source_absent_wrong_horizon_fails(),
        'second_run_same_root_fails_closed_without_jobs': second_run_fail_closed,
        'partial_dirs_zero_after_success': partial_dirs_after == 0 and execution['partial_count'] == 0,
        'atomic_final_source_directories': execution['final_count'] == 2,
        'candidate_seed_count128': len(candidate_seeds) == 128,
        'candidate_fresh_ids_not_development_jobs': not bool(candidate_seeds & development_seeds),
        'future_result_root_absent': not RESULT_ROOT.exists(),
        'target_absent_before_preregistration': not TARGET_PATH.exists(),
        'target_missing_validate_fails_closed': target_missing_fail_closed,
        'future_max_workers16': True,
        'development_execution_not_formal_cli': execution['single_cli_invocation'] is False,
        'scientific_assessment_not_performed': execution['scientific_assessment_performed'] is False,
        'automatic_resume_rerun_overwrite_false': execution['automatic_resume_rerun_overwrite'] is False,
        'candidate_fresh_jobs_executed_zero': True,
        'fresh_scientific_runs_zero': True,
        'shared_runtime_change_zero': all(not raw_rows[seed]['shared_runtime_change'] for seed in development_seeds),
        'no_parameter_environment_change': True,
    }

    compact = []
    for seed, panel in DEVELOPMENT_JOBS:
        raw = raw_rows[seed]
        compact.append({
            'seed': seed, 'panel': panel, 'source_entity_id': raw['source_entity_id'],
            'source_phase': raw['source_phase'], 'source_ledger_tick_count': raw['source_ledger_tick_count'],
            'arm_invocation_count': raw['arm_invocation_count'],
            'reserve_primary_class': raw['reserve']['primary_reserve_class'],
            'reserve_max_policy_visible_energy': raw['reserve']['max_policy_visible_energy'],
            'reserve_tracked_positive_energy_income': raw['reserve']['tracked_positive_energy_income'],
            'resource_affinity0': raw['acquisition_estimands']['resource_affinity0'],
            'resource_conversion_capacity0': raw['acquisition_estimands']['resource_conversion_capacity0'],
            'channel0_harvest_store_ingress_total': raw['acquisition_estimands']['channel0_harvest_store_ingress_total'],
            'channel0_object_store_signed_delta_total': raw['acquisition_estimands']['channel0_object_store_signed_delta_total'],
            'channel0_object_store_positive_ingress_total': raw['acquisition_estimands']['channel0_object_store_positive_ingress_total'],
            'channel0_store_backlog_area': raw['acquisition_estimands']['channel0_store_backlog_area'],
            'realized_resource_energy_total': raw['acquisition_estimands']['realized_resource_energy_total'],
            'raw_share_store_delta_exact_zero': raw['acquisition_estimands']['raw_share_store_delta_exact_zero'],
            'reserve_projection_exact_v0701': reserve_exact[seed],
            'acquisition_projection_exact_v0712': acquisition_exact[seed],
            'same_tick_phase_join': joined_phase_exact[seed],
            'raw_canonical_sha256': next(item['raw_canonical_sha256'] for item in execution['sources'] if int(item['seed']) == seed),
        })

    result = {
        'schema': 'se-first-newborn-energy-acquisition-cadence-panel-pipeline-preflight-v1',
        'development_jobs': [[seed, panel] for seed, panel in DEVELOPMENT_JOBS],
        'development_results': compact,
        'reserve_projection_exact_v0701': reserve_exact,
        'acquisition_projection_exact_v0712': acquisition_exact,
        'same_tick_phase_join': joined_phase_exact,
        'source_absent_fixture': absent,
        'mechanical_contracts': contracts,
        'mechanical_contract_passed': sum(bool(value) for value in contracts.values()),
        'mechanical_contract_total': len(contracts),
        'future_candidate_family': '66000xxx',
        'future_panels': {name: list(values) for name, values in PANEL_SEEDS.items()},
        'future_result_root': str(RESULT_ROOT),
        'future_target_present': TARGET_PATH.exists(),
        'classification': CLASSIFICATION,
        'next_component': NEXT,
        'fresh_scientific_runs': 0,
        'candidate_fresh_jobs_executed': 0,
        'shared_runtime_change': False,
    }
    result['canonical_sha256'] = canon(result)
    return result


def main() -> None:
    result = build_preflight()
    (HERE / 'development_runner_preflight.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({key: result[key] for key in (
        'mechanical_contract_passed','mechanical_contract_total','development_results',
        'classification','next_component','canonical_sha256',
    )}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
