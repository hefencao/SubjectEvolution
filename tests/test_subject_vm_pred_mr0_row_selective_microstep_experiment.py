from pathlib import Path
from se.experiments import subject_vm_prediction_microstep_row_selective as exp

def test_mr0_diagnostic_record_is_supported():
    r=exp.run_record(project=Path('.'),seed=71901,target_sha256='diagnostic-only',output_root=Path('/tmp'))
    assert r['assessment']['supported'] is True
    assert len(r['assessment']['gates']) == 19

def test_mr0_formal_seed_family_is_fresh():
    assert exp.DIAGNOSTIC_SEED_FAMILY == '719xx'
    assert exp.DEVELOPMENT_SEEDS == (72001,72002,72003,72004)

def test_mr0_target_claim_boundary_is_narrow():
    p=exp.target_payload(); assert 'row-selective' in p['claim_boundary']; assert p['formal_evidence'] is False
