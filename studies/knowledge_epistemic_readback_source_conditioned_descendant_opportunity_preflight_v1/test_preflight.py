import hashlib
import json
from pathlib import Path

from studies.knowledge_epistemic_readback_source_conditioned_descendant_opportunity_preflight_v1.preflight import canon

HERE = Path(__file__).resolve().parent


def frozen() -> dict:
    return json.loads((HERE / "preflight.json").read_text(encoding="utf-8"))


def test_frozen_artifact_identity_and_core_are_exact() -> None:
    result = frozen()
    unsigned = {key: value for key, value in result.items() if key != "canonical_sha256"}
    assert canon(unsigned) == result["canonical_sha256"]
    assert hashlib.sha256((HERE / "core.py").read_bytes()).hexdigest() == result["core_file_sha256"]


def test_mechanical_contracts_all_pass() -> None:
    result = frozen()
    assert result["mechanical_contract_passed"] == result["mechanical_contract_total"] == 18


def test_exact_horizon_is_preserved() -> None:
    result = frozen()
    assert all(row["phase_step_calls"] == 192 for row in result["development_results"])


def test_source_is_first_ordinary_newborn() -> None:
    result = frozen()
    for row in result["development_results"]:
        if row["ordinary_birth_count"]:
            assert row["selected_source_entity_id"] == row["birth_records"][0]["child_entity_id"]
            assert row["selected_source_phase_step"] == row["birth_records"][0]["phase_step"]


def test_no_fresh_or_shared_change() -> None:
    result = frozen()
    assert result["fresh_scientific_runs"] == 0
    assert result["formal_identity_selected"] is False
    assert result["shared_runtime_change"] is False
