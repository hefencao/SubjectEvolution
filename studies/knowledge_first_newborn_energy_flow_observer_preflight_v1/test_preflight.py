import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def frozen():return json.loads((HERE/'preflight.json').read_text())
def canon(v):return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def test_artifact_identity():
 r=frozen();u={k:v for k,v in r.items() if k!='canonical_sha256'};assert canon(u)==r['canonical_sha256'];assert hashlib.sha256((HERE/'preflight.py').read_bytes()).hexdigest()==r['observer_file_sha256']
def test_all():
 r=frozen();assert r['mechanical_contract_passed']==r['mechanical_contract_total']==18
def test_identity_and_bounds():
 for x in frozen()['development_results']:
  assert x['phase_step_calls']==192 and x['harvest_success_count']<=x['harvest_attempt_count'];assert x['tracked_positive_energy_income']>=0;assert x['tracked_income_retention_residual']>=-1e-6
def test_distinguishes_acquisition_and_retention_cases():
 rows={x['seed']:x for x in frozen()['development_results']};assert rows[5204]['harvest_success_count']==2 and rows[5204]['tracked_positive_energy_income']==0;assert rows[5205]['harvest_success_count']==8 and rows[5205]['tracked_positive_energy_income']>0.48;assert rows[5205]['tracked_income_retention_residual']>rows[5205]['base_maintenance_lower_bound']
def test_boundary():
 r=frozen();assert r['classification']=='FIRST_NEWBORN_ENERGY_FLOW_OBSERVER_MECHANICALLY_VALID_INFORMATION_VALUE_REVIEW_NEXT';assert r['next_component']=='REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_FLOW_INFORMATION_VALUE';assert r['fresh_scientific_runs']==0 and not r['shared_runtime_change']
