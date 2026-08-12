"""Independent selection replication for F1-v14 causal-ancestry lifetime learning.

This module does not change SubjectVM/runtime semantics.  It freezes an unused
seed panel before execution, reuses the already-qualified F1-v14 runner, keeps
one seed as the resumable shard unit, and performs a result-blind offline
selection assessment after all eight independent seeds are complete.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
import shutil
import zipfile
from pathlib import Path
from statistics import median
from typing import Any

from .catalytic_feedback_network_incubation_f1 import (
    ARMS,
    DEVELOPMENT_SCHEMA as F1_V14_DEVELOPMENT_SCHEMA,
    run_development,
)

TARGET_SCHEMA = "se-catalytic-feedback-network-incubation-f1-selection-replication-target-v1"
SEED_RESULT_SCHEMA = "se-catalytic-feedback-network-incubation-f1-selection-replication-seed-v1"
SUMMARY_SCHEMA = "se-catalytic-feedback-network-incubation-f1-selection-replication-summary-v1"
ASSESSMENT_SCHEMA = "se-catalytic-feedback-network-incubation-f1-selection-replication-assessment-v1"
STATUS_SCHEMA = "se-catalytic-feedback-network-incubation-f1-selection-replication-status-v1"
PACK_SCHEMA = "se-catalytic-feedback-network-incubation-f1-selection-replication-pack-v1"

FROZEN_SEEDS = tuple(range(6201, 6209))
FROZEN_CYCLES = 1024
FROZEN_POPULATION_SCALE = 8
FROZEN_EXPERIENCE_DENSITY = 2
FROZEN_FOUNDERS = 512
FROZEN_OBJECTS_PER_CYCLE = 256
SCREEN_SEEDS = tuple(range(5201, 5209))
SCREEN_RESULT_SHA256 = "3103ce844b2101cf1b86bda7a1730ba27cd0a82a63929de8d23ee9d38ac92dc4"
SCREEN_ACTION_DIVERGENCE_FRACTION = 4508 / 144586
V13_ACTION_DIVERGENCE_FRACTION = 3849 / 140642
CLEAN_V7_ACTION_DIVERGENCE_FRACTION = 3072 / 167917

REQUIRED_POSITIVE_ALIVE_SEEDS = 6
REQUIRED_POSITIVE_BIRTH_SEEDS = 6


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def _project_root(path: Path) -> Path:
    resolved = path.resolve()
    for candidate in (resolved.parent, *resolved.parents):
        if (candidate / "pyproject.toml").is_file() and (candidate / "src" / "se").is_dir():
            return candidate
    raise ValueError(f"cannot locate project root for {path}")


def target_payload(*, project_root: Path) -> dict[str, Any]:
    f1_source = project_root / "src/se/experiments/catalytic_feedback_network_incubation_f1.py"
    return {
        "schema": TARGET_SCHEMA,
        "stage": "FB-F1R",
        "protocol": "independent-causal-ancestry-selection-replication-v1",
        "source_development_schema": F1_V14_DEVELOPMENT_SCHEMA,
        "source_f1_sha256": _sha256(f1_source),
        "screen_evidence": {
            "seeds": list(SCREEN_SEEDS),
            "result_sha256": SCREEN_RESULT_SHA256,
            "action_divergence_fraction": SCREEN_ACTION_DIVERGENCE_FRACTION,
            "alive_positive_sources": 6,
            "birth_positive_sources": 6,
            "resource_positive_sources": 5,
            "alive_median": 7.0,
            "birth_median": 35.5,
            "resource_median": 96.11131398325597,
        },
        "formal_panel": {
            "seeds": list(FROZEN_SEEDS),
            "seed_derivation": "screen-seed-plus-1000-v1",
            "screen_seed_overlap": False,
            "cycles": FROZEN_CYCLES,
            "population_scale": FROZEN_POPULATION_SCALE,
            "founders": FROZEN_FOUNDERS,
            "objects_per_cycle": FROZEN_OBJECTS_PER_CYCLE,
            "experience_density": FROZEN_EXPERIENCE_DENSITY,
            "backend_rule": "founders>=500 => auto",
            "max_workers_required_for_run_all": True,
            "extension_after_results": False,
        },
        "selection_gate": {
            "minimum_positive_alive_sources": REQUIRED_POSITIVE_ALIVE_SEEDS,
            "minimum_positive_birth_sources": REQUIRED_POSITIVE_BIRTH_SEEDS,
            "require_positive_alive_median": True,
            "require_positive_birth_median": True,
            "require_positive_resource_median": True,
            "resource_positive_source_count_is_descriptive_only": True,
            "action_divergence_must_be_nonzero_in_every_seed": True,
            "screen_or_v13_fraction_is_not_a_tunable_threshold": True,
        },
        "hard_mechanism_gate": {
            "all_eight_actions_both_arms": True,
            "ancestry_audit_schema": "observer-sampled-policy-causal-eligibility-v2",
            "decision_schema": "sampled-categorical-causal-ancestry-score-v1",
            "commit_after_categorical_sample": True,
            "sampled_action_fact_consumer": True,
            "current_policy_reentry_consumer": False,
            "world_outcome_consumer": False,
            "feedback_consumer": False,
            "phase_or_event_identity": False,
            "reward_or_value_semantics": False,
            "intact_requires_marked_causal_edges": True,
            "intact_requires_edge_updates": True,
            "interaction_actual_equals_exchangeable": True,
            "interaction_slot_mismatch_zero": True,
            "full_shadow_action_exact": 1.0,
            "full_shadow_modulation_exact": 1.0,
            "direct_route_changed_modulation": 1.0,
            "direct_route_changed_action": 1.0,
        },
        "decision_rule": {
            "qualified": (
                "All hard mechanism gates pass; every seed has nonzero paired Action mediation; "
                "alive and births are positive in at least 6/8 independent seeds; median alive, "
                "births and original-responder resource gain are all positive."
            ),
            "if_mediation_without_selection": (
                "Freeze sampled-policy causal ancestry; STOP-CREDIT-STRUCTURE-EXPANSION and move "
                "to selection/world-consequence identifiability without retuning credit parameters."
            ),
            "if_qualified": (
                "Qualify replicated F1 lifetime-plasticity selection advantage only.  This does not "
                "qualify reinforcement learning, ThoughtEvent attribution, propagated knowledge, "
                "scalar value, or inherited acquired content."
            ),
        },
        "forbidden_after_results": [
            "drop or replace seeds",
            "extend horizon",
            "increase experience density",
            "retune temporal decay or mix",
            "retune categorical score or temperature",
            "increase ancestry depth",
            "add response-specific credit slots",
            "add historical selector",
            "use A7/K3/reward/value",
            "narrow eight-Action space",
        ],
    }


def generate_target(path: Path) -> dict[str, Any]:
    root = _project_root(path)
    payload = target_payload(project_root=root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload


def verify_target(path: Path) -> dict[str, Any]:
    root = _project_root(path)
    actual = json.loads(path.read_text(encoding="utf-8"))
    expected = target_payload(project_root=root)
    checks = {
        "target_exact": actual == expected,
        "source_schema_v14": F1_V14_DEVELOPMENT_SCHEMA == "se-catalytic-feedback-network-incubation-f1-development-v14",
        "formal_seeds_exact": tuple(actual.get("formal_panel", {}).get("seeds", ())) == FROZEN_SEEDS,
        "formal_seeds_disjoint_screen": not bool(set(FROZEN_SEEDS) & set(SCREEN_SEEDS)),
        "formal_scale_exact": actual.get("formal_panel", {}).get("founders") == FROZEN_FOUNDERS,
        "formal_cycles_exact": actual.get("formal_panel", {}).get("cycles") == FROZEN_CYCLES,
        "formal_density_exact": actual.get("formal_panel", {}).get("experience_density") == FROZEN_EXPERIENCE_DENSITY,
        "no_result_adaptive_extension": actual.get("formal_panel", {}).get("extension_after_results") is False,
    }
    return {
        "schema": "se-catalytic-feedback-network-incubation-f1-selection-replication-target-verification-v1",
        "target": str(path),
        "target_sha256": _sha256(path),
        "checks": checks,
        "passed": all(checks.values()),
    }


def _seed_result_path(output_root: Path, seed: int) -> Path:
    return output_root / "seeds" / f"seed_{int(seed)}.json"


def _validate_seed_result(
    payload: dict[str, Any], *, seed: int, target_sha256: str | None = None
) -> tuple[bool, list[str]]:
    errors: list[str] = []
    if payload.get("schema") != SEED_RESULT_SCHEMA:
        errors.append("schema")
    if payload.get("source_development_schema") != F1_V14_DEVELOPMENT_SCHEMA:
        errors.append("source_development_schema")
    if payload.get("seed") != int(seed):
        errors.append("seed")
    if target_sha256 is not None and payload.get("target_sha256") != target_sha256:
        errors.append("target_sha256")
    raw = payload.get("result")
    if not isinstance(raw, dict):
        errors.append("result")
        return False, errors
    if raw.get("seeds") != [int(seed)]:
        errors.append("raw_seeds")
    params = raw.get("parameters", {})
    if params.get("founders") != FROZEN_FOUNDERS:
        errors.append("founders")
    if params.get("cycles") != FROZEN_CYCLES:
        errors.append("cycles")
    if params.get("objects_per_cycle") != FROZEN_OBJECTS_PER_CYCLE:
        errors.append("objects_per_cycle")
    if params.get("experience_density_multiplier") != FROZEN_EXPERIENCE_DENSITY:
        errors.append("experience_density_multiplier")
    return not errors, errors


def run_seed(*, target: Path, output_root: Path, seed: int, overwrite: bool = False) -> dict[str, Any]:
    verification = verify_target(target)
    if not verification["passed"]:
        raise ValueError(f"replication target invalid: {verification}")
    if int(seed) not in FROZEN_SEEDS:
        raise ValueError(f"seed {seed} is outside frozen replication panel")
    output = _seed_result_path(output_root, seed)
    if output.is_file() and not overwrite:
        existing = json.loads(output.read_text(encoding="utf-8"))
        valid, errors = _validate_seed_result(existing, seed=seed, target_sha256=verification["target_sha256"])
        if not valid:
            raise ValueError(f"existing seed result invalid and will not be overwritten: {errors}")
        return {"seed": int(seed), "status": "already-complete", "output": str(output)}

    output.parent.mkdir(parents=True, exist_ok=True)
    raw_output = output.parent / f"seed_{int(seed)}.raw.tmp.json"
    runtime_root = raw_output.parent / f"{raw_output.stem}_runtime"
    if raw_output.exists():
        raw_output.unlink()
    if runtime_root.exists():
        shutil.rmtree(runtime_root)
    raw = run_development(
        seeds=(int(seed),),
        output=raw_output,
        cycles=FROZEN_CYCLES,
        max_workers=1,
        population_scale=FROZEN_POPULATION_SCALE,
        experience_density_multiplier=FROZEN_EXPERIENCE_DENSITY,
    )
    wrapped = {
        "schema": SEED_RESULT_SCHEMA,
        "formal_evidence": True,
        "target_sha256": verification["target_sha256"],
        "source_development_schema": raw["schema"],
        "seed": int(seed),
        "result": raw,
    }
    valid, errors = _validate_seed_result(wrapped, seed=seed, target_sha256=verification["target_sha256"])
    if not valid:
        raise RuntimeError(f"new seed result failed identity validation: {errors}")
    output.write_text(json.dumps(wrapped, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    raw_output.unlink(missing_ok=True)
    if runtime_root.exists():
        shutil.rmtree(runtime_root)
    return {"seed": int(seed), "status": "complete", "output": str(output), "sha256": _sha256(output)}


def _run_seed_worker(job: tuple[str, str, int]) -> dict[str, Any]:
    target_text, root_text, seed = job
    return run_seed(target=Path(target_text), output_root=Path(root_text), seed=int(seed))


def run_all(*, target: Path, output_root: Path, max_workers: int) -> dict[str, Any]:
    if max_workers < 1:
        raise ValueError("max_workers must be positive")
    verification = verify_target(target)
    if not verification["passed"]:
        raise ValueError(f"replication target invalid: {verification}")
    pending: list[int] = []
    complete: list[int] = []
    for seed in FROZEN_SEEDS:
        path = _seed_result_path(output_root, seed)
        if not path.is_file():
            pending.append(seed)
            continue
        payload = json.loads(path.read_text(encoding="utf-8"))
        valid, errors = _validate_seed_result(payload, seed=seed, target_sha256=verification["target_sha256"])
        if not valid:
            raise ValueError(f"seed {seed} result invalid: {errors}")
        complete.append(seed)
    jobs = [(str(target), str(output_root), seed) for seed in pending]
    results: list[dict[str, Any]] = []
    if jobs:
        with ProcessPoolExecutor(max_workers=min(max_workers, len(jobs))) as pool:
            results = list(pool.map(_run_seed_worker, jobs))
    return {
        "schema": "se-catalytic-feedback-network-incubation-f1-selection-replication-run-all-v1",
        "target_sha256": verification["target_sha256"],
        "already_complete_seeds": complete,
        "executed_seeds": [row["seed"] for row in results],
        "max_workers": int(max_workers),
    }


def status(*, target: Path, output_root: Path) -> dict[str, Any]:
    verification = verify_target(target)
    rows: list[dict[str, Any]] = []
    for seed in FROZEN_SEEDS:
        path = _seed_result_path(output_root, seed)
        if not path.is_file():
            rows.append({"seed": seed, "complete": False, "reason": "missing"})
            continue
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
            valid, errors = _validate_seed_result(payload, seed=seed, target_sha256=verification["target_sha256"])
        except Exception as exc:  # pragma: no cover - defensive status path
            valid, errors = False, [f"parse:{type(exc).__name__}"]
        rows.append({
            "seed": seed,
            "complete": bool(valid),
            "reason": None if valid else ",".join(errors),
            "sha256": _sha256(path) if valid else None,
        })
    complete = sum(bool(row["complete"]) for row in rows)
    result = {
        "schema": STATUS_SCHEMA,
        "formal_evidence": True,
        "target_valid": bool(verification["passed"]),
        "target_sha256": verification["target_sha256"],
        "required_seed_count": len(FROZEN_SEEDS),
        "complete_seed_count": complete,
        "ready_to_assemble": bool(verification["passed"] and complete == len(FROZEN_SEEDS)),
        "seeds": rows,
    }
    output_root.mkdir(parents=True, exist_ok=True)
    (output_root / "status.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


def _record_gate(record: dict[str, Any], *, intact: bool) -> dict[str, bool]:
    audit = record["sampled_policy_causal_eligibility_audit"]
    specificity = record["feedback_modulation_specificity_audit"]
    helper = record["study_helper"]
    gate = {
        "requested_backend_auto": record["requested_backend"] == "auto",
        "all_eight_actions_observed": int(record["actions_observed"]) == 8,
        "staging_geometry_clear": bool(helper["staging_geometry_contact_clear"]),
        "decision_audit_schema": audit["schema"] == "observer-sampled-policy-causal-eligibility-v2",
        "decision_schema": audit["decision_eligibility_schema"] == "sampled-categorical-causal-ancestry-score-v1",
        "commit_after_categorical_sample": bool(audit["commit_after_categorical_sample"]),
        "sampled_action_fact_consumer": bool(audit["sampled_action_fact_consumer"]),
        "current_policy_reentry_absent": not bool(audit["current_policy_reentry_consumer"]),
        "world_outcome_absent": not bool(audit["world_outcome_consumer"]),
        "feedback_absent": not bool(audit["feedback_consumer"]),
        "phase_or_event_identity_absent": not bool(audit["phase_or_event_identity"]),
        "reward_or_value_absent": not bool(audit["reward_or_value_semantics"]),
        "routing_actual_equals_exchangeable": abs(float(specificity["interaction_direct_route_fraction_of_reception"]) - float(specificity["interaction_exchangeable_coordinate_route_fraction_of_reception"])) <= 1e-12,
        "routing_slot_mismatch_zero": float(specificity["interaction_slot_mismatch_fraction_given_structural_route"]) == 0.0,
        "full_shadow_action_exact": float(specificity["full_shadow_action_exact_fraction"]) == 1.0,
        "full_shadow_modulation_exact": float(specificity["full_shadow_modulation_exact_fraction"]) == 1.0,
        "direct_changes_modulation": float(specificity["interaction_changed_graph_modulation_fraction_of_direct"]) == 1.0,
        "direct_changes_action": float(specificity["interaction_changed_action_potential_fraction_of_direct"]) == 1.0,
    }
    if intact:
        gate["causal_edge_marks_nonzero"] = int(audit["marked_causal_edges"]) > 0
        gate["edge_updates_nonzero"] = int(record["feedback_plasticity_accounting"]["updated_edges"]) > 0
    return gate


def assemble(*, target: Path, output_root: Path, output: Path) -> dict[str, Any]:
    st = status(target=target, output_root=output_root)
    if not st["ready_to_assemble"]:
        raise ValueError("replication panel is incomplete or invalid")
    seeds: list[dict[str, Any]] = []
    for seed in FROZEN_SEEDS:
        wrapped = json.loads(_seed_result_path(output_root, seed).read_text(encoding="utf-8"))
        raw = wrapped["result"]
        records = {row["arm"]: row for row in raw["records"]}
        intact = records[ARMS[0]]
        cut = records[ARMS[1]]
        paired = raw["paired_summary"][str(seed)]
        intact_gate = _record_gate(intact, intact=True)
        cut_gate = _record_gate(cut, intact=False)
        seeds.append({
            "seed": seed,
            "source_sha256": _sha256(_seed_result_path(output_root, seed)),
            "hard_gate_passed": all(intact_gate.values()) and all(cut_gate.values()) and bool(paired["both_arms_all_eight_actions_observed"]),
            "intact_gate": intact_gate,
            "cut_gate": cut_gate,
            "paired": {
                "shared_slots": int(paired["paired_response_shared_slots"]),
                "action_divergences": int(paired["paired_response_action_divergences"]),
                "action_divergence_fraction": float(paired["paired_response_action_divergence_fraction"]),
                "intact_minus_cut_final_alive": int(paired["intact_minus_cut_final_alive"]),
                "intact_minus_cut_births": int(paired["intact_minus_cut_births"]),
                "intact_minus_cut_original_responder_resource_gain": float(paired["intact_minus_cut_original_responder_resource_gain"]),
                "intact_lifetime_updates": int(paired["intact_lifetime_updates"]),
                "intact_l1_delta": float(paired["intact_l1_delta"]),
            },
            "intact_causal_ancestry": {
                "eligible_causal_edges": int(intact["sampled_policy_causal_eligibility_audit"]["eligible_causal_edges"]),
                "marked_causal_edges": int(intact["sampled_policy_causal_eligibility_audit"]["marked_causal_edges"]),
                "marked_fraction_of_eligible_causal_edges": float(intact["sampled_policy_causal_eligibility_audit"]["marked_fraction_of_eligible_causal_edges"]),
                "updated_edges": int(intact["feedback_plasticity_accounting"]["updated_edges"]),
            },
        })
    payload = {
        "schema": SUMMARY_SCHEMA,
        "formal_evidence": True,
        "target_sha256": st["target_sha256"],
        "source_development_schema": F1_V14_DEVELOPMENT_SCHEMA,
        "seeds": seeds,
        "claim_boundary": (
            "Independent replication of F1-v14 lifetime-plasticity mediation and ecological selection direction. "
            "This summary cannot by itself qualify reinforcement learning, ThoughtEvent attribution, propagated "
            "knowledge, scalar value, or inherited acquired content."
        ),
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload


def assess(summary: dict[str, Any]) -> dict[str, Any]:
    if summary.get("schema") != SUMMARY_SCHEMA:
        raise ValueError(f"unexpected summary schema: {summary.get('schema')!r}")
    rows = summary["seeds"]
    if [int(row["seed"]) for row in rows] != list(FROZEN_SEEDS):
        raise ValueError("replication summary seed panel differs from frozen target")
    hard = all(bool(row["hard_gate_passed"]) for row in rows)
    shared = sum(int(row["paired"]["shared_slots"]) for row in rows)
    divergences = sum(int(row["paired"]["action_divergences"]) for row in rows)
    divergence_fraction = float(divergences / shared) if shared else 0.0
    per_seed_nonzero_mediation = [int(row["paired"]["action_divergences"]) > 0 for row in rows]
    alive = [int(row["paired"]["intact_minus_cut_final_alive"]) for row in rows]
    births = [int(row["paired"]["intact_minus_cut_births"]) for row in rows]
    resource = [float(row["paired"]["intact_minus_cut_original_responder_resource_gain"]) for row in rows]
    selection_checks = {
        "all_hard_mechanism_gates": hard,
        "all_seeds_nonzero_action_mediation": all(per_seed_nonzero_mediation),
        "positive_alive_sources_at_least_6_of_8": sum(value > 0 for value in alive) >= REQUIRED_POSITIVE_ALIVE_SEEDS,
        "positive_birth_sources_at_least_6_of_8": sum(value > 0 for value in births) >= REQUIRED_POSITIVE_BIRTH_SEEDS,
        "median_alive_positive": median(alive) > 0,
        "median_births_positive": median(births) > 0,
        "median_resource_gain_positive": median(resource) > 0.0,
    }
    qualified = all(selection_checks.values())
    if not hard:
        status_text = "MECHANISM-GATE-FAILED"
    elif not all(per_seed_nonzero_mediation):
        status_text = "MEDIATION-NOT-REPLICATED"
    elif qualified:
        status_text = "QUALIFIED-REPLICATED-F1-LIFETIME-PLASTICITY-SELECTION-ADVANTAGE"
    else:
        status_text = "MEDIATION-REPLICATED-SELECTION-DIRECTION-NOT-QUALIFIED"
    return {
        "schema": ASSESSMENT_SCHEMA,
        "formal_evidence": True,
        "status": status_text,
        "qualified": bool(qualified),
        "selection_checks": selection_checks,
        "aggregate": {
            "shared_slots": shared,
            "action_divergences": divergences,
            "action_divergence_fraction": divergence_fraction,
            "screen_v14_action_divergence_fraction": SCREEN_ACTION_DIVERGENCE_FRACTION,
            "v13_action_divergence_fraction": V13_ACTION_DIVERGENCE_FRACTION,
            "clean_v7_action_divergence_fraction": CLEAN_V7_ACTION_DIVERGENCE_FRACTION,
            "positive_alive_sources": sum(value > 0 for value in alive),
            "positive_birth_sources": sum(value > 0 for value in births),
            "positive_resource_sources": sum(value > 0 for value in resource),
            "alive_median": median(alive),
            "birth_median": median(births),
            "resource_gain_median": median(resource),
            "alive_sum": sum(alive),
            "births_sum": sum(births),
            "resource_gain_sum": sum(resource),
        },
        "by_seed": [
            {
                "seed": int(row["seed"]),
                **row["paired"],
                "hard_gate_passed": bool(row["hard_gate_passed"]),
            }
            for row in rows
        ],
        "decision": (
            "Replicated lifetime-plasticity selection advantage qualified. Freeze sampled-policy causal ancestry; "
            "next attribution work may proceed upward without adding credit structure."
            if qualified
            else "Do not expand sampled-policy credit structure. If hard mechanism and mediation gates pass but selection direction fails, move to selection/world-consequence identifiability."
        ),
        "claim_boundary": summary["claim_boundary"],
    }


def assess_file(*, summary_path: Path, output: Path) -> dict[str, Any]:
    payload = assess(json.loads(summary_path.read_text(encoding="utf-8")))
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload


def pack_final(*, target: Path, output_root: Path, summary: Path, assessment: Path, output: Path) -> dict[str, Any]:
    st = status(target=target, output_root=output_root)
    if not st["ready_to_assemble"]:
        raise ValueError("cannot pack incomplete replication panel")
    summary_payload = json.loads(summary.read_text(encoding="utf-8"))
    assessment_payload = json.loads(assessment.read_text(encoding="utf-8"))
    if summary_payload.get("schema") != SUMMARY_SCHEMA or assessment_payload.get("schema") != ASSESSMENT_SCHEMA:
        raise ValueError("summary or assessment schema mismatch")
    output.parent.mkdir(parents=True, exist_ok=True)
    manifest = {
        "schema": PACK_SCHEMA,
        "target_sha256": _sha256(target),
        "status_sha256": _sha256(output_root / "status.json"),
        "summary_sha256": _sha256(summary),
        "assessment_sha256": _sha256(assessment),
        "raw_seed_files_omitted_from_lightweight_pack": True,
    }
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(target, "target.json")
        zf.write(output_root / "status.json", "status.json")
        zf.write(summary, "replication_summary.json")
        zf.write(assessment, "assessment.json")
        zf.writestr("PACK_MANIFEST.json", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    manifest["output"] = str(output)
    manifest["output_sha256"] = _sha256(output)
    return manifest


def _write_stdout(payload: dict[str, Any]) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="F1-v14 independent causal-ancestry selection replication")
    sub = parser.add_subparsers(dest="command", required=True)
    g = sub.add_parser("generate-target"); g.add_argument("--output", required=True, type=Path)
    v = sub.add_parser("verify-target"); v.add_argument("--target", required=True, type=Path)
    r = sub.add_parser("run-seed"); r.add_argument("--target", required=True, type=Path); r.add_argument("--output-root", required=True, type=Path); r.add_argument("--seed", required=True, type=int); r.add_argument("--overwrite", action="store_true")
    ra = sub.add_parser("run-all"); ra.add_argument("--target", required=True, type=Path); ra.add_argument("--output-root", required=True, type=Path); ra.add_argument("--max-workers", required=True, type=int)
    s = sub.add_parser("status"); s.add_argument("--target", required=True, type=Path); s.add_argument("--output-root", required=True, type=Path)
    a = sub.add_parser("assemble"); a.add_argument("--target", required=True, type=Path); a.add_argument("--output-root", required=True, type=Path); a.add_argument("--output", required=True, type=Path)
    ass = sub.add_parser("assess"); ass.add_argument("--summary", required=True, type=Path); ass.add_argument("--output", required=True, type=Path)
    p = sub.add_parser("pack-final"); p.add_argument("--target", required=True, type=Path); p.add_argument("--output-root", required=True, type=Path); p.add_argument("--summary", required=True, type=Path); p.add_argument("--assessment", required=True, type=Path); p.add_argument("--output", required=True, type=Path)
    args = parser.parse_args(argv)
    if args.command == "generate-target":
        _write_stdout(generate_target(args.output))
    elif args.command == "verify-target":
        _write_stdout(verify_target(args.target))
    elif args.command == "run-seed":
        _write_stdout(run_seed(target=args.target, output_root=args.output_root, seed=args.seed, overwrite=args.overwrite))
    elif args.command == "run-all":
        _write_stdout(run_all(target=args.target, output_root=args.output_root, max_workers=args.max_workers))
    elif args.command == "status":
        _write_stdout(status(target=args.target, output_root=args.output_root))
    elif args.command == "assemble":
        _write_stdout(assemble(target=args.target, output_root=args.output_root, output=args.output))
    elif args.command == "assess":
        _write_stdout(assess_file(summary_path=args.summary, output=args.output))
    elif args.command == "pack-final":
        _write_stdout(pack_final(target=args.target, output_root=args.output_root, summary=args.summary, assessment=args.assessment, output=args.output))


if __name__ == "__main__":
    main()
