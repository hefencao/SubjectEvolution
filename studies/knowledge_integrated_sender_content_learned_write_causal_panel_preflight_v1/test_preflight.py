from studies.knowledge_integrated_sender_content_learned_write_causal_panel_preflight_v1.preflight import build_preflight,validate_preflight

def test_preflight_contract():
    v=build_preflight();validate_preflight(v)
