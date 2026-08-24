"""Study-local contract checks for supplied parameterized evaluation context."""

from __future__ import annotations

import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CONTRACT = (
    ROOT
    / "studies"
    / "d1z_subject_vm_parameterized_evaluation_context_v1"
    / "contract.py"
)
TARGET = CONTRACT.parent / "target.json"
SPEC = importlib.util.spec_from_file_location("parameterized_evaluation_contract", CONTRACT)
assert SPEC is not None and SPEC.loader is not None
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def test_frozen_target_and_claim_boundary() -> None:
    result = MODULE.verify_target(project=ROOT, target=TARGET)
    assert len(result["target_sha256"]) == 64
    assert MODULE.STUDY_ID == "SUBJECT-NN-PARAMETERIZED-EVALUATION-CONTEXT"


def test_supplied_context_crosses_ordinary_settlement_and_e4() -> None:
    report = MODULE.evaluate_contract()
    positive = report["positive_context"]
    assert report["contract_validation_only"] is True
    assert report["parameterized_fixture_supplied"] is True
    assert report["observer_accounting_feed_back"] is False
    assert report["candidate_selection_or_ranking"] is False
    assert report["natural_capability_qualification"] is False
    assert report["learning_or_selection_evidence"] is False
    assert report["catalytic_qualification"] is False
    assert positive["share_success"] is True
    assert positive["resolved_target_index"] == 1
    assert positive["objective_event_target_entity_ids"] == [1002]
    assert positive["objective_event_argument_coordinates"] == [[0]]
    assert positive["e4_matched_index"] == 0
    assert positive["e4_reason"] == "matched"


def test_fail_closed_controls_and_legacy_equivalence() -> None:
    report = MODULE.evaluate_contract()
    controls = report["fail_closed_controls"]
    assert set(controls["materialization_failure_reasons"]) == {"stale", "dead", "remapped"}
    assert all(value == 1 for value in controls["materialization_failure_reasons"].values())
    assert controls["ambiguous_binding_reason"] == "ambiguous_binding_matches"
    assert controls["row_drift_binding_reason"] == "no_matching_emission"
    assert report["legacy_disabled_equivalence"]["legacy_sidecars_absent"] is True
    assert report["legacy_disabled_equivalence"]["padded_equivalent"] is True
