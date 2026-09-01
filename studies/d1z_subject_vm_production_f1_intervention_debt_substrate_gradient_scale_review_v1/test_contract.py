from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE)); import run_review as R

def test_review_rebuilds_exactly_and_interventions_are_demoted():
    r=R.build(); assert r==json.loads((HERE/'review.json').read_text())
    assert r['simulation_runs']==0 and r['fresh_supply_runs']==0 and not r['shared_runtime_changed']
    d=r['intervention_debt']
    assert d['role_free_fixed_scaffold']['disposition'].startswith('STUDY_ONLY')
    assert d['standing_bootstrap_075_x3']['disposition'].startswith('SUPPLY_PROBE_ONLY')
    assert d['matched_donor_mate_exact_copy']['disposition'].startswith('CAUSAL_CONTROL_ONLY')
    assert d['NGLK']['disposition'].startswith('EXPERIMENTAL_GENERIC_LINKAGE_CONTROL')
    assert d['source_recall_exact_match_neural_bit']['disposition'].startswith('DIAGNOSTIC_RELATION_ABI')

def test_diagnosis_separates_substrate_gradient_scale_and_heredity():
    r=R.build(); assert not r['substrate_diagnosis']['hard_substrate_absence_supported']
    assert not r['selection_gradient_diagnosis']['stable_general_positive_gradient_supported']
    assert r['scale_diagnosis']['current_scale_insufficient_for_uniform_clonal_bridge_search']
    assert r['heredity_diagnosis']['generic_hereditary_search_geometry_bottleneck_plausible']
    assert not r['heredity_diagnosis']['new_hereditary_mechanism_necessity_established']

def test_hold_mechanisms_are_not_admitted():
    r=R.build(); h=r['hold_dispositions']
    assert h['correlated_plasticity_motif_mutation'].startswith('KEEP_HOLD')
    assert h['heritable_latent_ownership_geometry'].startswith('KEEP_HOLD')
    assert h['fully_dynamic_lifetime_ownership'].startswith('KEEP_HOLD')
    assert h['cross_parent_recombination'].startswith('NO_RUNTIME_ADMISSION')
    assert not r['decision']['new_runtime_mechanism_admitted']
