import json
from pathlib import Path
from studies.knowledge_first_newborn_lifecycle_funnel_panel_v1_assessment.assessor import build_assessment,CLASS,NEXT
HERE=Path(__file__).resolve().parent
def frozen():return json.loads((HERE/'assessment.json').read_text())
def test_exact():assert frozen()==build_assessment()
def test_contracts():
 r=frozen();assert r['source_fact_passed']==r['source_fact_total']==8;assert r['assessment_contract_passed']==r['assessment_contract_total']==16
def test_stage_localization():
 a=frozen()['panel_assessment']['ALL']['stages'];assert a['energy_ready_any']['count']==0 and a['energy_ready_any']['wilson95'][1]<0.057;assert a['fertility_ready_any']['count']==22 and a['fertility_ready_any']['wilson95'][0]>0;assert a['eligible_any']['count']==0
def test_continuous_support():
 c=frozen()['continuous_support'];assert c['reproduction_energy_requirement']==1.8;assert c['max_energy_at_policy']['max']<1.8;assert c['max_energy_margin_to_requirement']<0
def test_boundary_and_next():
 r=frozen();assert r['classification']==CLASS and r['next_component']==NEXT;assert not r['lifecycle_intervention_authorized'];assert not r['readback_utility_qualified'];assert r['fresh_scientific_runs']==0
