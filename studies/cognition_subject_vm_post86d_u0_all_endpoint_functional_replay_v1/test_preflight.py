from studies.cognition_subject_vm_post86d_u0_all_endpoint_functional_replay_v1.preflight import (
    build_preflight,
)


def test_u0_all_endpoint_functional_replay() -> None:
    value = build_preflight()
    assert value["source_fact_passed"] == value["source_fact_total"]
    assert value["preflight_contract_passed"] == value["preflight_contract_total"]
    assert value["functional_replay"]["endpoint_count"] == 1024
    assert value["cross_node_edge_cut"]["pair_count"] == 8
    assert all(value["known_fixture"].values())
