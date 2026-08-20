import numpy as np
import pytest

from se.experiments import subject_vm_process_credit_pc0 as pc
from se.subject_vm.process_supervision import (
    PROCESS_ASPECT_REQUEST,
    PROCESS_ASSESSOR_KNOWLEDGE_ENTITY,
    SubjectVMProcessAssessmentBatch,
    apply_direct_process_supervision,
)


def test_pc0_diagnostic_record_has_identity_binding_controls():
    r=pc.run_record(seed=74091)
    assert r['assessment']['supported']
    assert r['recodings']['request-positive']['process-credit']['desired_margin'] >= 0.5
    assert r['recodings']['request-positive']['shuffled-process']['desired_margin'] <= -0.5
    assert abs(r['recodings']['request-positive']['terminal-only']['desired_margin']) <= 1e-7
    assert r['recodings']['request-positive']['process-cut']['learned_edge_delta'] == [0.0,0.0]


def test_process_direct_supervision_rejects_unqualified_knowledge_as_authoritative_reward():
    s=pc._storage(); pc._clear_local_eligibility(s)
    snap=pc._step_snapshot(s,tick=10,ordinal=1,input_port=0,activity=1.0)
    a=SubjectVMProcessAssessmentBatch(
        tick=10, rows=snap.rows.copy(), target_event_ids=snap.target_event_ids.copy(), cognition_ordinals=snap.cognition_ordinals.copy(),
        aspect_kinds=np.asarray([PROCESS_ASPECT_REQUEST],dtype=np.uint8),
        assessor_source_kinds=np.asarray([PROCESS_ASSESSOR_KNOWLEDGE_ENTITY],dtype=np.uint8),
        assessor_subject_ids=np.asarray([9001],dtype=np.uint64), score_values=np.asarray([[1.0]],dtype=np.float32), score_mask=np.asarray([[True]]),
        evidence=np.asarray([0.8],dtype=np.float32), provenance_event_ids=np.asarray([0],dtype=np.uint64), delay_ticks=np.asarray([2],dtype=np.uint32),
    )
    a.validate(s)
    with pytest.raises(ValueError, match='evidence-only'):
        apply_direct_process_supervision(s,snapshot=snap,assessment=a,step_scale=0.125)


def test_pc0_target_declares_fresh_panel_and_process_controls():
    t=pc.target_payload()
    assert t['development_seeds']==list(range(74101,74109))
    assert set(t['arms'])=={'process-credit','terminal-only','shuffled-process','process-cut'}
    assert any('same score multiset' in x for x in t['support_conditions'])
