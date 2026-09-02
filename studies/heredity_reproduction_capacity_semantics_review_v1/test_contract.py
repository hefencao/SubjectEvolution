from __future__ import annotations
import importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('m',HERE/'run_review.py'); M=importlib.util.module_from_spec(s); assert s and s.loader; s.loader.exec_module(M)

def test_zero_simulation_and_frozen_parent_identity():
 r=M.build_review(); assert r['simulation_runs']==r['simulation_step_calls']==r['fresh_sources_executed']==r['result_root_writes']==0
 assert r['frozen_identity']['assessment_canonical_sha256']==M.EXPECTED['assessment_canonical']

def test_cross_pairs_have_no_two_slot_supply():
 r=M.build_review(); s=r['slot_cardinality']; assert s['cross_both_candidate_pairs']==1319
 assert s['cross_pair_free_slot_counts']=={'zero':1300,'one':19,'two_or_more':0,'max':1}
 assert s['cross_pairs_with_two_slots_available']==0

def test_current_bridge_is_two_child_two_debit_contract():
 c=M.build_review()['current_semantics']; assert c['one_accepted_actor_one_birth_slot_one_physical_child'] is True
 assert c['reciprocal_pair_preserves_two_births'] is True and c['reciprocal_pair_preserves_two_ordinary_parent_debits'] is True
 assert c['reciprocal_pair_total_genetic_credit_per_parent']==1.0

def test_rank_only_and_result_first_rescues_are_not_admitted():
 o=M.build_review()['option_review']; assert o['pair_aware_two_slot_ranking']['status']=='REJECT_INSUFFICIENT'
 assert o['population_cap_density_or_proposal_pressure_retuning']['status'].startswith('HOLD')
 assert o['active_mate_synchronization_or_search']['status']=='HOLD_WRONG_STAGE'

def test_one_slot_and_queue_require_separate_semantic_admission():
 o=M.build_review()['option_review']; assert o['one_slot_two_parent_joint_birth']['status']=='CANDIDATE_NOT_ADMITTED'
 assert o['deferred_two_slot_reservation_queue']['status']=='CANDIDATE_NOT_ADMITTED'
 d=M.build_review()['decision']; assert d['next_component']==M.NEXT and d['next_runtime_or_ecology_change'] is False
 assert d['selection_qualification'] is False and d['V7_authorized'] is False
