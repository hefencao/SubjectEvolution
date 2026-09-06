import json
from pathlib import Path
from studies.knowledge_first_newborn_post_conversion_residual_reserve_budget_review_v1.review import build_review
HERE=Path(__file__).resolve().parent

def test_exact():assert build_review()==json.loads((HERE/'review.json').read_text())
def test_contract():
 r=build_review();assert r['source_fact_passed']==r['source_fact_total']==12;assert r['review_contract_passed']==r['review_contract_total']==14
 assert r['packet_negative30']['gross_insufficient_count']==25 and r['packet_negative30']['gross_sufficient_count']==5
 assert not r['intervention_authorized'] and not r['environment_change_authorized']
