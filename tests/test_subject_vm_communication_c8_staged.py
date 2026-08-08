from __future__ import annotations

import copy
import json
from pathlib import Path

from se.analysis.subject_vm_communication_c8a_reachability import assess as assess_c8a
from se.analysis.subject_vm_communication_c8b_standing_variation import assess as assess_c8b
from se.analysis.subject_vm_communication_c8c_short_ecological_exposure import assess as assess_c8c
from se.analysis.subject_vm_communication_c8d_role_free_lineage_frequency import assess as assess_c8d
from se.experiments.subject_vm_communication_c8d_role_free_lineage_frequency import (
    ARMS,
    STUDY_SCHEMA,
    load_target as load_c8d_target,
    run_branch as run_c8d_branch,
)
import se.experiments.subject_vm_communication_c8d_role_free_lineage_frequency as c8d_runner
from se.experiments.subject_vm_short_paired_study import _canonical_sha256

ROOT = Path(__file__).resolve().parents[1]


def _read(path: str) -> dict:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def test_c8a_c8b_c8b2_c8c_frozen_assessments_replay_exactly() -> None:
    cases = [
        (
            assess_c8a,
            "tests/fixtures/subject_vm_communication_c8a_reachability_study_v1.json",
            "protocols/targets/subject_vm_communication_c8a_reachability_v1.json",
            "tests/fixtures/subject_vm_communication_c8a_reachability_v1.json",
            "d01c485ff01bf94af05d723dacc314e4ea8f8bc64be602173ed3251e77adb081",
        ),
        (
            assess_c8b,
            "tests/fixtures/subject_vm_communication_c8b_standing_variation_study_v1.json",
            "protocols/targets/subject_vm_communication_c8b_standing_variation_v1.json",
            "tests/fixtures/subject_vm_communication_c8b_standing_variation_v1.json",
            "0861a5242d390b14e7845cb86b91471cc07eb07f44d54f1801b84eb215ea4029",
        ),
        (
            assess_c8b,
            "tests/fixtures/subject_vm_communication_c8b2_standing_variation_study_v1.json",
            "protocols/targets/subject_vm_communication_c8b2_standing_variation_v1.json",
            "tests/fixtures/subject_vm_communication_c8b2_standing_variation_v1.json",
            "3f27883c1f30eae30ef02a819260a316a591d3503c7d43e0bd4adc10eccb6a31",
        ),
        (
            assess_c8c,
            "tests/fixtures/subject_vm_communication_c8c_short_ecological_exposure_study_v1.json",
            "protocols/targets/subject_vm_communication_c8c_short_ecological_exposure_v1.json",
            "tests/fixtures/subject_vm_communication_c8c_short_ecological_exposure_v1.json",
            "96920fd1ee480ff7c09024145159e6719dd945b54b1816d9dd98e70727a215d6",
        ),
    ]
    for assessor, study, target, fixture, expected_sha in cases:
        replayed = assessor(ROOT / study, ROOT / target)
        frozen = _read(fixture)
        assert replayed == frozen
        assert replayed["assessment_sha256"] == expected_sha


def test_c8d_target_is_disjoint_local_only_and_role_free() -> None:
    target = load_c8d_target(ROOT / "protocols/targets/subject_vm_communication_c8d_role_free_lineage_frequency_v1.json")
    assert target["seed_panel"] == [15551, 15552, 15553, 15554, 15555, 15556]
    assert target["execution"]["smoke_seed"] == 15550
    assert target["execution"]["formal_run_location"] == "user-local"
    assert target["execution"]["remote_formal_run_authorized"] is False
    assert target["arms"] == ["intact-role-free", "transport-cut-equal-sender-cost"]
    assert target["source_contract"]["sender_receiver_roles_assigned"] is False
    assert target["source_contract"]["environment_or_outcome_used_for_bootstrap"] is False
    assert target["transport_cut_contract"]["signal_action_sampling_preserved"] is True
    assert target["transport_cut_contract"]["target_projection_preserved"] is True
    assert target["transport_cut_contract"]["carrier_projection_preserved"] is True
    assert target["transport_cut_contract"]["projection_physical_cost_preserved"] is True
    assert target["transport_cut_contract"]["random_stream_modified"] is False
    assert target["lineage_response_gate"]["effect_size_floor_added"] is False
    assert target["lineage_response_gate"]["structural_axis_direction_used_for_pass_fail"] is False
    assert target["forbidden"]["claim_natural_selection_or_fitness"] is True
    prereq_seeds = set(range(15521, 15527)) | set(range(15541, 15547))
    assert set(target["seed_panel"]).isdisjoint(prereq_seeds)
    assert int(target["execution"]["smoke_seed"]) not in set(target["seed_panel"])


def _metric(tick: int, lineage_counts: dict[str, int], *, received: int, cleared: int) -> dict:
    total = sum(lineage_counts.values())
    return {
        "tick": tick,
        "alive": total,
        "alive_fraction_to_initial": total / 256.0,
        "births": 180,
        "deaths": 56,
        "births_per_initial": 180 / 256.0,
        "living_descendants": 120,
        "living_descendants_per_initial": 120 / 256.0,
        "mean_generation": 0.6,
        "founder_fraction": 0.5,
        "signal_actions": 1000,
        "received_direct_events": received,
        "transport_cut_pending_messages_cleared": cleared,
        "signal_projection_energy": 10.0,
        "target_projection_energy": 5.0,
        "lineage_counts": lineage_counts,
        "axis_alive_counts": {
            "emission_path_present": total // 2,
            "signal_action_output_present": total // 3,
            "signal_input_present": total // 4,
        },
        "axis_alive_frequencies": {
            "emission_path_present": 0.5,
            "signal_action_output_present": 1.0 / 3.0,
            "signal_input_present": 0.25,
        },
    }


def _synthetic_c8d_study(*, responsive_sources: int, target_path: Path | None = None) -> dict:
    if target_path is None:
        target_path = ROOT / "protocols/targets/subject_vm_communication_c8d_role_free_lineage_frequency_v1.json"
    target = load_c8d_target(target_path)
    sources = []
    branches = []
    for index, seed in enumerate(target["seed_panel"]):
        source_sha = f"source-{seed}"
        sources.append({"seed": seed, "source_record_sha256": source_sha})
        responsive = index < responsive_sources
        intact_counts = {"1": 128, "2": 128}
        cut_counts = {"1": 144, "2": 112} if responsive else dict(intact_counts)
        intact_points = [
            _metric(tick, dict(intact_counts), received=200 + i, cleared=0)
            for i, tick in enumerate(target["checkpoints"])
        ]
        cut_points = [
            _metric(tick, dict(cut_counts), received=0, cleared=300 + i)
            for i, tick in enumerate(target["checkpoints"])
        ]
        branches.extend(
            [
                {
                    "seed": seed,
                    "arm": ARMS[0],
                    "source_record_sha256": source_sha,
                    "checkpoint_records": intact_points,
                    "final_metrics": intact_points[-1],
                    "study_only_transport_cut": False,
                    "sender_receiver_roles_assigned": False,
                    "communication_reward_or_value_added": False,
                    "random_stream_modified": False,
                },
                {
                    "seed": seed,
                    "arm": ARMS[1],
                    "source_record_sha256": source_sha,
                    "checkpoint_records": cut_points,
                    "final_metrics": cut_points[-1],
                    "study_only_transport_cut": True,
                    "sender_receiver_roles_assigned": False,
                    "communication_reward_or_value_added": False,
                    "random_stream_modified": False,
                },
            ]
        )
    study = {
        "schema": STUDY_SCHEMA,
        "project_version": "0.193.0",
        "target_registry_sha256": target["registry_sha256"],
        "source_records": sources,
        "branch_records": branches,
        "sender_receiver_roles_assigned": False,
        "communication_reward_or_value_added": False,
        "response_conditioned_lineage_selection_used": False,
        "natural_selection_claim_authorized": False,
        "language_claim_authorized": False,
    }
    study["study_sha256"] = _canonical_sha256(study)
    return study


def test_c8d_synthetic_assessment_requires_preregistered_source_count(tmp_path: Path) -> None:
    target = ROOT / "protocols/targets/subject_vm_communication_c8d_role_free_lineage_frequency_v1.json"
    passing = _synthetic_c8d_study(responsive_sources=4)
    passing_path = tmp_path / "passing.json"
    passing_path.write_text(json.dumps(passing), encoding="utf-8")
    result = assess_c8d(passing_path, target)
    assert result["passed"] is True
    assert result["lineage_frequency_response"]["final_nonzero_source_count"] == 4
    assert result["lineage_frequency_response"]["repeated_nonzero_source_count"] == 4
    assert result["lineage_frequency_response"]["structural_axes_used_for_pass_fail"] is False
    assert result["lineage_frequency_response"]["natural_selection_claim_authorized"] is False

    failing = _synthetic_c8d_study(responsive_sources=3)
    failing_path = tmp_path / "failing.json"
    failing_path.write_text(json.dumps(failing), encoding="utf-8")
    failed = assess_c8d(failing_path, target)
    assert failed["passed"] is False
    assert failed["lineage_frequency_response"]["final_nonzero_source_count"] == 3
    assert failed["status"] == "c8d-role-free-lineage-frequency-response-not-qualified"


def test_c8d_independent_replication_target_is_new_source_same_contract() -> None:
    original_path = ROOT / "protocols/targets/subject_vm_communication_c8d_role_free_lineage_frequency_v1.json"
    replication_path = ROOT / "protocols/targets/subject_vm_communication_c8d_independent_replication_v1.json"
    original = load_c8d_target(original_path)
    replication = load_c8d_target(replication_path)
    assert replication["seed_panel"] == [16001, 16002, 16003, 16004, 16005, 16006]
    assert set(replication["seed_panel"]).isdisjoint(original["seed_panel"])
    assert replication["execution"]["smoke_seed"] == 16000
    for key in (
        "source_contract", "merge_contract", "transport_cut_contract",
        "pre_registered_structural_axes", "turnover_validity", "lineage_response_gate",
    ):
        assert replication[key] == original[key]
    assert replication["replication_contract"]["original_target_registry_sha256"] == original["registry_sha256"]
    assert replication["replication_contract"]["original_sources_for_pass_fail_forbidden"] is True
    assert replication["pre_registered_structural_axes"]["axes_descriptive_not_response_selected"] is True


def test_c8d_independent_replication_synthetic_failure_boundary(tmp_path: Path) -> None:
    target = ROOT / "protocols/targets/subject_vm_communication_c8d_independent_replication_v1.json"
    passing = _synthetic_c8d_study(responsive_sources=4, target_path=target)
    passing_path = tmp_path / "replication-passing.json"
    passing_path.write_text(json.dumps(passing), encoding="utf-8")
    assert assess_c8d(passing_path, target)["passed"] is True
    failing = _synthetic_c8d_study(responsive_sources=3, target_path=target)
    failing_path = tmp_path / "replication-failing.json"
    failing_path.write_text(json.dumps(failing), encoding="utf-8")
    assert assess_c8d(failing_path, target)["passed"] is False


def test_c8d_branch_resumes_from_registered_checkpoint_after_interrupt(
    tmp_path: Path, monkeypatch
) -> None:
    original = json.loads((ROOT / "protocols/targets/subject_vm_communication_c8d_role_free_lineage_frequency_v1.json").read_text())
    original.pop("registry_sha256")
    original["seed_panel"] = [17001]
    original["initial_population"] = 32
    original["max_entities"] = 256
    original["horizon_ticks"] = 4
    original["checkpoints"] = [2, 4]
    original["execution"] = {**original["execution"], "smoke_seed": 17000}
    original["registry_sha256"] = _canonical_sha256(original)
    target = ROOT / "protocols/targets/subject_vm_communication_c8d_role_free_lineage_frequency_v1.json"
    monkeypatch.setattr(c8d_runner, "load_target", lambda _path: original)

    interrupted_root = tmp_path / "interrupted"
    uninterrupted_root = tmp_path / "uninterrupted"
    real_save = c8d_runner._save_branch_progress
    raised = False

    def save_then_interrupt(*args, **kwargs):
        nonlocal raised
        payload = real_save(*args, **kwargs)
        if not raised:
            raised = True
            raise RuntimeError("synthetic interruption after checkpoint")
        return payload

    monkeypatch.setattr(c8d_runner, "_save_branch_progress", save_then_interrupt)
    import pytest
    with pytest.raises(RuntimeError, match="synthetic interruption"):
        run_c8d_branch(target, interrupted_root, 17001, ARMS[0])
    progress = json.loads((interrupted_root / "branches/seed_17001/intact-role-free/branch_progress.json").read_text())
    assert progress["tick"] == 2

    monkeypatch.setattr(c8d_runner, "_save_branch_progress", real_save)
    resumed = run_c8d_branch(target, interrupted_root, 17001, ARMS[0])
    uninterrupted = run_c8d_branch(target, uninterrupted_root, 17001, ARMS[0])
    assert resumed["checkpoint_records"] == uninterrupted["checkpoint_records"]
    assert resumed["final_metrics"] == uninterrupted["final_metrics"]
