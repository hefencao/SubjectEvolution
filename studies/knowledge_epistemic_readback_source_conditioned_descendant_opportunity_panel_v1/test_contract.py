import inspect,json
from pathlib import Path
from studies.knowledge_epistemic_readback_source_conditioned_descendant_opportunity_panel_v1.contract import PANEL_SEEDS,RESULT_ROOT,TARGET_PATH,build_target,verify_target
from studies.knowledge_epistemic_readback_source_conditioned_descendant_opportunity_preflight_v1.core import execute_seed

def test_panel_and_root():
 assert PANEL_SEEDS['P1']==tuple(range(654101,654133));assert PANEL_SEEDS['P2']==tuple(range(654133,654165));assert not RESULT_ROOT.exists()
def test_target_rebuilds_exact():
 actual=json.loads(TARGET_PATH.read_text());assert actual==build_target();v=verify_target();assert v['independent_source_count']==64 and v['result_root_absent']
def test_actual_runner_development_preflight_is_frozen():
 t=json.loads(TARGET_PATH.read_text());a=t['runner_apparatus'];assert a['actual_runner_development_passed'] is True;assert a['actual_runner_development_seeds']==[5204,5205];assert a['actual_runner_development_preflight_canonical_sha256']=='6488332893064b70e17abe70b083ad8129868ce11fa177552d5b125d451277a4'
def test_runner_imports_validated_core_and_requires_explicit_flag():
 text=Path(__file__).with_name('run_panel.py').read_text();assert 'knowledge_epistemic_readback_source_conditioned_descendant_opportunity_preflight_v1.core import execute_seed' in text;assert "'--run-panel'" in text or '"--run-panel"' in text;assert tuple(inspect.signature(execute_seed).parameters)==('seed','output_root')
def test_estimand_and_execution_boundaries():
 t=json.loads(TARGET_PATH.read_text());assert t['estimands']['zero_positive_execution_valid'] is True;assert t['estimands']['descendant_support_floor'] is None;assert t['estimands']['source_absent_is_not_descendant_negative'] is True;assert t['execution_contract']['no_seed_replacement'] and t['execution_contract']['no_horizon_extension'];assert t['assessment_boundary']['runtime_request_qualification'] is False
