import json
from pathlib import Path

from studies.knowledge_epistemic_address_profile_composition_preflight_v1.preflight import build_preflight

HERE = Path(__file__).resolve().parent


def test_epistemic_address_profile_composition_preflight() -> None:
    result = build_preflight()
    assert result == json.loads((HERE / "preflight.json").read_text())
    assert result["mechanical_contract_passed"] == result["mechanical_contract_total"] == 26
    assert result["standing_profile"]["input_width"] == 111
    assert result["ecological_profile"]["input_width"] == 111
    assert result["standing_profile"]["address_schema"] == "schema-factorized-operations-v1"
    assert result["ecological_profile"]["address_schema"] == "schema-factorized-operations-v1"
    assert result["standing_profile"]["subjects_with_any_epistemic_address"] > 0
    assert result["ecological_profile"]["subjects_with_any_epistemic_address"] > 0
    assert result["subset_identity"]["owner_subset_violations"] == 0
    assert result["subset_identity"]["topology_identity_mismatches"] == 0
    assert result["simulation_runs"] == 0
    assert result["fresh_scientific_runs"] == 0
    assert result["shared_runtime_change"] is False
    assert result["new_mechanism_admitted"] is False
    assert result["selection_v7_authorized"] is False
    assert result["next_component"] == "REVIEW_UNIFIED_SUBJECT_GRAPH_NATURAL_IMMEDIATE_HORIZONTAL_EPISTEMIC_FLOW_PREREGISTRATION"
