from studies.cognition_structured_field_ef_fresh_transient_learned_delta_readout_preflight_v1 import preflight

def test_preflight():
    v = preflight.build()
    assert all(v['facts'].values())
    assert v['development']['simulation_units'] == 16
    assert v['development']['learned_positive_units'] > 0
