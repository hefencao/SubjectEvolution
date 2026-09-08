from studies.knowledge_founder_activated_integrated_sender_content_paired_panel_preflight_v1.preflight import build_preflight,validate_preflight

def test_preflight_contract():
    v=build_preflight();validate_preflight(v)
