from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def frozen() -> dict:
    return json.loads((HERE / 'closeout.json').read_text())


def test_integrity_facts_complete() -> None:
    result = frozen()
    assert result['source_fact_passed'] == result['source_fact_total'] == 31


def test_closeout_contracts_complete() -> None:
    result = frozen()
    assert result['closeout_contract_passed'] == result['closeout_contract_total'] == 11
    assert result['fresh_family_consumed'] is True
    assert result['formal_invocations'] == 1


def test_execution_shape_and_primary_raw_counts() -> None:
    raw = frozen()['aggregate_raw']
    assert raw['world_count_raw'] == raw['source_available_count_raw'] == 64
    assert raw['source_absent_count_raw'] == 0
    assert raw['primary_class_counts_raw'] == {
        'GROSS_INCOME_INSUFFICIENT': 50,
        'GROSS_SUFFICIENT_NEVER_TRANSIENT_READY': 12,
        'TRANSIENT_READY_NOT_POLICY_READY': 0,
        'POLICY_READY': 2,
    }


def test_refined_owner_gap_preserved_not_assigned() -> None:
    result = frozen()
    raw = result['aggregate_raw']
    assert raw['refined_owner_float_scale_closure_count_raw'] == 63
    assert raw['refined_owner_gap_count_raw'] == 1
    gap = result['refined_owner_gap_raw']
    assert len(gap) == 1 and gap[0]['seed'] == 65700112
    assert gap[0]['gap_records'] == [{
        'phase_step': 191,
        'unattributed_effective_outflow': 0.9999998807907104,
        'effective_total_outflow': 1.0126633048057556,
        'explicit_effective_sum': 0.012663424015045166,
        'post_signal_energy': 1.8221981525421143,
        'pre_central_energy': 0.8221981525421143,
        'post_signal_to_pre_central_drop': 1.0,
        'closure_error': 0.0,
    }]
    assert result['closeout_contracts']['owner_gap_not_posthoc_assigned'] is True


def test_handoff_is_owner_gap_source_review() -> None:
    result = frozen()
    assert result['classification'] == (
        'FRESH65700_TIME_PROFILE_RAW_COMPLETE_SINGLE_USE_CONSUMED_'
        'ONE_REFINED_OWNER_GAP_SOURCE_REVIEW_NEXT'
    )
    assert result['next_component'] == (
        'REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_'
        'ENERGY_RESERVE_TIME_PROFILE_OWNER_CLOSURE_GAP_SOURCE_FIRST'
    )
