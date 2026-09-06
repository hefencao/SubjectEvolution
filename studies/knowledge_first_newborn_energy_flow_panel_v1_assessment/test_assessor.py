from __future__ import annotations
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def frozen(): return json.loads((HERE/'assessment.json').read_text())
def test_facts():
 r=frozen(); assert r['source_fact_passed']==r['source_fact_total']==8
def test_contracts():
 r=frozen(); assert r['assessment_contract_passed']==r['assessment_contract_total']==13
def test_aggregate_flow():
 a=frozen()['panel_assessment']['ALL']; assert a['source_available_count']==64; assert a['flow_estimands']['harvest_success_any']['count']==64; assert a['flow_estimands']['tracked_positive_income_any']['count']==59
def test_continuous_boundary():
 c=frozen()['continuous_support']; assert c['all_max_policy_energy_below_requirement']; assert c['sources_tracked_income_at_least_birth_to_requirement_gap']==18; assert c['max_observed_policy_energy_margin_to_requirement']<0
def test_handoff():
 r=frozen(); assert not r['intervention_authorized']; assert r['next_component']=='REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_NET_ACCUMULATION_OUTFLOW_SOURCE_FIRST'
