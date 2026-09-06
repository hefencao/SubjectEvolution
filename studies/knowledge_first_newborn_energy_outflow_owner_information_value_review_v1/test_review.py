from __future__ import annotations
import hashlib, json
from pathlib import Path
HERE=Path(__file__).resolve().parent

def frozen(): return json.loads((HERE/'review.json').read_text())
def canon(v): return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def test_identity():
 r=frozen(); unsigned={k:v for k,v in r.items() if k!='canonical_sha256'}; assert canon(unsigned)==r['canonical_sha256']
def test_facts():
 r=frozen(); assert r['source_fact_passed']==r['source_fact_total']==26; assert all(r['source_facts'].values())
def test_review_contracts():
 r=frozen(); assert r['review_contract_passed']==r['review_contract_total']==12; assert all(r['review_contracts'].values())
def test_packet_arithmetic_is_diagnostic_not_attribution():
 d=frozen()['diagnostic_arithmetic']; assert abs(d['packet_receive_cost_per_accepted_packet']-0.64)<1e-12; assert d['seed5204_fraction_explained_by_hypothetical_one_packet']>0.99; assert 'does not infer' in d['interpretation']
def test_missing_owner_set():
 o=frozen()['owner_audit']; assert 'accepted epistemic packet receiver debit' in o['enabled_missing_high_information']; assert 'contained-object maintenance debit' in o['enabled_missing_high_information']; assert 'resource-metabolism processing energy' in o['present_but_zero_or_disabled_here']
def test_boundary_and_handoff():
 r=frozen(); assert r['fresh_scientific_runs']==0 and r['simulation_step_calls']==0 and not r['shared_runtime_change']; assert r['next_component']=='PREFLIGHT_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_OUTFLOW_OWNER_LEDGER_REFINEMENT'
