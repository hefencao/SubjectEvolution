from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def frozen() -> dict:
    return json.loads((HERE / 'closeout.json').read_text())


def test_integrity_facts_complete() -> None:
    result = frozen()
    assert result['source_fact_passed'] == result['source_fact_total'] == 35


def test_closeout_contracts_complete() -> None:
    result = frozen()
    assert result['closeout_contract_passed'] == result['closeout_contract_total'] == 12
    assert result['fresh_family_consumed'] is True
    assert result['formal_invocations'] == 1
    assert result['scientific_assessment_performed'] is False


def test_execution_integrity_summary() -> None:
    summary = frozen()['integrity_summary']
    assert summary['world_count'] == summary['source_present_count'] == 128
    assert summary['source_absent_count'] == 0
    assert summary['panel_counts'] == {'P1': 64, 'P2': 64}
    assert summary['final_count'] == 128 and summary['partial_count'] == 0
    assert summary['formal_invocation_count'] == 1
    assert summary['one_f1_arm_per_source_count'] == 128
    assert summary['exact192_count'] == 128
    assert summary['same_run_phase_join_count'] == 128
    assert summary['raw_share_zero_invariant_count'] == 128


def test_raw_identity_frozen() -> None:
    result = frozen()
    assert result['target_canonical_sha256'] == '53dbe0e9a8383dab2cec59b4f850abb083b7e442bb75a51d9d8fc4e04a349452'
    assert result['execution_canonical_sha256'] == '1b0a049de00ff9f0aec41ce57d74c4fb389bada3b84cdcad399185ebc381ecec'
    assert result['raw_tree_digest'] == '9c0fee76a662756c4d94f00b6cdcb338f428cd968195650173045acbfc9b940e'
    assert result['raw_tree_file_count'] == 641


def test_handoff_is_assessment_only() -> None:
    result = frozen()
    assert result['classification'] == (
        'FRESH66000_ACQUISITION_CADENCE_RAW_COMPLETE_SINGLE_USE_CONSUMED_'
        'INTEGRITY_CLOSED_ASSESSMENT_NEXT'
    )
    assert result['next_component'] == (
        'ASSESS_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_'
        'ENERGY_ACQUISITION_CADENCE_PANEL'
    )
    assert result['intervention_authorized'] is False
