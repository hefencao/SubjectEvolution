from __future__ import annotations
import importlib.util,sys
from pathlib import Path
P=Path(__file__).with_name('review.py'); spec=importlib.util.spec_from_file_location('lineage_assembly_review',P); assert spec and spec.loader
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);R=m.build_review()

def test_zero_simulation_source_first():
    assert R['simulation_runs']==0 and R['simulation_step_calls']==0 and R['fresh_scientific_runs']==0

def test_fresh423_already_has_generic_same_host_input_trace_assembly():
    x=R['frozen423_sidecar']
    assert x['same_birth_input_plus_trace_births']==12
    assert x['same_birth_input_plus_trace_source_support']==9
    assert x['trace_mutation_births']==13 and x['input_operation_births']==19

def test_lineage_geometry_is_shallow_but_not_promoted_to_motif_failure():
    x=R['lineage_geometry']; d=R['decision']
    assert x['two_birth_lineages']==628 and x['three_birth_lineages']==140 and x['maximum_birth_depth']==3
    assert d['lineage_depth_expansion_to_obtain_direct_motif'] is False

def test_recombination_is_whole_node_not_input_trace_cross_parent_mixing():
    h=R['heredity_geometry']
    assert h['node_recombination_origin_mask_is_per_node'] and h['whole_node_structural_arrays_share_one_parent_origin_per_node']
    assert h['input_and_trace_cannot_be_recombined_from_different_parents_within_one_node']

def test_functional_transfer_does_not_require_same_node():
    f=R['functional_graph_contract']
    assert f['same_node_input_trace_required'] is False
    assert f['therefore_cross_node_and_cross_tick_input_to_trace_paths_are_valid']

def test_next_is_functional_assay_preflight_not_new_fresh_panel():
    d=R['decision']
    assert d['functional_input_to_trace_causal_transfer_assay_preflight_authorized']
    assert d['repeat_fresh_generic_supply_panel'] is False
    assert d['direct_same_host_matching_motif_as_primary_gate'] is False
    assert d['next_p0'].startswith('PREFLIGHT_')
    assert not d['selection_qualification'] and not d['V7_authorized']
