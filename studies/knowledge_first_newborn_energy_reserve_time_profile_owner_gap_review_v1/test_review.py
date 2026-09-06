from __future__ import annotations
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent

def frozen(): return json.loads((HERE/'review.json').read_text())

def test_source_facts_complete():
 r=frozen(); assert r['source_fact_passed']==r['source_fact_total']==24

def test_contracts_complete():
 r=frozen(); assert r['review_contract_passed']==r['review_contract_total']==11; assert r['fresh_scientific_runs']==0

def test_unique_segment_and_reproduction_match():
 r=frozen(); assert r['segment_nonzero_rows']==[{'panel':'P1','seed':65700112,'phase_step':191,'segment_drop':1.0,'primary_reserve_class':'POLICY_READY'}]
 assert r['competing_precentral_energy_seams']['reproduction_parent_debit']=='UNIQUE_ENABLED_NONZERO_MATCH_EXACT1'

def test_revised_closure_complete():
 d=frozen()['derived_reproduction_owner_support']; assert d['source_count']==1; assert d['lifetime_total']==1.0; assert d['revised_bad_record_count']==0; assert d['max_abs_revised_residual']<4e-6

def test_reproduction_owner_boundary_is_posthoc_support():
 r=frozen(); assert r['review_contracts']['reproduction_owner_is_source_derived_posthoc_support']; assert r['review_contracts']['reproduction_owner_not_new_preregistered_primary']; assert r['intervention_authorized'] is False

def test_handoff_assessment():
 r=frozen(); assert r['next_component']=='ASSESS_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_RESERVE_TIME_PROFILE_PANEL'
