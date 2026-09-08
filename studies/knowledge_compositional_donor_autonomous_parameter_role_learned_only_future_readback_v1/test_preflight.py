from studies.knowledge_compositional_donor_autonomous_parameter_role_learned_only_future_readback_v1.preflight import build_preflight, validate_preflight

def test_preflight_contract():
 v=build_preflight(); validate_preflight(v)
 assert v['aggregate']['sources']==20
 assert v['aggregate']['target_sources']==11
 assert v['aggregate']['argument_sources']==9
