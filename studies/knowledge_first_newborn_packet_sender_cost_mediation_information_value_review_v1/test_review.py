import json
from pathlib import Path
from studies.knowledge_first_newborn_packet_sender_cost_mediation_information_value_review_v1.review import build_review,canon
H=Path(__file__).resolve().parent
def f():return json.loads((H/'review.json').read_text())
def test_exact():
 a=f();assert a==build_review();assert canon({k:v for k,v in a.items() if k!='canonical_sha256'})==a['canonical_sha256']
def test_all():
 a=f();assert a['source_fact_passed']==a['source_fact_total'];assert a['review_contract_passed']==a['review_contract_total']
def test_design():
 a=f();d=a['selected_design'];assert d['sample'].startswith('ALL_32');assert d['status'].startswith('POST_OUTCOME');assert d['fresh_prehistory_rerun'] is False
def test_not_repricing():
 a=f();assert not a['intervention_authorized'];assert a['architecture_options']['E_all32_source_local_post_admission_refund'].startswith('SELECT')
