from __future__ import annotations

from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v4 import contract, preexec


def test_v4_frozen_contract_and_preexec() -> None:
    verified = contract.verify_target(require_result_root_absent=True)
    assert verified["canonical_sha256"] == "cebb6942f80af48a269b3df2fe1716a5784505eae5c72ca0c463a39cf87818ac"
    assert verified["task_units"] == 16
    assert verified["total_step_budget"] == 2168
    result = preexec.validate_preexec()
    assert result["check_passed"] == result["check_total"] == 50
    assert result["formal_H128_steps"] == 0
