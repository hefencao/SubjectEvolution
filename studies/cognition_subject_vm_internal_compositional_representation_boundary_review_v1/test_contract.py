from __future__ import annotations

import json
from pathlib import Path

import review

STUDY = Path(__file__).resolve().parent


def test_review_rebuild_is_exact() -> None:
    assert review.build_review() == json.loads((STUDY / "review.json").read_text(encoding="utf-8"))


def test_argument_capacity_mismatch_is_explicit() -> None:
    audit = review.build_review()["candidate_argument_capacity_audit"]
    assert audit["declared_neural_argument_width"] == 288
    assert audit["potentially_nonzero_neural_argument_dimensions"] == 16
    assert audit["structurally_unreachable_neural_argument_dimensions"] == 272
    assert audit["current_graph_emission_argument_coordinates"] == 3
    assert audit["ordinary_share_valid_argument_coordinates"] == 5
    assert audit["ordinary_share_unreachable_from_graph_coordinates"] == [3, 4]


def test_trace_is_not_relabelled_semantic_free() -> None:
    audit = review.build_review()["trace_consumer_audit"]
    assert audit["continuous_trace_width"] == 24
    assert audit["fixed_consumer_semantic_port_count"] == 22
    assert audit["spare_ports"] == [22, 23]
    assert audit["mutation_sampler_semantic_blind"] is True
    assert audit["consumer_interpretation_semantic_blind"] is False


def test_knowledge_reentry_reuses_unified_owners() -> None:
    data = review.build_review()
    knowledge = data["knowledge_reentry_audit"]
    assert knowledge["subject_vm_knowledge_response_carrier_width_per_copy"] == 45
    assert knowledge["legacy_knowledge_transfer_reuses_signal_event_transport"] is False
    assert knowledge["legacy_knowledge_action_residual_forbidden_with_active_subject_vm"] is True
    assert data["direction_reorder"][1]["id"] == review.KNOWLEDGE_REENTRY


def test_no_runtime_or_fresh_admission() -> None:
    data = review.build_review()
    assert data["simulation_runs"] == 0
    assert data["shared_runtime_change"] is False
    assert data["decision"]["fresh_science_authorized"] is False
    assert data["decision"]["shared_runtime_repair_authorized"] is False
    assert data["decision"]["next_p0"] == review.NEXT_P0
