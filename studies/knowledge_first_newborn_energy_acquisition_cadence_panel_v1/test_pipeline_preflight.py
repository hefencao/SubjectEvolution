from __future__ import annotations

import json
from pathlib import Path

from studies.knowledge_first_newborn_energy_acquisition_cadence_panel_v1.development_runner_preflight import build_preflight

HERE = Path(__file__).resolve().parent


def frozen() -> dict:
    return json.loads((HERE / 'development_runner_preflight.json').read_text())


def test_mechanical_contracts_complete() -> None:
    result = frozen()
    assert result['mechanical_contract_passed'] == result['mechanical_contract_total'] == 33
    assert result['fresh_scientific_runs'] == 0
    assert result['candidate_fresh_jobs_executed'] == 0
    assert result['shared_runtime_change'] is False


def test_one_world_rebuilds_both_frozen_authorities() -> None:
    result = frozen()
    assert result['reserve_projection_exact_v0701'] == {'5204': True, '5205': True}
    assert result['acquisition_projection_exact_v0712'] == {'5204': True, '5205': True}
    assert result['same_tick_phase_join'] == {'5204': True, '5205': True}
    assert all(row['arm_invocation_count'] == 1 for row in result['development_results'])


def test_combined_continuous_fields_are_present() -> None:
    rows = {int(row['seed']): row for row in frozen()['development_results']}
    assert rows[5204]['reserve_primary_class'] == 'GROSS_INCOME_INSUFFICIENT'
    assert rows[5205]['reserve_primary_class'] == 'GROSS_INCOME_INSUFFICIENT'
    assert rows[5204]['resource_affinity0'] > 0.0 and rows[5205]['resource_affinity0'] > 0.0
    assert rows[5205]['channel0_harvest_store_ingress_total'] > 0.0
    assert rows[5205]['realized_resource_energy_total'] > 0.0
    assert rows[5204]['raw_share_store_delta_exact_zero'] is True
    assert rows[5205]['raw_share_store_delta_exact_zero'] is True


def test_source_absence_is_typed_na_across_both_projections() -> None:
    absent = frozen()['source_absent_fixture']
    assert absent['source_available'] is False
    assert absent['phase_step_calls'] == 192 and absent['ordinary_birth_count'] == 0
    assert absent['reserve']['primary_reserve_class'] is None
    assert absent['reserve']['records'] is None
    assert absent['acquisition']['records'] is None
    assert absent['acquisition_estimands']['resource_affinity0'] is None


def test_future_candidate_is_metadata_only() -> None:
    result = frozen()
    assert result['future_candidate_family'] == '66000xxx'
    assert result['future_panels']['P1'] == list(range(66000101, 66000165))
    assert result['future_panels']['P2'] == list(range(66000201, 66000265))
    candidate = {seed for panel in result['future_panels'].values() for seed in panel}
    assert not candidate.intersection({5204, 5205})
    assert result['future_target_present'] is False


def test_handoff_is_preregistration_review_not_formal() -> None:
    result = frozen()
    assert result['classification'] == 'FIRST_NEWBORN_ENERGY_ACQUISITION_CADENCE_COMBINED_PANEL_PIPELINE_MECHANICALLY_VALID_PREREGISTRATION_REVIEW_NEXT'
    assert result['next_component'] == 'REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_ACQUISITION_CADENCE_PREREGISTRATION'


def test_current_code_exact_rebuilds_frozen_preflight() -> None:
    expected = frozen()
    actual = build_preflight()
    assert actual['canonical_sha256'] == expected['canonical_sha256']
    assert json.loads(json.dumps(actual, ensure_ascii=False)) == expected
