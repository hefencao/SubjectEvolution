from __future__ import annotations

import json
from pathlib import Path

from studies.knowledge_natural_horizontal_u0_source_health_information_value_review_v1.review import build_review

HERE = Path(__file__).resolve().parent


def test_review_exact() -> None:
    value = build_review()
    assert value == json.loads((HERE / "review.json").read_text())
    assert value["source_fact_passed"] == value["source_fact_total"]
    assert value["review_contract_passed"] == value["review_contract_total"]
    assert value["source_health_layers"]["broad_gate"] is None
    assert value["source_health_layers"]["independent_unit"] == "COMPLETE_NATURAL_U0_WORLD_TRAJECTORY"
    assert value["next_pipeline_contract"]["NGLK_enabled"] is False
    assert value["next_pipeline_contract"]["schema_factorized_operations_enabled"] is False
    assert value["fresh_identity_selected"] is False
    assert value["simulation_runs"] == 0


def test_opportunity_authority_is_scale_only() -> None:
    value = build_review()
    p = value["opportunity_planning"]
    assert p["accepted_birth_total"] == 1676
    assert p["accepted_birth_min"] == 45
    assert p["accepted_birth_max"] == 65
    assert p["authority_kind"] == "OPPORTUNITY_SCALE_ONLY_NOT_CONFIG_OR_OUTCOME"
    assert p["development_scale_candidate"]["scientific_budget_selected"] is False
    assert p["mechanical_grid_rough_anchor"]["iid_or_prevalence_authority"] is False
