from __future__ import annotations

import json
import zipfile
from pathlib import Path

from se.analysis.subject_vm_communication_c8e_role_free_capacity_selection import assess
from se.experiments.subject_vm_communication_c8d_role_free_lineage_frequency import ARMS, STUDY_SCHEMA, load_target, pack_final
from se.experiments.subject_vm_short_paired_study import _canonical_sha256

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "protocols/targets/subject_vm_communication_c8e_role_free_capacity_selection_v1.json"


def _metric(tick: int, counts: dict[str, int], *, received: int, cleared: int) -> dict:
    total = sum(counts.values())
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
        "lineage_counts": counts,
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


def _source(seed: int) -> dict:
    mapping = {
        "1": {"emission_path_present": False, "signal_action_output_present": False, "signal_input_present": False},
        "2": {"emission_path_present": True, "signal_action_output_present": False, "signal_input_present": False},
        "3": {"emission_path_present": True, "signal_action_output_present": True, "signal_input_present": False},
        "4": {"emission_path_present": True, "signal_action_output_present": True, "signal_input_present": True},
    }
    return {
        "seed": seed,
        "source_record_sha256": f"source-{seed}",
        "source_profile": {"founder_lineage_to_structure": mapping, "founder_count": 256},
    }


def _study(positive_sources: int) -> dict:
    target = load_target(TARGET)
    sources = []
    branches = []
    cut_counts = {"1": 64, "2": 64, "3": 64, "4": 64}
    positive_counts = {"1": 48, "2": 56, "3": 72, "4": 80}
    for index, seed in enumerate(target["seed_panel"]):
        source = _source(seed)
        sources.append(source)
        intact_counts = positive_counts if index < positive_sources else cut_counts
        intact_points = [_metric(tick, dict(intact_counts), received=200 + i, cleared=0) for i, tick in enumerate(target["checkpoints"])]
        cut_points = [_metric(tick, dict(cut_counts), received=0, cleared=300 + i) for i, tick in enumerate(target["checkpoints"])]
        branches.extend([
            {
                "seed": seed, "arm": ARMS[0], "source_record_sha256": source["source_record_sha256"],
                "checkpoint_records": intact_points, "final_metrics": intact_points[-1],
                "study_only_transport_cut": False, "sender_receiver_roles_assigned": False,
                "communication_reward_or_value_added": False, "random_stream_modified": False,
            },
            {
                "seed": seed, "arm": ARMS[1], "source_record_sha256": source["source_record_sha256"],
                "checkpoint_records": cut_points, "final_metrics": cut_points[-1],
                "study_only_transport_cut": True, "sender_receiver_roles_assigned": False,
                "communication_reward_or_value_added": False, "random_stream_modified": False,
            },
        ])
    result = {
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
    result["study_sha256"] = _canonical_sha256(result)
    return result


def test_c8e_target_uses_all_axes_equal_weight_and_new_sources() -> None:
    target = load_target(TARGET)
    assert target["seed_panel"] == list(range(16021, 16029))
    assert set(target["seed_panel"]).isdisjoint(range(15551, 15557))
    assert set(target["seed_panel"]).isdisjoint(range(16001, 16007))
    score = target["selection_contract"]["communication_capacity_score"]
    assert score["axes"] == ["emission_path_present", "signal_action_output_present", "signal_input_present"]
    assert score["weights"] == [1, 1, 1]
    assert score["response_selected_axis_or_weight"] is False
    assert target["selection_gate"]["minimum_sources_with_positive_final_capacity_shift"] == 7
    assert target["selection_gate"]["numeric_effect_size_floor_added"] is False


def test_c8e_synthetic_directional_gate_requires_seven_of_eight(tmp_path: Path) -> None:
    passing = _study(7)
    passing_path = tmp_path / "passing.json"
    passing_path.write_text(json.dumps(passing), encoding="utf-8")
    result = assess(passing_path, TARGET)
    assert result["passed"] is True
    assert result["directional_capacity_selection"]["final_positive_source_count"] == 7
    assert result["directional_capacity_selection"]["repeated_positive_source_count"] == 7
    assert result["directional_capacity_selection"]["bounded_natural_selection_claim_authorized"] is True
    assert result["directional_capacity_selection"]["general_fitness_claim_authorized"] is False

    failing = _study(6)
    failing_path = tmp_path / "failing.json"
    failing_path.write_text(json.dumps(failing), encoding="utf-8")
    failed = assess(failing_path, TARGET)
    assert failed["passed"] is False
    assert failed["directional_capacity_selection"]["final_positive_source_count"] == 6
    assert failed["status"] == "c8e-role-free-communication-capacity-selection-not-qualified"


def test_c8e_pack_final_uses_distinct_manifest_schema(tmp_path: Path) -> None:
    target = load_target(TARGET)
    root = tmp_path / "result"
    root.mkdir()
    (root / "status.json").write_text(json.dumps({"ready_to_assemble": True}), encoding="utf-8")
    (root / "study_report.json").write_text(json.dumps({"target_registry_sha256": target["registry_sha256"], "study_sha256": "study"}), encoding="utf-8")
    (root / "assessment.json").write_text(json.dumps({"target_registry_sha256": target["registry_sha256"], "assessment_sha256": "assessment", "passed": True}), encoding="utf-8")
    (root / "summary.md").write_text("ok\n", encoding="utf-8")
    out = tmp_path / "bundle.zip"
    pack_final(TARGET, root, out)
    with zipfile.ZipFile(out) as z:
        manifest = json.loads(z.read("RESULT_BUNDLE_MANIFEST.json"))
    assert manifest["schema"] == "se-subject-vm-communication-c8e-final-bundle-v1"


def test_c8e_epoch_freezes_formal_negative_without_broadening_claim() -> None:
    epoch = json.loads((ROOT / "protocols" / "epochs" / "subject_graph_vm_v1.json").read_text(encoding="utf-8"))
    decision = json.loads((ROOT / "protocols" / "decisions" / "subject_vm_communication_c8e_role_free_capacity_selection_v1.json").read_text(encoding="utf-8"))
    assert epoch["status"] == "communication-c8e-directional-capacity-selection-not-qualified"
    assert epoch["current_stage"] == epoch["status"]
    contract = epoch["subject_vm_communication_c8_contract"]
    assert contract["c8e_formal_result_available"] is True
    assert contract["c8e_decision"] == "protocols/decisions/subject_vm_communication_c8e_role_free_capacity_selection_v1.json"
    assert contract["c8e_decision_sha256"] == decision["decision_sha256"]
    assert contract["c8e_study_sha256"] == decision["study_sha256"]
    assert contract["c8e_assessment_sha256"] == decision["assessment_sha256"]
    assert contract["c8e_final_positive_source_count"] == 4
    assert contract["c8e_repeated_positive_source_count"] == 4
    assert contract["c8e_directional_capacity_selection_qualified"] is False
    assert contract["c8e_clean_negative_result"] is True
    assert contract["c8e_response_conditioned_redesign_allowed"] is False
    assert contract["c8e_selection_chain_continues"] is False
    assert contract["c8e_bounded_natural_selection_claim_authorized"] is False
    assert contract["natural_selection_claim_authorized"] is False
    assert contract["fitness_claim_authorized"] is False
