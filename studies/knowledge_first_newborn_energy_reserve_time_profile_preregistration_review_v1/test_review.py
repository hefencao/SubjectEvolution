from __future__ import annotations

import json
from pathlib import Path

from studies.knowledge_first_newborn_energy_reserve_time_profile_panel_v1.contract import (
    TARGET_PATH,
    verify_target,
)
from studies.knowledge_first_newborn_energy_reserve_time_profile_preregistration_review_v1.review import (
    build_target,
)

HERE = Path(__file__).resolve().parent


def target() -> dict:
    return json.loads(TARGET_PATH.read_text())


def review() -> dict:
    return json.loads((HERE / "review.json").read_text())


def test_review_facts_and_contracts_complete() -> None:
    result = review()
    assert result["source_fact_passed"] == result["source_fact_total"] == 13
    assert result["review_contract_passed"] == result["review_contract_total"] == 26
    assert result["fresh_scientific_runs"] == 0
    assert result["candidate_fresh_jobs_executed"] == 0


def test_target_rebuild_exact() -> None:
    assert build_target() == target()


def test_target_verifies_and_root_absent() -> None:
    verification = verify_target()
    assert verification["independent_source_count"] == 64
    assert verification["source_identity_count"] == 26
    assert verification["result_root_absent"] is True


def test_fixed_panel_and_source_contract() -> None:
    value = target()
    assert value["panels"]["P1"] == list(range(65700101, 65700133))
    assert value["panels"]["P2"] == list(range(65700133, 65700165))
    assert value["source_contract"]["total_phase_horizon"] == 192
    assert value["source_contract"]["source_selection_outcome_blind"] is True
    assert value["source_contract"]["source_absence_estimands_na"] is True


def test_primary_timing_owner_authority_frozen() -> None:
    value = target()
    assert value["primary_reserve_classification"]["classification_order"] == [
        "POLICY_READY",
        "TRANSIENT_READY_NOT_POLICY_READY",
        "GROSS_SUFFICIENT_NEVER_TRANSIENT_READY",
        "GROSS_INCOME_INSUFFICIENT",
    ]
    assert len(value["estimands"]["timing_fields"]) == 6
    assert len(value["estimands"]["owner_total_fields"]) == 10
    assert value["estimands"]["per_tick_records_persisted"] is True
    assert value["estimands"]["old_lifetime_flow_primary_again"] is False


def test_single_use_and_assessment_boundaries() -> None:
    value = target()
    execution = value["execution_contract"]
    assessment = value["assessment_boundary"]
    assert execution["single_cli_invocation"] is True
    assert execution["max_workers"] == 16
    assert execution["automatic_resume_rerun_overwrite"] is False
    assert execution["no_seed_replacement"] is True
    assert execution["no_horizon_extension"] is True
    assert execution["no_adaptive_sample_extension"] is True
    assert execution["fresh_execution_before_prereg_commit"] is False
    assert assessment["raw_execution_scientific_assessment"] is False
    assert assessment["owner_prevalence_descriptive_not_causal"] is True
    assert assessment["energy_readback_environment_intervention_authorized"] is False
