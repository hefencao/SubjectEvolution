from studies.cognition_subject_vm_post86d_graph_internal_controlled19_reachability_preflight_v1.preflight import build_preflight
def test_preflight():
 v=build_preflight();assert v['source_fact_passed']==v['source_fact_total'];assert v['preflight_contract_passed']==v['preflight_contract_total'];assert v['reachable_count']==19
