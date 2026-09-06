from __future__ import annotations
import json
from pathlib import Path
from studies.knowledge_first_newborn_energy_conversion_cap_causal_panel_information_value_review_v1.review import build_review, CLASSIFICATION, NEXT
HERE=Path(__file__).resolve().parent

def frozen(): return json.loads((HERE/'review.json').read_text())
def test_rebuild_exact(): assert frozen()==build_review()
def test_facts_contracts_complete():
 r=frozen(); assert r['source_fact_passed']==r['source_fact_total']; assert r['review_contract_passed']==r['review_contract_total']
def test_prior_and_dynamic_estimator():
 r=frozen(); p=r['fresh66000_readonly_planning_prior']; assert p['exposure_count']==70 and p['denominator']==128; assert p['panel_counts']=={'P1':32,'P2':38}; assert r['selected_estimator']=='first_production_saturation_dynamic_regime'
def test_planning_is_fixed_but_not_realized_gate():
 p=frozen()['planning_design']; assert p['worlds']==64 and p['panels']==2 and p['panel_size']==32; assert p['pre_source_search_world_steps']==64; assert p['post_birth_first_saturation_search_steps']==64; assert p['paired_post_exposure_followup_steps']==24; assert p['realized_exposure_minimum_gate'] is None; assert p['probability_both32_panels_at_least8_exposed_at_prior_lower95']>0.99
def test_claim_boundary():
 r=frozen(); assert not r['formal_panel_authorized']; assert not r['intervention_authorized']; assert not r['fresh_family_allocated']; assert not r['shared_runtime_change']; assert not r['selection_qualified']; assert not r['V7_authorized']
def test_handoff():
 r=frozen(); assert r['classification']==CLASSIFICATION; assert r['next_component']==NEXT
