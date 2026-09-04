from __future__ import annotations
import importlib.util,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('v0571',HERE/'preflight.py');assert spec and spec.loader
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);R=m.build_preflight()
def test_zero_simulation_nonfresh():assert R['simulation_runs']==R['simulation_step_calls']==R['fresh_scientific_runs']==0 and R['shared_runtime_change'] is False
def test_snapshot_full_surface_roundtrip():
 s=R['snapshot'];assert s['structural_array_count']==38 and s['roundtrip_all_fields_exact'] and s['owner_identity_exact'] and s['restored_dynamic_state_zero']
def test_snapshot_serialization_is_byte_exact_and_small():
 s=R['snapshot'];assert s['byte_exact_repeat'] and s['byte_length']<100000
def test_all_endpoint_replays_survive_roundtrip():assert R['functional_replay']['all_24_pre_post_roundtrip_matrices_exact']
def test_known_functional_fixtures_pass():assert R['functional_replay']['known_fixtures_pass'] and R['functional_replay']['neutral_rows_zero_matrix']
def test_horizon_and_matrix_contract_frozen():assert R['functional_replay']['horizon_ticks']==8 and R['functional_replay']['matrix_shape']==[4,4]
