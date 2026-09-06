from __future__ import annotations
import json
from pathlib import Path
from studies.knowledge_first_newborn_energy_reserve_time_profile_panel_v1_assessment.assessor import build_assessment, CLASSIFICATION, NEXT
HERE=Path(__file__).resolve().parent

def frozen(): return json.loads((HERE/'assessment.json').read_text())

def test_assessment_rebuild_exact(): assert frozen()==build_assessment()

def test_source_facts_and_contracts():
 r=frozen(); assert r['source_fact_passed']==r['source_fact_total']==16; assert r['assessment_contract_passed']==r['assessment_contract_total']==22

def test_primary_counts_and_uncertainty():
 a=frozen()['panel_assessment']['ALL']['primary_class_prevalence']
 assert [a[k]['count'] for k in ('GROSS_INCOME_INSUFFICIENT','GROSS_SUFFICIENT_NEVER_TRANSIENT_READY','TRANSIENT_READY_NOT_POLICY_READY','POLICY_READY')]==[50,12,0,2]
 assert a['TRANSIENT_READY_NOT_POLICY_READY']['wilson95'][1] < 0.057
 assert a['POLICY_READY']['wilson95'][0] > 0

def test_gross_sufficient_conditional_split():
 c=frozen()['panel_assessment']['ALL']['gross_sufficient_conditional_primary']
 assert c['denominator_count']==14
 assert c['GROSS_SUFFICIENT_NEVER_TRANSIENT_READY']['count']==12
 assert c['TRANSIENT_READY_NOT_POLICY_READY']['count']==0
 assert c['POLICY_READY']['count']==2
 assert c['GROSS_SUFFICIENT_NEVER_TRANSIENT_READY']['rate'] > 0.8

def test_packet_and_transient_loss_not_observed():
 a=frozen()['panel_assessment']['ALL']
 assert a['timing_prevalence']['prepolicy_packet_readiness_loss_any']['count']==0
 assert a['timing_prevalence']['postincome_transient_ready_lost_before_next_policy_any']['count']==0
 assert a['owner_prevalence_descriptive']['packet_receive_effective_any']['count']==4

def test_policy_ready_sources_and_boundaries():
 r=frozen(); rows=r['policy_ready_source_support']; assert [x['seed'] for x in rows]==[65700101,65700112]
 assert rows[0]['death_cause']==1 and rows[1]['death_cause'] is None
 assert r['posthoc_reproduction_closure_support']['source_count']==1
 assert r['posthoc_reproduction_closure_support']['authority'].startswith('post-hoc')
 assert not r['energy_readback_environment_intervention_authorized']; assert not r['selection_qualified']; assert not r['V7_authorized']

def test_handoff():
 r=frozen(); assert r['classification']==CLASSIFICATION; assert r['next_component']==NEXT; assert r['fresh_scientific_runs']==0
