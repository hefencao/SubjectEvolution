from __future__ import annotations
import importlib.util
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent

def load(name):
 spec=importlib.util.spec_from_file_location(name,HERE/f"{name}.py"); m=importlib.util.module_from_spec(spec); assert spec and spec.loader; spec.loader.exec_module(m); return m
C=load("contract")
# run_audit imports `contract` normally; make the study directory importable for this test module load.
import sys
sys.path.insert(0,str(HERE)); R=load("run_audit")

def test_frozen_panel_and_zero_recombination_contract():
    assert C.PRIMARY_SEEDS == tuple(range(401101,401109)); assert C.AUX_SEEDS == tuple(range(401201,401209)); assert C.TICKS==256
    target=C.build_target(); assert target["observer_contract"]["recombination_enabled"] is False; assert target["observer_contract"]["genetic_parentage_writes"]==0
    assert target["interpretation_contract"]["no_posthoc_threshold"] is True

def test_locality_wraps_periodic_cells():
    assert R._is_local(0,63,64,64); assert R._is_local(0,64*63,64,64); assert not R._is_local(0,2,64,64)

def test_pairing_is_one_to_one_role_neutral_and_order_invariant():
    rows=np.array([1,2,3],dtype=np.int32); ids=np.array([11,22,33],dtype=np.uint64); active=np.array([1,2,3],dtype=np.int32); cells=np.array([0,1,64],dtype=np.int32); lin={11:1,22:2,33:3}
    a=R.pair_opportunity(seed=7,tick=9,parent_rows=rows,parent_ids=ids,active_rows=active,active_cells=cells,grid_x=64,grid_y=64,lineage_by_entity=lin)
    b=R.pair_opportunity(seed=7,tick=9,parent_rows=rows[::-1],parent_ids=ids[::-1],active_rows=active,active_cells=cells,grid_x=64,grid_y=64,lineage_by_entity=lin)
    assert a==b; assert a["local_edges"]==3; assert a["pairable_actors"]==3; assert a["canonical_pairs"]==1

def test_primary_result_interpretation_only_branches_on_zero_nonzero():
    assert C.classify_result(0)=="PRIMARY_ZERO_LOCAL_RECIPROCAL_OPPORTUNITY"
    assert C.classify_result(1)=="PRIMARY_NONZERO_LOCAL_RECIPROCAL_OPPORTUNITY"
