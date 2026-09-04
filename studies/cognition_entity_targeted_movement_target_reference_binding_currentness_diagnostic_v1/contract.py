from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
OLD_TARGET = PROJECT / "studies/cognition_entity_targeted_movement_request_formation_funnel_diagnostic_v1/target.json"

STUDY_ID = "COGNITION_ENTITY_TARGETED_MOVEMENT_TARGET_REFERENCE_BINDING_CURRENTNESS_DIAGNOSTIC_V1"
TARGET_SCHEMA = "subjectevolution-target-reference-binding-currentness-target-v1"
SEED_RESULT_SCHEMA = "subjectevolution-target-reference-binding-currentness-seed-result-v1"
EXECUTION_SCHEMA = "subjectevolution-target-reference-binding-currentness-execution-v1"
ASSESSMENT_SCHEMA = "subjectevolution-target-reference-binding-currentness-assessment-v1"
ARTIFACT_MANIFEST_SCHEMA = "subjectevolution-target-reference-binding-currentness-artifact-manifest-v1"

SEEDS = tuple(range(422101, 422133))
EXPOSURE_WINDOW_STEPS = 1024
MAXIMUM_TOTAL_WORLD_STEPS = len(SEEDS) * EXPOSURE_WINDOW_STEPS
REFERENCE_AGE_BUCKETS = 24

TRANSACTION_SCHEMA = "local-reciprocal-joint-birth-v1"
ENABLED_NATAL_SCHEMA = "inherited-energy-costed-isotropic-natal-dispersal-v1"
NATAL_MAX_DISTANCE = 4.0
NATAL_ENERGY_PER_DISTANCE = 0.01 / 0.35
ENABLED_MOVEMENT_SCHEMA = "current-observed-entity-targeted-move-social-v1"

RESULT_ROOT = Path(
    "/home/unkloser/projects/SubjectEvolution-results/"
    "cognition_entity_targeted_movement_target_reference_binding_currentness_diagnostic_v1"
)
LOG_ROOT = Path(
    "/home/unkloser/projects/SubjectEvolution-results/"
    "cognition_entity_targeted_movement_target_reference_binding_currentness_diagnostic_v1_logs"
)

BREADTH_METRICS = {
    "move_social_candidate": "move_social_candidate",
    "external_reference_supply": "move_social_external_reference_any",
    "graph_external_selection": "move_social_single_external_selection",
    "same_record_external_selection_present": "move_social_single_external_selected_present",
    "direct_external_bound": "move_social_direct_external_bound",
    "external_bound_all_routes": "move_social_external_bound",
}
CURRENTNESS_METRICS = {
    "external_bound_current_prebind": "move_social_external_bound_current",
    "external_bound_retained_prebind": "move_social_external_bound_retained_only",
    "external_requested": "movement_requested_external",
    "external_current_observed": "movement_current_observed_external",
    "external_valid": "movement_valid_external",
}


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _new_paths() -> tuple[str, ...]:
    f = "studies/cognition_entity_targeted_movement_target_reference_binding_currentness_diagnostic_v1"
    pre = "studies/cognition_entity_targeted_movement_target_reference_binding_currentness_recorder_preflight_v1"
    return (
        "docs/results/SUBJECT_GRAPH_CURRENT_OBSERVED_ENTITY_TARGETED_MOVEMENT_REQUEST_FORMATION_FUNNEL_DIAGNOSTIC.md",
        "docs/迭代/v0.542_current-observed_entity_targeted_move_social_target_reference_supply_lifetime_attribution_source-first审查.md",
        "docs/迭代/v0.543_current-observed_entity_targeted_move_social_target_reference_binding_currentness_recorder机械预检.md",
        "docs/迭代/v0.544_current-observed_entity_targeted_move_social_target_reference_binding_currentness_diagnostic预注册.md",
        f"{pre}/README.md",
        f"{pre}/preflight.json",
        f"{pre}/recorder.py",
        f"{pre}/run_preflight.py",
        f"{pre}/test_contract.py",
        f"{f}/README.md",
        f"{f}/LOCAL_RUN_COMMANDS.md",
        f"{f}/study.json",
        f"{f}/fresh_seed_audit.json",
        f"{f}/design_contract.json",
        f"{f}/preexec_integration.py",
        f"{f}/preexec_integration.json",
        f"{f}/recorder.py",
        f"{f}/contract.py",
        f"{f}/run_panel.py",
        f"{f}/independent_assessment.py",
        f"{f}/test_contract.py",
    )


def source_paths() -> tuple[str, ...]:
    old = json.loads(OLD_TARGET.read_text())
    paths = [str(row["path"]) for row in old["source_identity"]]
    paths.extend(_new_paths())
    return tuple(sorted(set(paths)))


def _unsigned_target() -> dict[str, Any]:
    identities = [
        {"path": path, "sha256": file_sha256(PROJECT / path)} for path in source_paths()
    ]
    return {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "seeds": list(SEEDS),
        "source_count": len(SEEDS),
        "exposure_window_steps": EXPOSURE_WINDOW_STEPS,
        "world_steps_per_source": EXPOSURE_WINDOW_STEPS,
        "maximum_total_world_steps": MAXIMUM_TOTAL_WORLD_STEPS,
        "recording_only": True,
        "same_production_config_and_bearing_cut_as_fresh421": True,
        "breadth_metrics": BREADTH_METRICS,
        "breadth_factor_rule": (
            "Among sources with any MOVE_SOCIAL candidate, compare source support for "
            "same-record external working-set reference supply vs graph exact-one external-slot "
            "selection. Lower support is the scarcer breadth dimension; equal support is a tie."
        ),
        "breadth_tie_rule": "explicit tie; no arbitrary winner",
        "breadth_factor_scope": (
            "Supply-vs-selection primary compares the direct entity-reference-port factors only; "
            "ObjectiveItem continuation and other external binding routes are reported separately "
            "and cannot redefine or rescue the breadth classification."
        ),
        "alternate_binding_routes_reported_separately": True,
        "joint_alignment_metric": "same_record_external_selection_present",
        "currentness_metrics": CURRENTNESS_METRICS,
        "reference_age_bucket_count": REFERENCE_AGE_BUCKETS,
        "self_reference_reported_separately": True,
        "historical_421_assessment_descriptive_only": True,
        "mechanical_5430001_is_scientific_evidence": False,
        "result_root": str(RESULT_ROOT),
        "log_root": str(LOG_ROOT),
        "source_replacement": False,
        "window_extension": False,
        "run_until_positive": False,
        "parameter_changes": False,
        "contact_effect_requalification": False,
        "scientific_assessment_performed": False,
        "selection_qualification": False,
        "V7_authorized": False,
        "source_identity": identities,
    }


def write_target(path: Path) -> dict[str, Any]:
    if path.exists():
        raise FileExistsError("target is immutable; existing target cannot be overwritten")
    unsigned = _unsigned_target()
    target = {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}
    path.write_text(json.dumps(target, ensure_ascii=False, indent=2) + "\n")
    return target


def verify_target(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text())
    digest = data.get("canonical_sha256")
    unsigned = {k: v for k, v in data.items() if k != "canonical_sha256"}
    if data.get("schema") != TARGET_SCHEMA or canonical_sha256(unsigned) != digest:
        raise ValueError("target canonical drift")
    if data.get("seeds") != list(SEEDS) or data.get("source_count") != len(SEEDS):
        raise ValueError("target seed/source drift")
    if (
        data.get("exposure_window_steps") != EXPOSURE_WINDOW_STEPS
        or data.get("maximum_total_world_steps") != MAXIMUM_TOTAL_WORLD_STEPS
    ):
        raise ValueError("target horizon/budget drift")
    if data.get("recording_only") is not True:
        raise ValueError("target recording-only drift")
    if data.get("same_production_config_and_bearing_cut_as_fresh421") is not True:
        raise ValueError("target common-world drift")
    if data.get("breadth_metrics") != BREADTH_METRICS:
        raise ValueError("target breadth metric drift")
    if data.get("currentness_metrics") != CURRENTNESS_METRICS:
        raise ValueError("target currentness metric drift")
    if data.get("alternate_binding_routes_reported_separately") is not True:
        raise ValueError("target alternate-binding-route boundary drift")
    if "cannot redefine or rescue" not in str(data.get("breadth_factor_scope", "")):
        raise ValueError("target breadth-factor scope drift")
    if data.get("reference_age_bucket_count") != REFERENCE_AGE_BUCKETS:
        raise ValueError("target reference-age drift")
    if data.get("result_root") != str(RESULT_ROOT) or data.get("log_root") != str(LOG_ROOT):
        raise ValueError("target root drift")
    if data.get("source_replacement") is not False or data.get("window_extension") is not False:
        raise ValueError("target rescue drift")
    for row in data["source_identity"]:
        if file_sha256(PROJECT / row["path"]) != row["sha256"]:
            raise ValueError(f"source identity drift: {row['path']}")
    return {
        "target_sha256": str(digest),
        "target_file_sha256": file_sha256(path),
        "source_identity_count": len(data["source_identity"]),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("write-target")
    w.add_argument("--target", type=Path, required=True)
    v = sub.add_parser("verify-target")
    v.add_argument("--target", type=Path, required=True)
    args = ap.parse_args()
    result = write_target(args.target) if args.cmd == "write-target" else verify_target(args.target)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
