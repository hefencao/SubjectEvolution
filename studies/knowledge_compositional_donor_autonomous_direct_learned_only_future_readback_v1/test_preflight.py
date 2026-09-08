from studies.knowledge_compositional_donor_autonomous_direct_learned_only_future_readback_v1.preflight import build_preflight,validate_preflight

def test_preflight_contract():
 v=build_preflight();validate_preflight(v)
 assert v['aggregate']['sources']==4
 assert all(r['realignment']['learned_only_exact_after_realign'] for r in v['records'])
