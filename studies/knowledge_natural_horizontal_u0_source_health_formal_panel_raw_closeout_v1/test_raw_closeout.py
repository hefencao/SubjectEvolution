import json
from pathlib import Path
from studies.knowledge_natural_horizontal_u0_source_health_formal_panel_raw_closeout_v1.closeout import build_closeout
HERE=Path(__file__).resolve().parent
def test_exact():
 v=build_closeout();assert v==json.loads((HERE/'raw_closeout.json').read_text());assert v['source_fact_passed']==v['source_fact_total'];assert v['closeout_contract_passed']==v['closeout_contract_total']
def test_complete_and_consumed():
 v=build_closeout();assert v['execution']['completed_source_count']==32 and v['execution']['world_steps_observed']==32000;assert v['execution']['partial_source_count']==0;assert v['fresh77100_permanently_consumed']
def test_no_assessment_or_distribution_aggregation():
 v=build_closeout();assert not v['scientific_assessment_performed'];assert not v['scientific_distribution_aggregated'];assert v['closeout_contracts']['assessment_next_only']
