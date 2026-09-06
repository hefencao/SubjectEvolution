import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _result():
    return json.loads((HERE / "preflight.json").read_text())


def test_all_mechanical_contracts_pass():
    r = _result()
    assert r["mechanical_contract_passed"] == r["mechanical_contract_total"] == 23


def test_natural_birth_opportunity_is_directly_counted():
    r = _result()["natural_control"]
    assert r["phase_step_calls"] == 192 and r["full_horizon_complete"] is True
    assert r["ordinary_births_first_191"] == r["readback_inherited_births_first_191"]
    assert len([x for x in r["birth_records"] if x["phase_step"] <= 191]) == 191


def test_controlled_focus_observes_not_due_zero_state_on_same_projection():
    r = _result()["controlled_source_control"]
    assert len(r["focus_records"]) == 2
    for record in r["focus_records"]:
        assert record["request_zero_classification"] == "DUE_ZERO_STATE"
        assert record["query_zero_classification"] == "DUE_ZERO_STATE"
        for path in record["query_paths"] + record["request_paths"]:
            assert path["activation_period"] == 1
            assert path["due"] is True
            assert path["state"] == 0.0


def test_zero_classification_controls_cover_remaining_cases():
    r = _result()["synthetic_classification_controls"]
    assert r == {
        "not_due": "NOT_DUE",
        "due_zero_state": "DUE_ZERO_STATE",
        "nonzero_cancellation": "NONZERO_CONTRIBUTION_CANCELLATION",
        "float_nonzero_quantized_zero": "FLOAT_NONZERO_QUANTIZED_ZERO",
    }


def test_no_fresh_or_parameter_intervention():
    r = _result()
    assert r["fresh_scientific_runs"] == 0
    assert r["shared_runtime_change"] is False
    assert r["next_component"].startswith("REVIEW_")

def test_natural_f1_period_schedule_is_fixed_due_every_tick():
    r = _result()["natural_f1_activation_period_authority"]
    assert r["node_period_probability"] == 0.0
    assert r["max_activation_period"] == 0
    assert set(r["initial_periods"]) == {1}
