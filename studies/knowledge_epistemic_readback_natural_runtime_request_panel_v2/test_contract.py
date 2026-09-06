import ast,inspect,json
from pathlib import Path
from studies.knowledge_epistemic_readback_natural_runtime_request_panel_v2.contract import PANEL_SEEDS,RESULT_ROOT,TARGET_PATH,build_target,verify_target
from studies.knowledge_epistemic_readback_runtime_request_runner_apparatus_v2.core import composed_cfg

def test_replacement_panel_and_root():
 assert PANEL_SEEDS['P1']==tuple(range(652101,652133));assert PANEL_SEEDS['P2']==tuple(range(652133,652165));assert not RESULT_ROOT.exists()
def test_target_rebuilds_exact():
 actual=json.loads(TARGET_PATH.read_text());assert actual==build_target();v=verify_target();assert v['independent_source_count']==64 and v['result_root_absent']
def test_actual_runner_development_preflight_is_frozen():
 t=json.loads(TARGET_PATH.read_text());a=t['runner_apparatus'];assert a['actual_runner_development_passed'] is True;assert a['actual_runner_development_seeds']==[5204,5205]
def test_runner_imports_shared_core_and_requires_explicit_flag():
 text=Path(__file__).with_name('run_panel.py').read_text();assert 'from studies.knowledge_epistemic_readback_runtime_request_runner_apparatus_v2.core import execute_seed' in text;assert 'def composed_cfg' not in text;assert "'--run-panel'" in text or '"--run-panel"' in text
 sig=inspect.signature(composed_cfg);assert tuple(sig.parameters)==('seed','p')
