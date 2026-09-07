from studies.cognition_subject_vm_post86d_fdr_information_value_review_v1.review import build_review


def test_post86d_fdr_information_value_review() -> None:
    value = build_review()
    assert value['source_fact_passed'] == value['source_fact_total']
    assert value['review_contract_passed'] == value['review_contract_total']
    assert value['options']['fixed_low_rate_neutral_birth_grid']['decision'] == 'SELECT'
    assert value['selected_grid']['births'] == 16384
    assert value['selected_grid']['production_owner_probability'] == 0.01
    assert value['simulation_runs'] == 0
