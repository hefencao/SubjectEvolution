from __future__ import annotations
import importlib.util, math
from pathlib import Path
HERE=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('m',HERE/'run_review.py'); M=importlib.util.module_from_spec(s); assert s and s.loader; s.loader.exec_module(M)

def test_zero_simulation_and_parent_identity():
 r=M.build_review(); assert r['simulation_runs']==r['simulation_step_calls']==r['fresh_sources_executed']==r['result_root_writes']==0
 assert r['frozen_identity']['prior_review_canonical_sha256']==M.EXPECTED['prior_canonical']

def test_legacy_joint_conserves_one_child_total_cost_endowment_fertility_and_credit_rate():
 a=M.build_review()['contribution_weighted_conservation']['legacy_baseline']
 assert a['ordinary_costs']==[1.399999976158142,1.399999976158142]
 assert math.isclose(a['joint_total_energy_debit'],1.399999976158142,abs_tol=1e-7)
 assert math.isclose(a['joint_child_endowment'],0.6299999952316284,abs_tol=1e-7)
 assert a['joint_total_fertility_debit']==0.5
 for x,y in zip(a['cost_per_genetic_credit'],a['ordinary_cost_per_genetic_credit']): assert math.isclose(x,y,abs_tol=1e-7)

def test_conservative_joint_debit_and_endowment_are_weighted_source_formulas():
 r=M.build_review()['contribution_weighted_conservation']
 f=r['fixed_conservative']; assert all(math.isclose(v,0.5,abs_tol=1e-7) for v in f['joint_parent_energy_debits'])
 assert math.isclose(f['joint_total_energy_debit'],1.0,abs_tol=1e-7) and math.isclose(f['joint_child_endowment'],0.9,abs_tol=1e-6)
 i=r['inherited_conservative_distinct_investment']; assert math.isclose(i['joint_total_energy_debit'],1.0,abs_tol=1e-6); assert math.isclose(i['joint_child_endowment'],0.9,abs_tol=1e-6)

def test_joint_transaction_separates_participation_from_genetic_parentage_and_preserves_compatibility():
 j=M.build_review()['joint_transaction_contract']; assert j['transaction_sidecar_required'] is True
 assert j['capacity_unit']=='birth event' and j['joint_event_slots']==1
 assert j['lineage_or_genotype_affects_pairing'] is False
 assert 'compatibility carrier' in j['legacy_lineage_and_generation']
 assert j['old_post_acceptance_exchange_compatibility'].startswith('Existing')

def test_deferred_queue_is_higher_state_debt_not_automatic_fallback():
 q=M.build_review()['deferred_two_slot_comparison']; assert q['status']=='HOLD_HIGHER_STATE_DEBT'; assert len(q['required_new_owners'])>=6

def test_mechanism_admission_is_default_off_engineering_only():
 r=M.build_review(); m=r['mechanism_admission']; d=r['decision']
 assert m['new_mechanism'] is True and m['mechanism_kind']=='owner' and len(m['unexplained_observation_evidence_ids'])==2
 assert d['admit_default_off_joint_transaction_engineering'] is True and d['engineering_version_planned']=='0.277.0' and d['full_validation_required'] is True
 assert d['scientific_activation_authorized'] is False and d['selection_qualification'] is False and d['V7_authorized'] is False
