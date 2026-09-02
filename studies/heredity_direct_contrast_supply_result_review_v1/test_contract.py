from __future__ import annotations
import importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
_spec=importlib.util.spec_from_file_location('direct_contrast_review',HERE/'run_review.py'); M=importlib.util.module_from_spec(_spec); assert _spec and _spec.loader; _spec.loader.exec_module(M)

def test_zero_simulation_and_frozen_identity():
    r=M.build_review(); assert r['simulation_runs']==r['simulation_step_calls']==r['fresh_sources_executed']==r['result_root_writes']==0
    assert r['frozen_identity']['v0482_review_file_sha256']==M.EXPECTED_482_FILE
    assert r['frozen_identity']['v0483_result_summary_file_sha256']==M.EXPECTED_407_FILE

def test_repeated_contrast_separates_body_from_subject_vm():
    r=M.build_review(); e=r['repeated_direct_contrast_evidence']
    assert e['combined_observed_pair_count']==15
    assert e['combined_subject_vm_structural_nonzero_pair_count']==0
    assert e['combined_same_legacy_lineage_pair_count_descriptive']==15
    assert e['v0483_body_nonzero_pair_count']==6

def test_spatial_assortativity_is_strong_without_mate_label_filter():
    r=M.build_review(); a=r['spatial_assortativity_existing_checkpoints']['aggregate']
    assert a['global_same']==385 and a['global_cross']==9247
    assert a['local_same']==350 and a['local_cross']==12
    assert a['global_same_lineage_fraction'] < 0.05
    assert a['radius1_same_lineage_fraction'] > 0.95
    assert a['radius1_same_lineage_enrichment_vs_global'] > 20.0
    assert r['mechanism_owner_diagnosis']['pairing_reads_lineage_or_genotype'] is False

def test_structural_mutation_gap_is_separate_from_standing_variant_transport():
    r=M.build_review(); o=r['mechanism_owner_diagnosis']
    assert o['body_endogenous_birth_variation_present'] is True
    assert o['subject_vm_endogenous_structural_variation_generation_in_baseline'] is False
    assert o['ordinary_action_controlled_movement_exists'] is True
    assert o['ordinary_move_realized_transport_measured_by_parent_panels'] is False

def test_next_action_observes_transport_funnel_without_repair():
    r=M.build_review(); d=r['decision']
    assert d['next_component']=='PREREGISTER_FRESH_HERITABLE_SPATIAL_TRANSPORT_FUNNEL_AUDIT'
    assert d['next_runtime_or_ecology_change'] is False
    assert d['admit_subject_vm_mutation_change_now'] is False
    assert d['admit_birth_or_adult_dispersal_change_now'] is False
    assert d['admit_radius_density_ecology_change_now'] is False
    assert d['adequacy_threshold'] is None
    assert d['selection_qualification'] is False and d['V7_authorized'] is False
