from pathlib import Path
import json

from se import __version__
from se.analysis.subject_vm_thought_event_t13_physical_cost import assess
from se.experiments.subject_vm_thought_event_t13_physical_cost import (
    ThoughtEventT13Parameters,
    run_t13_study,
)

CONFIG = Path("configs/mvp_short_subject_vm_thought_event_t13_physical_cost.json")


def test_t13_three_seed_physical_cost_smoke(tmp_path: Path) -> None:
    report = run_t13_study(
        CONFIG,
        output_dir=tmp_path / "study",
        parameters=ThoughtEventT13Parameters(seeds=(13601, 13602, 13603)),
        overwrite=True,
    )
    result = assess(
        tmp_path / "study" / "study_report.json",
        output=tmp_path / "assessment.json",
    )
    assert report["project_version"] == __version__
    assert result["passed"] is True
    assert result["mechanism_contract"]["ordinary_energy_settlement_used"] is True
    assert result["mechanism_contract"]["structure_plus_operation_additivity_exact"] is True
    assert result["mechanism_contract"]["zero_content_equal_structure_cost_exact"] is True
    assert result["mechanism_contract"]["no_recall_external_cost_match_exact"] is True
    assert result["mechanism_contract"]["objective_fact_or_value_used"] is False
    assert result["health"]["turnover_qualified"] is False


def test_t13_formal_fixture_contract() -> None:
    fixture = json.loads(Path("tests/fixtures/thought_event_t13_physical_cost.json").read_text())
    assert fixture["passed"] is True
    assert fixture["seed_count"] == 9
    assert fixture["energy"]["maximum_reconstruction_residual"] <= 1e-12
    assert fixture["health"]["short_horizon_alive_preserved_all_arms"] is True
    assert fixture["health"]["births_observed"] == 0
    assert fixture["health"]["deaths_observed"] == 0
    assert fixture["health"]["turnover_qualified"] is False
    assert fixture["next_stage"].startswith("T14")
