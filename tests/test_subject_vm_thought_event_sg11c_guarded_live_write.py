from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import numpy as np

from se.subject_vm import LIVE_WRITE_REASON_CODES
from se.subject_vm.attribution_credit import SubjectVMHistoricalCreditSelection
from se.subject_vm.attribution_live_write import (
    COMMIT_REASON_PLASTICITY_DISABLED,
    PREPARATION_REASON_PREPARED,
    PREPARATION_REASON_SELECTION_NOT_QUALIFIED,
    PREPARATION_REASON_TARGET_CONSENSUS_MISMATCH,
    SubjectVMHistoricalWriteTarget,
    audit_payload,
    commit_selected_historical_write,
    prepare_selected_historical_write,
)
from se.experiments.subject_vm_thought_event_sg11c_guarded_live_write import (
    _historical_targets,
    _runtime,
    run_smoke,
)

ROOT = Path(__file__).resolve().parents[1]


def _selection(*, locus: str = "early", ids=(1001, 1003, 1005, 1007), plasticity: bool = True, selected: bool = True):
    return SubjectVMHistoricalCreditSelection(
        requested=True,
        selected=selected,
        selected_locus=locus if selected else "none",
        selected_event_ids=tuple(ids) if selected else (),
        early_score=1.0 if locus == "early" else 0.0,
        late_score=1.0 if locus == "late" else 0.0,
        early_sample_count=4,
        late_sample_count=4,
        reason="selected" if selected else "no-qualified-locus",
        control_mode="intact" if plasticity else "plasticity-disabled",
        plasticity_enabled=plasticity,
        live_write_authorized=False,
    )


def _targets(runtime, ids=(1001, 1003, 1005, 1007)):
    return _historical_targets(runtime, tuple(int(v) for v in ids))


def test_panel_selected_events_require_exact_target_consensus() -> None:
    runtime = _runtime(); assert runtime.storage is not None
    selection = _selection(ids=(1001, 1003))
    targets = _targets(runtime, (1001, 1003))
    def lookup(event_id: int) -> SubjectVMHistoricalWriteTarget:
        target = targets[event_id]
        return target if event_id == 1001 else replace(target, target_id=999)
    prep = prepare_selected_historical_write(
        runtime.storage,
        selection=selection,
        target_lookup=lookup,
        update_cfg=runtime.cfg.update_safety,
        transaction_cfg=runtime.cfg.transaction,
    )
    assert prep.requested and not prep.prepared
    assert prep.reason == PREPARATION_REASON_TARGET_CONSENSUS_MISMATCH
    assert prep.binding is None and prep.transaction is None


def test_unqualified_selection_cannot_prepare_write() -> None:
    runtime = _runtime(); assert runtime.storage is not None
    prep = prepare_selected_historical_write(
        runtime.storage,
        selection=_selection(selected=False),
        target_lookup=lambda event_id: (_ for _ in ()).throw(KeyError(event_id)),
        update_cfg=runtime.cfg.update_safety,
        transaction_cfg=runtime.cfg.transaction,
    )
    assert not prep.requested and not prep.prepared
    assert prep.reason == PREPARATION_REASON_SELECTION_NOT_QUALIFIED


def test_selected_event_preparation_reuses_existing_update_and_shadow_transaction() -> None:
    runtime = _runtime(); assert runtime.storage is not None
    targets = _targets(runtime)
    prep = prepare_selected_historical_write(
        runtime.storage,
        selection=_selection(),
        target_lookup=targets.__getitem__,
        update_cfg=runtime.cfg.update_safety,
        transaction_cfg=runtime.cfg.transaction,
    )
    assert prep.prepared and prep.reason == PREPARATION_REASON_PREPARED
    assert prep.consensus_target is not None and prep.consensus_target.target_id == 101
    assert prep.binding is not None and prep.binding.eligibility_value[0] == np.float32(0.5)
    assert prep.update is not None and prep.update.proposed_any
    assert prep.update.bounded_delta[0] == np.float32(0.2)
    assert prep.transaction is not None
    assert prep.transaction.prepared and prep.transaction.rollback_verified
    assert prep.representative_event_id == 1007


def test_guarded_commit_records_selected_event_and_rolls_back_exactly() -> None:
    runtime = _runtime()
    assert runtime.storage is not None and runtime.live_write_ledger is not None
    selection = _selection()
    targets = _targets(runtime)
    before = runtime.storage.node_bias[0, 0].copy()
    prep = prepare_selected_historical_write(
        runtime.storage, selection=selection, target_lookup=targets.__getitem__,
        update_cfg=runtime.cfg.update_safety, transaction_cfg=runtime.cfg.transaction,
    )
    commit = commit_selected_historical_write(
        runtime.storage, selection=selection, preparation=prep,
        live_write_ledger=runtime.live_write_ledger, tick=100,
    )
    assert commit.authorized and commit.committed and commit.live_write is not None
    slot = commit.live_write.ledger_slot
    assert int(runtime.live_write_ledger.event_id[0, slot]) == prep.representative_event_id
    assert int(runtime.live_write_ledger.target_id[0, slot, 0]) == 101
    assert runtime.storage.node_bias[0, 0] == np.float32(0.3)
    usage = runtime.live_write_ledger.rollback_due(
        runtime.storage, rows=np.asarray([0], dtype=np.int32), tick=102
    )
    assert usage.rolled_back_transactions == 1 and usage.rolled_back_targets == 1
    assert runtime.storage.node_bias[0, 0] == before


def test_plasticity_disabled_preserves_same_preparation_but_never_touches_ledger() -> None:
    enabled = _runtime(); disabled = _runtime()
    assert enabled.storage is not None and disabled.storage is not None
    assert enabled.live_write_ledger is not None and disabled.live_write_ledger is not None
    sel_enabled = _selection(plasticity=True)
    sel_disabled = _selection(plasticity=False)
    targets_enabled = _targets(enabled)
    targets_disabled = _targets(disabled)
    prep_enabled = prepare_selected_historical_write(
        enabled.storage, selection=sel_enabled, target_lookup=targets_enabled.__getitem__,
        update_cfg=enabled.cfg.update_safety, transaction_cfg=enabled.cfg.transaction,
    )
    prep_disabled = prepare_selected_historical_write(
        disabled.storage, selection=sel_disabled, target_lookup=targets_disabled.__getitem__,
        update_cfg=disabled.cfg.update_safety, transaction_cfg=disabled.cfg.transaction,
    )
    assert prep_enabled.prepared and prep_disabled.prepared
    assert prep_enabled.selected_event_ids == prep_disabled.selected_event_ids
    assert prep_enabled.consensus_target == prep_disabled.consensus_target
    assert np.array_equal(prep_enabled.update.bounded_delta, prep_disabled.update.bounded_delta)
    ledger_before = {name: getattr(disabled.live_write_ledger, name).copy() for name in disabled.live_write_ledger.snapshot_array_names()}
    graph_before = disabled.storage.node_bias.copy()
    result = commit_selected_historical_write(
        disabled.storage, selection=sel_disabled, preparation=prep_disabled,
        live_write_ledger=disabled.live_write_ledger, tick=100,
    )
    assert not result.authorized and not result.committed
    assert result.reason == COMMIT_REASON_PLASTICITY_DISABLED and result.live_write is None
    assert np.array_equal(disabled.storage.node_bias, graph_before)
    for name, value in ledger_before.items():
        assert np.array_equal(getattr(disabled.live_write_ledger, name), value), name


def test_existing_compare_and_swap_rejects_state_changed_after_preparation() -> None:
    runtime = _runtime(); assert runtime.storage is not None and runtime.live_write_ledger is not None
    selection = _selection()
    targets = _targets(runtime)
    prep = prepare_selected_historical_write(
        runtime.storage, selection=selection, target_lookup=targets.__getitem__,
        update_cfg=runtime.cfg.update_safety, transaction_cfg=runtime.cfg.transaction,
    )
    assert prep.prepared
    runtime.storage.node_bias[0, 0] = np.float32(0.11)
    result = commit_selected_historical_write(
        runtime.storage, selection=selection, preparation=prep,
        live_write_ledger=runtime.live_write_ledger, tick=100,
    )
    assert not result.committed and result.live_write is not None
    assert result.live_write.reason == LIVE_WRITE_REASON_CODES["compare-and-swap-mismatch"]
    assert runtime.storage.node_bias[0, 0] == np.float32(0.11)


def test_sg11c_smoke_exact_write_target_follows_event_identity_not_nominal_locus(tmp_path: Path) -> None:
    report = run_smoke(output=tmp_path / "smoke")
    exposure = report["worlds"]["exposure-causal"]
    defense = report["worlds"]["defense-causal"]
    assert exposure["intact"]["selection"]["selected_locus"] == "early"
    assert exposure["intact"]["preparation"]["consensus_target"]["target_id"] == 101
    assert defense["intact"]["selection"]["selected_locus"] == "late"
    assert defense["intact"]["preparation"]["consensus_target"]["target_id"] == 102
    # Parent shuffle changes nominal locus, but immutable event identity still
    # resolves to the original event's historical target.
    assert exposure["historical-parent-shuffle"]["selection"]["selected_locus"] == "late"
    assert exposure["historical-parent-shuffle"]["preparation"]["consensus_target"]["target_id"] == 101
    assert defense["historical-parent-shuffle"]["selection"]["selected_locus"] == "early"
    assert defense["historical-parent-shuffle"]["preparation"]["consensus_target"]["target_id"] == 102
    assert exposure["early-locus-eligibility-cut"]["commit"]["committed"] is False
    assert defense["late-locus-eligibility-cut"]["commit"]["committed"] is False
    assert exposure["zero-content-no-recall"]["commit"]["ledger_changed"] is False
    assert defense["zero-content-no-recall"]["commit"]["ledger_changed"] is False
    assert exposure["plasticity-disabled"]["preparation"]["prepared"] is True
    assert exposure["plasticity-disabled"]["commit"]["ledger_changed"] is False
    assert defense["plasticity-disabled"]["preparation"]["prepared"] is True
    assert defense["plasticity-disabled"]["commit"]["ledger_changed"] is False
    assert report["behavioral_rewrite_executed"] is False


def test_sg11c_audit_reuses_existing_write_safety_and_denies_behavior_claim() -> None:
    audit = audit_payload()
    assert audit["selected_event_target_consensus_required"] is True
    assert audit["reuses_existing_update_safety"] is True
    assert audit["reuses_existing_shadow_transaction"] is True
    assert audit["reuses_existing_guarded_live_write"] is True
    assert audit["plasticity_disabled_no_ledger_touch"] is True
    assert audit["objective_consequence_is_scalar_reward"] is False
    assert audit["consequence_controls_update_sign"] is False
    assert audit["behavioral_rewrite_authorized"] is False


def test_sg11c_decision_identity_is_canonical() -> None:
    import hashlib, json
    for name in (
        "subject_vm_thought_event_sg11c_selected_credit_guarded_live_write_v1.json",
        "subject_vm_thought_event_causal_attribution_behavioral_rewrite_design_v1.json",
    ):
        path = ROOT / "protocols/decisions" / name
        payload = json.loads(path.read_text(encoding="utf-8"))
        recorded = payload.pop("decision_sha256")
        encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
        assert hashlib.sha256(encoded).hexdigest() == recorded


def test_exact_event_bridge_prepares_and_commits_without_sg11b_panel_selection() -> None:
    from se.subject_vm.attribution_live_write import (
        SubjectVMExactHistoricalWriteRequest,
        commit_exact_historical_write,
        prepare_exact_historical_write,
    )
    runtime = _runtime()
    assert runtime.storage is not None and runtime.live_write_ledger is not None
    target = _targets(runtime, (1001,))[1001]
    request = SubjectVMExactHistoricalWriteRequest(event_id=1001, selected_locus="causal-thought-event")
    before = np.float32(runtime.storage.node_bias[0, 0])
    prep = prepare_exact_historical_write(
        runtime.storage,
        request=request,
        target=target,
        update_cfg=runtime.cfg.update_safety,
        transaction_cfg=runtime.cfg.transaction,
    )
    assert prep.prepared and prep.representative_event_id == 1001
    assert prep.selected_event_ids == (1001,)
    assert prep.consensus_target == target
    result = commit_exact_historical_write(
        runtime.storage,
        request=request,
        preparation=prep,
        live_write_ledger=runtime.live_write_ledger,
        tick=100,
    )
    assert result.authorized and result.committed
    assert runtime.storage.node_bias[0, 0] != before
    assert result.live_write is not None
    slot = result.live_write.ledger_slot
    assert int(runtime.live_write_ledger.event_id[0, slot]) == 1001


def test_exact_event_bridge_fails_closed_on_event_target_mismatch_and_plasticity_cut() -> None:
    from se.subject_vm.attribution_live_write import (
        PREPARATION_REASON_TARGET_LOOKUP_FAILED,
        SubjectVMExactHistoricalWriteRequest,
        commit_exact_historical_write,
        prepare_exact_historical_write,
    )
    runtime = _runtime()
    assert runtime.storage is not None and runtime.live_write_ledger is not None
    target = _targets(runtime, (1001,))[1001]
    bad_request = SubjectVMExactHistoricalWriteRequest(event_id=1003)
    bad = prepare_exact_historical_write(
        runtime.storage,
        request=bad_request,
        target=target,
        update_cfg=runtime.cfg.update_safety,
        transaction_cfg=runtime.cfg.transaction,
    )
    assert not bad.prepared and bad.reason == PREPARATION_REASON_TARGET_LOOKUP_FAILED

    cut_request = SubjectVMExactHistoricalWriteRequest(event_id=1001, plasticity_enabled=False)
    prep = prepare_exact_historical_write(
        runtime.storage,
        request=cut_request,
        target=target,
        update_cfg=runtime.cfg.update_safety,
        transaction_cfg=runtime.cfg.transaction,
    )
    before = runtime.storage.node_bias.copy()
    ledger_before = runtime.live_write_ledger.entry_valid.copy()
    result = commit_exact_historical_write(
        runtime.storage,
        request=cut_request,
        preparation=prep,
        live_write_ledger=runtime.live_write_ledger,
        tick=100,
    )
    assert prep.prepared
    assert not result.authorized and not result.committed
    assert result.reason == COMMIT_REASON_PLASTICITY_DISABLED
    assert np.array_equal(runtime.storage.node_bias, before)
    assert np.array_equal(runtime.live_write_ledger.entry_valid, ledger_before)
