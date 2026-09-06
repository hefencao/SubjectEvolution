import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def frozen():
    return json.loads((HERE / "preflight.json").read_text())


def canon(value):
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def test_artifact_identity():
    result = frozen()
    unsigned = {key: value for key, value in result.items() if key != "canonical_sha256"}
    assert canon(unsigned) == result["canonical_sha256"]


def test_all_mechanical_contracts_pass():
    result = frozen()
    assert result["mechanical_contract_passed"] == result["mechanical_contract_total"] == 21
    assert all(result["mechanical_contracts"].values())


def test_level1_energy_ledger_closes_exactly():
    for row in frozen()["development_results"]:
        sums = row["sums"]
        assert abs(sums["effective_total_outflow"] - row["telescoping_outflow"]) <= 1e-9
        assert abs(sums["effective_total_outflow"] - (sums["explicit_effective_sum"] + sums["unattributed_effective_outflow"])) <= 1e-9
        assert sums["effective_total_outflow"] >= -1e-9
        assert sums["unattributed_effective_outflow"] >= -1e-9


def test_identity_and_lifecycle_match_reference():
    rows = {row["seed"]: row for row in frozen()["development_results"]}
    assert rows[5204]["source_entity_id"] == rows[5205]["source_entity_id"] == 65
    assert rows[5204]["source_phase"] == 7 and rows[5204]["death_phase"] == 18
    assert rows[5205]["source_phase"] == 14 and rows[5205]["death_phase"] == 85
    assert rows[5204]["source_ledger_tick_count"] == 11
    assert rows[5205]["source_ledger_tick_count"] == 71


def test_owner_subset_remains_explicitly_incomplete_when_needed():
    rows = {row["seed"]: row for row in frozen()["development_results"]}
    r5204 = rows[5204]["sums"]
    r5205 = rows[5205]["sums"]
    assert r5204["unattributed_effective_outflow"] > 0.64
    assert r5205["unattributed_effective_outflow"] < 0.07
    assert r5205["central_effective"] > 1.0


def test_boundary():
    result = frozen()
    assert result["classification"] == "FIRST_NEWBORN_EXACT_EFFECTIVE_OUTFLOW_LEDGER_MECHANICALLY_VALID_OWNER_SUBSET_INFORMATION_VALUE_REVIEW_NEXT"
    assert result["next_component"] == "REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_OUTFLOW_OWNER_INFORMATION_VALUE"
    assert result["fresh_scientific_runs"] == 0
    assert not result["shared_runtime_change"]
