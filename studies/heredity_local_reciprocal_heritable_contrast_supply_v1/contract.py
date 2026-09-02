from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Iterable

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
STUDY_ID = "LOCAL_RECIPROCAL_HERITABLE_CONTRAST_SUPPLY_V1"
TARGET_SCHEMA = "subjectevolution-local-reciprocal-heritable-contrast-supply-target-v1"
SEED_RESULT_SCHEMA = "subjectevolution-local-reciprocal-heritable-contrast-supply-seed-result-v1"
EXECUTION_SCHEMA = "subjectevolution-local-reciprocal-heritable-contrast-supply-execution-v1"
ASSESSMENT_SCHEMA = "subjectevolution-local-reciprocal-heritable-contrast-supply-assessment-v1"

SEEDS = tuple(range(407101, 407133))
TICKS = 1024
MAXIMUM_TOTAL_WORLD_STEPS = len(SEEDS) * TICKS
EXPECTED_BODY_GENOTYPE_WIDTH = 136
EXPECTED_SUBJECT_VM_STRUCTURAL_WIDTH = 608
PAIRING_DISABLED_SCHEMA = "disabled"
PAIRING_ENABLED_SCHEMA = "local-reciprocal-accepted-reproduce-hash-greedy-v1"
RESULT_ROOT = Path("/home/unkloser/projects/SubjectEvolution-results/heredity_local_reciprocal_heritable_contrast_supply_v1")
FRESH_AUDIT_SHA256 = "21974435d3cfafd057c6ebd911787d784c9c7b15d1f23e57484e4a9b24f959ac"
PARENT_REVIEW_CANONICAL_SHA256 = "30c5ac3fb1ed5242cd79dab62c02081e2a9d794f9c5f84b38501a5f84babda68"
PARENT_REVIEW_FILE_SHA256 = "f3d16a3cd511b0baa90b3a08646fd298e4be34868eb89bb6157dbe7b7eb921f8"

NO_PAIR = "NO_CANONICAL_LOCAL_RECIPROCAL_PAIR_OBSERVED_FIXED_PANEL"
ZERO_CONTRAST = "CANONICAL_PAIRING_OBSERVED_ZERO_DIRECT_HERITABLE_CONTRAST"
NONZERO_CONTRAST = "CANONICAL_PAIRING_OBSERVED_NONZERO_DIRECT_HERITABLE_CONTRAST_SUPPLY"
NEXT_REVIEW = "REVIEW_FRESH_LOCAL_RECIPROCAL_HERITABLE_CONTRAST_SUPPLY_RESULT"


def canonical_sha256(value: Any) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(payload).hexdigest()


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def classify_supply(body_diffs: Iterable[int], subject_vm_diffs: Iterable[int]) -> dict[str, Any]:
    body = [int(value) for value in body_diffs]
    svm = [int(value) for value in subject_vm_diffs]
    if len(body) != len(svm):
        raise ValueError("BODY and SubjectVM pair-contrast arrays must align")
    if any(value < 0 for value in body + svm):
        raise ValueError("pair contrast counts must be non-negative")
    count = len(body)
    body_nonzero = sum(value > 0 for value in body)
    svm_nonzero = sum(value > 0 for value in svm)
    any_nonzero = sum(a > 0 or b > 0 for a, b in zip(body, svm, strict=True))
    if count == 0:
        status = NO_PAIR
    elif any_nonzero == 0:
        status = ZERO_CONTRAST
    else:
        status = NONZERO_CONTRAST
    return {
        "status": status,
        "canonical_pair_event_count": count,
        "body_nonzero_pair_count": body_nonzero,
        "subject_vm_nonzero_pair_count": svm_nonzero,
        "any_direct_contrast_pair_count": any_nonzero,
        "exact_clone_pair_count": count - any_nonzero,
        "body_nonzero_fraction": (body_nonzero / count if count else None),
        "subject_vm_nonzero_fraction": (svm_nonzero / count if count else None),
        "any_direct_contrast_fraction": (any_nonzero / count if count else None),
        "adequacy_threshold": None,
        "adequacy_claim": False,
        "fitness_effect_claim": False,
        "selection_qualification": False,
        "V7_authorized": False,
        "next_component": NEXT_REVIEW,
    }


def _source_paths() -> tuple[str, ...]:
    base = "studies/heredity_local_reciprocal_heritable_contrast_supply_v1"
    return (
        "docs/迭代/v0.482_heritable_diversity_generation_local_mixing_source-first审查.md",
        "docs/迭代/v0.483_fresh_local_reciprocal_heritable_contrast_supply预注册.md",
        "docs/alignment/SUBJECT_GENOME_DEVELOPMENT_AUTHORITY.md",
        "studies/heredity_diversity_generation_local_mixing_review_v1/review.json",
        "studies/heredity_local_reciprocal_reproduction_opportunity_v1/result_summary.json",
        "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py",
        f"{base}/README.md",
        f"{base}/LOCAL_RUN_COMMANDS.md",
        f"{base}/study.json",
        f"{base}/fresh_seed_audit.json",
        f"{base}/contract.py",
        f"{base}/run_audit.py",
        f"{base}/independent_assessment.py",
        f"{base}/test_contract.py",
        "configs/mvp_small.json",
        "src/se/cfg.py",
        "src/se/evolution/lifecycle.py",
        "src/se/runtime/birth_runtime.py",
        "src/se/runtime/reproduction_pairing.py",
        "src/se/runtime/sim.py",
        "src/se/subject_vm/storage.py",
    )


def _load_fresh_audit() -> dict[str, Any]:
    path = STUDY / "fresh_seed_audit.json"
    if file_sha256(path) != FRESH_AUDIT_SHA256:
        raise ValueError("fresh seed audit identity drift")
    payload = json.loads(path.read_text())
    if payload.get("status") != "PASS" or payload.get("candidate_seeds") != list(SEEDS):
        raise ValueError("fresh seed audit did not freeze the expected panel")
    if payload.get("historical_science_used_for_seed_selection") is not False:
        raise ValueError("fresh seed selection read scientific outcomes")
    if int(payload.get("simulation_runs_during_audit", -1)) != 0 or int(payload.get("simulation_step_calls_during_audit", -1)) != 0:
        raise ValueError("freshness audit executed a Simulation")
    return payload


def _verify_parent_review(project: Path) -> None:
    path = project / "studies/heredity_diversity_generation_local_mixing_review_v1/review.json"
    if file_sha256(path) != PARENT_REVIEW_FILE_SHA256:
        raise ValueError("parent diversity/mixing review file drift")
    payload = json.loads(path.read_text())
    if payload.get("review_canonical_sha256") != PARENT_REVIEW_CANONICAL_SHA256:
        raise ValueError("parent diversity/mixing review canonical identity drift")


def build_target(project: Path = PROJECT) -> dict[str, Any]:
    audit = _load_fresh_audit()
    _verify_parent_review(project)
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "PREREGISTRATION",
        "parent_experiment_id": "PREREGISTER_FRESH_LOCAL_RECIPROCAL_HERITABLE_CONTRAST_SUPPLY_AUDIT",
        "runtime_version": "0.276.0",
        "fresh_source_panel": {
            "selected_family": "407xxx",
            "seeds": list(SEEDS),
            "source_count": len(SEEDS),
            "fresh_seed_audit_file_sha256": FRESH_AUDIT_SHA256,
            "outcome_independent": True,
            "source_replacement": False,
            "adaptive_extension": False,
            "run_until_k": False,
        },
        "baseline_context": {
            "config": "configs/mvp_small.json",
            "world_override": {"initial_entities": 24, "max_entities": 64},
            "grid": [64, 64],
            "periodic": True,
            "subject_vm_source": "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py::subject_vm_config/randomize_graph_structure",
            "thought_event_capacity_per_subject": 64,
            "thought_event_retention_ticks": 48,
            "runtime_reproduction_genetic_exchange_schema": PAIRING_DISABLED_SCHEMA,
            "environment_or_density_retuning": False,
            "movement_or_birth_placement_retuning": False,
        },
        "observer_contract": {
            "prospective_pairing_schema": PAIRING_ENABLED_SCHEMA,
            "production_pairing_transform": "src/se/runtime/reproduction_pairing.py::apply_reproduction_genetic_exchange",
            "observer_seam": "src/se/runtime/sim.py global prepare_birth_requests after ordinary accepted BirthRequestPlan is frozen",
            "returns_original_birth_request_plan": True,
            "runtime_genetic_parentage_writes": 0,
            "runtime_changes": 0,
            "ecology_changes": 0,
            "pair_selection_reads_body_genotype": False,
            "pair_selection_reads_subject_vm_structure": False,
            "pair_selection_reads_legacy_lineage": False,
            "pair_selection_reads_fitness_goal_or_probe": False,
            "contrast_read_only_after_prospective_parentage_frozen": True,
            "all_canonical_pairs_across_all_fixed_ticks_recorded": True,
            "sparse_parentage_rows_per_canonical_pair_expected": 2,
            "canonical_pair_deduplicated_by_stable_parent_identity": True,
        },
        "measurement_contract": {
            "body_metric": "count_nonzero(parent_a_genotype != parent_b_genotype)",
            "expected_body_genotype_width": EXPECTED_BODY_GENOTYPE_WIDTH,
            "subject_vm_metric": "sum count_nonzero across SubjectVMStorage.structural_array_names() parent rows",
            "expected_subject_vm_structural_width": EXPECTED_SUBJECT_VM_STRUCTURAL_WIDTH,
            "learned_delta_dynamic_state_excluded": True,
            "primary_pair_event_unit": "one canonical stable parent pair at one accepted-reproduction tick, counted once despite two reciprocal birth overrides",
            "legacy_lineage_role": "DESCRIPTIVE_SIDECAR_ONLY",
            "descriptive_fields": ["same_legacy_lineage", "parent_generation", "periodic_chebyshev_cell_distance"],
        },
        "panel_contract": {
            "ticks_per_source": TICKS,
            "maximum_total_world_steps": MAXIMUM_TOTAL_WORLD_STEPS,
            "one_world_per_source": True,
            "branch_worlds": 0,
            "dense_auxiliary": False,
            "source_replacement": False,
            "adaptive_extension": False,
            "run_until_k": False,
            "posthoc_adequacy_threshold": False,
        },
        "classification_contract": {
            "zero_pair": NO_PAIR,
            "pairs_all_exact_clone": ZERO_CONTRAST,
            "any_pair_direct_contrast_nonzero": NONZERO_CONTRAST,
            "nonzero_does_not_mean_adequate": True,
            "all_statuses_route_to": NEXT_REVIEW,
            "automatic_mechanism_change": False,
            "fitness_effect_test": False,
            "selection_qualification": False,
            "V7_authorized": False,
        },
        "execution_contract": {
            "result_root": str(RESULT_ROOT),
            "result_root_absent_at_freeze": not RESULT_ROOT.exists(),
            "single_use_result_root": True,
            "single_use_seed_final_dirs": True,
            "partial_prefix": "_partial_seed_",
            "final_prefix": "seed_",
            "source_process_isolation": True,
            "max_workers_allowed": [0, 16],
            "worker_count_scientific_identity": False,
            "runner_scientific_assessment": False,
            "independent_raw_only_assessment": True,
            "automatic_resume_rerun_overwrite": False,
        },
        "preregistration_execution_audit": {
            "simulation_runs": 0,
            "simulation_step_calls": 0,
            "fresh_worlds_executed": 0,
            "future_result_root_created": False,
        },
        "claim_boundary": "Fresh fixed-budget observer-only direct heritable-contrast supply audit preregistration. It does not execute the 407xxx panel, enable runtime recombination, define an adequacy threshold, test fitness effect, authorize environment/mutation/donor/search/preference/dispersal/latent ownership changes, or qualify Selection/V7.",
        "source_identity": [
            {"path": relative, "sha256": file_sha256(project / relative)}
            for relative in _source_paths()
        ],
    }
    if not unsigned["execution_contract"]["result_root_absent_at_freeze"]:
        raise FileExistsError("future result root already exists before preregistration freeze")
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(target: Path, project: Path = PROJECT) -> dict[str, Any]:
    payload = json.loads(target.read_text())
    if payload.get("schema") != TARGET_SCHEMA or payload.get("study_id") != STUDY_ID:
        raise ValueError("target schema/study mismatch")
    canonical = payload.get("canonical_sha256")
    if canonical_sha256({k: v for k, v in payload.items() if k != "canonical_sha256"}) != canonical:
        raise ValueError("target canonical checksum mismatch")
    panel = payload["fresh_source_panel"]
    if panel["seeds"] != list(SEEDS) or panel["source_count"] != len(SEEDS):
        raise ValueError("target fresh panel drift")
    if payload["panel_contract"]["ticks_per_source"] != TICKS or payload["panel_contract"]["maximum_total_world_steps"] != MAXIMUM_TOTAL_WORLD_STEPS:
        raise ValueError("target fixed panel budget drift")
    measure = payload["measurement_contract"]
    if measure["expected_body_genotype_width"] != EXPECTED_BODY_GENOTYPE_WIDTH or measure["expected_subject_vm_structural_width"] != EXPECTED_SUBJECT_VM_STRUCTURAL_WIDTH:
        raise ValueError("target direct contrast shape drift")
    if payload["panel_contract"]["posthoc_adequacy_threshold"] is not False:
        raise ValueError("target cannot define posthoc adequacy")
    for item in payload["source_identity"]:
        path = project / item["path"]
        if not path.is_file() or file_sha256(path) != item["sha256"]:
            raise ValueError(f"target source identity mismatch: {item['path']}")
    return {
        "target_sha256": canonical,
        "source_count": len(SEEDS),
        "source_identity_count": len(payload["source_identity"]),
        "ticks_per_source": TICKS,
        "maximum_total_world_steps": MAXIMUM_TOTAL_WORLD_STEPS,
        "result_root": payload["execution_contract"]["result_root"],
    }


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
    if args.command == "write-target":
        output = args.output.resolve()
        if output.exists():
            raise FileExistsError("target already exists; immutable preregistration refuses overwrite")
        payload = build_target(args.project.resolve())
        output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
        print(json.dumps({"target_sha256": payload["canonical_sha256"], "target_file_sha256": file_sha256(output), "source_identity_count": len(payload["source_identity"]), "result_root_absent_at_freeze": payload["execution_contract"]["result_root_absent_at_freeze"]}, ensure_ascii=False))
        return
    print(json.dumps(verify_target(args.target.resolve(), args.project.resolve()), ensure_ascii=False))


if __name__ == "__main__":
    main()
