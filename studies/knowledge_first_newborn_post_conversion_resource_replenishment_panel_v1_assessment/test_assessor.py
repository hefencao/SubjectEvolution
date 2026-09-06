import json
from pathlib import Path
from studies.knowledge_first_newborn_post_conversion_resource_replenishment_panel_v1_assessment.assessor import build_assessment
HERE=Path(__file__).resolve().parent
def test_exact():assert build_assessment()==json.loads((HERE/'assessment.json').read_text())
def test_contract():
 a=build_assessment();assert a['source_fact_passed']==a['source_fact_total']==18
 assert a['all32']['harvest_selected_total']==a['all32']['harvest_success_total']==122
 assert a['harvest_event_composition']['channel0_positive_events']==36 and a['harvest_event_composition']['other_channels_only_events']==86
 assert a['support_strata']['gross_sufficient5']['source_any_channel0_raw']==5
 assert not a['intervention_authorized'] and not a['environment_change_authorized']
