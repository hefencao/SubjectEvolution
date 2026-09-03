from __future__ import annotations
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import run_review as R

def review(): return R.build_review()

def test_zero_simulation_and_parent_binding():
    x=review(); assert x['simulation_runs']==x['simulation_step_calls']==x['fresh_scientific_runs']==0
    assert x['shared_runtime_changes']==0 and x['parent_review_canonical_sha256']==R.PARENT_CANONICAL

def test_existing_substrate_gap_is_exactly_target_to_direction():
    s=review()['source_contract']
    assert s['existing_target_identity_transport'] is True
    assert s['candidate_action_resampling_by_parameterized_route'] is False
    assert s['current_partner_identity_observed'] is True
    assert s['ordinary_movement_already_energy_costed'] is True
    assert s['movement_target_identity_currently_affects_direction'] is False
    assert s['object_bearing_direction_mediation_precedent'] is True

def test_accepts_only_generic_current_observed_targeted_move_social_preflight():
    x=review(); accepted=[c for c in x['candidate_matrix'] if c['decision']=='ACCEPT_MECHANICAL_PREFLIGHT_ONLY']
    assert len(accepted)==1 and accepted[0]['id'].startswith('B_CURRENT_OBSERVED_ENTITY_TARGETED')
    assert x['accepted_mechanism_id']==R.MECHANISM_ID and x['next_p0']==R.NEXT

def test_no_gps_no_hidden_mate_oracle_no_action_resampling():
    a=review()['accepted_scope']
    assert a['candidate_route_required'] is True and a['action_resampling'] is False
    assert a['retained_but_not_currently_observed_target']=='FAIL_CLOSED_NO_POSITION_TRACKING'
    assert a['hidden_structure_genotype_lineage_fitness_input'] is False
    assert a['sensing_or_pairing_radius_change'] is False
    assert a['contact_discovery_claim']=='NONE; current 3x3 detection is required, so mechanism can maintain/action an observed contact but cannot discover a nonlocal entity'

def test_existing_movement_cost_and_unparameterized_semantics_preserved():
    a=review()['accepted_scope']
    assert a['canonical_action']=='MOVE_SOCIAL'
    assert a['unparameterized_move_social']=='UNCHANGED_GROUP_DIRECTION'
    assert 'reuse ordinary MOVE_SOCIAL' in a['movement_energy_cost']
    assert 'already-sampled MOVE_SOCIAL' in a['opportunity_cost']

def test_rejects_narrow_or_result_conditioned_shortcuts():
    decisions={c['id']:c['decision'] for c in review()['candidate_matrix']}
    assert decisions['E_REPRODUCTION_SPECIFIC_ACTIVE_MATE_SEARCH_OR_PREFERENCE']=='REJECT_NARROW_OWNER'
    assert decisions['F_HIDDEN_STRUCTURE_GENOTYPE_LINEAGE_OR_FITNESS_DIRECTED_CONTACT']=='REJECT_ORACLE'
    assert decisions['G_DISTANCE_COST_RADIUS_DENSITY_MUTATION_RESCUE']=='REJECT_RESULT_CONDITIONED_PARAMETER_RESCUE'

def test_selection_and_v7_hold():
    x=review(); assert x['selection_qualification'] is False and x['V7_authorized'] is False
