from __future__ import annotations
from pathlib import Path
from se.experiments import subject_vm_prediction_physical_closure_psv4 as psv4
ROOT=Path(__file__).resolve().parents[1]

def test_sv4_smoke_source0_physical_gain(tmp_path: Path) -> None:
    rec=psv4._build_record(project=ROOT,source_index=0,seed=79901,runtime_root=tmp_path/'s0')
    assert rec['supported']
    assert len(rec['cells'])==4
    assert all(c['material_retention_gain']>0 and c['contained_gain']>0 for c in rec['cells'].values())

def test_sv4_smoke_positive_fold_changes_contained_identity(tmp_path: Path) -> None:
    rec=psv4._build_record(project=ROOT,source_index=2,seed=79903,runtime_root=tmp_path/'s2')
    assert rec['supported']
    cell=rec['cells']['a0_basis:heldout']
    assert cell['expected_positive_candidate_action']==psv4.ACTION_A
    assert cell['aligned']['contained_action']==psv4.ACTION_A
    assert cell['map_swap']['contained_action']==psv4.ACTION_B

def test_sv4_target_payload_keeps_physical_boundary() -> None:
    t=psv4.target_payload(project=ROOT)
    assert t['formal_evidence'] is False
    assert 'whole-policy optimality' in t['claim_boundary']
    assert t['protocol']['selection'].startswith('all frozen Actions retained')
