import json
from pathlib import Path
from se.experiments import subject_vm_sg57_physical_seed_replication_psr01c as psr
from se.historical_target_provenance import verify_historical_target_source_identity

ROOT=Path(__file__).resolve().parents[1]
TARGET=ROOT/'studies/d1z_subject_vm_sg57_physical_seed_replication_psr01c_v1/target.json'

def test_frozen_target_historical_provenance_preserves_population_exactly():
    out=verify_historical_target_source_identity(project=ROOT,target=TARGET)
    assert out['status']=='VERIFIED_HISTORICAL'
    assert out['source_count']==9
    assert out['live_source_identity_required_for_rerun'] is True
    t=json.loads(TARGET.read_text())
    assert len(t['sources'])==8
    assert sum(s['population_size'] for s in t['sources'])==165
    for s in t['sources']:
        assert sum(c['count'] for c in s['sign_classes'])==s['population_size']
        assert {'positive','zero'} <= {c['sign_class'] for c in s['sign_classes']}
    assert sum('negative' in {c['sign_class'] for c in s['sign_classes']} for s in t['sources'])==1

def test_sign_classes_are_exact_not_magnitude_buckets():
    assert psr.sign_class(12.0)=='positive'
    assert psr.sign_class(0.0001)=='positive'
    assert psr.sign_class(-12.0)=='negative'
    assert psr.sign_class(-0.0001)=='negative'
    assert psr.sign_class(0.0)=='zero'
    t=json.loads(TARGET.read_text())
    eq=t['equivalence_contract']
    assert eq['sg38_active_value_modulation_node_count']==1
    assert eq['primary_membership_reconstructed_from_frozen_counts'] is True
    assert eq['sampling_or_sign_filtering'] is False
    assert t['old_partial_outcomes_read_before_redesign'] is False

def test_assessor_is_data_only():
    text=(ROOT/'src/se/analysis/subject_vm_sg57_physical_seed_replication_assessor_psr01c.py').read_text()
    assert 'from se.experiments' not in text
    assert 'import se.experiments' not in text
    assert "'reads_json_only':True" in text
