from __future__ import annotations
import importlib.util
import sys
from pathlib import Path
import numpy as np
from se.evolution.lifecycle import BirthAllocationPlan, BirthRequestPlan, canonical_joint_reproduction_participation_plan
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('cut',HERE/'cut.py'); CUT=importlib.util.module_from_spec(spec); assert spec and spec.loader; sys.modules[spec.name]=CUT; spec.loader.exec_module(CUT)

def test_sparse_joint_bindings_skip_singleton():
    joint=canonical_joint_reproduction_participation_plan(
        birth_request_indices=np.array([0,2],np.int32),participant_a_source_rows=np.array([0,4],np.int32),participant_b_source_rows=np.array([1,5],np.int32),
        participant_a_indices=np.array([0,4],np.int32),participant_b_indices=np.array([1,5],np.int32),
        participant_a_entity_ids=np.array([1,3],np.uint64),participant_a_subject_ids=np.array([11,13],np.uint64),
        participant_b_entity_ids=np.array([2,4],np.uint64),participant_b_subject_ids=np.array([12,14],np.uint64),compatibility_carrier_entity_ids=np.array([1,4],np.uint64))
    req=BirthRequestPlan(source_rows=np.array([0,2,4],np.int32),parent_indices=np.array([0,2,4],np.int32),parent_entity_ids=np.array([1,9,3],np.uint64),parent_subject_ids=np.array([11,19,13],np.uint64),tick=1,joint_participation=joint)
    alloc=BirthAllocationPlan(req,np.array([10,11,12],np.int32),np.array([101,102,103],np.uint64),0)
    b=CUT.joint_newborn_cut_bindings(alloc)
    assert [x.birth_request_index for x in b]==[0,2]
    assert [x.child_entity_id for x in b]==[101,103]

def test_no_joint_sidecar_means_no_cut_targets():
    req=BirthRequestPlan(source_rows=np.array([0],np.int32),parent_indices=np.array([0],np.int32),parent_entity_ids=np.array([1],np.uint64),parent_subject_ids=np.array([11],np.uint64),tick=1)
    alloc=BirthAllocationPlan(req,np.array([10],np.int32),np.array([101],np.uint64),0)
    assert CUT.joint_newborn_cut_bindings(alloc)==()
