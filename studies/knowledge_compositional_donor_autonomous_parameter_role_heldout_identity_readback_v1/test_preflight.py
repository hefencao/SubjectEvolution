from studies.knowledge_compositional_donor_autonomous_parameter_role_heldout_identity_readback_v1.preflight import build_preflight, validate_preflight

def test_preflight_contract():
 v=build_preflight(); validate_preflight(v)
 assert v['aggregate']['sources']==20
 assert v['heldout_context']['heldout_entity_id']!=v['heldout_context']['source_entity_id']
