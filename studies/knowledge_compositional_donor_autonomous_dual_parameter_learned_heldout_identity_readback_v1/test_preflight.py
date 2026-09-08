from studies.knowledge_compositional_donor_autonomous_dual_parameter_learned_heldout_identity_readback_v1.preflight import build_preflight, validate_preflight

def test_preflight_contract():
 v=build_preflight(); validate_preflight(v)
 assert v['aggregate']['sources']==19
