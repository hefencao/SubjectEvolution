from __future__ import annotations
import importlib.util,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('v0570',HERE/'review.py');assert spec and spec.loader
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);R=m.build_review()
def test_zero_simulation_no_fresh():
 assert R['simulation_runs']==R['simulation_step_calls']==R['fresh_scientific_runs']==0
 assert R['frozen423_rerun_authorized'] is False
def test_endpoint_snapshot_is_complete_and_unconditioned():
 s=R['snapshot_contract'];assert s['endpoint_count']==768 and s['all_endpoints_persisted'] and not s['conditioned_on_mutation_or_motif'];assert s['structural_array_count']==38
def test_snapshot_cost_is_small_without_lossy_filtering():
 s=R['snapshot_contract'];assert s['raw_uncompressed_bytes_all_sources']==1314816;assert s['raw_uncompressed_mib_all_sources']<2.0
def test_horizon_is_source_derived():
 r=R['replay_contract'];assert r['horizon_ticks']==8 and r['ticks']==list(range(8));assert r['horizon_authority']['max_simple_edges']==7 and r['horizon_authority']['max_edge_delay_ticks']==1
def test_functional_matrix_is_slot_symmetric_and_path_agnostic():
 r=R['replay_contract'];assert r['per_endpoint_matrix_shape']==[4,4] and r['external_input_slots']==[1,2,3,4] and r['matching_trace_ports']==[1,2,3,4] and r['slot_names_used_symmetrically']
def test_no_positive_gate_or_direct_motif_gate():
 e=R['estimand_design'];assert e['minimum_positive_required']==0 and e['no_pool_widening_from_zero'] and e['direct_same_node_motif_not_used']
