from __future__ import annotations

import json
from pathlib import Path

from studies.knowledge_natural_horizontal_unassisted_baseline_authority_review_v1.review import build_review

HERE = Path(__file__).resolve().parent


def test_review_exact() -> None:
    value = build_review()
    assert value == json.loads((HERE / "review.json").read_text())
    assert value["source_fact_passed"] == value["source_fact_total"]
    assert value["review_contract_passed"] == value["review_contract_total"]
    assert value["interpretation_overlay"]["v0779_formal_raw_and_classification"] == "RETAIN_EXACT"
    assert value["interpretation_overlay"]["v0779_external_validity"].startswith("A1_ASSISTED")
    assert value["interpretation_overlay"]["v0780_hard_missing_alignment_owner_not_supported"].startswith("WITHHOLD_FOR_U0")
    assert value["u0_next_contract"]["NGLK_enabled"] is False
    assert value["u0_next_contract"]["fixed8_scaffold"] is False
    assert value["u0_next_contract"]["standing_high_rate_bootstrap"] is False
    assert value["u0_next_contract"]["inherited_strategy_neutralization"] is False
    assert value["new_mechanism_admitted"] is False
    assert value["fresh_identity_selected"] is False
    assert value["simulation_runs"] == 0
