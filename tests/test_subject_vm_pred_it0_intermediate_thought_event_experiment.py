from pathlib import Path
from se.experiments import subject_vm_prediction_intermediate_thought_event as exp

def test_it0_diagnostic_record_supported():
 r=exp.run_record(project=Path('.'),seed=72101,target_sha256='diagnostic-only',output_root=Path('/tmp'));assert r['assessment']['supported'];assert len(r['assessment']['gates'])==10

def test_it0_seed_hygiene():
 assert exp.DIAGNOSTIC_SEED_FAMILIES==('721xx','723xx');assert exp.DEVELOPMENT_SEEDS==(72401,72402,72403,72404)

def test_it0_claim_boundary_narrow():
 p=exp.target_payload();assert p['formal_evidence'] is False;assert 'learned attribution' in p['claim_boundary']
