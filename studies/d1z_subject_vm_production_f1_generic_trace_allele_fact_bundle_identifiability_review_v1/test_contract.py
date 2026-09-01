from pathlib import Path
import hashlib,json,subprocess,sys
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE)); import run_review as R

def test_review_rebuilds_exactly_and_preserves_zero_execution_boundary():
    got=R.build(); disk=json.loads((HERE/'review.json').read_text())
    assert got==disk
    assert disk['simulation_runs']==disk['simulation_step_calls']==disk['fresh_supply_runs']==0
    assert all(x['exact'] for x in disk['formal_180xxx_digest_exact'].values()) and len(disk['formal_180xxx_digest_exact'])==8

def test_trace_coordinate_is_generic_supply_not_structural_zero():
    d=json.loads((HERE/'review.json').read_text()); s=d['final_trace_coordinate_summary']
    assert d['generation_counts']['3']=={'query':94,'downstream':9,'joint':0,'active_trace_bindings':2745,'port20_active_bindings':103}
    assert s['trace_width']==24 and s['minimum']==100 and s['maximum']==137 and s['port20_count']==103
    assert s['port20_anomalous_absence_supported'] is False
    assert d['cross_generation']['ever_query_lineages']==99 and d['cross_generation']['ever_downstream_lineages']==9 and d['cross_generation']['ever_query_and_downstream_lineages']==0
    assert d['cross_generation']['overwrite_explains_zero_joint'] is False

def test_timescale_and_gate_do_not_smuggle_selection_or_targeted_mutation():
    d=json.loads((HERE/'review.json').read_text()); m=d['mutation_timescale']; g=d['gate_review']; h=d['historical_selection_opportunity_anchor']
    assert abs(m['standing']['specific_coordinate_creation_per_birth']-0.0195)<1e-15
    assert abs(m['ecological']['specific_coordinate_creation_per_birth']-0.00026)<1e-15
    assert abs(m['standing']['existing_specific_coordinate_same_node_overwrite_per_birth']-0.0585)<1e-15
    assert abs(m['ecological']['existing_specific_coordinate_same_node_overwrite_per_birth']-0.00078)<1e-15
    assert h['founders_per_world']==512 and h['cycles']==1024 and h['births_range']==[1266,7493] and h['births_median']==4710.0
    assert g['old_literal_rule_standing_entry_joint_required'] is False and g['selection_can_be_run_now'] is False
    assert g['new_runtime_mechanism_admitted'] is g['query_targeted_mutation_admitted'] is g['recombination_admitted'] is g['latent_ownership_admitted'] is g['V7_authorized'] is False
    src=(HERE/'run_review.py').read_text()
    for forbidden in ['generation4','run_until_positive']:
        assert forbidden not in src
