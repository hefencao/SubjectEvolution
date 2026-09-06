from __future__ import annotations
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def frozen(): return json.loads((HERE/'review.json').read_text())
def test_source_facts():
 r=frozen(); assert r['source_fact_passed']==r['source_fact_total']==9
def test_contracts():
 r=frozen(); assert r['review_contract_passed']==r['review_contract_total']==19
def test_source_absence_boundary():
 r=frozen(); assert r['frozen_target_design']['source_absence'].startswith('retained as source_available=false'); assert r['assessment_boundary']['flow_prevalence_denominator_source_present_only']
def test_execution_boundary():
 r=frozen(); e=r['execution_contract']; assert e['single_cli_invocation'] and e['max_workers']==16 and e['no_seed_replacement'] and not e['fresh_execution_before_prereg_commit']
def test_handoff():
 r=frozen(); assert r['classification']=='FRESH656_FIRST_NEWBORN_ENERGY_FLOW_PREREGISTRATION_DESIGN_ADMITTED_TARGET_FREEZE_NEXT'; assert r['next_component']=='PREREGISTER_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_FLOW_PANEL'
