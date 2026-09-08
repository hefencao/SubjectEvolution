from studies.cognition_protocol_joint_route_reassessment_v1.review import build_review, validate

def test_route_reassessment():
 v=build_review(); validate(v)
 assert v['simulation_runs']==0
 assert v['route_reassessment']['protocol_joint_role']=='DIAGNOSTIC_SUFFICIENT_MOTIF_NOT_NECESSARY_KNOWLEDGE_ARCHITECTURE_GATE'
 assert v['route_reassessment']['ecological_depth_hard_bottleneck']=='NOT_ESTABLISHED'
 assert v['next_design']['direct_input_trace_protocol_required'] is False
 assert v['next_design']['ticks']==256
