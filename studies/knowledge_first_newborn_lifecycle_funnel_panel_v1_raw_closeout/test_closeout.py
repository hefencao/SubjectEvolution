import json
from pathlib import Path
from studies.knowledge_first_newborn_lifecycle_funnel_panel_v1_raw_closeout.closeout import build_closeout
HERE=Path(__file__).resolve().parent
def frozen():return json.loads((HERE/'closeout.json').read_text())
def test_exact():assert frozen()==build_closeout()
def test_integrity():
 r=frozen();assert r['source_fact_passed']==r['source_fact_total']==16;assert r['closeout_contract_passed']==r['closeout_contract_total']==8
def test_complete():
 r=frozen();assert r['aggregate_raw']['source_count']==64;assert r['aggregate_raw']['source_available_count_raw']==64;assert r['aggregate_raw']['direct_birth_count_raw']==0
def test_stage_counts_raw():
 s=frozen()['aggregate_raw']['stage_counts_raw'];assert s['energy_ready_any']==0;assert s['fertility_ready_any']==22;assert s['eligible_any']==s['attempt_any']==s['success_any']==s['direct_birth_any']==0
def test_next():
 r=frozen();assert r['fresh_family_consumed'];assert r['next_component']=='ASSESS_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_LIFECYCLE_FUNNEL_PANEL'
