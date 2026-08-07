from __future__ import annotations

import json
from pathlib import Path
import shutil
from typing import Any

from se.analysis.subject_vm_thought_chain_long_horizon_effectiveness import assess
from se.analysis.subject_vm_thought_chain_support_scale_adequacy import (
    assess as assess_support_scale,
)
from se.analysis.subject_vm_thought_chain_independent_replication import (
    assess as assess_independent_replication,
)
from se.experiments.subject_vm_short_paired_study import _canonical_sha256
from se.experiments.subject_vm_thought_chain_long_horizon_effectiveness import (
    BRANCH_SCHEMA,
    STUDY_SCHEMA,
    expected_shards,
    load_registry,
    prepare_source,
    verify_registry_inputs,
    write_plan,
)

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "protocols/targets/subject_vm_thought_chain_long_horizon_effectiveness_v2.json"
SCALE_REGISTRY = ROOT / "protocols/targets/subject_vm_thought_chain_support_scale_256_v1.json"
REPLICATION_REGISTRY = ROOT / "protocols/targets/subject_vm_thought_chain_independent_replication_256_v1.json"
SCALE_FIXTURE = ROOT / "tests/fixtures/subject_vm_thought_chain_support_scale_256_v1.json"
P4C_FIXTURE = ROOT / "tests/fixtures/subject_vm_thought_chain_ecological_causal_validity_pilot_v1.json"
FORMAL_128_FIXTURE = ROOT / "tests/fixtures/subject_vm_thought_chain_long_horizon_effectiveness_v2.json"


def _healthy_metrics(relative_tick: int, *, damage: float = 0.0) -> dict[str, Any]:
    return {
        "tick": relative_tick + 1,
        "relative_tick": relative_tick,
        "alive": 128,
        "alive_fraction_to_initial": 1.0,
        "births_total": 160,
        "deaths_total": 160,
        "cumulative_births_per_initial": 1.25,
        "living_descendants_per_initial": 0.75,
        "mean_generation": 1.1,
        "max_generation": 3,
        "founder_alive_fraction": 0.25,
        "descendant_alive_fraction": 0.75,
        "energy_mean": 0.8,
        "energy_min": 0.1,
        "structure_cost_counts": {},
        "integrity_sum": 120.0,
        "integrity_mean": 0.9375,
        "integrity_min": 0.2,
        "energy_sum": 102.4,
        "harvested_resources": [20.0, 21.0, 22.0, 23.0],
        "requested_harvest_resources": [25.0, 26.0, 27.0, 28.0],
        "task_completed_total": 448,
        "task_correct_total": 400,
        "task_correct_fraction": 400 / 448,
        "task_integrity_damage_total": damage,
        "task_thought_cost_units_total": 1000,
        "task_thought_energy_total": 0.0078125,
    }


def _cost_for(arm: str, hidden: int) -> int:
    if arm == "no-thought-no-cost":
        return 0
    base = 100 + hidden
    if arm == "cut-chain":
        return base // 2
    return base


def _correct_for(condition: str, arm: str, slot: int) -> bool:
    if condition == "reactive-current-visible":
        return True
    if arm == "intact-chain":
        return True
    if arm == "shuffled-chain-equal-cost":
        return slot < 4
    return slot < 3


def _branch(registry: dict[str, Any], seed: int, condition: str, arm: str) -> dict[str, Any]:
    panel = registry["formal_panel"]
    episodes = []
    total_damage = 0.0
    for task_index, (tick, hidden) in enumerate(zip(panel["task_ticks"], panel["hidden_ticks"], strict=True)):
        outcomes = []
        cost = _cost_for(arm, int(hidden))
        for slot in range(16):
            correct = _correct_for(condition, arm, slot)
            damage = 0.0 if correct else 0.75
            total_damage += damage
            outcomes.append(
                {
                    "slot": slot,
                    "row": slot,
                    "entity_id": seed * 10_000 + slot,
                    "lineage_id": seed * 100 + slot,
                    "generation": 1,
                    "choice": 1 if correct else -1,
                    "correct": correct,
                    "integrity_damage": damage,
                    "thought_cost_units": cost,
                    "thought_energy_debit": cost * 0.0000078125,
                    "integrity_before": 1.0,
                    "integrity_after": 1.0 - damage,
                    "energy_before": 1.0,
                    "energy_after": 1.0 - cost * 0.0000078125,
                    "resource_exposure": [1.0, 1.0, 1.0, 1.0],
                    "hazard_exposure": damage,
                }
            )
        episodes.append(
            {
                "task_index": task_index,
                "relative_tick": int(tick),
                "hidden_ticks": int(hidden),
                "condition": condition,
                "arm": arm,
                "task_seed": seed * 100 + task_index + 1,
                "available_reservoir_slots": list(range(16)),
                "completed_reservoir_slots": list(range(16)),
                "completed_count": 16,
                "correct_count": sum(int(item["correct"]) for item in outcomes),
                "thought_cost_units_per_subject": cost,
                "thought_energy_per_subject": cost * 0.0000078125,
                "outcomes": outcomes,
                "task_accounting_sha256": "synthetic",
                "ordinary_policy_memory_zero": True,
                "node_state_cleared_before_every_activation": True,
            }
        )
    checkpoint_records = [_healthy_metrics(int(tick), damage=total_damage) for tick in panel["checkpoint_ticks"]]
    final = _healthy_metrics(1920, damage=total_damage)
    payload = {
        "schema": BRANCH_SCHEMA,
        "project_version": "0.193.0",
        "registry_sha256": registry["registry_sha256"],
        "source_record_sha256": f"source-{seed}",
        "seed": seed,
        "condition": condition,
        "arm": arm,
        "source_tick": 1,
        "relative_horizon_ticks": 1920,
        "checkpoint_records": checkpoint_records,
        "episodes": episodes,
        "final_metrics": final,
        "state_sha256": f"state-{seed}-{condition}-{arm}",
        "action_counts": [0] * 8,
        "communication_enabled": False,
        "secondary_two_cue_environment_enabled": False,
        "task_resource_bundle_injected": False,
        "single_resource_feedback_used": False,
        "entity_or_lineage_feedback_used": False,
    }
    payload["branch_record_sha256"] = _canonical_sha256(payload)
    return payload


def _study(registry: dict[str, Any]) -> dict[str, Any]:
    branches = [
        _branch(registry, key.seed, key.condition, key.arm)
        for key in expected_shards(registry)
    ]
    payload = {
        "schema": STUDY_SCHEMA,
        "project_version": "0.193.0",
        "registry": REGISTRY.name,
        "registry_file_sha256": "synthetic",
        "registry_sha256": registry["registry_sha256"],
        "authorization_source": registry["authorization_source"],
        "source_records": [
            {
                "seed": seed,
                "initial_alive": int(registry["shared_source_contract"].get("initial_population", 128)),
                "reservoirs": [
                    {
                        "slot": slot,
                        "lineage_ids": list(
                            range(
                                slot * int(registry["shared_source_contract"]["lineages_per_reservoir"]) + 1,
                                (slot + 1) * int(registry["shared_source_contract"]["lineages_per_reservoir"]) + 1,
                            )
                        ),
                    }
                    for slot in range(int(registry["shared_source_contract"]["reservoir_count"]))
                ],
            }
            for seed in registry["source_panel"]
        ],
        "branches": branches,
        "source_count": 6,
        "branch_count": 60,
        "sharded_execution": True,
        "all_shards_canonical": True,
        "communication_enabled": False,
        "secondary_two_cue_environment_enabled": False,
        "no_scalar_composite_score": True,
    }
    payload["study_sha256"] = _canonical_sha256(payload)
    return payload


def test_registry_and_p4c_authorization_are_canonical() -> None:
    registry = load_registry(REGISTRY)
    p4c = json.loads(P4C_FIXTURE.read_text(encoding="utf-8"))
    recorded = p4c["assessment_sha256"]
    unsigned = dict(p4c)
    unsigned.pop("assessment_sha256")
    assert recorded == _canonical_sha256(unsigned)
    assert p4c["passed"] is True
    assert p4c["formal_1920_tick_candidate_authorized"] is True
    assert registry["authorization_source"]["p4c_assessment_sha256"] == recorded


def test_formal_plan_contains_exactly_sixty_shards(tmp_path: Path) -> None:
    registry = load_registry(REGISTRY)
    assert len(expected_shards(registry)) == 60
    plan = write_plan(REGISTRY, tmp_path / "analysis", tmp_path / "plan.json")
    assert len(plan["prepare_commands"]) == 6
    assert len(plan["shards"]) == 60
    assert len({item["slug"] for item in plan["shards"]}) == 60
    assert all("--resume" in item["command"] for item in plan["shards"])


def test_prepare_source_freezes_sixteen_disjoint_eight_lineage_reservoirs(tmp_path: Path) -> None:
    record = prepare_source(REGISTRY, tmp_path / "analysis", 14201)
    assert record["initial_alive"] >= 1
    assert len(record["reservoirs"]) == 16
    assert all(len(item["lineage_ids"]) == 8 for item in record["reservoirs"])
    flattened = [value for item in record["reservoirs"] for value in item["lineage_ids"]]
    assert len(flattened) == 128
    assert len(set(flattened)) == 128
    assert record["reservoir_assignment_result_independent"] is True
    assert record["resource_or_lineage_feedback_used"] is False


def test_synthetic_sixty_shard_panel_passes_all_formal_gates(tmp_path: Path) -> None:
    registry = load_registry(REGISTRY)
    study = _study(registry)
    path = tmp_path / "study.json"
    path.write_text(json.dumps(study), encoding="utf-8")
    result = assess(path, REGISTRY)
    assert result["passed"] is True
    assert result["status"] == "qualified-1920-tick-ordered-thought-chain-ecological-effectiveness"
    assert result["paired_support_contract"]["minimum_common_support_observed"] == 16
    assert result["mechanism_contract"]["all_four_blocks_passed"] is True
    assert result["causal_validity_contract"]["reactive_ready_count"] == 30
    assert result["causal_validity_contract"]["delayed_ready_count"] == 30
    assert result["registered_ecological_consequence"]["passed"] is True
    assert result["ecological_outcomes"]["scalar_composite_score_used"] is False


def test_common_support_below_eight_rejects_formal_panel(tmp_path: Path) -> None:
    registry = load_registry(REGISTRY)
    study = _study(registry)
    target = next(
        branch
        for branch in study["branches"]
        if branch["seed"] == 14201
        and branch["condition"] == "delayed-single-cue"
        and branch["arm"] == "no-thought-no-cost"
    )
    for episode in target["episodes"]:
        episode["completed_reservoir_slots"] = list(range(7))
        episode["outcomes"] = episode["outcomes"][:7]
        episode["completed_count"] = 7
        episode["correct_count"] = sum(int(item["correct"]) for item in episode["outcomes"])
    target.pop("branch_record_sha256")
    target["branch_record_sha256"] = _canonical_sha256(target)
    study.pop("study_sha256")
    study["study_sha256"] = _canonical_sha256(study)
    path = tmp_path / "study.json"
    path.write_text(json.dumps(study), encoding="utf-8")
    result = assess(path, REGISTRY)
    assert result["passed"] is False
    assert result["paired_support_contract"]["minimum_common_support_observed"] == 7
    assert result["paired_support_contract"]["every_episode_common_support_passed"] is False


def test_local_execution_decision_and_epoch_do_not_claim_a_formal_result() -> None:
    decision = json.loads(
        (ROOT / "protocols/decisions/subject_vm_thought_chain_long_horizon_local_execution_v1.json").read_text(encoding="utf-8")
    )
    recorded = decision["decision_sha256"]
    unsigned = dict(decision)
    unsigned.pop("decision_sha256")
    assert recorded == _canonical_sha256(unsigned)
    assert decision["scientific_state"]["p4c_ecological_integration_qualified"] is True
    assert decision["scientific_state"]["formal_1920_run_authorized"] is True
    assert decision["scientific_state"]["formal_1920_result_available"] is False
    assert decision["scientific_state"]["long_horizon_effectiveness_qualified"] is False
    assert decision["execution_contract"]["formal_shard_count"] == 60
    assert decision["execution_contract"]["resume_checkpoint_interval_ticks"] == 480
    epoch = json.loads(
        (ROOT / "protocols/epochs/subject_graph_vm_v1.json").read_text(encoding="utf-8")
    )
    contract = epoch["subject_vm_thought_chain_long_horizon_execution_contract"]
    assert contract["formal_result_available"] is True
    assert contract["formal_128_status"] == "long-horizon-ordered-thought-chain-effectiveness-not-qualified"
    assert contract["effectiveness_qualified"] is False
    assert contract["communication_panel_authorized"] is False


def test_governance_requires_canonical_local_long_run_handoff() -> None:
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    assert "大型 checkpoint 保留在本地" not in agents  # instructions remain generic, not study-specific
    assert "大规模长 tick 正式面板可以交由操作员本地运行" in agents
    assert "canonical status/assemble" in agents
    status = (ROOT / "docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    # The status page must preserve the failed 128-founder boundary while also
    # reflecting the later 256-founder scale qualification and independent
    # replication; do not freeze one obsolete sentence as the project advances.
    assert "128-founder" in status and "support" in status
    assert "256-founder" in status
    assert "independent" in status.lower() or "独立复现" in status
    assert "独立复现" in status


def test_returned_128_founder_result_is_canonical_and_fails_only_support() -> None:
    value = json.loads(FORMAL_128_FIXTURE.read_text(encoding="utf-8"))
    recorded = value["assessment_sha256"]
    unsigned = dict(value)
    unsigned.pop("assessment_sha256")
    assert recorded == _canonical_sha256(unsigned)
    assert value["passed"] is False
    assert value["status"] == "long-horizon-ordered-thought-chain-effectiveness-not-qualified"
    assert value["paired_support_contract"]["required_floor"] == 8
    assert value["paired_support_contract"]["minimum_common_support_observed"] == 6
    assert value["paired_support_contract"]["every_episode_common_support_passed"] is False
    assert value["mechanism_contract"]["all_four_blocks_passed"] is True
    assert value["cost_contract"]["passed"] is True
    assert value["environment_contract"]["passed"] is True
    assert value["causal_validity_contract"]["reactive_ready_count"] == 30
    assert value["causal_validity_contract"]["delayed_ready_count"] == 30
    assert value["registered_ecological_consequence"]["passed"] is True


def test_scale_registry_changes_only_founder_support_substrate() -> None:
    baseline = load_registry(REGISTRY)
    candidate = load_registry(SCALE_REGISTRY)
    assert candidate["shared_source_contract"]["initial_population"] == 256
    assert candidate["shared_source_contract"]["reservoir_count"] == 16
    assert candidate["shared_source_contract"]["lineages_per_reservoir"] == 16
    assert candidate["source_panel"] == baseline["source_panel"]
    assert candidate["formal_panel"] == baseline["formal_panel"]
    assert candidate["shared_source_contract"]["ecological_world_initial_entities"] == 256
    assert candidate["shared_source_contract"]["task_template_world_initial_entities"] == 32
    assert candidate["shared_source_contract"]["task_template_world_fields_overwritten_by_ecological_source"] is True
    assert candidate["shared_source_contract"]["task_subject_count"] == 16
    assert candidate["long_horizon_effectiveness_claim_authorized_before_replication"] is False
    assert candidate["scale_repair_contract"]["single_resource_tuning_used"] is False


def test_prepare_scale_source_uses_256_ecological_founders_not_task_template_32(tmp_path: Path) -> None:
    record = prepare_source(SCALE_REGISTRY, tmp_path / "analysis", 14201)
    assert record["initial_alive"] == 256
    assert len(record["reservoirs"]) == 16
    assert all(len(item["lineage_ids"]) == 16 for item in record["reservoirs"])
    flattened = [value for item in record["reservoirs"] for value in item["lineage_ids"]]
    assert len(flattened) == 256
    assert len(set(flattened)) == 256
    merged = json.loads((tmp_path / "analysis" / "merged_source_config.json").read_text(encoding="utf-8"))
    task = json.loads((ROOT / "configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json").read_text(encoding="utf-8"))
    assert merged["world"]["initial_entities"] == 256
    assert task["world"]["initial_entities"] == 32


def test_synthetic_256_founder_panel_qualifies_support_scale_not_effectiveness(tmp_path: Path) -> None:
    registry = load_registry(SCALE_REGISTRY)
    study = _study(registry)
    path = tmp_path / "study.json"
    path.write_text(json.dumps(study), encoding="utf-8")
    result = assess_support_scale(path, SCALE_REGISTRY, FORMAL_128_FIXTURE)
    assert result["passed"] is True
    assert result["status"] == "qualified-256-founder-reservoir-support-scale"
    assert result["baseline_128"]["minimum_common_support_observed"] == 6
    assert result["candidate_256"]["minimum_common_support_observed"] == 16
    assert result["candidate_256"]["required_support_floor"] == 8
    assert result["independent_replication_authorized"] is True
    assert result["long_horizon_effectiveness_claim_authorized"] is False
    assert result["baseline_128"]["formal_result_reclassified"] is False


def test_independent_replication_registry_uses_disjoint_new_seed_panel() -> None:
    scale = load_registry(SCALE_REGISTRY)
    replication = load_registry(REPLICATION_REGISTRY)
    assert replication["source_panel"] == [14301, 14302, 14303, 14304, 14305, 14306]
    assert set(replication["source_panel"]).isdisjoint(scale["source_panel"])
    assert replication["shared_source_contract"]["initial_population"] == 256
    assert replication["shared_source_contract"]["reservoir_count"] == 16
    assert replication["shared_source_contract"]["lineages_per_reservoir"] == 16
    assert replication["formal_panel"] == scale["formal_panel"]
    assert replication["scale_repair_panel_used_for_replication_pass_fail"] is False
    assert replication["long_horizon_effectiveness_claim_authorized_before_replication"] is False


def test_prepare_replication_source_uses_256_founders_and_new_seed(tmp_path: Path) -> None:
    record = prepare_source(REPLICATION_REGISTRY, tmp_path / "analysis", 14301)
    assert record["seed"] == 14301
    assert record["initial_alive"] == 256
    assert len(record["reservoirs"]) == 16
    assert all(len(item["lineage_ids"]) == 16 for item in record["reservoirs"])
    flattened = [value for item in record["reservoirs"] for value in item["lineage_ids"]]
    assert len(flattened) == 256
    assert len(set(flattened)) == 256


def test_synthetic_new_seed_panel_qualifies_independent_replication(tmp_path: Path) -> None:
    registry = load_registry(REPLICATION_REGISTRY)
    study = _study(registry)
    path = tmp_path / "study.json"
    path.write_text(json.dumps(study), encoding="utf-8")
    result = assess_independent_replication(
        path, REPLICATION_REGISTRY, SCALE_FIXTURE
    )
    assert result["passed"] is True
    assert result["status"] == (
        "qualified-independent-256-founder-long-horizon-thought-chain-replication"
    )
    assert result["replication_identity"]["seed_panels_disjoint"] is True
    assert result["replication_identity"]["source_population_exact"] is True
    assert result["replication_identity"]["reservoir_partition_exact"] is True
    assert result["long_horizon_thought_chain_effectiveness_claim_authorized"] is True
    assert result["demographic_benefit_claim_authorized"] is False
    assert result["communication_panel_authorized"] is False


def test_scale_decision_is_canonical_and_authorizes_only_replication() -> None:
    decision = json.loads(
        (ROOT / "protocols/decisions/subject_vm_thought_chain_support_scale_256_v1.json").read_text(encoding="utf-8")
    )
    recorded = decision["decision_sha256"]
    unsigned = dict(decision)
    unsigned.pop("decision_sha256")
    assert recorded == _canonical_sha256(unsigned)
    assert decision["status"] == "qualified-256-founder-reservoir-support-scale"
    assert decision["independent_replication_authorized"] is True
    assert decision["long_horizon_effectiveness_claim_authorized"] is False
    assert decision["baseline_128_reclassified"] is False


def _copy_replication_input_project(tmp_path: Path) -> Path:
    project = tmp_path / "project"
    (project / "src" / "se").mkdir(parents=True)
    (project / "pyproject.toml").write_text("[project]\nname='input-fixture'\n", encoding="utf-8")
    relative_paths = [
        "protocols/targets/subject_vm_thought_chain_independent_replication_256_v1.json",
        "studies/d1n_staged_turnover_qualification_v1/frozen/qualification/source_config.json",
        "studies/d1z_subject_vm_thought_chain_support_scale_256_v1/frozen/source_config.json",
        "configs/mvp_short_subject_vm_thought_event_t13_physical_cost.json",
        "configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json",
    ]
    for relative in relative_paths:
        source = ROOT / relative
        target = project / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    return project


def test_replication_registry_input_verification_is_project_root_relative(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.chdir(tmp_path)
    report = verify_registry_inputs(REPLICATION_REGISTRY)
    assert report["passed"] is True
    assert report["inputs"]["turnover"]["accepted_by"] == (
        "materialized-canonical-json"
    )
    assert report["inputs"]["turnover"]["local_semantic_match"] is True
    assert report["inputs"]["task"]["raw_exact"] is True
    assert report["inputs"]["subject_vm"]["raw_exact"] is True


def test_stale_derived_turnover_copy_is_reported_but_not_executed(
    tmp_path: Path,
) -> None:
    project = _copy_replication_input_project(tmp_path)
    registry = (
        project
        / "protocols"
        / "targets"
        / "subject_vm_thought_chain_independent_replication_256_v1.json"
    )
    local = (
        project
        / "studies"
        / "d1z_subject_vm_thought_chain_support_scale_256_v1"
        / "frozen"
        / "source_config.json"
    )
    payload = json.loads(local.read_text(encoding="utf-8"))
    payload["world"]["initial_entities"] = 128
    local.write_text(json.dumps(payload, indent=4) + "\n", encoding="utf-8")

    report = verify_registry_inputs(registry)
    turnover = report["inputs"]["turnover"]
    assert report["passed"] is True
    assert turnover["local_semantic_match"] is False
    assert turnover["local_copy_used"] is False
    assert turnover["local_differences"] == [
        {
            "path": "$.world.initial_entities",
            "expected": 256,
            "actual": 128,
            "kind": "value",
        }
    ]

    record = prepare_source(registry, tmp_path / "analysis", 14301)
    merged = json.loads(
        (tmp_path / "analysis" / "merged_source_config.json").read_text(
            encoding="utf-8"
        )
    )
    verification = json.loads(
        (tmp_path / "analysis" / "registry_input_verification.json").read_text(
            encoding="utf-8"
        )
    )
    assert merged["world"]["initial_entities"] == 256
    assert record["initial_alive"] == 256
    assert record["registry_input_verification_sha256"] == (
        verification["verification_sha256"]
    )


def test_primary_task_semantic_change_is_rejected(tmp_path: Path) -> None:
    project = _copy_replication_input_project(tmp_path)
    registry = (
        project
        / "protocols"
        / "targets"
        / "subject_vm_thought_chain_independent_replication_256_v1.json"
    )
    task = project / "configs" / "mvp_short_subject_vm_thought_event_t8_chain_dynamics.json"
    payload = json.loads(task.read_text(encoding="utf-8"))
    payload["world"]["initial_entities"] = 31
    task.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    import pytest

    with pytest.raises(ValueError, match="task config identity mismatch"):
        verify_registry_inputs(registry)


def test_replication_epoch_and_local_commands_bind_new_input_verification() -> None:
    registry = load_registry(REPLICATION_REGISTRY)
    epoch = json.loads(
        (ROOT / "protocols/epochs/subject_graph_vm_v1.json").read_text(
            encoding="utf-8"
        )
    )
    contract = epoch["subject_vm_thought_chain_independent_replication_contract"]
    assert contract["registry_sha256"] == registry["registry_sha256"]
    assert contract["input_verification_required"] is True
    assert contract["turnover_source_materialized_from_frozen_base"] is True
    assert contract["local_frozen_copy_is_advisory"] is True

    commands = (
        ROOT
        / "studies"
        / "d1z_subject_vm_thought_chain_independent_replication_256_v1"
        / "LOCAL_RUN_COMMANDS.md"
    ).read_text(encoding="utf-8")
    verify_position = commands.index("verify-inputs")
    smoke_position = commands.index("## 可选短烟雾")
    prepare_position = commands.index("## 生成六个共享 source")
    assert verify_position < smoke_position < prepare_position
    assert "registry_input_verification.json" in commands
