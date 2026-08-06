from __future__ import annotations

import json
from pathlib import Path

from se.experiments.subject_vm_sg04_multi_history_turnover_health import (
    ARMS,
    CHECKPOINTS,
    Parameters,
    SAFE_SCALE,
)


def _load(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def test_turnover_parameters_and_arm_contract_are_frozen() -> None:
    Parameters().validate()
    assert CHECKPOINTS == (120, 240, 360, 480)
    assert SAFE_SCALE == 0.0000078125
    assert ARMS == (
        "top1-enabled-sham",
        "top2-count-only",
        "top2-physical",
        "top2-no-modulation-equal-cost-control",
    )


def test_sg04_multi_history_turnover_formal_fixture() -> None:
    fixture = _load("tests/fixtures/sg04_multi_history_turnover_health.json")
    assert fixture["passed"] is True
    assert fixture["status"] == (
        "qualified-multi-history-fact-read-physical-debit-turnover-health-current-equal-fact-semantics"
    )
    contract = fixture["turnover_contract"]
    assert contract["ready_seed_count"] == 3
    assert contract["all_arms_ready_in_all_sources"] is True
    assert contract["cost_count_contract_exact"] is True
    assert contract["equal_cost_no_modulation_control_exact"] is True
    assert contract["physical_debit_changes_world_vs_count_only"] is True
    assert all(item["all_arms_turnover_ready"] for item in fixture["per_seed"])


def test_turnover_decision_does_not_authorize_normalization_or_top2() -> None:
    decision = _load(
        "protocols/decisions/subject_vm_sg04_multi_history_turnover_health_v1.json"
    )
    interpretation = decision["interpretation"]
    assert interpretation["current_equal_fact_turnover_health_qualified"] is True
    assert interpretation["normalization_placement_qualified"] is False
    assert interpretation["runtime_top2_authorized"] is False
    assert interpretation["multi_head_authorized"] is False
    assert interpretation["retention_or_fitness_claim_authorized"] is False
