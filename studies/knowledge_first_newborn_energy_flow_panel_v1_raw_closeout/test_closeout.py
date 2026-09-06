from __future__ import annotations
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def frozen(): return json.loads((HERE/'closeout.json').read_text())
def test_integrity_facts():
 r=frozen(); assert r['source_fact_passed']==r['source_fact_total']==16
def test_closeout_contracts():
 r=frozen(); assert r['closeout_contract_passed']==r['closeout_contract_total']==10
def test_execution_complete_consumed():
 r=frozen(); assert r['fresh_family_consumed']; assert r['aggregate_raw']['world_count']==64; assert r['aggregate_raw']['source_available_count_raw']==64
def test_raw_counts_not_assessment():
 r=frozen(); assert r['closeout_contracts']['no_wilson_or_flow_interpretation']; assert r['aggregate_raw']['flow_counts_raw']['tracked_positive_income_any']==59
def test_handoff():
 r=frozen(); assert r['classification']=='FRESH656_FIRST_NEWBORN_ENERGY_FLOW_RAW_COMPLETE_SINGLE_USE_CONSUMED_ASSESSMENT_NEXT'; assert r['next_component']=='ASSESS_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_FLOW_PANEL'
