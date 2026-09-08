from studies.cognition_subject_vm_post86d_operation_consumer_compatible_functional_replay_v1.preflight import build_preflight, validate_preflight

def test_v0848_consumer_compatible_replay() -> None:
    value=build_preflight(); validate_preflight(value)
    assert value['replay']['endpoint_count']==1024
    assert value['replay']['condition_endpoint_counts']['zero']['strict_share_triple']==0
    assert value['replay']['standing_lineage81']['any_mechanical']['strict_share_triple'] is False
    assert value['simulation_runs']==0
