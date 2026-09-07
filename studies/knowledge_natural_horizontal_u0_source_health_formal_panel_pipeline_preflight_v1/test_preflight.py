import json
from pathlib import Path
from studies.knowledge_natural_horizontal_u0_source_health_formal_panel_pipeline_preflight_v1.preflight import build_preflight
HERE=Path(__file__).resolve().parent;VALUE=build_preflight()
def test_exact():
 v=VALUE;assert v==json.loads((HERE/'preflight.json').read_text());assert v['source_fact_passed']==v['source_fact_total'];assert v['preflight_contract_passed']==v['preflight_contract_total']
def test_runner_atomic_and_raw_only():
 v=VALUE;e=v['development_execution'];assert e['completed_source_count']==2 and e['partial_source_count']==0 and e['resolved_max_workers']==2;assert all(not r['scientific_assessment_performed'] for r in v['development_records'])
def test_zero_content_and_zero_downstream_are_valid():
 c=VALUE['controlled_schema'];assert c['zero_content_transport']['content_sidecars']['W5_any_packet_freeze']==1;assert c['zero_content_transport']['content_sidecars']['W5F_sender_float_nonzero_freeze']==0;assert all(x==0 for x in c['all_downstream_zero']['stage_counts'].values())
