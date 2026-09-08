from studies.knowledge_compositional_donor_bidirectional_learning_surface_sequential_accumulation_v1.preflight import build_preflight, validate_preflight

def test_preflight_contract():
 v=build_preflight(); validate_preflight(v)
 assert len(v['source_records'])==2
 assert sum(x['candidate_children'] for x in v['source_records'])==16384
