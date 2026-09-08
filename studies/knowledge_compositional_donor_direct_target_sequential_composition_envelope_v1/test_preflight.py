from studies.knowledge_compositional_donor_direct_target_sequential_composition_envelope_v1 import preflight
def test_preflight():
 v=preflight.build_preflight();preflight.validate_preflight(v);assert v['canonical_sha256']==preflight.canonical_sha256({k:x for k,x in v.items() if k!='canonical_sha256'})
