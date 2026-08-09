from __future__ import annotations

import hashlib
import inspect
import json
from pathlib import Path

from se.experiments import subject_vm_thought_event_sg11r8_disjoint_support_agreement as experiment

ROOT = Path(__file__).resolve().parents[1]


def test_r8_preregister_identity_and_holdout_derivation_are_frozen() -> None:
    path = ROOT / "protocols/decisions/subject_vm_thought_event_sg11r8_disjoint_support_agreement_preregister_v1.json"
    prereg = json.loads(path.read_text(encoding="utf-8"))
    assert prereg["schema"] == experiment.PREREG_SCHEMA
    assert prereg["baseline_main"] == experiment.BASELINE_MAIN
    assert prereg["holdout_seeds"] == list(experiment.HOLDOUT_SEEDS)
    assert prereg["support_blocks"] == [
        {"episode_start": start, "episode_stop": stop}
        for start, stop in experiment.SUPPORT_BLOCKS
    ]
    assert hashlib.sha256(path.read_bytes()).hexdigest() == experiment.PREREGISTER_SHA256


def test_r8_support_blocks_are_disjoint_and_frozen() -> None:
    assert experiment.SUPPORT_BLOCKS == ((0, 16), (16, 32), (32, 48), (48, 64))
    covered = []
    for start, stop in experiment.SUPPORT_BLOCKS:
        covered.extend(range(start, stop))
    assert covered == list(range(64))
    assert len(covered) == len(set(covered))
    audit = experiment.audit_payload()
    assert audit["new_fitted_numeric_threshold"] is False
    assert audit["all_support_scores_must_be_strictly_positive"] is True
    assert audit["minimum_independent_support_wins"] == 2
    assert audit["support_block_relation_consequence_correlations_ground_truth_audit_only"] == [
        [1.0, 0.0, 0.0, 0.0, 0.0],
        [1.0, 0.0, 0.0, 0.0, 0.0],
        [1.0, 0.0, 0.0, 0.0, 0.0],
        [1.0, 0.0, 0.0, 0.0, 0.0],
    ]


def test_r8_selection_surface_has_no_candidate_role_or_reward_input() -> None:
    signature = inspect.signature(experiment._disjoint_support_selection)
    for forbidden in ("roles", "candidate_roles", "causal_index", "reward", "value"):
        assert forbidden not in signature.parameters
    audit = experiment.audit_payload()
    assert audit["candidate_roles_used_to_fit_or_accept"] is False
    assert audit["automatic_runtime_owner_built"] is False
    assert audit["live_write_authorized"] is False


def test_r8_support_fit_requires_exact_block_outcomes() -> None:
    runtime = experiment.r5._configure_runtime()
    roots = experiment._root_bits(experiment.DEVELOPMENT_SEED)
    for episode in range(experiment.TRAINING_EPISODES):
        experiment._run_episode(runtime, episode=episode, roots=roots)
    models = experiment._fit_support_models(runtime.trace_storage, runtime.thought_event_arena)
    assert [model.training_outcomes for model in models] == [16, 16, 16, 16]
    assert all(model.training_edge_pairs == 80 for model in models)


def test_r8_frozen_result_is_negative_without_rescue() -> None:
    report = experiment.run_smoke()
    assert report["preregister_sha256"] == experiment.PREREGISTER_SHA256
    assert report["development"]["intact_top1_correct"] == 3
    assert report["development"]["causal_cut_none"] == 4
    assert [
        (item["intact_top1_correct"], item["causal_cut_none"], item["seed_gate_pass"])
        for item in report["holdouts"]
    ] == [
        (3, 3, False),
        (4, 5, False),
        (4, 5, False),
        (5, 5, True),
        (5, 4, False),
        (5, 5, True),
        (5, 5, True),
        (5, 5, True),
    ]
    assert report["checks"]["holdout_seed_pass_count"] == 4
    assert report["checks"]["canonical_holdout_invariance_pass"] is True
    assert report["checks"]["all_support_blocks_have_exactly_16_nonzero_outcomes"] is True
    assert report["checks"]["all_holdouts_pass"] is False
    assert report["authorization"]["experiment_only_disjoint_support_competition_substrate_qualified"] is False


def test_r8_decision_identity_is_canonical_and_parks_same_task_calibration() -> None:
    path = ROOT / "protocols/decisions/subject_vm_thought_event_sg11r8_disjoint_support_agreement_v1.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    recorded = payload.pop("decision_sha256")
    encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    assert hashlib.sha256(encoded).hexdigest() == recorded
    assert payload["status"] == "PARKED-AFTER-R8-DISJOINT-SUPPORT-NOT-SUFFICIENT"
    assert payload["frozen_results"]["holdout_seed_pass_count"] == "4/8"
    assert "Park further threshold/null/support calibration" in payload["next_gate"]
