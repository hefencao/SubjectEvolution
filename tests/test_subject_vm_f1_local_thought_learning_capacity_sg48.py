from pathlib import Path
from se.experiments.subject_vm_f1_local_thought_learning_capacity_sg48 import Parameters, route_audit

def test_sg48_route_is_same_scaffold_capacity_not_selection():
    Parameters().validate()
    audit=route_audit()
    assert audit['status']=='ROUTE-AUTHORIZED-F1-LOCAL-COMMON-GARDEN-CAPACITY-BRIDGE'
    assert audit['gap']['same_scaffold_capacity_not_yet_established'] is True
    assert audit['selection_claim_authorized'] is False
    assert audit['probe_fitness_used'] is False

def test_sg48_does_not_add_prediction_or_probe_fitness():
    audit=route_audit()
    assert audit['prediction_generalization_topology_layer_added'] is False
    assert audit['probe_fitness_used'] is False

def test_sg48_frozen_route_audit_matches_code():
    import json
    frozen=json.loads(Path('studies/d1z_subject_vm_f1_local_thought_learning_capacity_sg48_v1/audit/route_audit.json').read_text(encoding='utf-8'))
    assert frozen == route_audit()

def test_sg48_fresh_runner_is_full_panel_no_resume_and_no_pipe():
    text=Path('studies/d1z_subject_vm_f1_local_thought_learning_capacity_sg48_v1/run_development_fresh_processes.py').read_text(encoding='utf-8')
    assert 'output-root must be empty' in text
    assert 'stderr=log' in text
    assert 'stderr=subprocess.PIPE' not in text
    assert 'tempfile.mkdtemp' in text
    assert 'len(completed) != 16' in text
