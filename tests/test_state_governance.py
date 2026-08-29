from __future__ import annotations

import json
from pathlib import Path

import pytest

from se.cmd import workspace as workspace_cmd
from se.state_governance import (
    CANONICAL_FAILURE_CLASSES,
    REQUIRED_REGISTRIES,
    _evidence_artifact_errors,
    delivery_name_error,
    governance_check,
    load_state,
    validate_handoff_text,
)


ROOT = Path(__file__).resolve().parents[1]


def _json(relative: str) -> dict:
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def test_machine_state_has_exact_canonical_first_read_plane() -> None:
    manifest = _json("state/governance_manifest.json")
    assert tuple(manifest["required_machine_state"]) == REQUIRED_REGISTRIES
    assert manifest["authority_order"][:6] == [
        "state/governance_manifest.json",
        *REQUIRED_REGISTRIES,
    ]
    for relative in ("state/governance_manifest.json", *REQUIRED_REGISTRIES, "state/governance_incidents.json"):
        assert (ROOT / relative).is_file()


def test_current_sequence_matches_registry_and_preserves_frozen_prediction_progression() -> None:
    manifest = _json("state/governance_manifest.json")
    experiments = _json("state/experiment_registry.json")
    active_id = manifest["active_experiment_id"]
    assert active_id == experiments["active_experiment_id"]
    assert manifest["active_task"]["id"] == active_id
    assert manifest["next_experiment_ids"] == experiments["next_experiment_ids"]
    assert "TOPO-T0" in set(manifest["hard_blocks"])
    assert {"PRED-P1", "PRED-G0"}.isdisjoint(set(manifest["hard_blocks"]))
    by_id = {item["id"]: item for item in experiments["experiments"]}
    assert by_id[active_id]["status"] == manifest["active_task"]["status"]
    assert by_id["KNOW-CONTROL-01"]["status"] == "COMPLETE_DEVELOPMENT_SUPPORTED"
    assert by_id["KNOW-CONTROL-01"]["new_mechanism"] is False
    assert by_id["ATTR-TRACE-01"]["status"] == "COMPLETE_AUDIT_SUPPORTED"
    assert by_id["SG57-PSR-01C"]["status"] == "COMPLETE_AUDIT_SUPPORTED"
    assert by_id["GEN-CONTROL-01"]["status"] == "COMPLETE_DEVELOPMENT_SUPPORTED"
    assert by_id["PRED-P1"]["status"] == "COMPLETE_DEVELOPMENT_SUPPORTED"
    assert by_id["PRED-P1"]["new_mechanism"] is True
    assert by_id["PRED-G0"]["status"] == "COMPLETE_DEVELOPMENT_SUPPORTED"
    assert by_id["PRED-G0"]["new_mechanism"] is False


def test_learning_substrate_diagnostic_halts_fail_closed_on_partial_runtime_abort() -> None:
    manifest = _json("state/governance_manifest.json")
    experiments_doc = _json("state/experiment_registry.json")
    decisions_doc = _json("state/decision_ledger.json")
    evidence_doc = _json("state/evidence_ledger.json")
    experiments = {item["id"]: item for item in experiments_doc["experiments"]}
    decisions = {item["id"]: item for item in decisions_doc["decisions"]}
    evidence = {item["id"]: item for item in evidence_doc["evidence"]}

    active_id = "SUBJECT-NN-E6-LEARNING-SUBSTRATE-DIAGNOSTIC"
    repair_id = "SUBJECT-NN-THOUGHT-EVENT-ID-COLLISION-REPAIR"
    source_doc = "docs/迭代/v0.291_Learning_substrate诊断执行中止与ThoughtEvent_ID阻塞.md"
    active = experiments[active_id]
    repair = experiments[repair_id]

    assert manifest["active_experiment_id"] == active_id
    assert experiments_doc["active_experiment_id"] == active_id
    assert manifest["active_iteration_source"] == source_doc == active["source_doc"]
    assert manifest["active_research_line"] == active_id
    assert manifest["active_task"]["status"] == "EXECUTION_HALTED_PARTIAL_RUNTIME_ID_COLLISION_NO_ASSESSMENT"
    assert manifest["next_experiment_ids"] == [repair_id] == experiments_doc["next_experiment_ids"]
    assert active["next_experiment_ids"] == [repair_id]
    assert repair["status"] == "PLANNED_SOURCE_FIRST_ROOT_CAUSE_NOT_STARTED"
    assert repair["protocol"]["scientific_seed_rerun_forbidden"] is True
    assert repair["protocol"]["synthetic_unit_reproduction_required"] is True
    assert decisions["DEC-SUBJECT-NN-E6-LEARNING-SUBSTRATE-DIAGNOSTIC-PREREGISTRATION"]["status"] == (
        "FRESH_DIAGNOSTIC_TARGET_FROZEN_EXECUTION_HALTED_FAIL_CLOSED"
    )
    assert decisions["DEC-SUBJECT-NN-E6-LEARNING-SUBSTRATE-DIAGNOSTIC-HALTED"]["status"] == (
        "EXECUTION_HALTED_RUNTIME_ID_COLLISION_ENGINEERING_REPAIR_REQUIRED"
    )
    assert evidence["EVID-SUBJECT-NN-E6-LEARNING-SUBSTRATE-DIAGNOSTIC-PREREGISTRATION"]["status"] == (
        "TARGET_FROZEN_NOT_EXECUTED"
    )
    halted = evidence["EVID-SUBJECT-NN-E6-LEARNING-SUBSTRATE-DIAGNOSTIC-HALTED"]
    assert halted["status"] == "EXECUTION_HALTED_PARTIAL_RUNTIME_ID_COLLISION_NO_ASSESSMENT"

    frozen_v0287 = set(range(94001, 94017))
    fresh = list(range(95301, 95317))
    protocol = active["protocol"]
    execution = protocol["execution"]
    assert active["status"] == "EXECUTION_HALTED_PARTIAL_RUNTIME_ID_COLLISION_NO_ASSESSMENT"
    assert protocol["target_identity"] == "b5a4518ecd070065b457ef8b2e5cf9424076e44b8e7e0f5dcfeb2be67857604f"
    assert protocol["seeds"] == fresh
    assert not (frozen_v0287 & set(fresh))
    assert protocol["conditions"] == ["intact", "e6_binding_cut"]
    assert protocol["ticks_per_arm"] == 1024
    assert protocol["early_window_ticks"] == 64
    assert protocol["panel_gate_threshold"] is None
    assert protocol["v0287_threshold_reuse_forbidden"] is True
    assert protocol["pool_with_v0287_forbidden"] is True
    assert protocol["partial_pair_resume_forbidden"] is True
    assert protocol["assessment_requires_all_32_valid_reports"] is True
    assert execution["completed_pairs"] == list(range(95301, 95312))
    assert execution["completed_arm_reports"] == 22
    assert execution["partial_seed"] == 95312
    assert execution["partial_condition"] == "intact"
    assert execution["unstarted_seeds"] == list(range(95313, 95317))
    assert execution["arm_invocations_started"] == 23
    assert execution["partial_artifact_preserved"] is True
    assert execution["panel_assessment_run"] is False
    assert execution["artifact_manifest_written"] is False
    assert execution["panel_report_written"] is False
    assert execution["scientific_outcomes_interpreted"] is False
    assert execution["execution_closed_fail_closed"] is True
    assert halted["execution"]["partial_seed"] == 95312
    assert halted["execution"]["panel_assessment_run"] is False


def test_active_or_incomplete_issue_carries_all_five_competing_explanation_classes() -> None:
    ledger = _json("state/hypothesis_ledger.json")
    manifest = _json("state/governance_manifest.json")
    experiments = _json("state/experiment_registry.json")
    active_id = manifest["active_experiment_id"]
    active_experiment = next(item for item in experiments["experiments"] if item["id"] == active_id)
    active_hypotheses = set(active_experiment.get("discriminates_explanations", []))
    matching = [
        issue for issue in ledger["issues"]
        if active_hypotheses & {item["id"] for item in issue["competing_explanations"]}
    ]
    if not str(manifest["active_task"]["status"]).startswith("COMPLETE_"):
        assert len(matching) == 1
        classes = {item["class"] for item in matching[0]["competing_explanations"]}
        assert classes == set(CANONICAL_FAILURE_CLASSES)
    else:
        for issue in matching:
            classes = {item["class"] for item in issue["competing_explanations"]}
            assert classes == set(CANONICAL_FAILURE_CLASSES)


def test_new_mechanisms_remain_gated_while_existing_knowledge_route_is_reused() -> None:
    ledger = _json("state/hypothesis_ledger.json")
    proposals = {item["id"]: item for item in ledger["mechanism_proposals"]}
    assert proposals["MECH-KNOWLEDGE-PROPAGATION-CONTROL"]["status"] == "EXISTING_BASELINE_CONFIRMED_NO_NEW_OWNER"
    assert proposals["MECH-KNOWLEDGE-PROPAGATION-CONTROL"]["unexplained_observation_evidence_ids"]
    assert proposals["MECH-GENERALIZATION-CONTROL"]["status"] == "DEVELOPMENT_SUPPORTED_EXPERIMENT_ONLY_NO_PRODUCTION_PROMOTION"
    assert proposals["MECH-PRED-P1"]["status"] == "DEVELOPMENT_SUPPORTED_FIXED_TOPOLOGY_ONLY"
    assert proposals["MECH-PRED-P1"]["unexplained_observation_evidence_ids"]
    bind = proposals.get("MECH-BIND-G0")
    if bind is not None:
        assert bind["mechanism_kind"] == "route"
        assert bind["unexplained_observation_evidence_ids"]
        assert "TOPO" not in bind["statement"].upper()


def test_second_occurrence_incidents_have_machine_automation_assessment() -> None:
    incidents = _json("state/governance_incidents.json")["incidents"]
    expected = {
        "wrong-baseline",
        "package-naming",
        "patch-replay",
        "stale-target",
        "missing-max-workers",
        "result-in-repo",
        "formal-development-confusion",
        "handoff-purpose-loss",
    }
    assert expected.issubset({item["error_class"] for item in incidents})
    for item in incidents:
        if item["occurrences_at_least"] >= 2:
            assert item["automation"]["status"] in {"IMPLEMENTED", "EVALUATED_INFEASIBLE"}


def test_alignment_authority_and_active_decisions_are_machine_resolved() -> None:
    manifest = _json("state/governance_manifest.json")
    alignment = manifest["alignment_authority"]
    assert alignment["always_read"] == ["docs/alignment/SUBJECT_GRAPH_UNIFIED_CAPABILITY_ALIGNMENT.md"]
    line_key = manifest["active_research_line"].split("-", 1)[0]
    assert alignment["active_read"] == alignment["research_line_map"][line_key]
    for relative in [*alignment["always_read"], *alignment["active_read"]]:
        assert relative in manifest["authority_order"]
        assert (ROOT / relative).is_file()

    decisions = {item["id"]: item for item in _json("state/decision_ledger.json")["decisions"]}
    selected = set(manifest["active_decision_ids"])
    assert "DEC-NEXT-CONTROL-ORDER" not in selected
    assert "DEC-KNOW-TO-GEN-SEQUENCE" not in selected
    assert decisions["DEC-NEXT-CONTROL-ORDER"]["status"].startswith("SUPERSEDED")
    assert decisions["DEC-KNOW-TO-GEN-SEQUENCE"]["status"].startswith("SUPERSEDED")


def test_delivery_name_rejects_duplicate_style_suffix() -> None:
    assert delivery_name_error(Path("SubjectEvolution_v0193_full(1).zip")) is not None
    assert delivery_name_error(Path("SubjectEvolution_v0193_full.zip")) is None


def test_handoff_validator_requires_state_and_stage_purpose(tmp_path: Path) -> None:
    state = load_state(ROOT)
    bad = tmp_path / "bad.md"
    bad.write_text("# handoff\nSG-57\n", encoding="utf-8")
    assert validate_handoff_text(ROOT, bad, state)

    manifest = state["state/governance_manifest.json"]
    experiments = {item["id"]: item for item in state["state/experiment_registry.json"]["experiments"]}
    required = [
        "# handoff",
        "state/governance_manifest.json",
        "state/capability_registry.json",
        "state/experiment_registry.json",
        "state/hypothesis_ledger.json",
        "state/decision_ledger.json",
        "state/evidence_ledger.json",
        *manifest["handoff_required_tokens"],
        *manifest["alignment_authority"]["always_read"],
        *manifest["alignment_authority"]["active_read"],
        experiments[manifest["active_experiment_id"]]["source_doc"],
    ]
    good = tmp_path / "good.md"
    good.write_text("\n".join(required), encoding="utf-8")
    assert validate_handoff_text(ROOT, good, state) == []



def test_active_normative_authority_is_chinese_first() -> None:
    manifest = _json("state/governance_manifest.json")
    language = manifest["language_authority"]
    assert language["normative_language"] == "zh-CN"
    assert set(language["required_scopes"]) == {
        "alignment_authority.always_read",
        "alignment_authority.active_read",
        "active_experiment.source_doc",
    }
    experiments = {item["id"]: item for item in _json("state/experiment_registry.json")["experiments"]}
    active_source = experiments[manifest["active_experiment_id"]]["source_doc"]
    paths = [
        *manifest["alignment_authority"]["always_read"],
        *manifest["alignment_authority"]["active_read"],
        active_source,
    ]
    minimum = int(language["minimum_han_characters"])
    for relative in paths:
        text = (ROOT / relative).read_text(encoding="utf-8")
        han_count = sum(1 for ch in text if "\u4e00" <= ch <= "\u9fff")
        assert han_count >= minimum, (relative, han_count, minimum)


def test_governance_check_passes_on_repository_authority() -> None:
    report = governance_check(ROOT)
    assert report["status"] == "ok", report["errors"]
    assert set(report["checks"]) == {f"G{index:03d}" for index in range(1, 16)}


def test_external_evidence_artifact_is_checksum_bound_reference_not_live_dependency(
    tmp_path: Path,
) -> None:
    project = tmp_path / "project"
    project.mkdir()
    external_root = tmp_path / "external-results"
    missing_report = external_root / "historical" / "report.json"
    evidence = {
        "artifacts": [str(missing_report)],
        "result_root": str(external_root),
        "report_sha256": "a" * 64,
    }
    assert _evidence_artifact_errors(project, "EVID-EXTERNAL", evidence) == []

    no_checksum = dict(evidence)
    no_checksum.pop("report_sha256")
    assert any(
        "checksum-bound evidence metadata" in error
        for error in _evidence_artifact_errors(project, "EVID-EXTERNAL", no_checksum)
    )

    legacy_record = dict(evidence)
    legacy_record["report_sha256"] = "b" * 61
    legacy_record["external_artifact_identity_status"] = (
        "LEGACY_RECORDED_CHECKSUM_UNVERIFIABLE"
    )
    assert _evidence_artifact_errors(project, "EVID-PRED-OA0-DEVELOPMENT", legacy_record) == []
    assert any(
        "checksum-bound evidence metadata" in error
        for error in _evidence_artifact_errors(project, "EVID-NEW", legacy_record)
    )

    outside_root = dict(evidence, artifacts=[str(tmp_path / "other" / "report.json")])
    assert any(
        "outside result_root" in error
        for error in _evidence_artifact_errors(project, "EVID-EXTERNAL", outside_root)
    )


def test_repository_relative_evidence_artifact_still_must_exist(tmp_path: Path) -> None:
    project = tmp_path / "project"
    project.mkdir()
    evidence = {"artifacts": ["docs/results/frozen.md"]}
    errors = _evidence_artifact_errors(project, "EVID-LOCAL", evidence)
    assert errors == ["G006 EVID-LOCAL: missing artifact docs/results/frozen.md"]

    target = project / "docs/results/frozen.md"
    target.parent.mkdir(parents=True)
    target.write_text("frozen evidence\n", encoding="utf-8")
    assert _evidence_artifact_errors(project, "EVID-LOCAL", evidence) == []


def test_replay_summary_is_concise_and_json_remains_available(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    dry_payload = {
        "dry_run": True,
        "current_main_head": "14dd8e3123456789",
        "planned_final_head": "1e0556aabcdef012",
        "steps": [
            {
                "archive": "/tmp/SubjectEvolution_14dd8e3_to_1e0556a_exact_patch_replay_v1.zip",
                "baseline": "14dd8e3123456789",
                "promotion_head": "1e0556aabcdef012",
            }
        ],
    }
    monkeypatch.setattr(workspace_cmd, "find_project_root", lambda _: ROOT)
    monkeypatch.setattr(workspace_cmd, "replay_patch_chain", lambda *args, **kwargs: dry_payload)
    workspace_cmd.main(["patch", "replay", "--project", ".", "--dry-run"])
    assert capsys.readouterr().out == (
        "DRY-RUN OK: 14dd8e3 -> 1e0556a via 1 package(s)\n"
        "  14dd8e3 -> 1e0556a  SubjectEvolution_14dd8e3_to_1e0556a_exact_patch_replay_v1.zip\n"
    )

    actual_payload = {
        "dry_run": False,
        "initial_main_head": "14dd8e3123456789",
        "final_main_head": "1e0556aabcdef012",
        "steps": [{}],
        "passed": True,
    }
    monkeypatch.setattr(workspace_cmd, "replay_patch_chain", lambda *args, **kwargs: actual_payload)
    workspace_cmd.main(["patch", "replay", "--project", "."])
    assert capsys.readouterr().out == "OK: exact replay 14dd8e3 -> 1e0556a via 1 package(s)\n"

    workspace_cmd.main(["patch", "replay", "--project", ".", "--json"])
    parsed = json.loads(capsys.readouterr().out)
    assert parsed == actual_payload
