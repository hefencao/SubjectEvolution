from __future__ import annotations

import json
from pathlib import Path
from zipfile import ZipFile

import pytest

from se.experiments import catalytic_feedback_network_incubation_f1_selection_replication as repl


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _target(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr(repl, "_project_root", lambda _path: PROJECT_ROOT)
    target = tmp_path / "target.json"
    repl.generate_target(target)
    return target


def _gate_record(*, intact: bool) -> dict:
    return {
        "arm": repl.ARMS[0] if intact else repl.ARMS[1],
        "requested_backend": "auto",
        "actions_observed": 8,
        "study_helper": {"staging_geometry_contact_clear": True},
        "sampled_policy_causal_eligibility_audit": {
            "schema": "observer-sampled-policy-causal-eligibility-v2",
            "decision_eligibility_schema": "sampled-categorical-causal-ancestry-score-v1",
            "commit_after_categorical_sample": True,
            "sampled_action_fact_consumer": True,
            "current_policy_reentry_consumer": False,
            "world_outcome_consumer": False,
            "feedback_consumer": False,
            "phase_or_event_identity": False,
            "reward_or_value_semantics": False,
            "eligible_causal_edges": 100,
            "marked_causal_edges": 25 if intact else 0,
            "marked_fraction_of_eligible_causal_edges": 0.25 if intact else 0.0,
        },
        "feedback_modulation_specificity_audit": {
            "interaction_direct_route_fraction_of_reception": 0.25,
            "interaction_exchangeable_coordinate_route_fraction_of_reception": 0.25,
            "interaction_slot_mismatch_fraction_given_structural_route": 0.0,
            "full_shadow_action_exact_fraction": 1.0,
            "full_shadow_modulation_exact_fraction": 1.0,
            "interaction_changed_graph_modulation_fraction_of_direct": 1.0,
            "interaction_changed_action_potential_fraction_of_direct": 1.0,
        },
        "feedback_plasticity_accounting": {"updated_edges": 12 if intact else 0},
    }


def _seed_wrapper(*, seed: int, target_sha256: str, alive: int = 2, births: int = 3, resource: float = 4.0, divergences: int = 5) -> dict:
    raw = {
        "schema": repl.F1_V14_DEVELOPMENT_SCHEMA,
        "seeds": [seed],
        "parameters": {
            "founders": repl.FROZEN_FOUNDERS,
            "cycles": repl.FROZEN_CYCLES,
            "objects_per_cycle": repl.FROZEN_OBJECTS_PER_CYCLE,
            "experience_density_multiplier": repl.FROZEN_EXPERIENCE_DENSITY,
        },
        "records": [_gate_record(intact=True), _gate_record(intact=False)],
        "paired_summary": {
            str(seed): {
                "both_arms_all_eight_actions_observed": True,
                "paired_response_shared_slots": 100,
                "paired_response_action_divergences": divergences,
                "paired_response_action_divergence_fraction": divergences / 100.0,
                "intact_minus_cut_final_alive": alive,
                "intact_minus_cut_births": births,
                "intact_minus_cut_original_responder_resource_gain": resource,
                "intact_lifetime_updates": 50,
                "intact_l1_delta": 1.25,
            }
        },
    }
    return {
        "schema": repl.SEED_RESULT_SCHEMA,
        "formal_evidence": True,
        "target_sha256": target_sha256,
        "source_development_schema": repl.F1_V14_DEVELOPMENT_SCHEMA,
        "seed": seed,
        "result": raw,
    }


def _write_panel(output_root: Path, *, target_sha256: str, alive_values: list[int] | None = None) -> None:
    alive_values = alive_values or [2] * 8
    for seed, alive in zip(repl.FROZEN_SEEDS, alive_values, strict=True):
        path = repl._seed_result_path(output_root, seed)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(_seed_wrapper(seed=seed, target_sha256=target_sha256, alive=alive), indent=2) + "\n",
            encoding="utf-8",
        )


def test_target_freezes_disjoint_independent_panel_and_source_identity(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    target = _target(tmp_path, monkeypatch)
    payload = json.loads(target.read_text(encoding="utf-8"))
    verify = repl.verify_target(target)
    assert verify["passed"] is True
    assert payload["formal_panel"]["seeds"] == list(range(6201, 6209))
    assert set(payload["formal_panel"]["seeds"]).isdisjoint(payload["screen_evidence"]["seeds"])
    assert payload["formal_panel"]["seed_derivation"] == "screen-seed-plus-1000-v1"
    assert payload["formal_panel"]["extension_after_results"] is False
    assert payload["source_f1_sha256"] == repl._sha256(PROJECT_ROOT / "src/se/experiments/catalytic_feedback_network_incubation_f1.py")


def test_seed_validation_rejects_stale_target_identity(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    target = _target(tmp_path, monkeypatch)
    target_sha = repl._sha256(target)
    payload = _seed_wrapper(seed=6201, target_sha256="stale-target")
    valid, errors = repl._validate_seed_result(payload, seed=6201, target_sha256=target_sha)
    assert valid is False
    assert "target_sha256" in errors


def test_assessor_qualifies_only_preregistered_selection_direction() -> None:
    rows = []
    for seed in repl.FROZEN_SEEDS:
        rows.append({
            "seed": seed,
            "hard_gate_passed": True,
            "paired": {
                "shared_slots": 100,
                "action_divergences": 5,
                "action_divergence_fraction": 0.05,
                "intact_minus_cut_final_alive": 2,
                "intact_minus_cut_births": 3,
                "intact_minus_cut_original_responder_resource_gain": 4.0,
                "intact_lifetime_updates": 50,
                "intact_l1_delta": 1.0,
            },
        })
    result = repl.assess({"schema": repl.SUMMARY_SCHEMA, "seeds": rows, "claim_boundary": "test"})
    assert result["status"] == "QUALIFIED-REPLICATED-F1-LIFETIME-PLASTICITY-SELECTION-ADVANTAGE"
    assert result["qualified"] is True
    assert result["aggregate"]["positive_alive_sources"] == 8

    # Exactly five positive alive sources fails the frozen >=6/8 gate even when mediation is present.
    for index, row in enumerate(rows):
        row["paired"]["intact_minus_cut_final_alive"] = 1 if index < 5 else -1
    failed = repl.assess({"schema": repl.SUMMARY_SCHEMA, "seeds": rows, "claim_boundary": "test"})
    assert failed["status"] == "MEDIATION-REPLICATED-SELECTION-DIRECTION-NOT-QUALIFIED"
    assert failed["qualified"] is False
    assert failed["selection_checks"]["positive_alive_sources_at_least_6_of_8"] is False


def test_assessor_separates_mechanism_failure_from_mediation_failure() -> None:
    rows = []
    for seed in repl.FROZEN_SEEDS:
        rows.append({
            "seed": seed,
            "hard_gate_passed": True,
            "paired": {
                "shared_slots": 100,
                "action_divergences": 5,
                "action_divergence_fraction": 0.05,
                "intact_minus_cut_final_alive": 2,
                "intact_minus_cut_births": 3,
                "intact_minus_cut_original_responder_resource_gain": 4.0,
                "intact_lifetime_updates": 50,
                "intact_l1_delta": 1.0,
            },
        })
    rows[0]["hard_gate_passed"] = False
    mechanism = repl.assess({"schema": repl.SUMMARY_SCHEMA, "seeds": rows, "claim_boundary": "test"})
    assert mechanism["status"] == "MECHANISM-GATE-FAILED"

    rows[0]["hard_gate_passed"] = True
    rows[0]["paired"]["action_divergences"] = 0
    mediation = repl.assess({"schema": repl.SUMMARY_SCHEMA, "seeds": rows, "claim_boundary": "test"})
    assert mediation["status"] == "MEDIATION-NOT-REPLICATED"


def test_status_assemble_and_lightweight_pack_are_resumable_and_omit_raw_shards(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    target = _target(tmp_path, monkeypatch)
    target_sha = repl._sha256(target)
    output_root = tmp_path / "run"
    _write_panel(output_root, target_sha256=target_sha)

    status = repl.status(target=target, output_root=output_root)
    assert status["ready_to_assemble"] is True
    assert status["complete_seed_count"] == 8

    summary_path = output_root / "replication_summary.json"
    assessment_path = output_root / "assessment.json"
    summary = repl.assemble(target=target, output_root=output_root, output=summary_path)
    assert len(summary["seeds"]) == 8
    assert all(row["hard_gate_passed"] for row in summary["seeds"])
    assessment = repl.assess_file(summary_path=summary_path, output=assessment_path)
    assert assessment["qualified"] is True

    pack = tmp_path / "final.zip"
    manifest = repl.pack_final(
        target=target,
        output_root=output_root,
        summary=summary_path,
        assessment=assessment_path,
        output=pack,
    )
    assert manifest["raw_seed_files_omitted_from_lightweight_pack"] is True
    with ZipFile(pack) as zf:
        assert set(zf.namelist()) == {
            "target.json",
            "status.json",
            "replication_summary.json",
            "assessment.json",
            "PACK_MANIFEST.json",
        }
        assert not any(name.startswith("seeds/") for name in zf.namelist())
