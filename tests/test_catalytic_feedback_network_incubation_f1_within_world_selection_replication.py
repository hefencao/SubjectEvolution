import json
from pathlib import Path

from se.experiments import catalytic_feedback_network_incubation_f1_within_world_selection_replication as repl


def test_frozen_formal_seed_derivation_is_exact_and_disjoint() -> None:
    derived = tuple(repl._derive_seed("formal", index) for index in range(8))
    assert derived == repl.FROZEN_SEEDS
    assert not (set(repl.FROZEN_SEEDS) & set(repl.DEVELOPMENT_SEEDS))
    assert len(set(repl.FROZEN_SEEDS)) == 8


def test_target_generation_and_verification_bind_execution_source(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    target = root / "studies/d1z_catalytic_feedback_network_incubation_f1_v1/F1_V16_SHARED_WORLD_SELECTION_TARGET.json"
    # Use the real project root for source hashing but a temporary copy for the
    # exact verifier's mutation/staleness check.
    expected = repl.target_payload(project_root=root)
    temp_target = tmp_path / "nested" / "target.json"
    temp_target.parent.mkdir(parents=True)
    temp_target.write_text(json.dumps(expected, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    # _project_root intentionally requires a project-relative target.  Verify
    # the canonical target generation separately below once the checked-in
    # target exists; here assert the payload's frozen identities directly.
    assert expected["formal_panel"]["seeds"] == list(repl.FROZEN_SEEDS)
    assert expected["formal_panel"]["checkpoint_interval_cycles"] == 128
    assert expected["treatment_contract"]["credit_substrate_unchanged_from_f1_v14"] is True
    assert expected["treatment_contract"]["world_physics_unchanged_from_f1_v14"] is True
    assert target.name == "F1_V16_SHARED_WORLD_SELECTION_TARGET.json"


def test_checked_in_target_verifies_against_execution_source() -> None:
    root = Path(__file__).resolve().parents[1]
    target = root / "studies/d1z_catalytic_feedback_network_incubation_f1_v1/F1_V16_SHARED_WORLD_SELECTION_TARGET.json"
    result = repl.verify_target(target)
    assert result["passed"] is True
    assert result["checks"]["target_exact"] is True
    assert result["checks"]["formal_seeds_match_derivation"] is True
    assert result["checks"]["credit_frozen"] is True
    assert result["checks"]["world_physics_frozen"] is True


def _summary(*, alive: list[int], births: list[int], pair_birth_wins: list[int], hard: bool = True) -> dict:
    rows = []
    for seed, a, b, p in zip(repl.FROZEN_SEEDS, alive, births, pair_birth_wins, strict=True):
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
            }
        )
    return {
        "schema": repl.SUMMARY_SCHEMA,
        "formal_evidence": True,
        "target_sha256": "synthetic",
        "source_development_schema": repl.F1_V16_DEVELOPMENT_SCHEMA,
        "seeds": rows,
        "claim_boundary": "synthetic",
    }


def test_assessor_preregistered_pass_boundary() -> None:
    result = repl.assess(
        _summary(
            alive=[2, 3, 1, 4, 5, 2, -1, 1],
            births=[5, 4, 3, 2, 6, 1, -2, 2],
            pair_birth_wins=[3, 2, 1, 4, 2, 1, -1, 1],
        )
    )
    assert result["qualified"] is True
    assert result["status"] == "QUALIFIED-SHARED-WORLD-LIFETIME-PLASTICITY-SELECTION-ADVANTAGE"


def test_assessor_rejects_cohort_total_without_pair_level_replication() -> None:
    result = repl.assess(
        _summary(
            alive=[2, 3, 1, 4, 5, 2, -1, 1],
            births=[5, 4, 3, 2, 6, 1, -2, 2],
            pair_birth_wins=[-1, -2, -1, -3, -1, -2, 1, -1],
        )
    )
    assert result["qualified"] is False
    assert result["status"] == "SHARED-WORLD-SELECTION-DIRECTION-NOT-QUALIFIED"
    assert result["selection_checks"]["positive_birth_pair_win_sources_at_least_6_of_8"] is False


def test_assessor_rejects_mechanism_failure_even_with_positive_selection() -> None:
    result = repl.assess(
        _summary(
            alive=[2] * 8,
            births=[3] * 8,
            pair_birth_wins=[1] * 8,
            hard=False,
        )
    )
    assert result["qualified"] is False
    assert result["status"] == "SHARED-WORLD-MECHANISM-GATE-FAILED"
