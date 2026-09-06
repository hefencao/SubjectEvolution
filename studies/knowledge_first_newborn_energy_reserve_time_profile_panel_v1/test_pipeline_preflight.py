from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def frozen() -> dict:
    return json.loads((HERE / "development_runner_preflight.json").read_text())


def test_mechanical_contracts_complete() -> None:
    result = frozen()
    assert result["mechanical_contract_passed"] == result["mechanical_contract_total"] == 23


def test_development_exact_and_candidate_not_executed() -> None:
    result = frozen()
    assert result["development_jobs"] == [[5204, "DEV1"], [5205, "DEV2"]]
    assert result["source_present_exact_reference"] == {"5204": True, "5205": True}
    assert result["future_candidate_family"] == "65700xxx"
    candidate = {seed for seeds in result["future_panels"].values() for seed in seeds}
    assert not candidate.intersection({5204, 5205})
    assert result["fresh_scientific_runs"] == 0


def test_per_tick_raw_is_persisted() -> None:
    rows = {int(row["seed"]): row for row in frozen()["development_results"]}
    assert rows[5204]["records_persisted"] == rows[5204]["source_ledger_tick_count"] == 11
    assert rows[5205]["records_persisted"] == rows[5205]["source_ledger_tick_count"] == 71


def test_source_absence_is_typed_na() -> None:
    absent = frozen()["source_absent_fixture"]
    assert absent["source_available"] is False
    assert absent["records"] is None
    assert absent["primary_reserve_class"] is None
    assert absent["policy_requirement_crossing_any"] is None
    assert absent["packet_receive_effective_any"] is None


def test_all_primary_classes_are_mechanically_reachable() -> None:
    assert frozen()["synthetic_primary_classes"] == {
        "gross_insufficient": "GROSS_INCOME_INSUFFICIENT",
        "gross_sufficient_never_transient": "GROSS_SUFFICIENT_NEVER_TRANSIENT_READY",
        "transient_not_policy": "TRANSIENT_READY_NOT_POLICY_READY",
        "policy_ready": "POLICY_READY",
    }


def test_handoff_is_preregistration_review() -> None:
    result = frozen()
    assert result["classification"] == (
        "FIRST_NEWBORN_RESERVE_TIME_PROFILE_FORMAL_PIPELINE_MECHANICALLY_VALID_"
        "PREREGISTRATION_REVIEW_NEXT"
    )
    assert result["next_component"] == (
        "REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_"
        "ENERGY_RESERVE_TIME_PROFILE_PREREGISTRATION"
    )
    assert result["shared_runtime_change"] is False
