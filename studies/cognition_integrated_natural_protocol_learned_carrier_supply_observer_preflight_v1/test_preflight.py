from studies.cognition_integrated_natural_protocol_learned_carrier_supply_observer_preflight_v1.preflight import build_preflight,validate

def test_preflight_contract():
 v=build_preflight();validate(v)
 assert v['fixtures']['actual_learned_protocol_carrier']['learned_protocol_trace_carrier']
 assert v['fixtures']['decoy_learned_elsewhere']['any_actual_learned_state']
 assert not v['fixtures']['decoy_learned_elsewhere']['learned_protocol_trace_carrier']
