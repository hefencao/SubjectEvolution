from studies.knowledge_compositional_donor_autonomous_feedback_address_maturation_envelope_v1.preflight import build_preflight,validate_preflight

def test_preflight_contract():
 v=build_preflight(); validate_preflight(v)
 assert v['source']['entity_id']==8886000093
 assert v['source']['consequence_ports']==[19,27]
 assert v['aggregate']['no_topology_hits']==v['aggregate']['nonlearning_nohit_exact']
