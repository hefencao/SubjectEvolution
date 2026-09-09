from __future__ import annotations

from studies.cognition_structured_field_donor_source_cue_geometry_preflight_v1.preflight import validate_frozen


def test_frozen_v0972_structured_field_source_and_cue_preflight() -> None:
    value = validate_frozen()
    assert value["source_fact_passed"] == value["source_fact_total"]
    assert value["preflight_contract_passed"] == value["preflight_contract_total"]
    assert value["maturation"]["E_selection"]["generation"] == 4096
    assert value["maturation"]["F_selection"]["generation"] == 1024
    assert value["F_lifecycle_cue_geometry"]["all_four_strict_reachable_in_full_6d"]
