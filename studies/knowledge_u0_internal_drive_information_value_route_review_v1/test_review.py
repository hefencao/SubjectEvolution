import json
from pathlib import Path
from studies.knowledge_u0_internal_drive_information_value_route_review_v1.review import build_review
HERE=Path(__file__).resolve().parent
def test_exact():
 v=build_review();assert v==json.loads((HERE/'review.json').read_text());assert v['source_fact_passed']==v['source_fact_total'];assert v['review_contract_passed']==v['review_contract_total']
def test_route_returns_generic_cognition():
 v=build_review();assert v['decision_value']['continue_Knowledge_transport_line'].startswith('REJECT');assert v['decision_value']['return_generic_post86D_composition_review'].startswith('SELECT')
def test_no_assisted_promotion():
 v=build_review();assert v['review_contracts']['factorized_operations_not_promoted'];assert v['review_contracts']['nglk_not_promoted'];assert not v['new_mechanism_admitted']
