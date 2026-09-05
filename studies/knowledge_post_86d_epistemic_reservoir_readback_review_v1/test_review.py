from studies.knowledge_post_86d_epistemic_reservoir_readback_review_v1.review import build_review


def test_source_facts_are_exact() -> None:
    result = build_review()
    assert result["source_fact_passed"] == result["source_fact_total"] == 8


def test_architecture_contracts_are_exact() -> None:
    result = build_review()
    assert result["contract_passed"] == result["contract_total"] == 17
    assert result["classification"] == "GRAPH_QUERY_ASSOCIATIVE_EPISTEMIC_RESERVOIR_READBACK_SELECTED_DESIGN_NEXT"
    assert result["next_p0"] == "DESIGN_POST_86D_EPISTEMIC_RESERVOIR_ASSOCIATIVE_READBACK"


def test_one_dimensional_query_counterexample_is_preserved() -> None:
    result = build_review()
    candidate = result["candidates"]["port20_only_associative_query"]
    assert candidate["decision"] == "REJECT"
    geometry = candidate["mechanical_counterexample"]
    assert geometry["one_dim_ranked_ids"][0] == 1002
    assert geometry["content_ranked_ids"][0] == 1001
