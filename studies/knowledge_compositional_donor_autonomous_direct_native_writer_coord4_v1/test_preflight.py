from studies.knowledge_compositional_donor_autonomous_direct_native_writer_coord4_v1.preflight import build_preflight,validate_preflight

def test_preflight_contract():
 v=build_preflight(); validate_preflight(v)
 assert v['aggregate']['sources']==4
 assert all(x['native']['candidate']['coordinate']==4 for x in v['source_records'])
