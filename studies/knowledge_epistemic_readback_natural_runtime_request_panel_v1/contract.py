from __future__ import annotations

from dataclasses import replace
import hashlib
import json
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
REVIEW = PROJECT / "studies/knowledge_epistemic_readback_runtime_request_fresh_preregistration_review_v1/review.json"
AUDIT = PROJECT / "studies/knowledge_epistemic_readback_runtime_request_fresh_preregistration_review_v1/fresh_identity_audit.json"
TARGET_PATH = STUDY / "target.json"
RESULT_ROOT = Path("/home/unkloser/projects/SubjectEvolution-results/knowledge_epistemic_readback_natural_runtime_request_panel_v1")
STUDY_ID = "SUBJECT-KNOWLEDGE-NATURAL-EPISTEMIC-READBACK-RUNTIME-REQUEST-PANEL-V1"
TARGET_SCHEMA = "se-natural-epistemic-readback-runtime-request-panel-target-v1"
RAW_SOURCE_SCHEMA = "se-natural-epistemic-readback-runtime-request-raw-source-v1"
RAW_EXECUTION_SCHEMA = "se-natural-epistemic-readback-runtime-request-raw-execution-v1"
PANEL_SEEDS = {"P1": tuple(range(651101, 651133)), "P2": tuple(range(651133, 651165))}
SEARCH_PHASE_STEPS = 191
FOLLOWUP_PHASE_STEPS = 1
TOTAL_PHASE_HORIZON = 192
SOURCE_FLOOR = 8
REQUEST_FLOOR = 8
VALID_EXECUTION_MINIMUM_POSITIVE = 0
MAX_WORKERS = 16
REVIEW_SHA256 = "b58b8dc3a968d75aa8596d4ea225ba41c57d7869402a72f12fff57df754ab929"
BASELINE_REF = "b92f5b1f2529"


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def target_source_paths() -> tuple[str, ...]:
    return (
        "docs/迭代/v0.655_post_repair_natural_epistemic_readback_runtime_request_fresh_preregistration_source-first审查.md",
        "studies/knowledge_epistemic_readback_runtime_request_fresh_preregistration_review_v1/review.json",
        "studies/knowledge_epistemic_readback_runtime_request_fresh_preregistration_review_v1/fresh_identity_audit.json",
        "docs/迭代/v0.654_post_repair_natural_epistemic_readback_runtime_request_panel_pipeline机械复验.md",
        "studies/knowledge_epistemic_readback_runtime_request_panel_pipeline_repreflight_v1/preflight.json",
        "studies/knowledge_epistemic_readback_runtime_request_panel_pipeline_repreflight_v1/preflight.py",
        "studies/knowledge_epistemic_readback_runtime_request_observer_preflight_v1/preflight.py",
        "studies/knowledge_epistemic_readback_activation_composition_preflight_v1/preflight.py",
        "src/se/experiments/catalytic_feedback_network_incubation_f1.py",
        "src/se/runtime/subject_vm_activation.py",
        "src/se/runtime/subject_vm_epistemic_readback.py",
        "src/se/subject_vm/epistemic_readback.py",
        "src/se/subject_vm/runtime.py",
        "src/se/knowledge/epistemic_readback.py",
        "src/se/knowledge/diagnostics.py",
        "pyproject.toml",
        "studies/knowledge_epistemic_readback_natural_runtime_request_panel_v1/contract.py",
        "studies/knowledge_epistemic_readback_natural_runtime_request_panel_v1/run_panel.py",
        "studies/knowledge_epistemic_readback_natural_runtime_request_panel_v1/README.md",
    )


def _review() -> dict[str, Any]:
    value = json.loads(REVIEW.read_text(encoding="utf-8"))
    if value.get("canonical_sha256") != REVIEW_SHA256:
        raise RuntimeError("v0.655 review canonical identity drift")
    if value.get("fresh_scientific_runs") != 0:
        raise RuntimeError("v0.655 review unexpectedly consumed fresh science")
    return value


def build_target(*, project: Path = PROJECT) -> dict[str, Any]:
    review = _review()
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    source_identity = [
        {"path": path, "sha256": file_sha256(project / path)}
        for path in target_source_paths()
    ]
    contracts = review["contracts"]
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "PREREGISTRATION",
        "parent_experiment_id": "REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_RUNTIME_REQUEST_FRESH_PREREGISTRATION",
        "runtime_version": "0.290.0",
        "baseline_ref": BASELINE_REF,
        "question": "Across two fresh32-world-seed exact-F1 panels, does the first prospectively selected ordinary-birth joint readback structure form a runtime-visible epistemic request on its exact next F1 phase activation?",
        "fresh_identity_audit": audit,
        "panels": {key: list(value) for key, value in PANEL_SEEDS.items()},
        "independent_source_unit": "world_seed",
        "independent_source_count": 64,
        "arm": "intact-lifetime-plasticity",
        "source_contract": {
            "source_search_phase_steps": SEARCH_PHASE_STEPS,
            "followup_phase_steps": FOLLOWUP_PHASE_STEPS,
            "total_phase_horizon": TOTAL_PHASE_HORIZON,
            "candidate": "first_alive_joint_structural_newborn_after_completed_phase_step",
            "joint_structural_definition": "expressed_query_port_and_expressed_nonzero_request_gate",
            "within_tick_tie_break": "lowest_offspring_entity_id",
            "source_selection_uses_future_request": False,
            "source_selection_uses_future_hit": False,
            "source_selection_uses_fitness_or_action_success": False,
            "final_192nd_phase_birth_is_not_source_eligible": True,
            "focus_observation": "exact_next_f1_phase_activation_only",
        },
        "primary_estimand": {
            "event": "projection_paid_and_threshold_requested_and_quantized_query_nonzero",
            "source_availability_floor_per_panel": SOURCE_FLOOR,
            "runtime_request_floor_per_panel": REQUEST_FLOOR,
            "valid_execution_minimum_positive": VALID_EXECUTION_MINIMUM_POSITIVE,
            "source_availability_denominator": "all_32_world_seeds",
            "request_support_denominator": "all_32_world_seeds",
            "conditional_request_rate_also_reported": True,
            "threshold_crossing_recorded_separately": True,
            "older_content_opportunity_secondary_only": True,
            "selection_and_exposure_secondary_only": True,
        },
        "frozen_parameters": {
            "readback_ordinary_ecological_mutation_probability": float(contracts["readback_ordinary_ecological_mutation_probability"]),
            "request_threshold": float(contracts["request_threshold"]),
            "similarity_threshold": float(contracts["similarity_threshold"]),
            "readback_standing_bootstrap_forbidden": bool(contracts["readback_standing_bootstrap_forbidden"]),
        },
        "execution_contract": {
            "single_cli_invocation": True,
            "runner_flag": "--run-panel",
            "max_workers": MAX_WORKERS,
            "single_use_result_root": str(RESULT_ROOT),
            "result_root_absent_at_freeze": not RESULT_ROOT.exists(),
            "partial_to_final_atomic_per_seed": True,
            "automatic_resume_rerun_overwrite": False,
            "no_seed_replacement": True,
            "no_search_horizon_extension": True,
            "no_followup_extension_after_negative_first_activation": True,
            "no_threshold_or_mutation_tuning": True,
            "controlled_v0654_fixture_excluded_from_support": True,
            "fresh_execution_before_prereg_commit": False,
        },
        "assessment_boundary": {
            "raw_execution_does_not_interpret_floors": True,
            "assessment_is_separate_unit": True,
            "runtime_request_qualification_before_assessment": False,
            "knowledge_utility_qualification": False,
            "selection_qualification": False,
            "V7_authorized": False,
        },
        "source_identity": source_identity,
        "source_identity_count": len(source_identity),
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(path: Path = TARGET_PATH, *, require_result_root_absent: bool = True) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    canonical = data.get("canonical_sha256")
    unsigned = {key: value for key, value in data.items() if key != "canonical_sha256"}
    if canonical_sha256(unsigned) != canonical:
        raise RuntimeError("target canonical drift")
    if data["panels"] != {key: list(value) for key, value in PANEL_SEEDS.items()}:
        raise RuntimeError("fresh panel seed drift")
    if int(data["source_contract"]["source_search_phase_steps"]) != SEARCH_PHASE_STEPS:
        raise RuntimeError("source search horizon drift")
    if int(data["source_contract"]["followup_phase_steps"]) != FOLLOWUP_PHASE_STEPS:
        raise RuntimeError("followup horizon drift")
    if int(data["primary_estimand"]["source_availability_floor_per_panel"]) != SOURCE_FLOOR:
        raise RuntimeError("source breadth floor drift")
    if int(data["primary_estimand"]["runtime_request_floor_per_panel"]) != REQUEST_FLOOR:
        raise RuntimeError("request breadth floor drift")
    if int(data["primary_estimand"]["valid_execution_minimum_positive"]) != 0:
        raise RuntimeError("valid fresh execution must permit zero positive sources")
    if not bool(data["execution_contract"]["result_root_absent_at_freeze"]):
        raise RuntimeError("result root was not absent at freeze")
    for item in data["source_identity"]:
        source = PROJECT / item["path"]
        if not source.is_file() or file_sha256(source) != item["sha256"]:
            raise RuntimeError(f"source identity drift: {item['path']}")
    if require_result_root_absent and RESULT_ROOT.exists():
        raise RuntimeError("single-use fresh result root already exists")
    return {
        "target_sha256": canonical,
        "independent_source_count": int(data["independent_source_count"]),
        "source_identity_count": int(data["source_identity_count"]),
        "result_root_absent": not RESULT_ROOT.exists(),
    }
