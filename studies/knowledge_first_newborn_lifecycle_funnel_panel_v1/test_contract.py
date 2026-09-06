import json
from pathlib import Path
from studies.knowledge_first_newborn_lifecycle_funnel_panel_v1.contract import PANEL_SEEDS,TARGET_PATH,build_target,verify_target

def test_panel_family():
 assert PANEL_SEEDS['P1']==tuple(range(655101,655133));assert PANEL_SEEDS['P2']==tuple(range(655133,655165))
def test_target_rebuilds_exact_long_term():
 actual=json.loads(TARGET_PATH.read_text());assert actual==build_target();v=verify_target();assert v['independent_source_count']==64
def test_funnel_authority():
 t=json.loads(TARGET_PATH.read_text());f=t['funnel_contract'];assert f['formal_authority']=='nonexclusive source-level stages';assert f['category_secondary_only'];assert f['zero_positive_valid'];assert f['support_floor'] is None
def test_execution_contract():
 t=json.loads(TARGET_PATH.read_text());e=t['execution_contract'];assert e['max_workers']==16 and e['single_cli_invocation'];assert e['result_root_absent_at_freeze'] is True;assert not e['automatic_resume_rerun_overwrite'];assert not e['fresh_execution_before_prereg_commit']
def test_assessment_separate():
 a=json.loads(TARGET_PATH.read_text())['assessment_boundary'];assert a['raw_execution_does_not_interpret_stage_prevalence'] and a['assessment_is_separate_unit'] and not a['readback_utility_qualification']
