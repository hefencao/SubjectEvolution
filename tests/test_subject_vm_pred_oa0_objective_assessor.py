from __future__ import annotations

from dataclasses import replace
import importlib.util
import json
from pathlib import Path
import sys

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "studies" / "d1z_subject_vm_objective_process_assessor_poa0_v1"
SPEC = importlib.util.spec_from_file_location("pred_oa0_test_contract", HERE / "contract.py")
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("cannot load PRED-OA0 contract")
oa = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = oa
SPEC.loader.exec_module(oa)


def test_pred_oa0_diagnostic_composes_objective_evidence_with_process_credit() -> None:
    record = oa.run_record(seed=oa.DIAGNOSTIC_SEEDS[0])
    assert record["assessment"]["status"] == "SUPPORTED"
    assert all(record["assessment"]["gates"].values())
    for recoding in oa.RECODINGS:
        objective = record["recodings"][recoding]["objective-assessment"]
        assert objective["mean_absolute_error"] <= oa.Parameters().intact_mae_ceiling
        assert all(objective["evidence_contract"].values())
        assert objective["action_abs_max"] == 0.0
        assert objective["native_prediction_write_enabled"] is False


def test_pred_oa0_adapter_requires_later_world_provenance_and_commitment_identity() -> None:
    runtime = oa._runtime()
    item = oa._capture_settlement(
        runtime,
        input_value=1.0,
        realized_resource0=0.8,
        tick=10,
        world_event_id=9001,
    )
    storage = runtime.storage
    assert storage is not None
    assessment = item["assessment"]
    assert assessment.target_event_ids.tolist() == item["snapshot"].target_event_ids.tolist()
    assert assessment.provenance_event_ids.tolist() == [9001]
    assert assessment.delay_ticks.tolist() == [1]
    assert int(assessment.assessor_source_kinds[0]) == int(oa.PROCESS_ASSESSOR_OBJECTIVE)
    assert bool(assessment.score_mask[0, oa.RESOURCE0_FACT])

    with pytest.raises(ValueError, match="time-separated"):
        oa.objective_prediction_process_assessment(
            storage,
            snapshot=item["snapshot"],
            settlement=replace(item["settlement"], tick=item["snapshot"].tick),
            expected_commitment_serial=item["expected_serial"],
            fact_coordinate=oa.RESOURCE0_FACT,
        )
    with pytest.raises(ValueError, match="serial mismatch"):
        oa.objective_prediction_process_assessment(
            storage,
            snapshot=item["snapshot"],
            settlement=item["settlement"],
            expected_commitment_serial=item["expected_serial"] + np.uint64(1),
            fact_coordinate=oa.RESOURCE0_FACT,
        )
    with pytest.raises(ValueError, match="world-event provenance"):
        oa.objective_prediction_process_assessment(
            storage,
            snapshot=item["snapshot"],
            settlement=replace(
                item["settlement"],
                event_ids=np.zeros_like(item["settlement"].event_ids),
            ),
            expected_commitment_serial=item["expected_serial"],
            fact_coordinate=oa.RESOURCE0_FACT,
        )


def test_pred_oa0_preserves_fresh_panel_until_target_freeze() -> None:
    assert not set(oa.DIAGNOSTIC_SEEDS) & set(oa.FUTURE_FRESH_SEEDS)
    with pytest.raises(ValueError, match="frozen canonical target"):
        oa.run_record(seed=oa.FUTURE_FRESH_SEEDS[0])


def test_pred_oa0_target_freeze_separates_diagnostic_and_fresh_contracts() -> None:
    target = HERE / "target.json"
    assert target.is_file()
    verified = oa.verify_target(project=ROOT, target=target)
    assert verified["target_sha256"] == json.loads(target.read_text(encoding="utf-8"))["canonical_sha256"]
    with pytest.raises(ValueError, match="diagnostic/fresh seed panels"):
        oa.run_record(seed=oa.DIAGNOSTIC_SEEDS[0], target_sha256=verified["target_sha256"])


def test_pred_oa0_checked_in_diagnostic_and_owner_audit_keep_claim_bounded() -> None:
    report = json.loads((HERE / "diagnostic_report.json").read_text(encoding="utf-8"))
    audit = json.loads((HERE / "owner_audit.json").read_text(encoding="utf-8"))
    assert report["all_supported"] is True
    assert report["supported_source_count"] == len(oa.DIAGNOSTIC_SEEDS)
    assert report["fresh_seed_execution_authorized"] is False
    assert report["diagnostic_summary"]["all_evidence_contracts"] is True
    assert audit["admission"]["new_mechanism"] is False
    assert audit["knowledge_social_review"]["direct_process_write_authorized"] is False
    assert audit["separated_self_review"]["same_tick_self_reinforcement_authorized"] is False
