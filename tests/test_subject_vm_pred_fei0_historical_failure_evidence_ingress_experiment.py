from pathlib import Path
from se.experiments import subject_vm_prediction_failure_evidence_ingress as exp

def test_pred_fei0_diagnostic_record_is_supported(tmp_path: Path) -> None:
    r=exp.run_record(project=Path('.'),seed=71101,target_sha256='diagnostic',output_root=tmp_path)
    assert r['assessment']['supported'] is True
    assert all(r['assessment']['gates'].values())

def test_pred_fei0_target_payload_is_stop_first_and_fresh_seeded() -> None:
    t=exp.target_payload()
    assert t['development_seeds']==[71201,71202,71203,71204]
    assert t['diagnostic_seed_family_excluded']=='711xx'
    assert list(t).index('stop_conditions') < list(t).index('support_conditions') < list(t).index('protocol')
