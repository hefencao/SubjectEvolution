from __future__ import annotations

from pathlib import Path

from se.experiments import subject_vm_prediction_cross_tick_query_carry as exp


def test_qc0_diagnostic_record_supports_all_frozen_route_gates(tmp_path: Path) -> None:
    record = exp.run_record(
        project=Path('.'), seed=71501, target_sha256='diagnostic-only', output_root=tmp_path
    )
    assert record['assessment']['supported']
    assert len(record['assessment']['gates']) == 13
    assert all(record['assessment']['gates'].values())


def test_qc0_target_is_stop_first_and_keeps_microstep_outside_claim() -> None:
    payload = exp.target_payload()
    assert payload['diagnostic_seed_family_excluded'] == '715xx'
    assert payload['development_seeds'] == [71601, 71602, 71603, 71604]
    assert payload['stop_conditions']
    assert payload['support_conditions']
    assert 'not frozen-world cognition' in payload['claim_boundary']
    assert 'microsteps' in payload['claim_boundary']


def test_qc0_source_identity_covers_transport_owner_and_assessor() -> None:
    paths = set(exp.SOURCE_IDENTITY_PATHS)
    assert 'src/se/subject_vm/runtime.py' in paths
    assert 'src/se/runtime/subject_vm_activation.py' in paths
    assert 'src/se/subject_vm/thought_event.py' in paths
    assert 'tests/test_subject_vm_pred_qc0_cross_tick_query_carry.py' in paths
    assert 'studies/d1z_subject_vm_prediction_cross_tick_query_carry_pqc0_v1/independent_assessment.py' in paths
