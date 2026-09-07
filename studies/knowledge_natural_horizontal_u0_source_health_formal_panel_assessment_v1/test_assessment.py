import json
from pathlib import Path
from studies.knowledge_natural_horizontal_u0_source_health_formal_panel_assessment_v1.assess import build_assessment
HERE=Path(__file__).resolve().parent
def test_exact():
 v=build_assessment();assert v==json.loads((HERE/'assessment.json').read_text());assert v['source_fact_passed']==v['source_fact_total'];assert v['assessment_contract_passed']==v['assessment_contract_total']
def test_dual_zero_and_transport_present():
 v=build_assessment();s=v['stage_assessment'];c=v['content_assessment'];assert s['W3']['world_support']==s['W4']['world_support']==0;assert s['W5']['world_support']==9 and s['W6']['world_support']==7 and s['W7']['world_support']==6;assert c['W5F_sender_float_nonzero_freeze']['event_count_total']==0;assert c['W5Q_quantized_nonzero_freeze']['event_count_total']==0
def test_no_rescue_or_simulation():
 v=build_assessment();assert v['simulation_runs']==0 and v['formal_runner_invocations']==0 and v['fresh77100_reruns']==0 and not v['new_mechanism_admitted']
