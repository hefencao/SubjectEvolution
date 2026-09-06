from __future__ import annotations
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def frozen():return json.loads((HERE/'review.json').read_text())
def canon(v):return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def test_identity():
 r=frozen();u={k:v for k,v in r.items() if k!='canonical_sha256'};assert canon(u)==r['canonical_sha256']
def test_facts():
 r=frozen();assert r['source_fact_passed']==r['source_fact_total']==18;assert all(r['source_facts'].values())
def test_contracts():
 r=frozen();assert r['review_contract_passed']==r['review_contract_total']==11;assert all(r['review_contracts'].values())
def test_lifetime_outflow_is_reusable():
 a=frozen()['reusable_authority'];assert a['cumulative_income_reaches_birth_to_requirement_gap_count']==18;assert a['those18_also_have_lifetime_outflow_at_least_gap_count']==18;assert a['max_policy_energy_max']<1.8
def test_owner_and_time_are_not_reconstructed():
 m=frozen()['irrecoverable_from_fresh656_raw'];assert 'accepted packet receive count/debit' in m['cannot_reconstruct'];assert 'per-tick policy energy trajectory' in m['cannot_reconstruct_temporal']
def test_boundary():
 r=frozen();assert r['fresh_scientific_runs']==0 and r['simulation_step_calls']==0 and not r['shared_runtime_change'];assert r['next_component']=='PREFLIGHT_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_RESERVE_TIME_PROFILE_OBSERVER'
