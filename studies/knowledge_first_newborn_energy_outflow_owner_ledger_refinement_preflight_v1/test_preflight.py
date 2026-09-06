from __future__ import annotations
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent

def frozen():return json.loads((HERE/'preflight.json').read_text())
def canon(v):return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def test_identity():
 r=frozen();u={k:v for k,v in r.items() if k!='canonical_sha256'};assert canon(u)==r['canonical_sha256']
def test_mechanical_contracts():
 r=frozen();assert r['mechanical_contract_passed']==r['mechanical_contract_total']==22;assert all(r['mechanical_contracts'].values())
def test_refined_residual_is_float_scale_on_both_development_sources():
 for row in frozen()['development_results']:assert abs(row['sums']['unattributed_effective_outflow'])<2e-7
def test_seed5204_packet_and_object_decomposition():
 row={r['seed']:r for r in frozen()['development_results']}[5204]['sums'];assert abs(row['packet_receive_effective']-0.64)<2e-6;assert abs(row['object_interaction_effective']-0.0005)<2e-6;assert abs(row['custody_transition_effective']-0.005)<2e-6;assert abs(row['contained_maintenance_effective'])<2e-6
def test_seed5205_object_ecology_decomposition():
 row={r['seed']:r for r in frozen()['development_results']}[5205]['sums'];assert abs(row['packet_receive_effective'])<2e-6;assert abs(row['object_interaction_effective']-0.002)<2e-6;assert abs(row['custody_transition_effective']-0.02)<2e-6;assert abs(row['contained_maintenance_effective']-0.04)<2e-6
def test_boundary():
 r=frozen();assert r['fresh_scientific_runs']==0 and not r['shared_runtime_change'];assert r['next_component']=='REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_REFINED_ENERGY_OUTFLOW_OWNER_INFORMATION_VALUE'
