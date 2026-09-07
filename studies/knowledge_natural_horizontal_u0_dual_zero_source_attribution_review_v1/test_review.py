import json
from pathlib import Path
from studies.knowledge_natural_horizontal_u0_dual_zero_source_attribution_review_v1.review import build_review
HERE=Path(__file__).resolve().parent
def test_exact():
 v=build_review();assert v==json.loads((HERE/'review.json').read_text());assert v['source_fact_passed']==v['source_fact_total'];assert v['review_contract_passed']==v['review_contract_total']
def test_no_assisted_rescue():
 v=build_review();assert v['options']['A_enable_NGLK'].startswith('REJECT');assert v['options']['B_enable_schema_factorized_operations'].startswith('REJECT');assert v['options']['C_enable_bias_retention_now'].startswith('REJECT')
def test_address_zero_is_not_hard_failure():
 v=build_review();assert v['planning']['optimistic_iid_pooled_zero_probability']>0.05;assert not v['planning']['iid_prevalence_authority']
