import json
from pathlib import Path
from studies.cognition_subject_vm_post86d_parameterized_operation_role_cohistory_grid_v1.preflight import build_preflight, validate_preflight

HERE = Path(__file__).resolve().parent


def test_parameterized_operation_role_cohistory_grid_exact() -> None:
    value = build_preflight(); validate_preflight(value)
    frozen = json.loads((HERE / "preflight.json").read_text())
    assert value == frozen
    assert value["identity_contract"]["extends_v0814_family"] is False
    assert value["config_contract"]["births"] == 131072
    assert value["same_identity_repeatability_exact"] is True
    assert value["simulation_runs"] == value["fresh_scientific_runs"] == 0
