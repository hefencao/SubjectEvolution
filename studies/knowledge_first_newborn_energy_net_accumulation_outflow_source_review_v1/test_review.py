from __future__ import annotations
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def frozen(): return json.loads((HERE/'review.json').read_text())
def test_facts():
 r=frozen();assert r['source_fact_passed']==r['source_fact_total']==20
def test_contracts():
 r=frozen();assert r['review_contract_passed']==r['review_contract_total']==17
def test_architecture():
 r=frozen();assert r['architecture_options']['E_two_level_study_local_energy_ledger']=='SELECT_LOWEST_DEBT';assert r['architecture_options']['C_add_shared_per_entity_cost_sidecar'].startswith('REJECT')
def test_closure_boundary():
 l=frozen()['selected_ledger'];assert l['unattributed_allowed'];assert 'unattributed' in l['closure_required'];assert l['requested_vs_effective_separate']
def test_handoff():
 r=frozen();assert r['next_component']=='PREFLIGHT_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_OUTFLOW_LEDGER_OBSERVER'
