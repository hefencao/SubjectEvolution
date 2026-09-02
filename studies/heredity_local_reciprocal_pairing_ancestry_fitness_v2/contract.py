from __future__ import annotations

import hashlib
import json
import math
import statistics
from pathlib import Path
from typing import Any, Iterable

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
STUDY_ID = "LOCAL_RECIPROCAL_PAIRING_ANCESTRY_FITNESS_V2"
TARGET_SCHEMA = "subjectevolution-local-reciprocal-pairing-ancestry-fitness-target-v2"
SEED_RESULT_SCHEMA = "subjectevolution-local-reciprocal-pairing-ancestry-fitness-seed-result-v2"
EXECUTION_SCHEMA = "subjectevolution-local-reciprocal-pairing-ancestry-fitness-execution-v2"
ASSESSMENT_SCHEMA = "subjectevolution-local-reciprocal-pairing-ancestry-fitness-assessment-v2"
ARTIFACT_MANIFEST_SCHEMA = "subjectevolution-local-reciprocal-pairing-ancestry-fitness-artifact-manifest-v2"

SEEDS = tuple(range(406101, 406133))
EXPOSURE_WINDOW_STEPS = 1024
POST_LANDMARK_FOLLOWUP_STEPS = 1024
MINIMUM_COMMON_EXPOSURE_SOURCES = 8
POSITIVE_SOURCE_FRACTION_REQUIRED = 0.75
MAXIMUM_TOTAL_WORLD_STEPS = 98_368
BLUEPRINT_CANONICAL_SHA256 = "cef9fba8ef5ac1d48b74df5ce5e4ca7f98d8c298df45c131f6e1e53132f2b00b"
BLUEPRINT_FILE_SHA256 = "f4ae18a026ab48e64e01470cbbca3053a9eaa1f161933b6f8954423f5340b17d"
PAIRING_DISABLED_SCHEMA = "disabled"
PAIRING_ENABLED_SCHEMA = "local-reciprocal-accepted-reproduce-hash-greedy-v1"
RESULT_ROOT = Path("/home/unkloser/projects/SubjectEvolution-results/heredity_local_reciprocal_pairing_ancestry_fitness_v2")


def canonical_sha256(value: Any) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(payload).hexdigest()


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def required_positive_sources(exposed_source_count: int) -> int:
    if exposed_source_count < 0:
        raise ValueError("exposed source count must be non-negative")
    return int(math.ceil(POSITIVE_SOURCE_FRACTION_REQUIRED * int(exposed_source_count)))


def classify_primary_deltas(primary_deltas: Iterable[float]) -> dict[str, Any]:
    values = [float(value) for value in primary_deltas]
    if any(not math.isfinite(value) for value in values):
        raise ValueError("primary deltas must be finite")
    exposed = len(values)
    positive = sum(value > 0.0 for value in values)
    median = float(statistics.median(values)) if values else None
    required = required_positive_sources(exposed)
    if exposed < MINIMUM_COMMON_EXPOSURE_SOURCES:
        status = "INSUFFICIENT_COMMON_EXPOSURE_SUPPORT_NO_EFFECT_SIGN_CLAIM"
        qualified = False
        direction_evaluated = False
    else:
        direction_evaluated = True
        qualified = positive >= required and bool(median is not None and median > 0.0)
        status = (
            "DEVELOPMENT_GRADE_POSITIVE_DESCENDANT_ANCESTRY_EFFECT"
            if qualified
            else "COMMON_EXPOSURE_SUPPORTED_POSITIVE_DESCENDANT_ANCESTRY_EFFECT_NOT_QUALIFIED"
        )
    return {
        "status": status,
        "common_exposure_source_count": exposed,
        "minimum_common_exposure_sources": MINIMUM_COMMON_EXPOSURE_SOURCES,
        "direction_evaluated": direction_evaluated,
        "positive_primary_delta_source_count": positive,
        "required_positive_primary_delta_source_count": required,
        "primary_delta_median": median,
        "positive_median_required": True,
        "effect_size_floor": None,
        "development_grade_positive_effect": qualified,
        "selection_qualification": False,
        "V7_authorized": False,
    }


def _source_paths() -> tuple[str, ...]:
    base = "studies/heredity_local_reciprocal_pairing_ancestry_fitness_v2"
    return (
        "docs/迭代/v0.476_local_reciprocal_pairing_scientific_activation_estimand_source-first审查.md",
        "docs/迭代/v0.477_fresh_local_reciprocal_pairing_ancestry_fitness预注册.md",
        "docs/迭代/v0.478_local_reciprocal_pairing_replay_identity_preflight_source-first审查.md",
        "docs/迭代/v0.479_repaired_local_reciprocal_pairing_ancestry_fitness_v2预注册.md",
        "studies/heredity_local_reciprocal_pairing_replay_identity_review_v1/review.json",
        "studies/heredity_local_reciprocal_pairing_ancestry_fitness_v1/target.json",
        "studies/heredity_local_reciprocal_pairing_ancestry_fitness_v1/fresh_seed_audit.json",
        "docs/alignment/SUBJECT_GENOME_DEVELOPMENT_AUTHORITY.md",
        "studies/heredity_local_reciprocal_pairing_scientific_activation_estimand_review_v1/preregistration_blueprint.json",
        "studies/heredity_local_reciprocal_reproduction_opportunity_v1/contract.py",
        "studies/heredity_local_reciprocal_reproduction_opportunity_v1/result_summary.json",
        "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py",
        f"{base}/README.md",
        f"{base}/LOCAL_RUN_COMMANDS.md",
        f"{base}/study.json",
        f"{base}/carry_forward_seed_audit.json",
        f"{base}/contract.py",
        f"{base}/run_panel.py",
        f"{base}/independent_assessment.py",
        f"{base}/test_contract.py",
        "configs/mvp_small.json",
        "src/se/cfg.py",
        "src/se/config_identity.py",
        "src/se/analysis/parity.py",
        "src/se/checkpointing.py",
        "src/se/evolution/lifecycle.py",
        "src/se/runtime/checkpointing.py",
        "src/se/runtime/reproduction_pairing.py",
        "src/se/runtime/birth_runtime.py",
        "src/se/runtime/birth_ancestry.py",
        "src/se/runtime/sim.py",
    )


def _load_blueprint() -> dict[str, Any]:
    path = PROJECT / "studies/heredity_local_reciprocal_pairing_scientific_activation_estimand_review_v1/preregistration_blueprint.json"
    if file_sha256(path) != BLUEPRINT_FILE_SHA256:
        raise ValueError("accepted preregistration blueprint file drift")
    payload = json.loads(path.read_text(encoding="utf-8"))
    if payload.get("canonical_sha256") != BLUEPRINT_CANONICAL_SHA256:
        raise ValueError("accepted preregistration blueprint canonical identity drift")
    unsigned = {k: v for k, v in payload.items() if k != "canonical_sha256"}
    if canonical_sha256(unsigned) != BLUEPRINT_CANONICAL_SHA256:
        raise ValueError("accepted preregistration blueprint checksum mismatch")
    return payload


def _load_carry_forward_audit() -> dict[str, Any]:
    path = STUDY / "carry_forward_seed_audit.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    if payload.get("status") != "PASS_UNEXECUTED_FROZEN_406XXX_PANEL_CARRIED_FORWARD_WITHOUT_RESELECTION":
        raise ValueError("carry-forward seed audit did not pass")
    if payload.get("candidate_seeds") != list(SEEDS) or int(payload.get("source_count", -1)) != len(SEEDS):
        raise ValueError("carry-forward seed panel drift")
    if payload.get("v1_target_canonical_sha256") != "8ae409936a838918e96ffeb5fe718676c1410e1deb3274050678100a9c76a7c2":
        raise ValueError("v1 frozen target identity drift")
    if payload.get("v1_formal_result_root_created") is not False or int(payload.get("v1_formal_execution_invocations", -1)) != 0:
        raise ValueError("v1 formal execution was consumed")
    if int(payload.get("fresh_406_scientific_sources_executed", -1)) != 0 or int(payload.get("fresh_406_simulation_step_calls", -1)) != 0:
        raise ValueError("406xxx panel is no longer unexecuted")
    if payload.get("new_freshness_scan_performed") is not False or payload.get("outcome_data_used_for_seed_selection") is not False:
        raise ValueError("v2 may not reselect the frozen panel")
    if payload.get("seed_replacement") is not False:
        raise ValueError("v2 carry-forward panel cannot replace seeds")
    return payload


def build_target(project: Path = PROJECT) -> dict[str, Any]:
    blueprint = _load_blueprint()
    audit = _load_carry_forward_audit()
    if blueprint["source_panel"]["fresh_seed_pair_count"] != len(SEEDS):
        raise ValueError("blueprint source count drift")
    if blueprint["common_prehistory_contract"]["exposure_window_steps"] != EXPOSURE_WINDOW_STEPS:
        raise ValueError("blueprint exposure window drift")
    if blueprint["branch_contract"]["post_landmark_followup_steps_excluding_landmark"] != POST_LANDMARK_FOLLOWUP_STEPS:
        raise ValueError("blueprint follow-up drift")
    if blueprint["maximum_execution_budget"]["maximum_total_world_steps"] != MAXIMUM_TOTAL_WORLD_STEPS:
        raise ValueError("blueprint maximum execution budget drift")
    if blueprint["support_and_direction_contract"]["minimum_common_exposure_sources"] != MINIMUM_COMMON_EXPOSURE_SOURCES:
        raise ValueError("blueprint support floor drift")
    if float(blueprint["support_and_direction_contract"]["positive_source_fraction_required"]) != POSITIVE_SOURCE_FRACTION_REQUIRED:
        raise ValueError("blueprint direction fraction drift")

    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "PREREGISTRATION",
        "parent_experiment_id": "PREREGISTER_FRESH_LOCAL_RECIPROCAL_PAIRING_ANCESTRY_FITNESS_PANEL_V2",
        "runtime_version": "0.276.0",
        "blueprint": {
            "canonical_sha256": BLUEPRINT_CANONICAL_SHA256,
            "file_sha256": BLUEPRINT_FILE_SHA256,
        },
        "source_panel": {
            "seeds": list(SEEDS),
            "source_count": len(SEEDS),
            "carry_forward_seed_audit": audit,
            "original_freshness_audit_file_sha256": audit["v1_fresh_seed_audit_file_sha256"],
            "carried_forward_from_retired_unexecuted_v1": True,
            "outcome_independent": True,
            "replacement_after_no_exposure": False,
            "adaptive_extension": False,
            "run_until_k_exposures": False,
        },
        "baseline_context": blueprint["baseline_context"],
        "common_prehistory_contract": blueprint["common_prehistory_contract"],
        "branch_contract": blueprint["branch_contract"],
        "landmark_cohort_contract": blueprint["landmark_cohort_contract"],
        "ancestry_observer_contract": blueprint["ancestry_observer_contract"],
        "estimands": blueprint["estimands"],
        "support_and_direction_contract": blueprint["support_and_direction_contract"],
        "validity_and_stop_contract": {
            **blueprint["validity_and_stop_contract"],
            "rolling_tick_start_checkpoint": True,
            "rolling_checkpoint_replaced_only_after_no_pair_scout_step": True,
            "first_pair_uses_previous_exact_tick_start_checkpoint": True,
        },
        "execution_contract": {
            "result_root": str(RESULT_ROOT),
            "result_root_absent_at_freeze": not RESULT_ROOT.exists(),
            "single_use_result_root": True,
            "source_process_isolation": True,
            "max_workers_allowed": [0, 16],
            "worker_count_scientific_identity": False,
            "first_child_failure_terminates_active_children": True,
            "partial_prefix": "_partial_seed_",
            "final_source_prefix": "seed_",
            "runner_scientific_assessment": False,
            "independent_raw_only_assessment": True,
            "assessment_single_use": True,
            "exposure_window_steps": EXPOSURE_WINDOW_STEPS,
            "post_landmark_followup_steps_excluding_landmark": POST_LANDMARK_FOLLOWUP_STEPS,
            "branch_steps_per_exposed_source": 2 * (POST_LANDMARK_FOLLOWUP_STEPS + 1),
            "maximum_total_world_steps": MAXIMUM_TOTAL_WORLD_STEPS,
            "automatic_rerun_after_failure": False,
        },
        "mechanical_preflight": {
            "preregistration_simulation_runs": 0,
            "preregistration_simulation_step_calls": 0,
            "formal_result_root_absent": not RESULT_ROOT.exists(),
            "shared_runtime_change": False,
            "replay_identity_comparator_owner": "src/se/analysis/parity.py::_semantic_leaves",
            "replay_identity_exact_path_type_value": True,
            "v1_raw_pickle_comparator_reused": False,
            "unexecuted_406_panel_carried_forward": True,
            "new_freshness_scan_performed": False,
        },
        "claim_boundary": blueprint["claim_boundary"],
        "selection_qualification": False,
        "V7_authorized": False,
        "source_identity": [
            {"path": relative, "sha256": file_sha256(project / relative)}
            for relative in _source_paths()
        ],
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(target: Path, project: Path = PROJECT) -> dict[str, Any]:
    payload = json.loads(target.read_text(encoding="utf-8"))
    if payload.get("schema") != TARGET_SCHEMA or payload.get("study_id") != STUDY_ID:
        raise ValueError("target schema/study mismatch")
    expected = payload.get("canonical_sha256")
    unsigned = {k: v for k, v in payload.items() if k != "canonical_sha256"}
    if canonical_sha256(unsigned) != expected:
        raise ValueError("target canonical checksum mismatch")
    panel = payload.get("source_panel", {})
    if panel.get("seeds") != list(SEEDS) or panel.get("source_count") != len(SEEDS):
        raise ValueError("target seed panel drift")
    execution = payload.get("execution_contract", {})
    if execution.get("exposure_window_steps") != EXPOSURE_WINDOW_STEPS:
        raise ValueError("target exposure window drift")
    if execution.get("post_landmark_followup_steps_excluding_landmark") != POST_LANDMARK_FOLLOWUP_STEPS:
        raise ValueError("target follow-up drift")
    if execution.get("maximum_total_world_steps") != MAXIMUM_TOTAL_WORLD_STEPS:
        raise ValueError("target world-step budget drift")
    if payload.get("selection_qualification") is not False or payload.get("V7_authorized") is not False:
        raise ValueError("preregistration cannot qualify Selection/V7")
    for item in payload.get("source_identity", []):
        path = project / item["path"]
        if not path.is_file() or file_sha256(path) != item["sha256"]:
            raise ValueError(f"target source identity drift: {item['path']}")
    return {
        "target_sha256": expected,
        "source_count": len(SEEDS),
        "source_identity_count": len(payload.get("source_identity", [])),
        "result_root": execution.get("result_root"),
    }


__all__ = [
    "ASSESSMENT_SCHEMA",
    "ARTIFACT_MANIFEST_SCHEMA",
    "EXECUTION_SCHEMA",
    "EXPOSURE_WINDOW_STEPS",
    "MAXIMUM_TOTAL_WORLD_STEPS",
    "MINIMUM_COMMON_EXPOSURE_SOURCES",
    "PAIRING_DISABLED_SCHEMA",
    "PAIRING_ENABLED_SCHEMA",
    "POST_LANDMARK_FOLLOWUP_STEPS",
    "RESULT_ROOT",
    "SEEDS",
    "SEED_RESULT_SCHEMA",
    "STUDY_ID",
    "TARGET_SCHEMA",
    "build_target",
    "canonical_sha256",
    "classify_primary_deltas",
    "file_sha256",
    "required_positive_sources",
    "verify_target",
]


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    write = sub.add_parser("write-target")
    write.add_argument("--project", type=Path, default=PROJECT)
    write.add_argument("--output", type=Path, required=True)
    verify = sub.add_parser("verify-target")
    verify.add_argument("--project", type=Path, default=PROJECT)
    verify.add_argument("--target", type=Path, required=True)
    args = parser.parse_args()
    project = args.project.resolve()
    if args.command == "write-target":
        output = args.output.resolve()
        if output.exists():
            raise FileExistsError("target already exists; preregistration target is immutable")
        payload = build_target(project)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({
            "target_sha256": payload["canonical_sha256"],
            "target_file_sha256": file_sha256(output),
            "source_identity_count": len(payload["source_identity"]),
            "result_root_absent_at_freeze": payload["execution_contract"]["result_root_absent_at_freeze"],
        }, ensure_ascii=False))
        return
    print(json.dumps(verify_target(args.target.resolve(), project), ensure_ascii=False))


if __name__ == "__main__":
    main()
