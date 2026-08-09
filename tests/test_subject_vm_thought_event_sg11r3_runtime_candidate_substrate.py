from __future__ import annotations

import hashlib
import inspect
import json
from pathlib import Path

import numpy as np
import pytest

from se.experiments import subject_vm_thought_event_sg11r3_runtime_candidate_substrate as experiment
from se.subject_vm.attribution_candidates import (
    HISTORICAL_ATTRIBUTION_CANDIDATE_SCHEMA,
    snapshot_runtime_historical_attribution_candidates,
)

ROOT = Path(__file__).resolve().parents[1]


def test_runtime_state_candidate_substrate_returns_full_real_chain_without_roles() -> None:
    runtime, _ = experiment._build_history(arm="intact-chain")
    batch = snapshot_runtime_historical_attribution_candidates(runtime.thought_event_arena, 0, tick=7, max_delay_ticks=7)
    assert batch.schema == HISTORICAL_ATTRIBUTION_CANDIDATE_SCHEMA
    assert batch.candidate_count == 7
    assert batch.event_ticks.tolist() == list(range(7))
    assert batch.delay_ticks.tolist() == list(range(7, 0, -1))
    assert np.all(np.linalg.norm(batch.tokens, axis=1) > 0.0)
    assert batch.parent_count.tolist() == [0, 1, 1, 1, 1, 1, 1]
    assert np.array_equal(batch.parent_event_ids[1:, 0], batch.event_ids[:-1])
    assert np.all(batch.parent_weights[1:, 0] == 1.0)
    assert batch.event_ids.flags.writeable is False
    assert batch.tokens.flags.writeable is False
    with pytest.raises(ValueError):
        batch.tokens[0, 0] = 0.0


def test_candidate_snapshot_is_ring_slot_invariant_and_bounded() -> None:
    a, _ = experiment._build_history(arm="intact-chain", initial_ring_cursor=0)
    b, _ = experiment._build_history(arm="intact-chain", initial_ring_cursor=5)
    left = snapshot_runtime_historical_attribution_candidates(a.thought_event_arena, 0, tick=7, max_delay_ticks=7)
    right = snapshot_runtime_historical_attribution_candidates(b.thought_event_arena, 0, tick=7, max_delay_ticks=7)
    for name in ("event_ids", "event_ticks", "tokens", "parent_count", "parent_event_ids", "parent_weights"):
        assert np.array_equal(getattr(left, name), getattr(right, name))
    recent = snapshot_runtime_historical_attribution_candidates(a.thought_event_arena, 0, tick=7, min_delay_ticks=2, max_delay_ticks=4)
    assert recent.event_ticks.tolist() == [3, 4, 5]
    with pytest.raises(ValueError):
        snapshot_runtime_historical_attribution_candidates(a.thought_event_arena, 0, tick=7, min_delay_ticks=0)
    with pytest.raises(ValueError):
        snapshot_runtime_historical_attribution_candidates(a.thought_event_arena, 0, tick=7, min_delay_ticks=4, max_delay_ticks=3)


def test_real_content_control_and_corrected_midchain_cut_are_not_overclaimed() -> None:
    report = experiment.run_smoke()
    checks = report["checks"]
    assert checks["intact_candidate_count"] == 7
    assert checks["intact_nonempty_token_count"] == 7
    assert checks["intact_parent_linked_candidate_count"] == 6
    assert checks["storage_ring_permutation_invariant"] is True
    assert checks["zero_content_descendants_are_empty"] is True
    assert checks["corrected_cut_chain_parent_counts"] == [0, 1, 1, 1, 0, 1, 1]
    assert checks["corrected_cut_is_single_missing_parent_link"] is True
    auth = report["authorization"]
    assert auth["runtime_state_candidate_substrate"] is True
    assert auth["historical_credit_selection"] is False
    assert auth["realistic_distractor_attribution"] is False
    assert auth["ordinary_runtime_behavioral_learning"] is False


def test_r3_experiment_does_not_supply_candidate_ids_roles_or_call_sg11b_selector() -> None:
    source = inspect.getsource(experiment)
    assert "select_historical_credit_locus" not in source
    assert "select_multilocus_historical_credit" not in source
    audit = experiment.audit_payload()
    assert audit["experiment_supplied_candidate_membership"] is False
    assert audit["experiment_supplied_candidate_roles"] is False
    assert audit["credit_scoring_owner_built"] is False
    assert audit["true_noncausal_similar_distractors_present"] is False
    assert audit["attribution_breadth_claim_authorized"] is False


def test_r3_decision_identity_is_canonical() -> None:
    path = ROOT / "protocols/decisions/subject_vm_thought_event_sg11r3_runtime_candidate_substrate_v1.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    recorded = payload.pop("decision_sha256")
    encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    assert hashlib.sha256(encoded).hexdigest() == recorded
