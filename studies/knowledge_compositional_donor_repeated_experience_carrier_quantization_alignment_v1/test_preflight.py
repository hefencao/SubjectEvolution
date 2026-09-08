from studies.knowledge_compositional_donor_repeated_experience_carrier_quantization_alignment_v1.preflight import build_preflight, validate_preflight

def test_preflight_contract():
 v=build_preflight(); validate_preflight(v)
 assert v['aggregate']['sources']==6
 assert v['checkpoints']==[1,2,4,8,16,32,64,128]
