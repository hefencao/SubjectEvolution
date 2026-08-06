from __future__ import annotations

import json
from pathlib import Path

from se.analysis.subject_vm_sg03_value_free_retention_contract import (
    CONTRACT,
    SG03_RETENTION_ASSESSMENT_SCHEMA,
    SG03_RETENTION_CONTRACT_SCHEMA,
    evaluate_retention_contract,
)
from se.experiments.subject_vm_short_paired_study import _canonical_sha256


def _dossier(**overrides):
    source = {
        "seed": 1,
        "proposal_event_count": 3,
        "proposal_provenance_exact": True,
        "bounded_write_integrity_exact": True,
        "rollback_integrity_observed": True,
        "attributed_nonzero_effect_count": 2,
        "action_crossing_count": 0,
        "maximum_reconstruction_error": 0.0,
        "foreign_target_count": 0,
        "matched_context_reencounter_count": 2,
        "post_rollback_reencounter_count": 1,
        "disjoint_context_control_count": 1,
        "registered_reencounter_identity_available": True,
    }
    source.update(overrides)
    payload = {
        "schema": SG03_RETENTION_CONTRACT_SCHEMA,
        "project_version": "0.193.0",
        "evidence_origin": {},
        "contract": dict(CONTRACT),
        "source_records": [dict(source, seed=index) for index in (1, 2, 3)],
        "objective_fact_scalarization_used": False,
        "coordinate_value_labels_used": False,
        "runtime_semantics_changed": False,
        "graph_state_written": False,
    }
    payload["dossier_sha256"] = _canonical_sha256(payload)
    return payload


def test_contract_is_non_scalar_and_missing_does_not_default_keep() -> None:
    assert CONTRACT["objective_fact_scalarization_allowed"] is False
    assert CONTRACT["coordinate_value_labels_allowed"] is False
    assert CONTRACT["missing_evidence_defaults_to_keep"] is False


def test_complete_evidence_is_keep_eligible_for_bounded_study_only() -> None:
    result = evaluate_retention_contract(_dossier())
    assert result["schema"] == SG03_RETENTION_ASSESSMENT_SCHEMA
    assert result["panel_outcome"] == "KEEP_ELIGIBLE"
    assert result["permanent_retention_authorized"] is False
    assert result["automatic_keep_or_revert_authorized"] is False


def test_missing_reencounter_evidence_is_unresolved() -> None:
    result = evaluate_retention_contract(
        _dossier(
            matched_context_reencounter_count=0,
            post_rollback_reencounter_count=0,
            disjoint_context_control_count=0,
            registered_reencounter_identity_available=False,
        )
    )
    assert result["panel_outcome"] == "UNRESOLVED"
    assert result["qualified_source_count"] == 0
    assert result["failed_source_count"] == 0


def test_integrity_failure_requires_revert() -> None:
    result = evaluate_retention_contract(_dossier(bounded_write_integrity_exact=False))
    assert result["panel_outcome"] == "REVERT_REQUIRED"
    assert result["failed_source_count"] == 3


def test_formal_fixture_freezes_current_boundary() -> None:
    fixture = json.loads(
        Path("tests/fixtures/sg03_value_free_retention_contract.json").read_text()
    )
    assert fixture["schema"] == SG03_RETENTION_ASSESSMENT_SCHEMA
    assert fixture["panel_outcome"] == "UNRESOLVED"
    assert fixture["source_count"] == 4
    assert fixture["qualified_source_count"] == 0
    assert fixture["failed_source_count"] == 0
    assert fixture["automatic_keep_or_revert_authorized"] is False
    assert fixture["permanent_retention_authorized"] is False


def test_sg03_study_workflow_is_offline_and_hold() -> None:
    study = json.loads(
        Path("studies/d1z_subject_vm_sg03_value_free_retention_contract_v1/study.json").read_text()
    )
    assert study["integration_disposition"] == "hold"
    assert study["validation_profile"] == "scoped"
    assert study["authorization"]["runtime_semantics_change"] is False
    assert study["authorization"]["permanent_retention"] is False
    workflow = Path(
        "studies/d1z_subject_vm_sg03_value_free_retention_contract_v1/workflow.toml"
    ).read_text()
    assert "se.analysis.subject_vm_sg03_value_free_retention_contract" in workflow
    assert "--dossier-output" in workflow


def test_sg03_decision_protocol_keeps_keep_eligible_narrow() -> None:
    protocol = json.loads(
        Path("protocols/decisions/subject_vm_sg03_value_free_retention_contract_v1.json").read_text()
    )
    assert protocol["current_panel_outcome"] == "UNRESOLVED"
    assert "bounded persistence qualification study" in protocol["keep_eligible_boundary"]
    assert protocol["automatic_keep_or_revert_authorized"] is False
    assert protocol["permanent_retention_authorized"] is False
