from studies.cognition_subjectvm_founder_initialization_shared_implementation_v1.preflight import build_preflight, validate_preflight


def test_preflight() -> None:
    validate_preflight(build_preflight())
