from studies.cognition_structured_field_complete_operation_source_development_h128_v1 import closeout


def test_frozen_closeout():
    value = closeout.build()
    assert all(value['facts'].values())
    assert value['canonical_sha256'] == 'ae42f76326a303f2da34dd8d2826ee687b43c1a0af9148013db9d2acb282f057'
    assert value['H128']['E']['attempt_positive_sources'] == 8
    assert value['H128']['F']['attempt_positive_sources'] == 6
    assert value['H128']['E']['contradictions'] == 0
    assert value['H128']['F']['contradictions'] == 0
    assert value['route_decision']['fresh_v5'] == 'HOLD'
