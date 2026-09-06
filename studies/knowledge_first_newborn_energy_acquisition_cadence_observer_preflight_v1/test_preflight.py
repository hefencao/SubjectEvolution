import json
from pathlib import Path

from studies.knowledge_first_newborn_energy_acquisition_cadence_observer_preflight_v1.preflight import CLASS, NEXT, build_preflight

HERE = Path(__file__).resolve().parent


def frozen():
    return json.loads((HERE / 'preflight.json').read_text())


def test_exact_rebuild():
    assert frozen() == build_preflight()


def test_contracts():
    result = frozen()
    assert result['mechanical_contract_passed'] == result['mechanical_contract_total'] == 27


def test_development_identity_and_existing_flow_match():
    rows = {row['seed']: row for row in frozen()['development_results']}
    assert rows[5204]['source_entity_id'] == rows[5205]['source_entity_id'] == 65
    assert rows[5204]['source_phase'] == 7
    assert rows[5205]['source_phase'] == 14
    assert rows[5204]['harvest_attempt_count'] == rows[5204]['harvest_success_count'] == 2
    assert rows[5205]['harvest_attempt_count'] == rows[5205]['harvest_success_count'] == 8


def test_store_and_metabolism_closure():
    for row in frozen()['development_results']:
        assert row['max_metabolism_store_abs_error'] < 3e-6
        assert row['max_whole_tick_store_abs_error'] < 3e-6
        assert row['max_store_continuity_abs_error'] < 3e-6
        assert row['max_realized_vs_converted0_abs_error'] < 3e-6
        assert row['max_converted0_rule_abs_error'] < 3e-6
        assert row['max_harvest_assimilation_abs_error'] < 3e-6


def test_observer_boundary():
    result = frozen()
    assert result['classification'] == CLASS
    assert result['next_component'] == NEXT
    assert result['fresh_scientific_runs'] == 0
    assert result['candidate_fresh_jobs_executed'] == 0
    assert not result['shared_runtime_change']
