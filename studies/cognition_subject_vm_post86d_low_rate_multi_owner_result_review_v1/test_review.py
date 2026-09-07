from studies.cognition_subject_vm_post86d_low_rate_multi_owner_result_review_v1.review import (
    build_review,
)


def test_multi_owner_result_review() -> None:
    value = build_review()
    assert value["source_fact_passed"] == value["source_fact_total"]
    assert value["review_contract_passed"] == value["review_contract_total"]
    assert value["endpoint_catalog"]["all_endpoint_count"] == 1024
    assert value["endpoint_catalog"]["cross_endpoint_count"] == 8
    assert value["decision"]["all_endpoints"] == 1024
