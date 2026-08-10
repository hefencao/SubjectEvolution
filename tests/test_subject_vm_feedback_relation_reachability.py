from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from se.experiments.subject_vm_feedback_relation_reachability import SEEDS, feedback_relation_motifs, verify_target
from se.experiments.subject_vm_feedback_relation_reachability import Parameters, _subject_vm_config
from se.subject_vm import SubjectVMRuntime

TARGET=Path('protocols/targets/subject_vm_feedback_relation_reachability_v1.json')

def test_feedback_relation_target_is_frozen_no_selection() -> None:
    assert verify_target(TARGET)['verified']
    t=json.loads(TARGET.read_text())
    assert tuple(t['seeds'])==SEEDS and t['selection_enabled'] is False and t['founder_graph']=='exactly-empty'
    assert 'specific Action/Fact semantics' in t['not_authorized_even_if_qualified']

def test_feedback_relation_motif_requires_both_feedback_families_in_same_readout_ancestry() -> None:
    p=Parameters()
    cfg=_subject_vm_config(p,topology_mutate=False,feedback_mutate=False)
    runtime=SubjectVMRuntime.initialize(cfg,entity_capacity=1,active_rows=np.array([0],np.int32),entity_ids=np.array([1],np.uint64),subject_ids=np.array([2],np.uint64))
    s=runtime.storage; assert s is not None
    s.node_expressed[0,0:3]=True
    s.node_feedback_port[0,0]=0; s.node_feedback_gate[0,0]=1.0
    s.node_feedback_port[0,1]=8; s.node_feedback_gate[0,1]=1.0
    s.node_output_port[0,2]=0; s.node_output_gate[0,2]=1.0
    s.edge_expressed[0,0:2]=True; s.edge_source[0,0]=0; s.edge_target[0,0]=2; s.edge_source[0,1]=1; s.edge_target[0,1]=2
    s.edge_delay[0,0:2]=1; s.edge_bandwidth[0,0:2]=1.0; s.edge_phase_mask[0,0:2]=1
    result=feedback_relation_motifs(runtime,np.array([0],np.int32))
    assert result['subjects_with_joint_action_fact_readout_ancestry']==1
    s.node_feedback_port[0,1]=0
    result=feedback_relation_motifs(runtime,np.array([0],np.int32))
    assert result['subjects_with_joint_action_fact_readout_ancestry']==0
