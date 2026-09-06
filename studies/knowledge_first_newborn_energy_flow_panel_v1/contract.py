from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
TARGET_PATH = STUDY / "target.json"
RESULT_ROOT = Path(
    "/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_energy_flow_panel_v1"
)
PANEL_SEEDS = {
    "P1": tuple(range(656101, 656133)),
    "P2": tuple(range(656133, 656165)),
}
MAX_WORKERS = 16
TARGET_SCHEMA = "se-first-newborn-energy-flow-panel-target-v1"
RAW_SOURCE_SCHEMA = "se-first-newborn-energy-flow-raw-source-v1"
RAW_EXECUTION_SCHEMA = "se-first-newborn-energy-flow-raw-execution-v1"
INFO = PROJECT / "studies/knowledge_first_newborn_energy_flow_information_value_review_v1/review.json"
PIPE = PROJECT / "studies/knowledge_first_newborn_energy_flow_panel_v1/development_runner_preflight.json"
PREREG_REVIEW = PROJECT / "studies/knowledge_first_newborn_energy_flow_preregistration_review_v1/review.json"
FRESH_AUDIT = PROJECT / "studies/knowledge_first_newborn_energy_flow_information_value_review_v1/fresh_identity_audit.json"
INFO_SHA = "86966b001cbc18bffa8bcb63cbd59b7abe4bc147389b3edc8f007e03a7ae2de1"
PIPE_SHA = "39f75f6f715176a4da4098b56a2ab97c174087449de94a12f65e1dc706c9a3a3"
PREREG_REVIEW_SHA = "242595da861f11b9b56e89ea51523458c1f83d22eed9f2fde27c31010a2635be"
BASELINE_REF = "60b30d8cc8b3"


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(
            value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        ).encode()
    ).hexdigest()


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_paths() -> tuple[str, ...]:
    return (
        "docs/迭代/v0.690_post_repair_natural_epistemic_readback_first_newborn_energy_flow_information_value_source-first审查.md",
        "docs/迭代/v0.691_post_repair_natural_epistemic_readback_first_newborn_energy_flow_panel_pipeline机械预检.md",
        "docs/迭代/v0.692_post_repair_natural_epistemic_readback_first_newborn_energy_flow_preregistration_source-first审查.md",
        "studies/knowledge_first_newborn_energy_flow_information_value_review_v1/review.json",
        "studies/knowledge_first_newborn_energy_flow_information_value_review_v1/fresh_identity_audit.json",
        "studies/knowledge_first_newborn_energy_flow_preregistration_review_v1/review.json",
        "studies/knowledge_first_newborn_energy_flow_panel_v1/core.py",
        "studies/knowledge_first_newborn_energy_flow_panel_v1/run_panel.py",
        "studies/knowledge_first_newborn_energy_flow_panel_v1/development_runner_preflight.json",
        "studies/knowledge_first_newborn_energy_flow_panel_v1/contract.py",
        "studies/knowledge_first_newborn_energy_flow_panel_v1/formal_entrypoint.py",
        "studies/knowledge_first_newborn_lifecycle_funnel_observer_preflight_v1/preflight.py",
        "studies/knowledge_epistemic_readback_activation_composition_preflight_v1/preflight.py",
        "src/se/experiments/catalytic_feedback_network_incubation_f1.py",
        "src/se/runtime/sim.py",
        "src/se/runtime/state.py",
        "src/se/runtime/resource_metabolism.py",
        "src/se/runtime/harvest_commit.py",
        "src/se/runtime/share_settlement.py",
        "src/se/runtime/reproduction.py",
        "src/se/runtime/reproduction_transaction.py",
        "src/se/policy.py",
        "pyproject.toml",
    )


def build_target() -> dict[str, Any]:
    info = json.loads(INFO.read_text())
    pipe = json.loads(PIPE.read_text())
    prereg = json.loads(PREREG_REVIEW.read_text())
    audit = json.loads(FRESH_AUDIT.read_text())
    assert info["canonical_sha256"] == INFO_SHA
    assert pipe["canonical_sha256"] == PIPE_SHA
    assert prereg["canonical_sha256"] == PREREG_REVIEW_SHA
    assert audit["candidate_family"] == "656xxx"
    assert audit["current_repo_and_results_exact_integer_token_hits"] == 0
    assert audit["git_history_exact_integer_token_hits"] == 0
    assert audit["filename_exact_token_hits"] == 0
    identity = [
        {"path": path, "sha256": file_sha256(PROJECT / path)}
        for path in source_paths()
    ]
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": "SUBJECT-KNOWLEDGE-FIRST-NEWBORN-ENERGY-FLOW-PANEL-V1",
        "evidence_class": "PREREGISTRATION",
        "parent_experiment_id": "REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_FLOW_PREREGISTRATION",
        "runtime_version": "0.290.0",
        "baseline_ref": BASELINE_REF,
        "panels": {name: list(seeds) for name, seeds in PANEL_SEEDS.items()},
        "independent_source_unit": "world_seed",
        "independent_source_count": 64,
        "arm": "intact-lifetime-plasticity",
        "source_contract": {
            "total_phase_horizon": 192,
            "candidate": "first ordinary newborn after completed phase step",
            "within_tick_tie_break": "lowest newborn stable entity_id",
            "source_selection_outcome_blind": True,
            "source_absence_retained": True,
            "source_absence_flow_estimands_na": True,
            "source_absence_seed_replacement": False,
        },
        "estimands": {
            "source_availability_per_panel": True,
            "flow_prevalence_denominator": "source_present_worlds_only",
            "source_absent_is_not_flow_negative": True,
            "fields": [
                "harvest_attempt_any",
                "harvest_success_any",
                "energy_channel0_acquired_any",
                "nonenergy_harvest_success_without_energy_channel",
                "realized_harvested_energy_any",
                "shared_energy_received_any",
                "tracked_positive_income_any",
                "energy_channel_acquired_but_no_realized_energy",
                "positive_income_but_energy_not_ready",
            ],
            "continuous_support": [
                "harvest_attempt_count",
                "harvest_success_count",
                "harvest_resource_delta_sum",
                "realized_harvested_energy",
                "shared_energy_received",
                "tracked_positive_energy_income",
                "birth_energy",
                "max_policy_energy",
                "terminal_energy",
                "max_resource_store",
                "terminal_resource_store",
                "base_maintenance_lower_bound",
                "tracked_income_retention_residual",
                "action_counts",
                "death_phase",
                "death_cause",
            ],
            "tracked_residual_component_exact": False,
            "report_panel_and_aggregate_wilson95": True,
            "zero_positive_execution_valid": True,
            "support_floor": None,
        },
        "frozen_environment": {
            "phase_horizon": 192,
            "reproduction_energy_requirement": 1.8,
            "endowment_tuning_forbidden": True,
            "requirement_tuning_forbidden": True,
            "environment_resource_tuning_forbidden": True,
            "maintenance_tuning_forbidden": True,
            "readback_tuning_forbidden": True,
        },
        "runner_apparatus": {
            "shared_core_path": "studies/knowledge_first_newborn_energy_flow_panel_v1/core.py",
            "actual_runner_path": "studies/knowledge_first_newborn_energy_flow_panel_v1/run_panel.py",
            "formal_entrypoint_path": "studies/knowledge_first_newborn_energy_flow_panel_v1/formal_entrypoint.py",
            "development_preflight_canonical_sha256": pipe["canonical_sha256"],
            "development_seeds": pipe["development_seeds"],
            "development_contracts_complete": pipe["mechanical_contract_passed"]
            == pipe["mechanical_contract_total"],
            "source_absence_typed_not_negative": pipe["mechanical_contracts"][
                "source_absent_typed_not_negative"
            ],
        },
        "freshness_authority": {
            "audit_path": str(FRESH_AUDIT.relative_to(PROJECT)),
            "audit_file_sha256": file_sha256(FRESH_AUDIT),
            "audit_scope": "frozen pre-design exact-token audit",
            "current_repo_and_results_exact_integer_token_hits": 0,
            "git_history_exact_integer_token_hits": 0,
            "filename_exact_token_hits": 0,
        },
        "execution_contract": {
            "single_cli_invocation": True,
            "runner_flag": "--run-panel",
            "max_workers": MAX_WORKERS,
            "single_use_result_root": str(RESULT_ROOT),
            "result_root_absent_at_freeze": True,
            "partial_to_final_atomic_per_seed": True,
            "automatic_resume_rerun_overwrite": False,
            "no_seed_replacement": True,
            "no_horizon_extension": True,
            "no_parameter_tuning": True,
            "fresh_execution_before_prereg_commit": False,
        },
        "assessment_boundary": {
            "raw_execution_does_not_interpret_flow": True,
            "assessment_is_separate_unit": True,
            "source_availability_separate": True,
            "flow_prevalence_source_present_only": True,
            "residual_component_exact_claim_forbidden": True,
            "energy_lifecycle_intervention_authorized": False,
            "readback_utility_qualification": False,
            "selection_qualification": False,
            "V7_authorized": False,
        },
        "source_identity": identity,
        "source_identity_count": len(identity),
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(
    path: Path = TARGET_PATH, *, require_result_root_absent: bool = True
) -> dict[str, Any]:
    target = json.loads(path.read_text())
    unsigned = {key: value for key, value in target.items() if key != "canonical_sha256"}
    if canonical_sha256(unsigned) != target["canonical_sha256"]:
        raise RuntimeError("target canonical drift")
    if target["panels"] != {
        name: list(seeds) for name, seeds in PANEL_SEEDS.items()
    }:
        raise RuntimeError("panel drift")
    if target["freshness_authority"]["audit_file_sha256"] != file_sha256(FRESH_AUDIT):
        raise RuntimeError("freshness authority drift")
    for item in target["source_identity"]:
        source = PROJECT / item["path"]
        if not source.is_file() or file_sha256(source) != item["sha256"]:
            raise RuntimeError(f"source drift: {item['path']}")
    if require_result_root_absent and RESULT_ROOT.exists():
        raise RuntimeError("single-use energy-flow result root already exists")
    return {
        "target_sha256": target["canonical_sha256"],
        "independent_source_count": 64,
        "source_identity_count": target["source_identity_count"],
        "result_root_absent": not RESULT_ROOT.exists(),
    }


def main() -> None:
    target = build_target()
    TARGET_PATH.write_text(json.dumps(target, ensure_ascii=False, indent=2) + "\n")
    print(target["canonical_sha256"], target["source_identity_count"])


if __name__ == "__main__":
    main()
