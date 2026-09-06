import json
from pathlib import Path
from studies.knowledge_first_newborn_channel0_harvest_allocation_opportunity_identifiability_review_v1.review import build_review
HERE=Path(__file__).resolve().parent
def test_exact():assert build_review()==json.loads((HERE/'review.json').read_text())
def test_contract():
 r=build_review();assert r['source_fact_passed']==r['source_fact_total']==12;assert r['review_contract_passed']==r['review_contract_total']==12;assert r['simulation_runs']==0 and not r['intervention_authorized']
 assert r['architecture_options']['D_passive_resolver_observer'].startswith('SELECT_')
