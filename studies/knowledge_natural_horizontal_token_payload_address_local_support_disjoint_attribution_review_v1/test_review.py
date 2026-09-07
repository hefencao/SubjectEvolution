from __future__ import annotations

import json
from pathlib import Path

from studies.knowledge_natural_horizontal_token_payload_address_local_support_disjoint_attribution_review_v1.review import build_review

HERE = Path(__file__).resolve().parent


def test_review_exact() -> None:
    value = build_review()
    assert value == json.loads((HERE / "review.json").read_text())
    assert value["source_fact_passed"] == value["source_fact_total"]
    assert value["review_contract_passed"] == value["review_contract_total"]
    assert value["mechanism_admission"] == "NO_NEW_MECHANISM"
    assert value["production_owner_review"]["node_input_and_trace_are_whole_node_heritable_fields"] is True
    assert value["production_owner_review"]["coordinate_identity_draws_are_distinct"] is True
    assert value["basis_permutation_diagnostic"]["monte_carlo"]["sender_event"]["zero_fraction"] > 0.05
    assert value["basis_permutation_diagnostic"]["formal_p_value_authority"] is False
    assert value["simulation_runs"] == 0
    assert value["fresh77000_reruns"] == 0
