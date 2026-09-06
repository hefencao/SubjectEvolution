import json
from pathlib import Path
from studies.knowledge_first_newborn_packet_sender_cost_mediation_preflight_v1.preflight import build_preflight,canon
H=Path(__file__).resolve().parent
def f():return json.loads((H/'preflight.json').read_text())
def test_exact_rebuild():
 a=f();assert a==build_preflight();assert canon({k:v for k,v in a.items() if k!='canonical_sha256'})==a['canonical_sha256']
def test_all():
 a=f();assert a['source_fact_passed']==a['source_fact_total'];assert a['mechanical_contract_passed']==a['mechanical_contract_total']
def test_packet_identity_and_refund():
 a=f();assert all(x['first_source_packet_identity_exact'] for x in a['positive_results']);assert all(abs(next(q for q in x['M']['packet_audit'] if q['source_packet_count']>0)['refund_total']-1.14)<1e-6 for x in a['positive_results'])
def test_peak_estimator_rejected():assert f()['estimator_diagnostic']['mechanical_result'].startswith('BLIND')
def test_negative_exact_noop():assert f()['negative_result']['M_equals_T'] is True
