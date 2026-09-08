from studies.cognition_subject_vm_post86d_full_share_ordinary_context_candidate_route_v1.preflight import build_preflight, validate_preflight


def test_preflight_contract() -> None:
    value = build_preflight()
    validate_preflight(value)
    assert all(r['valid']['primary_positive'] for r in value['child_records'])
    assert all(not r['missing_required_item']['primary_positive'] for r in value['child_records'])
    assert all(not r['unbound_required_target']['primary_positive'] for r in value['child_records'])
