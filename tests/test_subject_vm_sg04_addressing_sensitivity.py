from __future__ import annotations

import json
from pathlib import Path

from se.experiments.subject_vm_short_paired_study import _canonical_sha256


ROOT = Path(__file__).resolve().parents[1]


def _json(path: str) -> dict:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def test_sg04_registry_freezes_existing_bounded_profiles() -> None:
    registry = _json("protocols/targets/subject_vm_sg04_addressing_sensitivity_v1.json")
    recorded = registry.pop("registry_sha256")
    assert recorded == _canonical_sha256(registry)
    assert [
        (item["name"], item["tie_break"], item["candidate_limit"])
        for item in registry["addressing_profiles"]
    ] == [
        ("latest-top1", "latest", 1),
        ("oldest-top1", "oldest", 1),
        ("latest-top2", "latest", 2),
        ("oldest-top2", "oldest", 2),
    ]
    assert registry["target_contract"]["target_event_count"] == 20
    assert registry["forbidden"]["choose_best_profile_from_outcomes"] is True


def test_sg04_formal_boundary_is_tie_break_stable_but_top2_sensitive() -> None:
    assessment = _json("tests/fixtures/sg04_addressing_sensitivity.json")
    assert assessment["audit_integrity_passed"] is True
    assert assessment["passed"] is False
    assert assessment["status"] == (
        "sg04-primary-history-and-tie-break-stable-but-top2-allocation-structurally-sensitive"
    )
    contract = assessment["addressing_contract"]
    assert contract["tie_break_robust_source_count"] == 4
    assert contract["primary_history_identity_robust_source_count"] == 4
    assert contract["top1_top2_structurally_robust_source_count"] == 0
    assert contract["tie_break_changed_target_count"] == 0
    assert contract["primary_history_changed_target_count"] == 0
    assert contract["top2_transaction_availability_changed_target_count"] == 3
    assert contract["top2_target_identity_changed_target_count"] == 2
    assert contract["top2_bounded_delta_sign_changed_target_count"] == 3
    assert assessment["runtime_addressing_change_authorized"] is False
    assert assessment["multi_history_or_multi_head_authorized"] is False


def test_sg04_decision_and_epoch_do_not_authorize_top2_runtime() -> None:
    decision = _json("protocols/decisions/subject_vm_sg04_addressing_sensitivity_v1.json")
    unsigned = dict(decision)
    recorded = unsigned.pop("decision_sha256")
    assert recorded == _canonical_sha256(unsigned)
    assert decision["addressing_generalization_qualified"] is False
    assert decision["runtime_addressing_change_authorized"] is False
    assert decision["multi_history_or_multi_head_authorized"] is False
    epoch = _json("protocols/epochs/subject_graph_vm_v1.json")
    assert epoch["status"] == (
        "sg04-extra-fact-read-physical-debit-qualified-normalization-placement-unresolved-turnover-not-qualified"
    )
    contract = epoch["subject_vm_sg04_contract"]
    assert contract["top1_top2_structurally_robust_source_count"] == 0
    assert contract["runtime_addressing_change_authorized"] is False
