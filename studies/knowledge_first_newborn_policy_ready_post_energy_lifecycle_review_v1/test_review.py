from __future__ import annotations
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent

def frozen(): return json.loads((HERE/'review.json').read_text())

def test_facts_and_contracts():
 r=frozen(); assert r['source_fact_passed']==r['source_fact_total']==24; assert r['review_contract_passed']==r['review_contract_total']==12

def test_policy_ready_source_split():
 rows={x['seed']:x for x in frozen()['policy_ready_source_review']}
 a=rows[65700101]; b=rows[65700112]
 assert a['energy_ready_policy_tick_count']==6 and (a['first_energy_ready_phase'],a['last_energy_ready_phase'])==(65,70)
 assert a['committed_direct_birth_count_source_authority']==0 and a['death_phase']==113 and a['death_cause']==1
 assert b['energy_ready_policy_tick_count']==2 and (b['first_energy_ready_phase'],b['last_energy_ready_phase'])==(190,191)
 assert b['committed_direct_birth_count_source_authority']==1 and b['endpoint_alive'] is True

def test_source112_exact_commit_support():
 row={x['seed']:x for x in frozen()['policy_ready_source_review']}[65700112]
 assert row['reproduction_parent_debit_records']==[{'phase_step':191,'parent_debit':1.0,'policy_visible_energy':1.8221981525421143,'step_end_energy':0.8095347285270691}]

def test_unresolved_source101_internal_funnel():
 r=frozen(); u=r['source101_unresolved_internal_funnel']
 assert u['energy_ready_authority'] is True and u['committed_direct_birth_authority'] is False
 assert u['fertility_ready']=='IRRECOVERABLE_FROM_FROZEN65700'
 assert u['reproduce_action_selected']=='IRRECOVERABLE_FROM_FROZEN65700'
 assert u['resolution_success_or_rejection_reason']=='IRRECOVERABLE_FROM_FROZEN65700'

def test_artifact_serialization_boundary():
 for row in frozen()['policy_ready_source_review']:
  assert row['source_fertility_serialized'] is False
  assert row['source_selected_action_serialized'] is False
  assert row['source_reproduction_resolution_serialized'] is False
  assert row['metrics_file_bytes']==0 and row['knowledge_events_file_bytes']==0
  assert row['evolution_progress_row_count']==1 and row['population_progress_source_identity_available'] is False

def test_next_and_intervention_boundary():
 r=frozen(); assert r['next_component']=='REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_RESERVE_FORMATION_VS_POST_ENERGY_INFORMATION_VALUE'; assert r['fresh_scientific_runs']==0; assert not r['intervention_authorized']
