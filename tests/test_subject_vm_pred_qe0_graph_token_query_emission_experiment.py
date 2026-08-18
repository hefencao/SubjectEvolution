from __future__ import annotations
from pathlib import Path
from se.experiments import subject_vm_prediction_query_emission as exp

def test_qe0_diagnostic_record_gates_are_self_consistent(tmp_path: Path) -> None:
    rec=exp.run_record(project=Path('.'),seed=71301,target_sha256='diagnostic-only',output_root=tmp_path)
    assert rec['assessment']['supported']
    assert all(rec['assessment']['gates'].values())

def test_qe0_target_payload_is_stop_first_and_fresh_family_is_separate() -> None:
    target=exp.target_payload()
    assert target['development_seeds']==[71401,71402,71403,71404]
    assert target['diagnostic_seed_family_excluded']=='713xx'
    assert target['stop_conditions'] and target['support_conditions'] and target['protocol']
