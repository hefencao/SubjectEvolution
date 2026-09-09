from __future__ import annotations

from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v3 import contract, preexec


def test_v3_frozen_contract_and_preexec() -> None:
    verified = contract.verify_target(require_result_root_absent=True)
    assert verified["canonical_sha256"] == "44cbb782047db62a133847fe026bda25e0974ef23e2bbdccb3a2a891e0f6e32e"
    assert verified["task_units"] == 16
    assert verified["total_step_budget"] == 2168
    result = preexec.validate_preexec()
    assert result["check_passed"] == result["check_total"] == 36
    assert result["formal_H128_steps"] == 0
