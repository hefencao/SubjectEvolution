from __future__ import annotations

import json
from pathlib import Path

from studies.knowledge_first_newborn_energy_rate_balance_causal_assay_information_value_review_v1.review import (
    CLASSIFICATION, NEXT, build_review,
)

HERE = Path(__file__).resolve().parent


def frozen() -> dict:
    return json.loads((HERE / 'review.json').read_text())


def test_rebuild_exact() -> None:
    assert frozen() == build_review()


def test_source_facts_and_contracts_complete() -> None:
    result = frozen()
    assert result['source_fact_passed'] == result['source_fact_total'] == 18
    assert result['review_contract_passed'] == result['review_contract_total'] == 23


def test_conversion_cut_selected_without_parameter_tuning() -> None:
    result = frozen()
    assert result['selected_assay'] == 'conversion_cap_expression_cut'
    treatment = result['selected_development_treatment_contract']
    assert treatment['target_or_outcome_read'] is False
    assert treatment['treatment'].endswith('resource_store_capacity0')
    assert treatment['genotype'] == 'unchanged'
    assert treatment['config'] == 'same enabled production config both branches'


def test_other_candidates_remain_hold() -> None:
    candidates = frozen()['candidate_assays']
    assert candidates['central_bundle_expression_cut']['decision'] == 'HOLD_SECOND_LINE'
    assert candidates['acquisition_cadence_environment_perturbation']['decision'] == 'HOLD_NOT_FIRST_CAUSAL_ASSAY'
    assert candidates['horizon_right_censoring_control']['decision'] == 'HOLD_AS_PROTOCOL_CONTROL'


def test_no_formal_or_intervention_authority() -> None:
    result = frozen()
    assert result['fresh_scientific_runs'] == 0
    assert result['simulation_step_calls'] == 0
    assert result['shared_runtime_change'] is False
    assert result['intervention_authorized'] is False
    assert result['formal_panel_authorized'] is False
    assert result['selection_qualified'] is False
    assert result['V7_authorized'] is False


def test_handoff() -> None:
    result = frozen()
    assert result['classification'] == CLASSIFICATION
    assert result['next_component'] == NEXT
