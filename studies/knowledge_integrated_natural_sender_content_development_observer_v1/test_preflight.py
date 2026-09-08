from studies.knowledge_integrated_natural_sender_content_development_observer_v1.preflight import build_preflight, validate_preflight


def test_preflight():
    validate_preflight(build_preflight())
