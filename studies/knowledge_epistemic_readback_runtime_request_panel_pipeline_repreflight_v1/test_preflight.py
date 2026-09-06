import pytest
from studies.knowledge_epistemic_readback_runtime_request_panel_pipeline_repreflight_v1.preflight import build_preflight

@pytest.fixture(scope='module')
def result():
    return build_preflight()

def test_contracts_all_pass(result):
    assert result['mechanical_contract_passed']==result['mechanical_contract_total']==20

def test_absent_is_fixed_horizon_and_found_is_prospective(result):
    a=result['natural_source_absent_control']; f=result['controlled_source_found_control']
    assert a['phase_step_calls']==192 and a['source_found'] is False
    assert f['source_found'] is True and f['phase_step_calls']==f['source_birth_phase_step']+1

def test_focus_observer_captures_two_transition_layers(result):
    rec=result['controlled_source_found_control']['focus_records']; assert len(rec)==2
    assert all({'threshold_requested','quantized_query_nonzero','projection_paid','request_visible','eligible_copy_count','search_paid','selected','exposed'} <= set(x) for x in rec)

def test_no_scientific_promotion(result):
    assert result['fresh_scientific_runs']==0 and not result['runtime_request_qualification'] and not result['selection_qualification'] and not result['V7_authorized']
