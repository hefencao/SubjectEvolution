from studies.cognition_subject_vm_post86d_entity_first_activation_support_preflight_v1.preflight import build_preflight
def test_preflight():
 v=build_preflight();assert v['source_fact_passed']==v['source_fact_total'];assert v['preflight_contract_passed']==v['preflight_contract_total'];assert v['supported_count']==9;assert v['history_dependent_zero_count']==7
