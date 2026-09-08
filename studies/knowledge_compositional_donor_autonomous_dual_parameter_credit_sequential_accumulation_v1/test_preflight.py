from studies.knowledge_compositional_donor_autonomous_dual_parameter_credit_sequential_accumulation_v1.preflight import build_preflight, validate_preflight

def test_preflight_contract():
 v=build_preflight(); validate_preflight(v)
 assert len(v['source_records'])==2
 assert sum(r['candidate_children'] for r in v['source_records'])==16384
