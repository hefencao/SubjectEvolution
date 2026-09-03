from __future__ import annotations
import importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('r',HERE/'run_review.py');M=importlib.util.module_from_spec(s);assert s and s.loader;s.loader.exec_module(M)
def test_zero_simulation():
 r=M.build_review();assert r['simulation_runs']==r['simulation_step_calls']==r['fresh_sources_executed']==r['result_root_writes']==0;assert r['formal_reassessment_performed'] is False
def test_existing_transport_owner_is_real():
 e=M.build_review()['existing_physical_mixing_evidence'];assert e['realized_existing_entity_movement_count']==777252;assert e['movement_cell_transition_count']==89795;assert e['cross_lineage_radius1_contact_pair_ticks_descriptive']==97530;assert e['birth_cell_offset_median']==0.0;assert e['birth_cell_offset_max']==1
def test_contrast_coopportunity_preexists():
 e=M.build_review()['existing_contrast_coopportunity_evidence'];assert e['cross_both_final_intent_pair_count']==1319;assert e['cross_both_valid_capacity_candidate_pair_count']==1319;assert e['cross_body_differing_locus_count_per_pair']==136;assert e['cross_subject_vm_structural_differing_element_median']==184
def test_current_matcher_can_mechanically_access_cross_contrast_before_divergence():
 x=M.build_review()['current_joint_matcher_historical_predivergence_replay'];assert x['source_count_with_first_accepted_joint_event']==30;assert x['first_accepted_joint_cross_structural_source_count']==2;assert x['first_accepted_joint_same_lineage_source_count']==28
def test_new_mixing_rescues_not_admitted():
 o=M.build_review()['option_review'];assert o['increase_fixed_newborn_jitter']['status'].startswith('REJECT');assert o['add_new_generic_adult_dispersal_action_or_gene']['status'].startswith('REJECT');assert o['retune_density_geometry_or_pairing_radius']['status'].startswith('REJECT');assert o['no_new_mixing_mechanism']['status']=='ADMIT_AS_CURRENT_DECISION'
def test_route_to_estimand_review_selection_hold():
 d=M.build_review()['decision'];assert d['next_component']==M.NEXT;assert d['new_spatial_mixing_mechanism_admitted'] is False;assert d['runtime_change_authorized'] is False;assert d['selection_qualification'] is False;assert d['V7_authorized'] is False
