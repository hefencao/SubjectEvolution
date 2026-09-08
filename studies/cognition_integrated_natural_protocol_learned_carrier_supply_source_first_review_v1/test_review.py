from studies.cognition_integrated_natural_protocol_learned_carrier_supply_source_first_review_v1.review import build_review,validate

def test_review_contract():
 v=build_review();validate(v)
 assert v['next_design']['world_runs']==32
 assert v['decision']['transport_mechanics_status']=='SUFFICIENT_EXISTING_EVIDENCE_NO_RERUN'
 assert v['decision']['selection_status']=='DIRECTIONAL_COMMUNICATION_CAPACITY_NOT_QUALIFIED'
