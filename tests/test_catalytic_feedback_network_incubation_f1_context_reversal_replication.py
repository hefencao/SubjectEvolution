import json
from pathlib import Path

from se.experiments import catalytic_feedback_network_incubation_f1_context_reversal_replication as repl


def test_frozen_formal_seed_derivation_is_exact_and_disjoint() -> None:
    derived = tuple(repl._derive_seed("formal", index) for index in range(8))
    assert derived == repl.FROZEN_SEEDS
    assert not (set(repl.FROZEN_SEEDS) & set(repl.DEVELOPMENT_SEEDS))
    assert len(set(repl.FROZEN_SEEDS)) == 8


def test_target_payload_freezes_context_credit_and_formal_scale() -> None:
    root = Path(__file__).resolve().parents[1]
    expected = repl.target_payload(project_root=root)
    assert expected["formal_panel"]["seeds"] == list(repl.FROZEN_SEEDS)
    assert expected["formal_panel"]["founders"] == 512
    assert expected["formal_panel"]["cycles"] == 1024
    assert expected["formal_panel"]["checkpoint_interval_cycles"] == 128
    assert expected["context_contract"]["epoch_cycles"] == 64
    assert expected["context_contract"]["formal_high_epochs"] == 8
    assert expected["context_contract"]["formal_low_epochs"] == 8
    assert expected["context_contract"]["credit_substrate_unchanged_from_f1_v14"] is True
    assert expected["context_contract"]["per_event_world_physics_unchanged_from_f1_v14"] is True
    assert expected["context_adaptation_gate"]["minimum_positive_sources"] == 6


def _summary(
    *,
    alive: list[int],
    births: list[int],
    pair_birth_wins: list[int],
    adaptation: list[float],
    hard: bool = True,
) -> dict:
    rows = []
    for seed, a, b, p, c in zip(
        repl.FROZEN_SEEDS, alive, births, pair_birth_wins, adaptation, strict=True
    ):
        rows.append(
            {
                "seed": seed,
                "hard_gate_passed": hard,
                "selection_contrast": {
                    "intact_minus_cut_final_alive": a,
                    "intact_minus_cut_living_lineages": 0,
                    "intact_minus_cut_cumulative_births": b,
                    "intact_minus_cut_cumulative_deaths": 0,
                    "intact_minus_cut_final_alive_pair_wins": p,
                    "intact_minus_cut_birth_pair_wins": p,
                },
                "context_adaptation_audit": {
                    "intact": {"high_attached_actions": 10, "low_attached_actions": 10},
                    "write-cut": {"high_attached_actions": 10, "low_attached_actions": 10},
                    "intact_minus_cut_context_adaptation_contrast": c,
                },
            }
        )
    return {
        "schema": repl.SUMMARY_SCHEMA,
        "formal_evidence": True,
        "target_sha256": "synthetic",
        "source_development_schema": repl.F1_V17_DEVELOPMENT_SCHEMA,
        "seeds": rows,
        "claim_boundary": "synthetic",
    }


def test_assessor_requires_selection_and_context_adaptation() -> None:
    result = repl.assess(
        _summary(
            alive=[2, 3, 1, 4, 5, 2, -1, 1],
            births=[5, 4, 3, 2, 6, 1, -2, 2],
            pair_birth_wins=[3, 2, 1, 4, 2, 1, -1, 1],
            adaptation=[0.1, 0.2, 0.05, 0.08, 0.03, 0.04, -0.01, 0.02],
        )
    )
    assert result["qualified"] is True
    assert result["status"] == "QUALIFIED-CONTEXT-REVERSAL-LIFETIME-PLASTICITY-SELECTION-ADVANTAGE"


def test_assessor_rejects_population_advantage_without_context_adaptation() -> None:
    result = repl.assess(
        _summary(
            alive=[2, 3, 1, 4, 5, 2, -1, 1],
            births=[5, 4, 3, 2, 6, 1, -2, 2],
            pair_birth_wins=[3, 2, 1, 4, 2, 1, -1, 1],
            adaptation=[-0.1, -0.2, -0.05, -0.08, -0.03, -0.04, 0.01, -0.02],
        )
    )
    assert result["qualified"] is False
    assert result["context_adaptation_checks"]["positive_context_adaptation_sources_at_least_6_of_8"] is False


def test_assessor_rejects_pair_level_selection_failure_even_with_adaptation() -> None:
    result = repl.assess(
        _summary(
            alive=[2, 3, 1, 4, 5, 2, -1, 1],
            births=[5, 4, 3, 2, 6, 1, -2, 2],
            pair_birth_wins=[-1, -2, -1, -3, -1, -2, 1, -1],
            adaptation=[0.1] * 8,
        )
    )
    assert result["qualified"] is False
    assert result["selection_checks"]["positive_birth_pair_win_sources_at_least_6_of_8"] is False


def test_assessor_rejects_hard_gate_failure() -> None:
    result = repl.assess(
        _summary(
            alive=[2] * 8,
            births=[3] * 8,
            pair_birth_wins=[1] * 8,
            adaptation=[0.1] * 8,
            hard=False,
        )
    )
    assert result["qualified"] is False
    assert result["status"] == "CONTEXT-REVERSAL-MECHANISM-GATE-FAILED"


def test_checked_in_target_matches_current_sources_exactly() -> None:
    root = Path(__file__).resolve().parents[1]
    target = root / "studies/d1z_catalytic_feedback_network_incubation_f1_v1/F1_V17_CONTEXT_REVERSAL_SELECTION_TARGET.json"
    verification = repl.verify_target(target)
    assert verification["passed"] is True
    assert verification["target_sha256"] == "f850eb5b9e090cfa97bdf8c84e6871465e554217d220cc22f52e3349e3c9950b"
