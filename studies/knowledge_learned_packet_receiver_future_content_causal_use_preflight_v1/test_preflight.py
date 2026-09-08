from studies.knowledge_learned_packet_receiver_future_content_causal_use_preflight_v1.preflight import (
    build_preflight,
    validate,
)


def test_preflight_contract() -> None:
    value = build_preflight()
    validate(value)
    assert value["simulation_runs"] == 0
    assert value["design"]["fixed_primary_denominator"] == 6
