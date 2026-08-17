from pathlib import Path
import numpy as np
from se.experiments import subject_vm_prediction_learned_value_action_psv1 as sv1

ROOT=Path(__file__).resolve().parents[1]

def test_pred_sv1_smoke_source0_all_gates_without_formal_seed():
    rec=sv1._build_record(project=ROOT,source_index=0,seed=999,target_sha256="SMOKE")
    assert rec["supported"]
    assert all(rec["gates"].values())
    assert rec["probe_direct_outcome_samples"]==0

def test_pred_sv1_negative_carrier_source_is_retained_and_sign_sensitive():
    rec=sv1._build_record(project=ROOT,source_index=6,seed=1999,target_sha256="SMOKE")
    assert rec["supported"]
    gates=[float(c["carrier_gate"]) for c in rec["recodings"]["a0_plus"]["carriers"]]
    assert any(g<0 for g in gates) and any(g==0 for g in gates) and any(g>0 for g in gates)
    neg=next(c for c in rec["recodings"]["a0_plus"]["carriers"] if float(c["carrier_gate"])<0)
    assert sv1._margin(neg["intact"])<0
    assert sv1._margin(neg["carrier_sign_flip"])>0

def test_pred_sv1_prediction_binding_cut_removes_candidate_difference():
    rec=sv1._build_record(project=ROOT,source_index=0,seed=2999,target_sha256="SMOKE")
    for r in rec["recodings"].values():
        vals=np.asarray(r["binding_cut_candidate_resource0"],float)
        assert np.max(np.abs(vals))<=sv1.Parameters().cut_abs_max
        assert all(abs(sv1._margin(c["prediction_binding_cut"]))<=sv1.Parameters().cut_abs_max for c in r["carriers"])
