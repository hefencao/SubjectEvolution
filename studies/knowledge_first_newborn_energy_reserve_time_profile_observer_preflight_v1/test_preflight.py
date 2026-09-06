from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def frozen() -> dict:
    return json.loads((HERE / "preflight.json").read_text())


def by_seed() -> dict[int, dict]:
    return {int(row["seed"]): row for row in frozen()["development_results"]}


def test_mechanical_contracts_complete() -> None:
    result = frozen()
    assert result["mechanical_contract_passed"] == result["mechanical_contract_total"] == 20


def test_development_identity_and_no_fresh() -> None:
    result = frozen()
    assert result["development_seeds"] == [5204, 5205]
    assert result["fresh_scientific_runs"] == 0
    assert result["shared_runtime_change"] is False


def test_packet_receive_is_pre_policy_visible() -> None:
    row = by_seed()[5204]
    record = next(r for r in row["records"] if r["phase_step"] == 17)
    assert record["owners"]["packet_receive_effective"] > 0.63
    assert record["checkpoints"]["post_packet_receive"] == record["checkpoints"]["policy_visible"]
    assert record["checkpoints"]["post_packet_receive"] < record["checkpoints"]["post_metabolism"]


def test_positive_income_can_create_transient_reserve_above_policy_peak() -> None:
    row = by_seed()[5205]
    assert row["positive_income_tick_count"] == 5
    assert row["max_any_stage_energy"] > row["max_policy_visible_energy"]
    record = next(r for r in row["records"] if r["phase_step"] == 25)
    assert record["stage_income"]["share_income"] > 0.19
    assert record["checkpoints"]["post_share"] > record["checkpoints"]["policy_visible"]
    assert record["checkpoints"]["step_end"] < record["checkpoints"]["post_share"]


def test_refined_owner_ledger_closes_per_tick() -> None:
    for row in frozen()["development_results"]:
        assert row["all_residual_float_scale"] is True
        assert row["max_abs_closure_error"] == 0.0
        assert row["all_policy_capture_once"] is True


def test_handoff_is_information_value_review() -> None:
    result = frozen()
    assert result["classification"] == (
        "FIRST_NEWBORN_RESERVE_TIME_PROFILE_OBSERVER_MECHANICALLY_VALID_INFORMATION_VALUE_REVIEW_NEXT"
    )
    assert result["next_component"] == (
        "REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_RESERVE_TIME_PROFILE_INFORMATION_VALUE"
    )
    assert len(result["observer_file_sha256"]) == 64
