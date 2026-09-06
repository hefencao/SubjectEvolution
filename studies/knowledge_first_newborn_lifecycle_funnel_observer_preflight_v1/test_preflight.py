import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent

def frozen():return json.loads((HERE/'preflight.json').read_text())
def canon(v):return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def test_frozen_identity_and_observer_source():
 r=frozen();u={k:v for k,v in r.items() if k!='canonical_sha256'};assert canon(u)==r['canonical_sha256'];assert hashlib.sha256((HERE/'preflight.py').read_bytes()).hexdigest()==r['observer_file_sha256']
def test_contracts_all_pass():
 r=frozen();assert r['mechanical_contract_passed']==r['mechanical_contract_total']==18
def test_two_exact192_development_worlds():
 r=frozen();assert all(x['phase_step_calls']==192 for x in r['development_results'])
def test_source_identity_and_birth_match_prior_pipeline():
 r=frozen();assert [(x['seed'],x['ordinary_birth_count'],x['source_phase']) for x in r['development_results']]==[(5204,12,7),(5205,8,14)]
def test_no_fresh_or_shared_change():
 r=frozen();assert r['fresh_scientific_runs']==0 and not r['shared_runtime_change']
