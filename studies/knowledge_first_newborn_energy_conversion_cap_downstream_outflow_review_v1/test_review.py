import json
from pathlib import Path
from studies.knowledge_first_newborn_energy_conversion_cap_downstream_outflow_review_v1.review import build_review,canon
H=Path(__file__).resolve().parent
def frozen(): return json.loads((H/'review.json').read_text())
def test_exact_rebuild():
 a=frozen(); b=build_review(); assert a==b; assert canon({k:v for k,v in a.items() if k!='canonical_sha256'})==a['canonical_sha256']
def test_facts_contracts():
 r=frozen(); assert r['source_fact_passed']==r['source_fact_total']; assert r['review_contract_passed']==r['review_contract_total']
def test_packet_signature_boundary():
 r=frozen(); a=r['owner_source_audit']; assert a['packet_sender_cost']==1.1400000000000001; assert len(a['packet_signature_events'])==2; assert 'NOT_SERIALIZED' in a['packet_signature_interpretation']
def test_next_is_mediation_review_not_repricing():
 r=frozen(); assert r['information_value']['packet_sender_cost_mediation_review'].startswith('SELECT'); assert not r['intervention_authorized']
