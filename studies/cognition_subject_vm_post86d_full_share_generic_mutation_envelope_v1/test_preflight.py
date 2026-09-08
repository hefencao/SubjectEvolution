from studies.cognition_subject_vm_post86d_full_share_generic_mutation_envelope_v1.preflight import build_preflight, validate_preflight


def test_preflight_contract() -> None:
    value = build_preflight()
    validate_preflight(value)
    assert value['aggregate']['candidate_births'] == 40960
    assert value['source_fact_passed'] == value['source_fact_total']
    assert value['preflight_contract_passed'] == value['preflight_contract_total']
