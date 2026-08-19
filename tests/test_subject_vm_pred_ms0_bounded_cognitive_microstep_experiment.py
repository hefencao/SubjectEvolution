from __future__ import annotations

from pathlib import Path

from se.experiments import subject_vm_prediction_bounded_cognitive_microstep as exp


def test_ms0_diagnostic_record_supports_same_tick_cycle() -> None:
    record = exp.run_record(
        project=Path('.'), seed=71701, target_sha256='diagnostic-only', output_root=Path('/tmp')
    )
    assert record['assessment']['supported'] is True
    assert len(record['assessment']['gates']) == 12
    assert record['intact']['executed_microsteps'] == 1
    assert record['intact']['activation_delta'] == 2
    assert record['disabled']['activation_delta'] == 1
    assert record['budget']['budget_exhausted'] is True


def test_ms0_formal_seed_family_is_fresh_and_diagnostic_family_excluded() -> None:
    assert exp.DIAGNOSTIC_SEED_FAMILY == '717xx'
    assert exp.DEVELOPMENT_SEEDS == (71801, 71802, 71803, 71804)
    assert all(seed // 100 == 718 for seed in exp.DEVELOPMENT_SEEDS)


def test_ms0_target_claim_boundary_does_not_overreach() -> None:
    payload = exp.target_payload()
    claim = payload['claim_boundary'].lower()
    assert 'same-world-tick' in claim
    assert 'not open-ended cognition' in claim
    assert payload['formal_evidence'] is False
    assert any('wall time is reported observationally' in x for x in payload['support_conditions'])


def test_ms0_source_identity_is_explicit_and_contains_scheduler_and_assay() -> None:
    paths = set(exp.SOURCE_IDENTITY_PATHS)
    assert 'src/se/runtime/subject_vm_activation.py' in paths
    assert 'src/se/experiments/subject_vm_prediction_bounded_cognitive_microstep.py' in paths
    assert 'tests/test_subject_vm_pred_ms0_bounded_cognitive_microstep.py' in paths
    assert 'tests/test_subject_vm_pred_ms0_bounded_cognitive_microstep_experiment.py' in paths
    assert len(paths) == len(exp.SOURCE_IDENTITY_PATHS) == 15
