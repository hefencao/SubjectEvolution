from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v2 import contract, preexec, run_panel


def test_v0976_frozen_preregistration() -> None:
    target = contract.verify_target(require_result_root_absent=True)
    static = run_panel.validate_only()
    checked = preexec.validate_preexec()
    assert target["canonical_sha256"] == "310b9af94a147844a2f8abfe0ba82e69f4eb5db50e7ff2adea617bb7a6a36035"
    assert static["total_step_budget"] == 2168
    assert static["fresh_task_simulations_constructed"] == 0
    assert static["H128_executed"] is False
    assert checked["check_passed"] == checked["check_total"] == 39
    assert checked["fresh_H128_steps"] == 0
