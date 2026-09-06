from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def frozen() -> dict:
    return json.loads((HERE / "review.json").read_text())


def test_source_facts_complete() -> None:
    result = frozen()
    assert result["source_fact_passed"] == result["source_fact_total"] == 18


def test_review_contracts_complete() -> None:
    result = frozen()
    assert result["review_contract_passed"] == result["review_contract_total"] == 21
    assert result["fresh_scientific_runs"] == 0
    assert result["shared_runtime_change"] is False


def test_fresh_family_and_fixed_sample() -> None:
    result = frozen()
    assert result["candidate_fresh_family"] == "65700xxx"
    assert result["panels"]["P1"] == list(range(65700101, 65700133))
    assert result["panels"]["P2"] == list(range(65700133, 65700165))
    assert result["sample_size_review"]["worlds"] == 64
    assert result["architecture_options"]["D_new_fresh64_two_panel"].startswith("SELECT_")


def test_freshness_is_zero_hit_without_relaxing_rule() -> None:
    audit = frozen()["freshness_audit"]
    assert audit["current_repo_and_results_exact_integer_token_hits"] == 0
    assert audit["git_history_exact_integer_token_hits"] == 0
    assert audit["filename_exact_token_hits"] == 0
    assert audit["result_root_absent"] is True
    assert audit["six_digit_namespace_scan"]["clean_complete_64_seed_families"] == 0


def test_primary_reserve_classes_keep_timing_distinction() -> None:
    classes = frozen()["frozen_estimands"]["primary_reserve_class"]
    assert "GROSS_SUFFICIENT_NEVER_TRANSIENT_READY" in classes
    assert "TRANSIENT_READY_NOT_POLICY_READY" in classes
    assert "POLICY_READY" in classes
    assert frozen()["frozen_estimands"]["old_lifetime_flow_role"].startswith(
        "lifetime total outflow is retained only as closure/support"
    )


def test_no_intervention_and_handoff() -> None:
    result = frozen()
    assert result["intervention_authorized"] is False
    assert result["timing_prevalence_qualified"] is False
    assert result["owner_prevalence_qualified"] is False
    assert result["next_component"] == (
        "PREFLIGHT_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_"
        "ENERGY_RESERVE_TIME_PROFILE_PANEL_PIPELINE"
    )
