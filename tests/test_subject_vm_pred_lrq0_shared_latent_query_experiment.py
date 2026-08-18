from __future__ import annotations

import importlib.util
from pathlib import Path

from se.experiments.subject_vm_prediction_shared_latent_recall_query import (
    DIAGNOSTIC_SEED_FAMILY,
    DEVELOPMENT_SEEDS,
    SOURCE_IDENTITY_PATHS,
    assess_record,
    run_record,
    target_payload,
)


def _independent_assessor_module():
    path=Path('studies/d1z_subject_vm_prediction_shared_latent_recall_query_plrq0_v1/independent_assessment.py')
    spec=importlib.util.spec_from_file_location('pred_lrq0_independent_assessment_test',path)
    assert spec is not None and spec.loader is not None
    module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module); return module


def test_pred_lrq0_diagnostic_record_is_supported_and_independently_recomputed(tmp_path: Path) -> None:
    record=run_record(project=Path('.').resolve(),seed=70791,target_sha256='diagnostic-only',output_root=tmp_path)
    assert DIAGNOSTIC_SEED_FAMILY=='707xx'
    assert record['assessment']['supported'] is True
    assert all(record['assessment']['gates'].values())
    independent=_independent_assessor_module().assess(record)
    assert independent==assess_record(record)['gates']
    assert all(independent.values())


def test_pred_lrq0_target_keeps_formal_seeds_fresh_query_and_read_disjoint() -> None:
    payload=target_payload()
    assert DEVELOPMENT_SEEDS==(70801,70802,70803,70804)
    assert payload['development_seeds']==list(DEVELOPMENT_SEEDS)
    assert payload['formal_evidence'] is False
    assert set(payload['parameters']['query_coordinates']).isdisjoint(payload['parameters']['recall_coordinates'])
    assert payload['stop_conditions'] and payload['support_conditions']
    assert 'branch-neutral' in payload['claim_boundary']


def test_pred_lrq0_source_identity_covers_shared_query_primitive_experiment_and_assessor() -> None:
    required={
      'src/se/subject_vm/association.py','src/se/subject_vm/recall_request.py',
      'src/se/experiments/subject_vm_prediction_shared_latent_recall_query.py',
      'tests/test_subject_vm_pred_lrq0_shared_latent_query.py',
      'tests/test_subject_vm_pred_lrq0_shared_latent_query_experiment.py',
      'studies/d1z_subject_vm_prediction_shared_latent_recall_query_plrq0_v1/run_development.py',
      'studies/d1z_subject_vm_prediction_shared_latent_recall_query_plrq0_v1/independent_assessment.py',
    }
    assert required.issubset(set(SOURCE_IDENTITY_PATHS))
