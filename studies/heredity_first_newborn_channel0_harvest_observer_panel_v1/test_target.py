import json
from pathlib import Path

from studies.heredity_first_newborn_channel0_harvest_observer_panel_v1.freeze_target import build_target
from studies.heredity_first_newborn_channel0_harvest_observer_panel_v1.run_panel import validate_target

HERE = Path(__file__).resolve().parent


def test_target_freeze_and_validate_only_contract() -> None:
    target = json.loads((HERE / "target.json").read_text())
    assert build_target() == target
    jobs = validate_target(target)
    assert len(jobs) == target["source_count"] == 32
    assert target["followup_steps"] == 24
    assert target["cohort_contract"]["source_replacement"] is False
    assert target["cohort_contract"]["horizon_extension"] is False
    assert target["cohort_contract"]["fresh_supply"] is False
    assert target["execution_contract"]["single_cli_invocation"] is True
    assert target["execution_contract"]["automatic_resume_rerun_overwrite"] is False
    assert target["interpretation_contract"]["post_assessment_hard_stop"]
