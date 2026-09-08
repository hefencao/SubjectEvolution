from studies.cognition_subjectvm_founder_activation_paired_development_panel_preflight_v1.preflight import build_preflight, validate_preflight


def test_preflight_contract() -> None:
    value = build_preflight()
    validate_preflight(value)
