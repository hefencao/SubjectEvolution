from studies.knowledge_epistemic_readback_runtime_request_observer_preflight_v1.preflight import (
    CLASSIFICATION,
    NEXT_COMPONENT,
    build_preflight,
)


def test_all_mechanical_contracts_pass() -> None:
    p=build_preflight(); assert p['mechanical_contract_passed']==p['mechanical_contract_total']


def test_observer_is_exact_and_does_not_duplicate_projection() -> None:
    p=build_preflight(); m=p['mechanical_contracts']
    assert m['project_wrapper_call_count_exact'] and m['production_accounting_projection_calls_exact']
    assert m['subject_vm_snapshot_exact'] and m['entity_energy_exact'] and m['readback_stats_exact']
    assert p['baseline_accounting']==p['observed_accounting']


def test_request_and_exposure_are_separable_in_real_transition_path() -> None:
    p=build_preflight(); first,second=p['observer_records']
    assert first['focus_request_visible'] and first['focus_exposed']
    assert second['focus_request_visible'] and second['focus_eligible_copy_count']==1 and second['focus_search_paid']
    assert not second['focus_selection_selected'] and not second['focus_exposed']


def test_preflight_stops_before_fresh_runtime_qualification() -> None:
    p=build_preflight(); assert p['classification']==CLASSIFICATION; assert p['next_component']==NEXT_COMPONENT
    assert p['fresh_scientific_runs']==0 and p['shared_runtime_change'] is False
    assert p['runtime_request_qualification'] is False and p['knowledge_utility_qualification'] is False
