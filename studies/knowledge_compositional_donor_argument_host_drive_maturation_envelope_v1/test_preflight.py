from studies.knowledge_compositional_donor_argument_host_drive_maturation_envelope_v1.preflight import build_preflight, validate_preflight


def test_preflight_contract() -> None:
    value = build_preflight()
    validate_preflight(value)
    assert len(value["source_records"]) == 3
    assert sum(record["candidate_children"] for record in value["source_records"]) == 24576
    assert all(not record["source_argument_host"]["any_structural_drive"] for record in value["source_records"])
