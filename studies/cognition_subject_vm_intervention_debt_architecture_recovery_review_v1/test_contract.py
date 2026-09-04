from __future__ import annotations

import json
from pathlib import Path

import review

S = Path(__file__).resolve().parent


def test_review_rebuilds_exact() -> None:
    rebuilt = review.build_review()
    persisted = json.loads((S / "review.json").read_text())
    assert rebuilt == persisted


def test_route_drift_and_fresh_stop() -> None:
    data = review.build_review()
    assert data["unassisted_authority_recovered_from_v0550"] is True
    assert data["frozen428_result_preserved"] is True
    assert data["decision"]["fresh_sign_decomposition"] == "SKIP"
    assert data["fresh_family_selected"] is False


def test_exact_architecture_pressure() -> None:
    data = review.build_review()
    abi = data["input_abi"]
    assert abi["total_width"] == 462
    assert abi["objective_item_width"] == 404
    assert abi["candidate_context_width"] == 320
    assert abi["standing_scaffold_expressed_nodes"] == 8
    assert abi["standing_scaffold_expressed_edges"] == 8
    risks = {row["id"]: row["risk"] for row in data["interventions"]}
    assert risks["FIXED_ROLE_FREE_MIXING_BOOTSTRAP"] == "HIGH"
    assert risks["CARRIER_PRESERVING_TOPOLOGY_FREEZE"] == "HIGH"
    assert risks["ENGINEERED_462D_INTERMEDIATE_INGRESS"] == "HIGH"


def test_next_route_is_unassisted_architecture_recovery() -> None:
    data = review.build_review()
    assert data["decision"]["next_p0"] == "REVIEW_GENERIC_SUBJECT_VM_UNASSISTED_COMPOSITIONAL_ARCHITECTURE_RECOVERY_SOURCE_FIRST"
    assert [row["priority"] for row in data["missing_capabilities"]] == [1, 2, 3, 4]
    assert data["simulation_runs"] == 0
    assert data["shared_runtime_change"] is False
