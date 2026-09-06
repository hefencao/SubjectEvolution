import inspect,json
from pathlib import Path
from studies.knowledge_epistemic_readback_natural_runtime_request_attribution_panel_v1.contract import PANEL_SEEDS,RESULT_ROOT,TARGET_PATH,build_target,verify_target
from studies.knowledge_epistemic_readback_natural_runtime_request_attribution_panel_v1.core import composed_cfg,functional_censor

def test_panel_and_root():
 assert PANEL_SEEDS['P1']==tuple(range(653101,653133));assert PANEL_SEEDS['P2']==tuple(range(653133,653165));assert not RESULT_ROOT.exists()
def test_target_rebuilds_exact():
 actual=json.loads(TARGET_PATH.read_text());assert actual==build_target();v=verify_target();assert v['independent_source_count']==64 and v['result_root_absent']
def test_actual_runner_development_preflight_is_frozen():
 t=json.loads(TARGET_PATH.read_text());a=t['runner_apparatus'];assert a['actual_runner_development_passed'] is True;assert a['actual_runner_development_seeds']==[5204,5205]
def test_runner_imports_attribution_core_and_requires_explicit_flag():
 text=Path(__file__).with_name('run_panel.py').read_text();assert 'from studies.knowledge_epistemic_readback_natural_runtime_request_attribution_panel_v1.core import execute_seed' in text;assert "'--run-panel'" in text or '"--run-panel"' in text
 sig=inspect.signature(composed_cfg);assert tuple(sig.parameters)==('seed','p')
def test_functional_censor_contract():
 assert functional_censor(source_phase=189)['functional_complete'] is True
 assert functional_censor(source_phase=190)['functional_right_censor_reason']=='F1_HORIZON'
 assert functional_censor(source_phase=100,source_alive=False)['functional_right_censor_reason']=='SOURCE_LOST'
def test_attribution_is_not_v0663_qualification_retry():
 t=json.loads(TARGET_PATH.read_text());assert t['attribution_estimands']['qualification_retry'] is False;assert t['attribution_estimands']['no_8_of_32_qualification_gate_applied'] is True
