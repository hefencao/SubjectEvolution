from __future__ import annotations
from pathlib import Path
from se.experiments.subject_vm_prediction_context_fact_addressed_recall import run_record

def test_pred_ctx0_single_seed_mechanism_smoke(tmp_path: Path) -> None:
    record=run_record(project=Path('.').resolve(),seed=70301,target_sha256='diagnostic-only',output_root=tmp_path)
    assert record['assessment']['supported'] is True
    assert record['row_count']==16
    assert record['intact']['activation_call_delta']==1
    assert record['address_cut']['activation_call_delta']==1
