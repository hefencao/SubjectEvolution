from studies.cognition_structured_field_complete_operation_source_supply_preflight_v1 import preflight

def test_preflight():
    value=preflight.build()
    assert all(value['facts'].values())
    assert value['source_manifest']['E']['qualified_pool']==14
    assert value['source_manifest']['F']['qualified_pool']==17
