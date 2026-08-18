from __future__ import annotations

import importlib.util
from pathlib import Path

from se.experiments.subject_vm_prediction_recall_read_bandwidth import (
    DIAGNOSTIC_SEED_FAMILY,
    DEVELOPMENT_SEEDS,
    SOURCE_IDENTITY_PATHS,
    assess_record,
    run_record,
    target_payload,
)


def _independent_assessor_module():
    path = Path("studies/d1z_subject_vm_prediction_recall_read_bandwidth_prbw0_v1/independent_assessment.py")
    spec = importlib.util.spec_from_file_location("pred_rbw0_independent_assessment_test", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_pred_rbw0_diagnostic_record_is_supported_and_independently_recomputed(tmp_path: Path) -> None:
    record = run_record(
        project=Path(".").resolve(),
        seed=70591,
        target_sha256="diagnostic-only",
        output_root=tmp_path,
    )
    assert DIAGNOSTIC_SEED_FAMILY == "705xx"
    assert record["assessment"]["supported"] is True
    assert all(record["assessment"]["gates"].values())
    independent = _independent_assessor_module().assess(record)
    assert independent == assess_record(record)["gates"]
    assert all(independent.values())


def test_pred_rbw0_target_keeps_formal_seeds_fresh_and_claim_bounded() -> None:
    payload = target_payload()
    assert DEVELOPMENT_SEEDS == (70601, 70602, 70603, 70604)
    assert payload["development_seeds"] == list(DEVELOPMENT_SEEDS)
    assert payload["formal_evidence"] is False
    assert "long-horizon" in payload["claim_boundary"] or "deep solver" in payload["claim_boundary"]
    assert payload["stop_conditions"]
    assert payload["support_conditions"]
    assert payload["protocol"]["memory"].startswith("one older current-fact-matching")


def test_pred_rbw0_source_identity_covers_experiment_assessor_and_contract_test() -> None:
    required = {
        "src/se/experiments/subject_vm_prediction_recall_read_bandwidth.py",
        "tests/test_subject_vm_pred_rbw0_multi_coordinate_recall.py",
        "tests/test_subject_vm_pred_rbw0_recall_read_bandwidth.py",
        "studies/d1z_subject_vm_prediction_recall_read_bandwidth_prbw0_v1/run_development.py",
        "studies/d1z_subject_vm_prediction_recall_read_bandwidth_prbw0_v1/independent_assessment.py",
    }
    assert required.issubset(set(SOURCE_IDENTITY_PATHS))
