from studies.knowledge_compositional_donor_autonomous_parameter_role_credit_maturation_envelope_v1.preflight import build_preflight,validate_preflight

def test_preflight_contract():
 v=build_preflight();validate_preflight(v)
 assert v['source']['entity_id']==8888001336
 assert v['aggregate']['matching_address']>0
