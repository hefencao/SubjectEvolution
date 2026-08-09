from pathlib import Path

import numpy as np
import pytest

from se.subject_vm.attribution_behavior import audit_payload, read_binary_behavior_from_target
from se.experiments.subject_vm_thought_event_sg11d_behavioral_rewrite import (
    _historical_targets,
    _runtime,
    run_smoke,
)

ROOT = Path(__file__).resolve().parents[1]


def test_binary_behavior_readout_flips_only_when_exact_target_crosses_matched_draw() -> None:
    runtime = _runtime(); assert runtime.storage is not None
    targets = _historical_targets(runtime, (1001,))
    target = targets[1001]
    before = read_binary_behavior_from_target(runtime.storage, target=target, draw=0.5, gain=8.0)
    assert before.target_id == 101 and before.active is False
    runtime.storage.node_bias[0, 0] = np.float32(0.1)
    after = read_binary_behavior_from_target(runtime.storage, target=target, draw=0.5, gain=8.0)
    assert after.active is True
    assert before.draw == after.draw == 0.5
    assert before.probability < 0.5 < after.probability


def test_binary_behavior_readout_rejects_stale_target() -> None:
    runtime = _runtime(); assert runtime.storage is not None
    target = _historical_targets(runtime, (1001,))[1001]
    runtime.storage.node_id[0, 0] = np.uint32(999)
    with pytest.raises(ValueError, match="stale"):
        read_binary_behavior_from_target(runtime.storage, target=target)


def test_sg11d_smoke_intact_changes_locus_specific_next_episode_behavior(tmp_path: Path) -> None:
    report = run_smoke(output=tmp_path / "smoke")
    exposure = report["worlds"]["exposure-causal"]["intact"]
    defense = report["worlds"]["defense-causal"]["intact"]

    assert exposure["selection"]["selected_locus"] == "early"
    assert exposure["target_id"] == 101
    assert exposure["commit"]["committed"] is True
    assert exposure["behavior_before"]["active"] is False
    assert exposure["behavior_after"]["active"] is True
    assert exposure["behavior_changed"] is True
    physical = exposure["physical_next_episode"]
    assert physical["actuator"] == "custody-exposure-choice"
    assert physical["same_contest_draw"] is True
    assert physical["before"]["contained"] is False
    assert physical["after"]["contained"] is True
    assert physical["before"]["access_allowed"] is True
    assert physical["after"]["access_allowed"] is False

    assert defense["selection"]["selected_locus"] == "late"
    assert defense["target_id"] == 102
    assert defense["commit"]["committed"] is True
    assert defense["behavior_before"]["active"] is False
    assert defense["behavior_after"]["active"] is True
    assert defense["behavior_changed"] is True
    physical = defense["physical_next_episode"]
    assert physical["actuator"] == "one-step-defensive-avoidance"
    assert physical["before"]["contact"] is True
    assert physical["before"]["access_allowed"] is True
    assert physical["after"]["contact"] is False
    assert physical["after"]["access_allowed"] is False
    assert physical["after"]["distance"] > physical["contact_radius"]


def test_sg11d_parent_shuffle_behavior_follows_event_target_not_nominal_locus(tmp_path: Path) -> None:
    report = run_smoke(output=tmp_path / "smoke")
    exposure = report["worlds"]["exposure-causal"]["historical-parent-shuffle"]
    defense = report["worlds"]["defense-causal"]["historical-parent-shuffle"]
    assert exposure["selection"]["selected_locus"] == "late"
    assert exposure["target_id"] == 101
    assert exposure["physical_next_episode"]["actuator"] == "custody-exposure-choice"
    assert defense["selection"]["selected_locus"] == "early"
    assert defense["target_id"] == 102
    assert defense["physical_next_episode"]["actuator"] == "one-step-defensive-avoidance"


def test_sg11d_plasticity_disabled_preserves_credit_but_no_behavior_rewrite(tmp_path: Path) -> None:
    report = run_smoke(output=tmp_path / "smoke")
    for world in ("exposure-causal", "defense-causal"):
        intact = report["worlds"][world]["intact"]
        disabled = report["worlds"][world]["plasticity-disabled"]
        assert disabled["selection"]["selected_locus"] == intact["selection"]["selected_locus"]
        assert disabled["selection"]["selected_event_ids"] == intact["selection"]["selected_event_ids"]
        assert disabled["target_id"] == intact["target_id"]
        assert disabled["commit"]["committed"] is False
        assert disabled["behavior_before"]["active"] is False
        assert disabled["behavior_after"]["active"] is False
        assert disabled["behavior_changed"] is False


def test_sg11d_required_locus_cuts_and_no_recall_do_not_rewrite_behavior(tmp_path: Path) -> None:
    report = run_smoke(output=tmp_path / "smoke")
    assert report["worlds"]["exposure-causal"]["early-locus-eligibility-cut"]["behavior_changed"] is False
    assert report["worlds"]["defense-causal"]["late-locus-eligibility-cut"]["behavior_changed"] is False
    for world in ("exposure-causal", "defense-causal"):
        no_recall = report["worlds"][world]["zero-content-no-recall"]
        assert no_recall["target_id"] is None
        assert no_recall["behavior_before"] is None
        assert no_recall["behavior_after"] is None


def test_sg11d_rolls_back_after_next_episode_window(tmp_path: Path) -> None:
    report = run_smoke(output=tmp_path / "smoke")
    for world in ("exposure-causal", "defense-causal"):
        rollback = report["worlds"][world]["intact"]["rollback"]
        assert rollback == {"rolled_back_transactions": 1, "rolled_back_targets": 1, "failed_transactions": 0}


def test_sg11d_audit_denies_ordinary_runtime_and_persistence_claims() -> None:
    audit = audit_payload()
    assert audit["credit_selection_authority"] is False
    assert audit["graph_write_authority"] is False
    assert audit["reward_or_value_input"] is False
    assert audit["ordinary_runtime_behavior_owner"] is False


def test_sg11d_decision_identity_is_canonical() -> None:
    import hashlib, json
    for name in (
        "subject_vm_thought_event_sg11d_next_episode_behavioral_rewrite_v1.json",
        "subject_vm_thought_event_causal_attribution_behavioral_rewrite_design_v1.json",
    ):
        path = ROOT / "protocols/decisions" / name
        payload = json.loads(path.read_text(encoding="utf-8"))
        recorded = payload.pop("decision_sha256")
        encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
        assert hashlib.sha256(encoded).hexdigest() == recorded
