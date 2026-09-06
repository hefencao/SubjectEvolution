from __future__ import annotations
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent

def frozen(): return json.loads((HERE/'review.json').read_text())

def test_facts_contracts():
 r=frozen(); assert r['source_fact_passed']==r['source_fact_total']==14; assert r['review_contract_passed']==r['review_contract_total']==10

def test_upstream_reuse_selected():
 o=frozen()['information_value_options']; a=o['A_reuse_fresh65700_reserve_temporal_decomposition']; assert a['decision']=='SELECT_FIRST'; assert a['new_simulation_worlds']==0; assert a['existing_source_support']==64; assert a['non_policy_ready_support']==62; assert a['per_tick_authority_available']

def test_downstream_sampling_burden():
 b=frozen()['information_value_options']['B_new_post_energy_lifecycle_panel']; assert b['decision'].startswith('PARK_'); assert b['new_observer_required'] and b['new_fresh_required']; assert b['sample_options']['256']['probability_at_least_8'] < 0.55; assert b['sample_options']['384']['probability_at_least_8'] > 0.91; assert b['sample_options']['512']['probability_at_least_8'] > 0.99

def test_no_new_fresh_or_intervention():
 r=frozen(); assert not r['new_fresh_authorized']; assert not r['intervention_authorized']; assert r['fresh_scientific_runs']==0

def test_next():
 assert frozen()['next_component']=='REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_RESERVE_FORMATION_TEMPORAL_DECOMPOSITION_SOURCE_FIRST'
