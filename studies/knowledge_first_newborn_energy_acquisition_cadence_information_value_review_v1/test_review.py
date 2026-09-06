from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def frozen() -> dict:
    return json.loads((HERE / 'review.json').read_text())


def test_source_facts_complete() -> None:
    result = frozen()
    assert result['source_fact_passed'] == result['source_fact_total'] == 22


def test_review_contracts_complete() -> None:
    result = frozen()
    assert result['review_contract_passed'] == result['review_contract_total'] == 19
    assert result['fresh_scientific_runs'] == 0
    assert result['candidate_fresh_jobs_executed'] == 0
    assert result['shared_runtime_change'] is False


def test_fixed128_is_planning_not_rare_ready_gate() -> None:
    result = frozen()
    sample = result['sample_size_review']
    assert sample['planning_only_not_preregistration'] is True
    assert sample['worlds'] == 128 and sample['panels'] == 2 and sample['panel_size'] == 64
    assert sample['probability_at_least16_gross_sufficient'] > 0.99
    assert sample['both_panels_probability_at_least8_gross_sufficient'] > 0.95
    assert sample['two48_both_panels_probability_at_least8_gross_sufficient'] < 0.95
    assert sample['policy_ready_minimum_support_gate'] is None
    assert result['architecture_options']['E_new128_two64'].startswith('SELECT_')


def test_nonharvest_coverage_is_not_a_fixture_gate() -> None:
    result = frozen()
    assert result['source_facts']['current_f1_raw_resource_share_disabled'] is True
    assert result['source_facts']['fresh656_realized_without_own_harvest_channel0_4_of64'] is True
    assert result['sample_size_review']['probability_at_least4_object_only_if_rate_repeats'] > 0.95
    assert result['planned_estimands']['raw_share_contract'].startswith('Current F1 freezes raw-resource SHARE disabled')
    assert result['planned_estimands']['object_path_contract'].startswith('Object transfer remains a real positive ingress owner')


def test_fresh_identity_audit_is_strict() -> None:
    result = frozen()
    audit = result['freshness_audit']
    assert audit['rejected_candidate_family'] == '65800xxx'
    assert audit['rejected_candidate_collision_token'] == 65800221
    assert audit['candidate_family'] == '66000xxx'
    assert audit['git_history_exact_integer_token_hits'] == 0
    assert audit['external_results_exact_integer_token_hits'] == 0
    assert audit['filename_exact_token_hits'] == 0
    assert audit['result_root_absent'] is True
    assert result['panels']['P1'] == list(range(66000101, 66000165))
    assert result['panels']['P2'] == list(range(66000201, 66000265))


def test_pipeline_preflight_before_prereg_and_formal() -> None:
    result = frozen()
    req = result['pipeline_requirements']
    assert req['compose_v0712_acquisition_with_v0701_reserve_timing_same_invocation'] is True
    assert req['development5204_5205_exact_rebuild_against_both_authorities'] is True
    assert result['formal_panel_authorized'] is False
    assert result['intervention_authorized'] is False
    assert result['next_component'] == (
        'PREFLIGHT_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_'
        'ENERGY_ACQUISITION_CADENCE_PANEL_PIPELINE'
    )
