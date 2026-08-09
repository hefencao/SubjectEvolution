from __future__ import annotations

from pathlib import Path

import numpy as np

from se.subject_vm.attribution_credit import (
    CREDIT_LOCUS_EARLY,
    CREDIT_LOCUS_LATE,
    CREDIT_LOCUS_NONE,
    audit_payload,
    select_historical_credit_locus,
)
from se.subject_vm.attribution_episode import SubjectVMAttributionEpisodeLedger

ROOT = Path(__file__).resolve().parents[1]


def _synthetic_panel(*, early: np.ndarray, late: np.ndarray, consequence: np.ndarray, mode: str = "intact"):
    ledger = SubjectVMAttributionEpisodeLedger(entity_capacity=1, capacity_per_subject=len(early), consequence_width=1)
    tokens = {}
    records = []
    for index in range(len(early)):
        early_id = 101 + index * 2; late_id = early_id + 1
        tokens[early_id] = np.asarray([early[index], 0.0], dtype=np.float32)
        tokens[late_id] = np.asarray([0.0, late[index]], dtype=np.float32)
        records.append(ledger.register(
            row=0, episode_id=index + 1, consequence_tick=10 + index,
            early_event_id=early_id, late_event_id=late_id,
            objective_consequence=np.asarray([consequence[index]], dtype=np.float32),
            control_mode=mode,
        ))
    return records, tokens


def test_selector_prefers_associated_locus_without_using_sign_as_value() -> None:
    consequence = np.asarray([0, 1, 0, 1, 0, 1], dtype=np.float32)
    records, tokens = _synthetic_panel(
        early=np.asarray([-1, 1, -1, 1, -1, 1], dtype=np.float32),
        late=np.ones(6, dtype=np.float32), consequence=consequence,
    )
    result = select_historical_credit_locus(records, token_lookup=tokens.__getitem__, min_score=0.5, min_margin=0.2, min_samples=4)
    assert result.selected and result.selected_locus == CREDIT_LOCUS_EARLY
    inverse_records, inverse_tokens = _synthetic_panel(
        early=np.asarray([1, -1, 1, -1, 1, -1], dtype=np.float32),
        late=np.ones(6, dtype=np.float32), consequence=consequence,
    )
    inverse = select_historical_credit_locus(inverse_records, token_lookup=inverse_tokens.__getitem__, min_score=0.5, min_margin=0.2, min_samples=4)
    assert inverse.selected and inverse.selected_locus == CREDIT_LOCUS_EARLY
    assert np.isclose(result.early_score, inverse.early_score)


def test_selector_rejects_ambiguous_tie_instead_of_positional_tiebreak() -> None:
    consequence = np.asarray([0, 1, 0, 1, 0, 1], dtype=np.float32)
    signal = np.asarray([-1, 1, -1, 1, -1, 1], dtype=np.float32)
    records, tokens = _synthetic_panel(early=signal, late=signal, consequence=consequence)
    result = select_historical_credit_locus(records, token_lookup=tokens.__getitem__, min_score=0.5, min_margin=0.2, min_samples=4)
    assert not result.selected and result.selected_locus == CREDIT_LOCUS_NONE
    assert result.reason == "ambiguous-margin"


def test_eligibility_cut_does_not_force_uncorrelated_remaining_locus() -> None:
    consequence = np.asarray([0, 1, 0, 1, 0, 1], dtype=np.float32)
    signal = np.asarray([-1, 1, -1, 1, -1, 1], dtype=np.float32)
    records, tokens = _synthetic_panel(early=signal, late=np.ones(6), consequence=consequence, mode="early-locus-eligibility-cut")
    result = select_historical_credit_locus(records, token_lookup=tokens.__getitem__, min_score=0.5, min_margin=0.2, min_samples=4)
    assert not result.selected and result.reason == "no-qualified-locus"
    assert result.early_sample_count == 0 and result.late_score == 0.0


def test_parent_shuffle_moves_content_evidence_to_opposite_nominal_locus() -> None:
    consequence = np.asarray([0, 1, 0, 1, 0, 1], dtype=np.float32)
    signal = np.asarray([-1, 1, -1, 1, -1, 1], dtype=np.float32)
    records, tokens = _synthetic_panel(early=signal, late=np.ones(6), consequence=consequence, mode="historical-parent-shuffle")
    result = select_historical_credit_locus(records, token_lookup=tokens.__getitem__, min_score=0.5, min_margin=0.2, min_samples=4)
    assert result.selected and result.selected_locus == CREDIT_LOCUS_LATE


def test_no_recall_returns_no_candidates_and_plasticity_disabled_does_not_change_selector() -> None:
    consequence = np.asarray([0, 1, 0, 1, 0, 1], dtype=np.float32)
    signal = np.asarray([-1, 1, -1, 1, -1, 1], dtype=np.float32)
    no_records, no_tokens = _synthetic_panel(early=signal, late=np.ones(6), consequence=consequence, mode="zero-content-no-recall")
    no_result = select_historical_credit_locus(no_records, token_lookup=no_tokens.__getitem__, min_score=0.5, min_margin=0.2, min_samples=4)
    assert not no_result.selected and no_result.early_sample_count == 0 and no_result.late_sample_count == 0
    p_records, p_tokens = _synthetic_panel(early=signal, late=np.ones(6), consequence=consequence, mode="plasticity-disabled")
    p_result = select_historical_credit_locus(p_records, token_lookup=p_tokens.__getitem__, min_score=0.5, min_margin=0.2, min_samples=4)
    assert p_result.selected and p_result.selected_locus == CREDIT_LOCUS_EARLY
    assert p_result.plasticity_enabled is False and p_result.live_write_authorized is False


def test_sg11b_physical_double_dissociation_smoke_contract(tmp_path: Path) -> None:
    from se.experiments.subject_vm_thought_event_sg11b_historical_credit import run_smoke
    report = run_smoke(output=tmp_path / "smoke")
    exposure = report["worlds"]["exposure-causal"]["controls"]
    defense = report["worlds"]["defense-causal"]["controls"]
    assert exposure["intact"]["selected_locus"] == CREDIT_LOCUS_EARLY
    assert exposure["early-locus-eligibility-cut"]["selected_locus"] == CREDIT_LOCUS_NONE
    assert exposure["late-locus-eligibility-cut"]["selected_locus"] == CREDIT_LOCUS_EARLY
    assert exposure["historical-parent-shuffle"]["selected_locus"] == CREDIT_LOCUS_LATE
    assert exposure["zero-content-no-recall"]["selected_locus"] == CREDIT_LOCUS_NONE
    assert exposure["plasticity-disabled"]["selected_locus"] == CREDIT_LOCUS_EARLY
    assert defense["intact"]["selected_locus"] == CREDIT_LOCUS_LATE
    assert defense["early-locus-eligibility-cut"]["selected_locus"] == CREDIT_LOCUS_LATE
    assert defense["late-locus-eligibility-cut"]["selected_locus"] == CREDIT_LOCUS_NONE
    assert defense["historical-parent-shuffle"]["selected_locus"] == CREDIT_LOCUS_EARLY
    assert defense["zero-content-no-recall"]["selected_locus"] == CREDIT_LOCUS_NONE
    assert defense["plasticity-disabled"]["selected_locus"] == CREDIT_LOCUS_LATE
    assert report["live_write_executed"] is False
    assert report["behavioral_rewrite_executed"] is False


def test_sg11b_selector_audit_denies_reward_and_live_write_semantics() -> None:
    audit = audit_payload()
    assert audit["single_episode_causal_identification"] is False
    assert audit["objective_consequence_is_scalar_reward"] is False
    assert audit["association_sign_is_value_semantics"] is False
    assert audit["positional_tie_break"] is False
    assert audit["live_write_authorized"] is False


def test_sg11b_decision_identity_is_canonical() -> None:
    import hashlib, json
    path = ROOT / "protocols/decisions/subject_vm_thought_event_sg11b_historical_credit_selector_v1.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    recorded = payload.pop("decision_sha256")
    encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    assert hashlib.sha256(encoded).hexdigest() == recorded
