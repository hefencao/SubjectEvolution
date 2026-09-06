import json
from pathlib import Path
from studies.knowledge_first_newborn_post_conversion_resource_replenishment_information_value_review_v1.review import build_review
HERE=Path(__file__).resolve().parent

def test_exact(): assert build_review()==json.loads((HERE/'review.json').read_text())
def test_contract():
 r=build_review(); assert r['source_fact_passed']==r['source_fact_total']==12; assert r['review_contract_passed']==r['review_contract_total']==17
 assert len(r['sources'])==32 and r['scientific_all32_runs']==0 and not r['intervention_authorized']
 assert r['architecture_options']['D_replay_all32_T_passive_observer'].startswith('SELECT_')
