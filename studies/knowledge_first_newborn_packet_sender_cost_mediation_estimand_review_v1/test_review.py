import json
from pathlib import Path
from studies.knowledge_first_newborn_packet_sender_cost_mediation_estimand_review_v1.review import build_review, canon

HERE=Path(__file__).resolve().parent

def frozen(): return json.loads((HERE/'review.json').read_text())

def test_exact_rebuild():
    a=frozen(); b=build_review(); assert a==b; assert canon({k:v for k,v in a.items() if k!='canonical_sha256'})==a['canonical_sha256']

def test_all_contracts():
    a=frozen(); assert a['source_fact_passed']==a['source_fact_total']; assert a['review_contract_passed']==a['review_contract_total']

def test_holdout_is_M_unseen_and_cross_panel():
    a=frozen(); c=a['cohorts']; assert len(c['natural_exposure_context32'])==32; assert len(c['development_M_consumed3'])==3; assert len(c['M_unseen_internal_holdout29'])==29; assert c['holdout_panel_counts']=={'P1':11,'P2':18}; assert not set(c['development_M_consumed3']) & set(c['M_unseen_internal_holdout29'])

def test_primary_and_intervention_are_retention_localized():
    a=frozen(); assert a['estimand_selection']['selected_primary']=='M1_MINUS_T_MEAN24_POST_STEP_SOURCE_ENERGY'; assert a['intervention_selection']['selected'].startswith('M1_FIRST_'); assert a['intervention_selection']['later_source_packet_cost']=='PRODUCTION_COST_RESTORED'
