from __future__ import annotations
import json
from pathlib import Path

REPORT = Path(__file__).with_name('report.json')

def test_formal_halt_surface_is_single_use_and_unassessed() -> None:
    d=json.loads(REPORT.read_text())
    assert d['formal_invocation']['formal_panel_invocation_count']==1
    assert d['formal_invocation']['orchestrator_exit_code']==1
    assert d['formal_invocation']['first_reported_failure_seed']==414114
    m=d['mechanical_state_after_halt']
    assert m['partial_source_count']==16
    assert m['partial_sources']==list(range(414101,414117))
    assert m['final_source_count']==0
    assert m['nonempty_stderr_count']==1
    assert m['execution_json_exists'] is False
    assert m['assessment_json_exists'] is False

def test_failure_is_runner_horizon_config_check_not_scientific_direction() -> None:
    d=json.loads(REPORT.read_text())
    f=d['failure_identity']
    assert f['exception']=='RuntimeError: same-enabled branch config drift'
    assert f['restore_with_until_tick'] is True
    assert f['scientific_outcome_required_for_diagnosis'] is False
    s=d['scientific_boundary']
    assert s['D_mix_values_read_for_execution_steering'] is False
    assert s['scientific_assessment_performed'] is False
    assert s['414xxx_rerun_authorized'] is False
    assert s['414xxx_replacement_or_resume_authorized'] is False
