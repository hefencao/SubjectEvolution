import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / "studies/d1z_catalytic_selection_substrate_s0_v1/final/catalytic_selection_substrate_s0_result.json"
ASSESSMENT = ROOT / "studies/d1z_catalytic_selection_substrate_s0_v1/final/cat_s0_assessment.json"


def test_cat_s0_formal_negative_is_frozen_without_rescue() -> None:
    result = json.loads(RESULT.read_text(encoding="utf-8"))
    assessment = json.loads(ASSESSMENT.read_text(encoding="utf-8"))
    assert result["qualified"] is False
    assert result["qualified_sources"] == 3
    assert result["required_sources"] == 7
    assert assessment["scientific_qualification"] is False
    assert assessment["qualified_sources"] == 3
    assert assessment["gate_counts"] == result["gate_counts"]
    assert assessment["raw_result_sha256"] == hashlib.sha256(RESULT.read_bytes()).hexdigest()


def test_cat_s0_failure_is_concentrated_in_exposed_persistence_gate() -> None:
    assessment = json.loads(ASSESSMENT.read_text(encoding="utf-8"))
    assert assessment["failure_concentration"] == {
        "all_other_frozen_gates_pass_sources": 8,
        "gate_pass_sources": 3,
        "only_gate_below_7_of_8": "exposed_long_horizon_survival_or_reproduction_failure",
    }
    audit = assessment["root_cause_audit"]
    assert audit["pressure_pool_lifecycle_confound"]["maintenance_only_energy_budget_after_240"] < 0.0
    assert audit["population_scaled_opportunity_supply_confound"]["fixed_reference_if_supply_did_not_scale_with_alive"] == 7680
