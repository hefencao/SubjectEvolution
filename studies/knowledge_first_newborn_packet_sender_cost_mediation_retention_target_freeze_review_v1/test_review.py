import json
from pathlib import Path
from studies.knowledge_first_newborn_packet_sender_cost_mediation_retention_target_freeze_review_v1.review import build_review
H=Path(__file__).resolve().parent
def f():return json.loads((H/'review.json').read_text())
def test_exact():assert f()==build_review()
def test_all():a=f();assert a['source_fact_passed']==a['source_fact_total'];assert a['review_contract_passed']==a['review_contract_total'];assert a['candidate_jobs_executed']==0
