from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
TARGET = PROJECT / "studies/heredity_joint_reproduction_descendant_ancestry_fitness_v1/target.json"
HALT = Path("/home/unkloser/projects/SubjectEvolution-results/heredity_joint_reproduction_descendant_ancestry_fitness_v1/halt_manifest.json")
EXPECTED_TARGET_FILE = "54012618cf9ff65e247352f5809907d1e93441b18010d69c26d78e00bff8d0eb"
EXPECTED_TARGET_CANONICAL = "80e212a194cf14dbdf84fe418293f4709667f9832d9c272f842e69a23054818c"
EXPECTED_HALT_FILE = "53d723a9d4528ee6c39cfaf13ffe73db336c6e494085d226f4ec3d261428303f"
EXPECTED_HALT_CANONICAL = "6db9640c98df96aa08732a46363cf8238f22bfe2b7681519a9b26dca750dd6c8"
NEXT = "REPAIR_AND_PREFLIGHT_CHECKPOINT_COMPATIBLE_JOINT_REPRODUCTION_DESCENDANT_ANCESTRY_RUNNER_V2"


def file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _load_bound() -> tuple[dict[str, Any], dict[str, Any]]:
    if file_sha(TARGET) != EXPECTED_TARGET_FILE:
        raise AssertionError("retired target file drift")
    target = json.loads(TARGET.read_text())
    if target.get("canonical_sha256") != EXPECTED_TARGET_CANONICAL:
        raise AssertionError("retired target canonical drift")
    unsigned = {k: v for k, v in target.items() if k != "canonical_sha256"}
    if canonical_sha(unsigned) != EXPECTED_TARGET_CANONICAL:
        raise AssertionError("retired target payload mismatch")
    if file_sha(HALT) != EXPECTED_HALT_FILE:
        raise AssertionError("halt manifest file drift")
    halt = json.loads(HALT.read_text())
    stored = halt.get("manifest_sha256")
    halt_unsigned = {k: v for k, v in halt.items() if k != "manifest_sha256"}
    if stored != EXPECTED_HALT_CANONICAL or canonical_sha(halt_unsigned) != stored:
        raise AssertionError("halt manifest canonical mismatch")
    return target, halt


def _source_identity(target: dict[str, Any], relative: str) -> str:
    matches = [row["sha256"] for row in target["source_identity"] if row["path"] == relative]
    if len(matches) != 1:
        raise AssertionError(f"target source identity missing/duplicate: {relative}")
    path = PROJECT / relative
    if file_sha(path) != matches[0]:
        raise AssertionError(f"target-bound source drift: {relative}")
    return matches[0]


def _ephemeral_wrapper_identity_probe() -> dict[str, Any]:
    # No Simulation is constructed.  This proves the proposed observer can
    # override the bound resolve attribute while the checkpoint owner's
    # isinstance trust boundary still sees the built-in resolver class.
    import sys
    sys.path.insert(0, str(PROJECT / "src"))
    from se.cfg import load_config
    from se.execution import DeterministicActionConflictResolver

    resolver = DeterministicActionConflictResolver(load_config(PROJECT / "configs/mvp_small.json"))
    original = resolver.resolve
    before = isinstance(resolver, DeterministicActionConflictResolver)

    def recording_resolve(snapshot: Any, intents: Any, harvest_allocator: Any):
        return original(snapshot, intents, harvest_allocator)

    resolver.resolve = recording_resolve  # type: ignore[method-assign]
    during = isinstance(resolver, DeterministicActionConflictResolver)
    resolver.resolve = original  # type: ignore[method-assign]
    after = isinstance(resolver, DeterministicActionConflictResolver)
    restored_bound_method = getattr(resolver.resolve, "__func__", None) is getattr(original, "__func__", None)
    return {
        "before_builtin_identity": before,
        "during_ephemeral_wrapper_builtin_identity": during,
        "after_restore_builtin_identity": after,
        "original_bound_method_restored": restored_bound_method,
        "simulation_constructed": False,
        "simulation_step_calls": 0,
    }


def build_review() -> dict[str, Any]:
    target, halt = _load_bound()
    checkpointing_sha = _source_identity(target, "src/se/runtime/checkpointing.py")
    runner_sha = _source_identity(target, "studies/heredity_joint_reproduction_descendant_ancestry_fitness_v1/run_panel.py")
    checkpointing_text = (PROJECT / "src/se/runtime/checkpointing.py").read_text()
    runner_text = (PROJECT / "studies/heredity_joint_reproduction_descendant_ancestry_fitness_v1/run_panel.py").read_text()
    required_checkpoint_tokens = [
        "if not isinstance(",
        "(DeterministicActionConflictResolver, GpuActionConflictResolver)",
        "full checkpoints currently support only the built-in deterministic",
    ]
    required_runner_tokens = [
        "class RecordingConflictResolver:",
        "source=Simulation(cfg,partial/'common_source',backend='cpu',conflict_resolver=resolver)",
        "source.save_full_checkpoint(rolling)",
    ]
    if any(token not in checkpointing_text for token in required_checkpoint_tokens):
        raise AssertionError("checkpoint trust-boundary source token drift")
    if any(token not in runner_text for token in required_runner_tokens):
        raise AssertionError("retired runner failure-path token drift")
    probe = _ephemeral_wrapper_identity_probe()
    if not all(probe[k] is True for k in (
        "before_builtin_identity",
        "during_ephemeral_wrapper_builtin_identity",
        "after_restore_builtin_identity",
        "original_bound_method_restored",
    )):
        raise AssertionError("ephemeral wrapper identity probe failed")

    review: dict[str, Any] = {
        "schema": "subjectevolution-joint-reproduction-checkpoint-observer-repair-review-v1",
        "evidence_class": "SOURCE_FIRST_MECHANICAL_HALT_REPAIR_REVIEW",
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_supply_runs": 0,
        "partial_scientific_raw_interpreted": False,
        "retired_target": {
            "target_canonical_sha256": EXPECTED_TARGET_CANONICAL,
            "target_file_sha256": EXPECTED_TARGET_FILE,
            "fresh_family": "410xxx",
            "resume_rerun_reassessment_authorized": False,
        },
        "halt_provenance": {
            "halt_manifest_canonical_sha256": EXPECTED_HALT_CANONICAL,
            "halt_manifest_file_sha256": EXPECTED_HALT_FILE,
            "formal_invocation_count": int(halt["formal_invocation_count"]),
            "started_seed_count": int(halt["started_seed_count"]),
            "started_seeds": halt["started_seeds"],
            "final_seed_count": int(halt["final_seed_count"]),
            "partial_seed_count": int(halt["partial_seed_count"]),
            "seed_result_count": int(halt["seed_result_count"]),
            "assessment_exists": bool(halt["assessment_exists"]),
            "failure_stage": halt["failure_stage"],
            "common_failure_message": halt["common_failure_message"],
            "identical_failure_across_started_children": bool(halt["identical_failure_across_started_children"]),
            "unique_child_stderr_sha256": halt["unique_child_stderr_sha256"],
            "scientific_verdict": "NONE_MECHANICAL_HALT_BEFORE_FIRST_WORLD_STEP",
        },
        "source_localization": {
            "checkpointing_source_sha256": checkpointing_sha,
            "retired_runner_source_sha256": runner_sha,
            "checkpoint_owner_rule": "save_full_checkpoint accepts only built-in DeterministicActionConflictResolver/GpuActionConflictResolver instances",
            "retired_runner_violation": "common source injects study-local RecordingConflictResolver before its first rolling save_full_checkpoint",
            "failure_is_shared_runtime_bug": False,
            "failure_is_scientific_negative": False,
            "failure_is_study_observer_checkpoint_compatibility_bug": True,
        },
        "candidate_repairs": [
            {
                "id": "allow-scientific-safe-custom-resolver-in-checkpoint-owner",
                "decision": "REJECT",
                "reason": "Broadens the trusted checkpoint/replay boundary in shared runtime solely to accommodate one study observer; no production need or evidence justifies that trust expansion.",
            },
            {
                "id": "remove-rolling-checkpoint-or-branch-after-scout",
                "decision": "REJECT",
                "reason": "Breaks the v0.491 exact tick-start common-prehistory causal identity and can condition branches after treatment-relevant resolution.",
            },
            {
                "id": "reuse-post-capacity-prepare-birth-request-observer",
                "decision": "REJECT",
                "reason": "Would move exposure back behind independent capacity acceptance and reinstate the estimand error that v0.491 explicitly corrected.",
            },
            {
                "id": "built-in-resolver-with-ephemeral-study-recording-wrapper",
                "decision": "ADMIT_STUDY_LOCAL_REPAIR",
                "reason": "Simulation retains the built-in deterministic resolver object required by checkpointing; only its bound resolve call is temporarily wrapped during one scout step to record immutable snapshot/intents and ordinary candidate order, then restored before any checkpoint write.",
            },
        ],
        "admitted_repair_contract": {
            "shared_runtime_change": False,
            "science_contract_change": False,
            "ecology_or_mate_semantic_change": False,
            "simulation_conflict_resolver_object": "built-in DeterministicActionConflictResolver",
            "observer_scope": "study-local context around scout Simulation.step only",
            "observer_records": ["immutable resolver snapshot", "materialized intents", "ordinary valid reproduction candidate order", "prospective scratch joint plan"],
            "scratch_plan_mutates_runtime": False,
            "resolver_resolve_restored_before_save_full_checkpoint": True,
            "rolling_tick_start_checkpoint_preserved": True,
            "first_effective_joint_event_definition_preserved": True,
            "branch_transaction_difference_preserved": True,
            "ephemeral_wrapper_identity_probe": probe,
        },
        "required_repair_preflight_before_fresh_freeze": {
            "historical_nonfresh_source_only": True,
            "fresh_seed_selection_before_preflight": False,
            "must_construct_simulation_with_builtin_resolver": True,
            "must_save_initial_tick0_full_checkpoint": True,
            "must_run_recording_observer_without_custom_resolver_identity": True,
            "must_restore_resolver_before_each_checkpoint": True,
            "must_verify_disabled_scout_replay_exact_on_shared_semantic_leaf_surface": True,
            "must_verify_prospective_scratch_joint_plan_equals_enabled_landmark_plan": True,
            "scientific_effect_assessment": False,
            "purpose": "mechanical checkpoint/observer/replay plumbing only",
        },
        "fresh_replacement_boundary": {
            "410xxx_permanently_retired": True,
            "old_result_root_permanently_consumed": True,
            "old_log_dir_permanently_consumed": True,
            "new_target_required": True,
            "new_fresh_family_required": True,
            "new_result_root_required": True,
            "new_log_dir_required": True,
            "same_v0491_scientific_estimand_required": True,
            "seed_selection_after_repair_preflight_only": True,
        },
        "decision": {
            "classification": "MECHANICAL_CHECKPOINT_RESOLVER_IDENTITY_HALT_STUDY_LOCAL_EPHEMERAL_BUILTIN_RESOLVER_OBSERVER_REPAIR_ADMITTED",
            "admit_shared_runtime_change": False,
            "admit_study_local_repair": True,
            "scientific_result_from_410xxx": False,
            "selection_qualification": False,
            "V7_authorized": False,
            "next_component": NEXT,
        },
    }
    review["review_canonical_sha256"] = canonical_sha(review)
    return review


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    review = build_review()
    args.output.write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "classification": review["decision"]["classification"],
        "review_canonical_sha256": review["review_canonical_sha256"],
        "file_sha256": file_sha(args.output),
        "next_component": review["decision"]["next_component"],
        "simulation_runs": review["simulation_runs"],
    }, ensure_ascii=False))

if __name__ == "__main__":
    main()
