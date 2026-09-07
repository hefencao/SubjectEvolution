import json
from pathlib import Path
from studies.knowledge_natural_horizontal_u0_source_health_pipeline_preflight_v1.preflight import build_preflight
HERE=Path(__file__).resolve().parent
def test_exact():
 v=build_preflight(); assert v==json.loads((HERE/'preflight.json').read_text()); assert v['source_fact_passed']==v['source_fact_total']; assert v['preflight_contract_passed']==v['preflight_contract_total']; assert v['simulation_runs']==0
def test_u0_and_controlled_join():
 v=build_preflight(); c=v['development_config']; assert not c['NGLK_enabled']; assert c['input_schema']=='legacy-flat-v1'; assert c['input_presence_probability']==0.0; assert all(v['controlled_aligned']['stage']['stage_counts'][w]>0 for w in ('W8','W9','W10')); assert all(v['controlled_disjoint']['stage']['stage_counts'][w]==0 for w in ('W8','W9','W10'))
def test_validate_only_process_shell():
 v=build_preflight(); p=v['process_shell']; assert p['worker_count']==2; assert p['partial_dirs_after_closeout']==[]; assert p['all_simulation_constructed_false']; assert p['all_step_calls_zero']
