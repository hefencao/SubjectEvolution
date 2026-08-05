from pathlib import Path
import json

from se.analysis.subject_vm_thought_event_t12_phenotype_cost import assess
from se.experiments.subject_vm_thought_event_t12_phenotype_cost import (
    ThoughtEventT12Parameters,
    run_t12_study,
)

CONFIG = Path("configs/mvp_short_subject_vm_thought_event_t12_phenotype_cost.json")


def test_t12_three_seed_mechanism_smoke(tmp_path: Path) -> None:
    report = run_t12_study(
        CONFIG,
        output_dir=tmp_path / "study",
        parameters=ThoughtEventT12Parameters(seeds=(13501, 13502, 13503)),
        overwrite=True,
    )
    result = assess(
        tmp_path / "study" / "study_report.json",
        output=tmp_path / "assessment.json",
    )
    assert report["project_version"]
    assert result["passed"] is True
    assert result["mechanism_contract"]["cost_order_disabled_low_medium_high"] is True
    assert result["mechanism_contract"]["equal_width_port_identity_has_equal_cost"] is True
    assert result["mechanism_contract"]["cost_substrate_disabled_preserves_activation_semantics"] is True
    assert result["mechanism_contract"]["energy_debited"] is False


def test_t12_formal_fixture_contract() -> None:
    fixture = json.loads(Path("tests/fixtures/thought_event_t12_phenotype_cost.json").read_text())
    assert fixture["passed"] is True
    assert fixture["seed_count"] == 9
    assert fixture["qualification"]["physical_energy_coupling_authorized"] is False
    assert fixture["qualification"]["next_stage"].startswith("T13")
