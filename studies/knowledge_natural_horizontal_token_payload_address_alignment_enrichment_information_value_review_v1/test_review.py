from __future__ import annotations

import json
from pathlib import Path

from studies.knowledge_natural_horizontal_token_payload_address_alignment_enrichment_information_value_review_v1.review import build_review

HERE = Path(__file__).resolve().parent


def test_review_exact() -> None:
    value = build_review()
    assert value == json.loads((HERE / "review.json").read_text())
    assert value["source_fact_passed"] == value["source_fact_total"]
    assert value["review_contract_passed"] == value["review_contract_total"]
    assert value["information_value"]["existing_frozen_authority_can_answer_structural_alignment"] is False
    assert value["information_value"]["development_structural_observer_adds_unique_information"] is True
    assert value["future_source_count_selected"] is False
    assert value["fresh_identity_selected"] is False
    assert value["new_mechanism_admitted"] is False
    assert value["simulation_runs"] == 0
