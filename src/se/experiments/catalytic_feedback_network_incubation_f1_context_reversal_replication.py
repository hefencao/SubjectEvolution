"""Preregistered formal F1-v17 context-reversal plasticity selection panel.

F1-v15 reproduced sampled-policy behavioral mediation but not cross-world
selection direction. F1-v16 then removed cross-world ecological noise with exact
matched intact/write-cut founder pairs in one shared world, yet pair-level
selection still failed its frozen gate. This protocol therefore keeps credit
frozen and adds a result-independent latent context-reversal requirement inside
the same shared-world selection design.

Formal seeds and gates are fixed before any formal seed executes.  Development
smoke uses a disjoint seed namespace from the formal panel.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, replace
import hashlib
import json
import shutil
import zipfile
from pathlib import Path
from statistics import median
from typing import Any

from .catalytic_feedback_network_incubation_f1 import Parameters
from .catalytic_feedback_network_incubation_f1_context_reversal import (
    CONTEXT_EPOCH_CYCLES,
    CONTEXT_SCHEMA,
    DEVELOPMENT_SCHEMA as F1_V17_DEVELOPMENT_SCHEMA,
    DEVELOPMENT_SEEDS,
    _context_schedule,
    _run_source,
)
from .catalytic_feedback_network_incubation_f1_within_world_selection import (
    COHORTS,
    PROGRESS_SCHEMA,
)

TARGET_SCHEMA = "se-catalytic-feedback-network-incubation-f1-context-reversal-selection-target-v1"
SEED_RESULT_SCHEMA = "se-catalytic-feedback-network-incubation-f1-context-reversal-selection-seed-v1"
SUMMARY_SCHEMA = "se-catalytic-feedback-network-incubation-f1-context-reversal-selection-summary-v1"
ASSESSMENT_SCHEMA = "se-catalytic-feedback-network-incubation-f1-context-reversal-selection-assessment-v1"
STATUS_SCHEMA = "se-catalytic-feedback-network-incubation-f1-context-reversal-selection-status-v1"
PACK_SCHEMA = "se-catalytic-feedback-network-incubation-f1-context-reversal-selection-pack-v1"

PARENT_AUTHORITY = "2b32f602fd3e22a17eadc4e38582a68d642e5d25"
SEED_DERIVATION_SCHEMA = "sha256-parent-authority-f1-v17-context-reversal-selection-v1"
FROZEN_SEEDS = (
    572250772,
    1837895448,
    1109915444,
    1790307034,
    488037538,
    424270448,
    1442651774,
    1679191251,
)
FROZEN_CYCLES = 1024
FROZEN_POPULATION_SCALE = 8
FROZEN_EXPERIENCE_DENSITY = 2
FROZEN_FOUNDERS = 512
FROZEN_OBJECTS_PER_CYCLE = 256
FROZEN_CHECKPOINT_INTERVAL_CYCLES = 128

V16_FINAL_BUNDLE_SHA256 = "48143b6cc7ef110f6f3a68aedcad9e48687a14836b8ac40e9fe0de539d15baa2"
V16_ASSESSMENT_SHA256 = "640c5e3404a3ab67c3f1a0911f13f3d3b35c9994f781dc7c53ffb147f21c30a8"
V16_STATUS = "SHARED-WORLD-SELECTION-DIRECTION-NOT-QUALIFIED"
V16_POSITIVE_ALIVE_SOURCES = 5
V16_POSITIVE_BIRTH_SOURCES = 5
V16_POSITIVE_BIRTH_PAIR_WIN_SOURCES = 4
V16_FINAL_ALIVE_MEDIAN = 10.0
V16_CUMULATIVE_BIRTH_MEDIAN = 109.5
V16_BIRTH_PAIR_WIN_MEDIAN = 0.0

REQUIRED_POSITIVE_ALIVE_SOURCES = 6
REQUIRED_POSITIVE_BIRTH_SOURCES = 6
REQUIRED_POSITIVE_BIRTH_PAIR_WIN_SOURCES = 6
REQUIRED_POSITIVE_CONTEXT_ADAPTATION_SOURCES = 6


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


def _derive_seed(scope: str, index: int) -> int:
    digest = hashlib.sha256(
        f"{PARENT_AUTHORITY}|F1-V17|context-reversal-selection|{scope}|{int(index)}".encode()
    ).digest()
    return int.from_bytes(digest[:4], "big") & 0x7FFFFFFF


def target_payload(*, project_root: Path) -> dict[str, Any]:
    context_source = (
        project_root
        / "src/se/experiments/catalytic_feedback_network_incubation_f1_context_reversal.py"
    )
    shared_world_source = (
        project_root
        / "src/se/experiments/catalytic_feedback_network_incubation_f1_within_world_selection.py"
    )
    runner_source = (
        project_root
        / "src/se/experiments/catalytic_feedback_network_incubation_f1_context_reversal_replication.py"
    )
    f1_source = project_root / "src/se/experiments/catalytic_feedback_network_incubation_f1.py"
    return {
        "schema": TARGET_SCHEMA,
        "stage": "FB-F1CR",
        "protocol": "balanced-latent-context-reversal-shared-world-selection-v1",
        "parent_authority": PARENT_AUTHORITY,
        "source_development_schema": F1_V17_DEVELOPMENT_SCHEMA,
        "source_context_sha256": _sha256(context_source),
        "source_shared_world_sha256": _sha256(shared_world_source),
        "source_runner_sha256": _sha256(runner_source),
        "source_f1_v14_sha256": _sha256(f1_source),
        "prerequisite_evidence": {
            "v16_final_bundle_sha256": V16_FINAL_BUNDLE_SHA256,
            "v16_assessment_sha256": V16_ASSESSMENT_SHA256,
            "v16_status": V16_STATUS,
            "v16_positive_alive_sources": V16_POSITIVE_ALIVE_SOURCES,
            "v16_positive_birth_sources": V16_POSITIVE_BIRTH_SOURCES,
            "v16_positive_birth_pair_win_sources": V16_POSITIVE_BIRTH_PAIR_WIN_SOURCES,
            "v16_final_alive_median": V16_FINAL_ALIVE_MEDIAN,
            "v16_cumulative_birth_median": V16_CUMULATIVE_BIRTH_MEDIAN,
            "v16_birth_pair_win_median": V16_BIRTH_PAIR_WIN_MEDIAN,
            "decision": "STOP-CREDIT-STRUCTURE-EXPANSION",
            "world_only_physical_precedent": "CAT-W0R qualified context-dependent custody energy/material leverage",
            "lifecycle_gradient_precedent": "CAT-S1 qualified controlled catalytic lifecycle gradient",
        },
        "formal_panel": {
            "seeds": list(FROZEN_SEEDS),
            "seed_derivation_schema": SEED_DERIVATION_SCHEMA,
            "seed_derivation_parent_authority": PARENT_AUTHORITY,
            "development_seeds": list(DEVELOPMENT_SEEDS),
            "formal_development_overlap": False,
            "cycles": FROZEN_CYCLES,
            "population_scale": FROZEN_POPULATION_SCALE,
            "founders": FROZEN_FOUNDERS,
            "matched_founder_pairs": FROZEN_FOUNDERS // 2,
            "initial_lineages_per_cohort": FROZEN_FOUNDERS // 2,
            "objects_per_cycle": FROZEN_OBJECTS_PER_CYCLE,
            "experience_density": FROZEN_EXPERIENCE_DENSITY,
            "backend_rule": "founders>=500 => auto",
            "max_workers_required_for_run_all": True,
            "checkpoint_interval_cycles": FROZEN_CHECKPOINT_INTERVAL_CYCLES,
            "extension_after_results": False,
        },
        "context_contract": {
            "schema": CONTEXT_SCHEMA,
            "epoch_cycles": CONTEXT_EPOCH_CYCLES,
            "epoch_world_ticks": CONTEXT_EPOCH_CYCLES * 3,
            "formal_epochs": FROZEN_CYCLES // CONTEXT_EPOCH_CYCLES,
            "formal_high_epochs": FROZEN_CYCLES // CONTEXT_EPOCH_CYCLES // 2,
            "formal_low_epochs": FROZEN_CYCLES // CONTEXT_EPOCH_CYCLES // 2,
            "minimum_forced_within_pair_reversals": FROZEN_CYCLES // CONTEXT_EPOCH_CYCLES // 2,
            "pair_orientation": "source-hash-result-independent-v1",
            "context_subject_visible": False,
            "context_policy_consumer": False,
            "context_subject_graph_consumer": False,
            "context_feedback_consumer": False,
            "context_random_stream_consumer": False,
            "context_is_inferred_only_from_ordinary_world_consequences": True,
            "per_event_world_physics_unchanged_from_f1_v14": True,
            "credit_substrate_unchanged_from_f1_v14": True,
            "matched_frequency_static_shortcut_note": (
                "Balanced high/low epochs imply a context-effective attached-action frequency of 50/50; "
                "aggregate Action frequency alone cannot identify which epoch requires containment versus exposure."
            ),
        },
        "treatment_contract": {
            "shared_world": True,
            "exact_matched_founder_pairs": True,
            "one_intact_and_one_write_cut_lineage_per_pair": True,
            "pair_label_assignment": "result-blind-pair-hash-v1",
            "both_cohorts_execute_feedback_plasticity": True,
            "both_cohorts_pay_feedback_plasticity_cost": True,
            "write_cut_only_clears_acquired_node_and_edge_deltas_after_each_world_step": True,
            "cohort_identity_subject_visible": False,
            "cohort_identity_policy_consumer": False,
            "cohort_identity_subject_graph_consumer": False,
            "cohort_identity_environment_consumer": False,
            "cohort_identity_random_stream_consumer": False,
        },
        "hard_mechanism_gate": {
            "all_execution_hard_gate_fields_true": True,
            "all_context_hard_gate_fields_true": True,
            "cut_clear_reverted_l1_positive": True,
            "cut_final_acquired_l1_zero": True,
            "both_cohorts_plasticity_cost_positive": True,
            "both_cohorts_updated_targets_positive": True,
            "both_cohorts_causal_edge_marks_positive": True,
            "all_eight_actions_observed": True,
        },
        "selection_gate": {
            "minimum_positive_final_alive_sources": REQUIRED_POSITIVE_ALIVE_SOURCES,
            "minimum_positive_cumulative_birth_sources": REQUIRED_POSITIVE_BIRTH_SOURCES,
            "minimum_positive_birth_pair_win_sources": REQUIRED_POSITIVE_BIRTH_PAIR_WIN_SOURCES,
            "require_positive_final_alive_median": True,
            "require_positive_cumulative_birth_median": True,
            "require_positive_birth_pair_win_median": True,
        },
        "context_adaptation_gate": {
            "metric": (
                "(intact high-minus-low contained share among REST/SIGNAL) - "
                "(write-cut high-minus-low contained share among REST/SIGNAL)"
            ),
            "minimum_positive_sources": REQUIRED_POSITIVE_CONTEXT_ADAPTATION_SOURCES,
            "require_positive_median": True,
            "minimum_attached_action_count_per_context_per_cohort": 1,
        },
        "decision_rule": {
            "if_qualified": (
                "Qualify a relative within-world selection advantage for acquired lifetime plasticity under a "
                "balanced latent context-reversal requirement, with regime-conditioned Action adaptation. Keep the "
                "F1-v14 credit substrate frozen. This still does not by itself qualify RL or ThoughtEvent attribution."
            ),
            "if_mechanism_or_context_gate_fails": (
                "Treat as protocol/runtime failure before science; do not interpret selection direction."
            ),
            "if_not_qualified_with_mechanism_intact": (
                "Keep STOP-CREDIT-STRUCTURE-EXPANSION. Do not tune epoch length, contest probabilities, credit, "
                "density, horizon, or seeds. Re-read world/context ownership and decide whether a stronger ordinary "
                "context signal or a different lifecycle consequence substrate is required."
            ),
        },
        "forbidden_after_results": [
            "drop or replace formal seeds",
            "extend horizon",
            "increase experience density",
            "change 64-cycle context epoch",
            "change balanced paired reversal schedule",
            "change pair assignment",
            "retune contest probabilities or custody costs",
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
    derived_formal = tuple(_derive_seed("formal", index) for index in range(len(FROZEN_SEEDS)))
    context = actual.get("context_contract", {})
    checks = {
        "target_exact": actual == expected,
        "source_schema_v17": F1_V17_DEVELOPMENT_SCHEMA
        == "se-catalytic-feedback-network-incubation-f1-context-reversal-v17",
        "formal_seeds_match_derivation": derived_formal == FROZEN_SEEDS,
        "formal_seeds_disjoint_development": not bool(set(FROZEN_SEEDS) & set(DEVELOPMENT_SEEDS)),
        "formal_scale_exact": actual.get("formal_panel", {}).get("founders") == FROZEN_FOUNDERS,
        "formal_cycles_exact": actual.get("formal_panel", {}).get("cycles") == FROZEN_CYCLES,
        "formal_density_exact": actual.get("formal_panel", {}).get("experience_density")
        == FROZEN_EXPERIENCE_DENSITY,
        "checkpoint_interval_exact": actual.get("formal_panel", {}).get("checkpoint_interval_cycles")
        == FROZEN_CHECKPOINT_INTERVAL_CYCLES,
        "no_result_adaptive_extension": actual.get("formal_panel", {}).get("extension_after_results") is False,
        "context_epoch_exact": context.get("epoch_cycles") == CONTEXT_EPOCH_CYCLES,
        "context_balanced_exact": context.get("formal_high_epochs") == 8 and context.get("formal_low_epochs") == 8,
        "context_hidden": context.get("context_subject_visible") is False
        and context.get("context_policy_consumer") is False
        and context.get("context_subject_graph_consumer") is False
        and context.get("context_feedback_consumer") is False,
        "credit_frozen": context.get("credit_substrate_unchanged_from_f1_v14") is True,
        "per_event_world_physics_frozen": context.get("per_event_world_physics_unchanged_from_f1_v14") is True,
    }
    return {
        "schema": "se-catalytic-feedback-network-incubation-f1-context-reversal-selection-target-verification-v1",
        "target": str(path),
        "target_sha256": _sha256(path),
        "source_context_sha256": expected["source_context_sha256"],
        "source_shared_world_sha256": expected["source_shared_world_sha256"],
        "source_runner_sha256": expected["source_runner_sha256"],
        "checks": checks,
        "passed": all(checks.values()),
    }

def _formal_parameters() -> Parameters:
    p = replace(
        Parameters(),
        cycles=FROZEN_CYCLES,
        founders=FROZEN_FOUNDERS,
        max_entities=FROZEN_FOUNDERS * 3,
        objects_per_cycle=FROZEN_OBJECTS_PER_CYCLE,
        material_per_channel_per_object=0.025 / FROZEN_EXPERIENCE_DENSITY,
        experience_density_multiplier=FROZEN_EXPERIENCE_DENSITY,
    )
    p.validate()
    return p


def _seed_result_path(output_root: Path, seed: int) -> Path:
    return output_root / "seeds" / f"seed_{int(seed)}.json"


def _validate_seed_result(
    payload: dict[str, Any], *, seed: int, target_sha256: str | None = None
) -> tuple[bool, list[str]]:
    errors: list[str] = []
    if payload.get("schema") != SEED_RESULT_SCHEMA:
        errors.append("schema")
    if payload.get("source_development_schema") != F1_V17_DEVELOPMENT_SCHEMA:
        errors.append("source_development_schema")
    if payload.get("seed") != int(seed):
        errors.append("seed")
    if target_sha256 is not None and payload.get("target_sha256") != target_sha256:
        errors.append("target_sha256")
    raw = payload.get("result")
    if not isinstance(raw, dict):
        errors.append("result")
        return False, errors
    if raw.get("schema") != F1_V17_DEVELOPMENT_SCHEMA:
        errors.append("raw_schema")
    if raw.get("seed") != int(seed):
        errors.append("raw_seed")
    params = raw.get("parameters", {})
    if params.get("founders") != FROZEN_FOUNDERS:
        errors.append("founders")
    if params.get("cycles") != FROZEN_CYCLES:
        errors.append("cycles")
    if params.get("objects_per_cycle") != FROZEN_OBJECTS_PER_CYCLE:
        errors.append("objects_per_cycle")
    if params.get("experience_density_multiplier") != FROZEN_EXPERIENCE_DENSITY:
        errors.append("experience_density_multiplier")
    context = raw.get("context_schedule", {})
    if context.get("schema") != CONTEXT_SCHEMA:
        errors.append("context_schema")
    if context.get("epoch_cycles") != CONTEXT_EPOCH_CYCLES:
        errors.append("context_epoch_cycles")
    if context.get("epochs") != 16 or context.get("high_epochs") != 8 or context.get("low_epochs") != 8:
        errors.append("context_balance")
    if context.get("within_pair_reversals") != 8 or context.get("every_epoch_pair_reverses") is not True:
        errors.append("context_reversal")
    if not all(bool(value) for value in raw.get("context_hard_gate", {}).values()):
        errors.append("context_hard_gate")
    return not errors, errors


def run_seed(*, target: Path, output_root: Path, seed: int, overwrite: bool = False) -> dict[str, Any]:
    verification = verify_target(target)
    if not verification["passed"]:
        raise ValueError(f"F1-v17 target invalid: {verification}")
    if int(seed) not in FROZEN_SEEDS:
        raise ValueError(f"seed {seed} is outside frozen F1-v17 panel")
    output = _seed_result_path(output_root, seed)
    if output.is_file() and not overwrite:
        existing = json.loads(output.read_text(encoding="utf-8"))
        valid, errors = _validate_seed_result(
            existing, seed=seed, target_sha256=verification["target_sha256"]
        )
        if not valid:
            raise ValueError(f"existing F1-v17 seed result invalid and will not be overwritten: {errors}")
        return {"seed": int(seed), "status": "already-complete", "output": str(output)}
    if overwrite and output.exists():
        output.unlink()

    output.parent.mkdir(parents=True, exist_ok=True)
    runtime_root = output_root / "runtime" / f"seed_{int(seed)}"
    progress_path = output_root / "progress" / f"seed_{int(seed)}.json"
    if overwrite and runtime_root.exists():
        shutil.rmtree(runtime_root)
    if overwrite and progress_path.exists():
        progress_path.unlink()
    checkpoint_dir = progress_path.parent / f"seed_{int(seed)}_checkpoints"
    if overwrite and checkpoint_dir.exists():
        shutil.rmtree(checkpoint_dir)
    progress_identity = {
        "target_sha256": verification["target_sha256"],
        "source_context_sha256": verification["source_context_sha256"],
        "source_shared_world_sha256": verification["source_shared_world_sha256"],
        "source_runner_sha256": verification["source_runner_sha256"],
    }
    result = _run_source(
        seed=int(seed),
        output_root=runtime_root,
        p=_formal_parameters(),
        progress_path=progress_path,
        progress_identity=progress_identity,
        checkpoint_interval_cycles=FROZEN_CHECKPOINT_INTERVAL_CYCLES,
    )
    wrapped = {
        "schema": SEED_RESULT_SCHEMA,
        "formal_evidence": True,
        "target_sha256": verification["target_sha256"],
        "source_development_schema": result["schema"],
        "seed": int(seed),
        "result": result,
    }
    valid, errors = _validate_seed_result(
        wrapped, seed=seed, target_sha256=verification["target_sha256"]
    )
    if not valid:
        raise RuntimeError(f"new F1-v17 seed result failed identity validation: {errors}")
    output.write_text(json.dumps(wrapped, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"seed": int(seed), "status": "complete", "output": str(output), "sha256": _sha256(output)}


def _run_seed_worker(job: tuple[str, str, int]) -> dict[str, Any]:
    target_text, root_text, seed = job
    return run_seed(target=Path(target_text), output_root=Path(root_text), seed=int(seed))


def run_all(*, target: Path, output_root: Path, max_workers: int) -> dict[str, Any]:
    if max_workers < 1:
        raise ValueError("max_workers must be positive")
    verification = verify_target(target)
    if not verification["passed"]:
        raise ValueError(f"F1-v17 target invalid: {verification}")
    pending: list[int] = []
    complete: list[int] = []
    for seed in FROZEN_SEEDS:
        path = _seed_result_path(output_root, seed)
        if not path.is_file():
            pending.append(seed)
            continue
        payload = json.loads(path.read_text(encoding="utf-8"))
        valid, errors = _validate_seed_result(
            payload, seed=seed, target_sha256=verification["target_sha256"]
        )
        if not valid:
            raise ValueError(f"seed {seed} result invalid: {errors}")
        complete.append(seed)
    jobs = [(str(target), str(output_root), seed) for seed in pending]
    results: list[dict[str, Any]] = []
    if jobs:
        with ProcessPoolExecutor(max_workers=min(max_workers, len(jobs))) as pool:
            results = list(pool.map(_run_seed_worker, jobs))
    return {
        "schema": "se-catalytic-feedback-network-incubation-f1-context-reversal-selection-run-all-v1",
        "target_sha256": verification["target_sha256"],
        "already_complete_seeds": complete,
        "executed_seeds": [int(row["seed"]) for row in results],
        "max_workers": int(max_workers),
    }


def status(*, target: Path, output_root: Path) -> dict[str, Any]:
    verification = verify_target(target)
    rows: list[dict[str, Any]] = []
    for seed in FROZEN_SEEDS:
        path = _seed_result_path(output_root, seed)
        if not path.is_file():
            progress_path = output_root / "progress" / f"seed_{int(seed)}.json"
            progress_cycles = None
            progress_valid = False
            if progress_path.is_file():
                try:
                    progress = json.loads(progress_path.read_text(encoding="utf-8"))
                    progress_valid = bool(
                        progress.get("schema") == PROGRESS_SCHEMA
                        and int(progress.get("seed", -1)) == int(seed)
                        and progress.get("progress_identity")
                        == {
                            "target_sha256": verification["target_sha256"],
                            "source_context_sha256": verification["source_context_sha256"],
                            "source_shared_world_sha256": verification["source_shared_world_sha256"],
                            "source_runner_sha256": verification["source_runner_sha256"],
                        }
                    )
                    if progress_valid:
                        progress_cycles = int(progress.get("completed_cycles", 0))
                except Exception:
                    progress_valid = False
            rows.append({
                "seed": seed,
                "complete": False,
                "reason": "resumable-progress" if progress_valid else "missing",
                "completed_cycles": progress_cycles,
            })
            continue
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
            valid, errors = _validate_seed_result(
                payload, seed=seed, target_sha256=verification["target_sha256"]
            )
        except Exception as exc:  # pragma: no cover
            valid, errors = False, [f"parse:{type(exc).__name__}"]
        rows.append(
            {
                "seed": seed,
                "complete": bool(valid),
                "reason": None if valid else ",".join(errors),
                "sha256": _sha256(path) if valid else None,
            }
        )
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
    (output_root / "status.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return result


def _seed_hard_gate(raw: dict[str, Any]) -> dict[str, bool]:
    execution = {key: bool(value) for key, value in raw["hard_mechanism_gate"].items()}
    context = {key: bool(value) for key, value in raw["context_hard_gate"].items()}
    treatment = raw["treatment_audit"]
    gate = {f"execution:{key}": value for key, value in execution.items()}
    gate.update({f"context:{key}": value for key, value in context.items()})
    gate.update(
        {
            "cut_clear_reverted_l1_positive": float(treatment["cut_clear_reverted_l1"]) > 0.0,
            "cut_final_acquired_l1_zero": float(treatment["cut_final_acquired_l1"]) == 0.0,
            "intact_plasticity_cost_positive": int(treatment["intact_plasticity_cost_units"]) > 0,
            "write_cut_plasticity_cost_positive": int(treatment["write_cut_plasticity_cost_units"]) > 0,
            "intact_updated_targets_positive": int(treatment["intact_plasticity_updated_targets"]) > 0,
            "write_cut_updated_targets_positive": int(treatment["write_cut_plasticity_updated_targets"]) > 0,
            "intact_causal_edge_marks_positive": int(treatment["intact_policy_marked_causal_edges"]) > 0,
            "write_cut_causal_edge_marks_positive": int(treatment["write_cut_policy_marked_causal_edges"]) > 0,
            "only_post_step_clear_intervention": bool(
                treatment["only_intervention_is_post_step_acquired_delta_clear"]
            ),
        }
    )
    return gate

def assemble(*, target: Path, output_root: Path, output: Path) -> dict[str, Any]:
    st = status(target=target, output_root=output_root)
    if not st["ready_to_assemble"]:
        raise ValueError("F1-v17 panel is incomplete or invalid")
    seeds: list[dict[str, Any]] = []
    for seed in FROZEN_SEEDS:
        path = _seed_result_path(output_root, seed)
        wrapped = json.loads(path.read_text(encoding="utf-8"))
        raw = wrapped["result"]
        gate = _seed_hard_gate(raw)
        contrast = raw["selection_contrast"]
        seeds.append(
            {
                "seed": int(seed),
                "source_sha256": _sha256(path),
                "hard_gate_passed": all(gate.values()),
                "hard_gate": gate,
                "context_schedule": raw["context_schedule"],
                "context_adaptation_audit": raw["context_adaptation_audit"],
                "selection_contrast": {
                    "intact_minus_cut_final_alive": int(contrast["intact_minus_cut_final_alive"]),
                    "intact_minus_cut_living_lineages": int(contrast["intact_minus_cut_living_lineages"]),
                    "intact_minus_cut_cumulative_births": int(contrast["intact_minus_cut_cumulative_births"]),
                    "intact_minus_cut_cumulative_deaths": int(contrast["intact_minus_cut_cumulative_deaths"]),
                    "intact_minus_cut_final_alive_pair_wins": int(
                        contrast["intact_minus_cut_final_alive_pair_wins"]
                    ),
                    "intact_minus_cut_birth_pair_wins": int(contrast["intact_minus_cut_birth_pair_wins"]),
                },
                "final_cohorts": raw["final_cohorts"],
                "pair_outcomes": raw["pair_outcomes"],
                "treatment_audit": raw["treatment_audit"],
                "response_behavior": {
                    cohort: {
                        "response_slots_high": int(raw["cohort_accounting"][cohort]["response_slots_high"]),
                        "response_slots_low": int(raw["cohort_accounting"][cohort]["response_slots_low"]),
                        "response_action_counts_high": raw["cohort_accounting"][cohort]["response_action_counts_high"],
                        "response_action_counts_low": raw["cohort_accounting"][cohort]["response_action_counts_low"],
                        "response_custody_modes_high": raw["cohort_accounting"][cohort]["response_custody_modes_high"],
                        "response_custody_modes_low": raw["cohort_accounting"][cohort]["response_custody_modes_low"],
                    }
                    for cohort in COHORTS
                },
            }
        )
    payload = {
        "schema": SUMMARY_SCHEMA,
        "formal_evidence": True,
        "target_sha256": st["target_sha256"],
        "source_development_schema": F1_V17_DEVELOPMENT_SCHEMA,
        "seeds": seeds,
        "claim_boundary": (
            "Preregistered balanced latent-context reversal panel for the frozen F1-v14 sampled-policy causal-ancestry "
            "lifetime-plasticity substrate. It can qualify only a relative within-world survival/reproduction advantage "
            "that is accompanied by regime-conditioned Action adaptation. Context identity is not subject-visible; "
            "the study cannot by itself qualify reinforcement learning, ThoughtEvent attribution, propagated knowledge, "
            "scalar value, or inherited acquired content."
        ),
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload


def assess(summary: dict[str, Any]) -> dict[str, Any]:
    if summary.get("schema") != SUMMARY_SCHEMA:
        raise ValueError(f"unexpected F1-v17 summary schema: {summary.get('schema')!r}")
    rows = summary.get("seeds", [])
    if [int(row["seed"]) for row in rows] != list(FROZEN_SEEDS):
        raise ValueError("F1-v17 summary seed panel differs from frozen target")
    hard = all(bool(row["hard_gate_passed"]) for row in rows)
    alive = [int(row["selection_contrast"]["intact_minus_cut_final_alive"]) for row in rows]
    births = [int(row["selection_contrast"]["intact_minus_cut_cumulative_births"]) for row in rows]
    birth_pair_wins = [
        int(row["selection_contrast"]["intact_minus_cut_birth_pair_wins"]) for row in rows
    ]
    alive_pair_wins = [
        int(row["selection_contrast"]["intact_minus_cut_final_alive_pair_wins"]) for row in rows
    ]
    adaptation: list[float] = []
    attached_support = True
    for row in rows:
        audit = row["context_adaptation_audit"]
        value = audit["intact_minus_cut_context_adaptation_contrast"]
        if value is None:
            attached_support = False
            adaptation.append(float("nan"))
            continue
        for cohort in COHORTS:
            bucket = audit[cohort]
            if int(bucket["high_attached_actions"]) < 1 or int(bucket["low_attached_actions"]) < 1:
                attached_support = False
        adaptation.append(float(value))
    finite_adaptation = [value for value in adaptation if value == value]
    context_checks = {
        "attached_action_support_all_sources": attached_support and len(finite_adaptation) == len(rows),
        "positive_context_adaptation_sources_at_least_6_of_8": (
            len(finite_adaptation) == len(rows)
            and sum(value > 0.0 for value in finite_adaptation) >= REQUIRED_POSITIVE_CONTEXT_ADAPTATION_SOURCES
        ),
        "median_context_adaptation_positive": (
            len(finite_adaptation) == len(rows) and median(finite_adaptation) > 0.0
        ),
    }
    selection_checks = {
        "all_hard_mechanism_and_context_gates": hard,
        "positive_final_alive_sources_at_least_6_of_8": sum(value > 0 for value in alive)
        >= REQUIRED_POSITIVE_ALIVE_SOURCES,
        "positive_cumulative_birth_sources_at_least_6_of_8": sum(value > 0 for value in births)
        >= REQUIRED_POSITIVE_BIRTH_SOURCES,
        "positive_birth_pair_win_sources_at_least_6_of_8": sum(value > 0 for value in birth_pair_wins)
        >= REQUIRED_POSITIVE_BIRTH_PAIR_WIN_SOURCES,
        "median_final_alive_difference_positive": median(alive) > 0,
        "median_cumulative_birth_difference_positive": median(births) > 0,
        "median_birth_pair_win_difference_positive": median(birth_pair_wins) > 0,
    }
    qualified = all(selection_checks.values()) and all(context_checks.values())
    if not hard:
        status_text = "CONTEXT-REVERSAL-MECHANISM-GATE-FAILED"
    elif qualified:
        status_text = "QUALIFIED-CONTEXT-REVERSAL-LIFETIME-PLASTICITY-SELECTION-ADVANTAGE"
    else:
        status_text = "CONTEXT-REVERSAL-SELECTION-OR-ADAPTATION-NOT-QUALIFIED"
    return {
        "schema": ASSESSMENT_SCHEMA,
        "formal_evidence": True,
        "status": status_text,
        "qualified": bool(qualified),
        "selection_checks": selection_checks,
        "context_adaptation_checks": context_checks,
        "aggregate": {
            "positive_final_alive_sources": sum(value > 0 for value in alive),
            "positive_cumulative_birth_sources": sum(value > 0 for value in births),
            "positive_birth_pair_win_sources": sum(value > 0 for value in birth_pair_wins),
            "positive_final_alive_pair_win_sources_descriptive": sum(value > 0 for value in alive_pair_wins),
            "positive_context_adaptation_sources": sum(value > 0.0 for value in finite_adaptation),
            "final_alive_difference_median": median(alive),
            "cumulative_birth_difference_median": median(births),
            "birth_pair_win_difference_median": median(birth_pair_wins),
            "context_adaptation_median": median(finite_adaptation) if finite_adaptation else None,
            "final_alive_pair_win_difference_median_descriptive": median(alive_pair_wins),
            "final_alive_difference_sum": sum(alive),
            "cumulative_birth_difference_sum": sum(births),
            "birth_pair_win_difference_sum": sum(birth_pair_wins),
        },
        "by_seed": [
            {
                "seed": int(row["seed"]),
                "hard_gate_passed": bool(row["hard_gate_passed"]),
                "context_adaptation_contrast": row["context_adaptation_audit"][
                    "intact_minus_cut_context_adaptation_contrast"
                ],
                **row["selection_contrast"],
            }
            for row in rows
        ],
        "decision": (
            "Context-reversal selection advantage qualified. Keep F1-v14 credit structure frozen; next work may move "
            "upward to response-knowledge/ThoughtEvent attribution while retaining the claim boundary."
            if qualified
            else "Keep STOP-CREDIT-STRUCTURE-EXPANSION. Do not tune the 64-cycle epoch, context schedule, contest physics, "
            "credit, density, horizon, or seeds. Re-read world/context ownership before the next substrate."
        ),
        "claim_boundary": summary["claim_boundary"],
    }

def assess_file(*, summary_path: Path, output: Path) -> dict[str, Any]:
    payload = assess(json.loads(summary_path.read_text(encoding="utf-8")))
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload


def pack_final(
    *, target: Path, output_root: Path, summary: Path, assessment: Path, output: Path
) -> dict[str, Any]:
    st = status(target=target, output_root=output_root)
    if not st["ready_to_assemble"]:
        raise ValueError("cannot pack incomplete F1-v17 panel")
    summary_payload = json.loads(summary.read_text(encoding="utf-8"))
    assessment_payload = json.loads(assessment.read_text(encoding="utf-8"))
    if summary_payload.get("schema") != SUMMARY_SCHEMA or assessment_payload.get("schema") != ASSESSMENT_SCHEMA:
        raise ValueError("F1-v17 summary or assessment schema mismatch")
    output.parent.mkdir(parents=True, exist_ok=True)
    manifest = {
        "schema": PACK_SCHEMA,
        "target_sha256": _sha256(target),
        "status_sha256": _sha256(output_root / "status.json"),
        "summary_sha256": _sha256(summary),
        "assessment_sha256": _sha256(assessment),
        "raw_seed_files_and_checkpoints_omitted_from_lightweight_pack": True,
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


def _stdout(payload: dict[str, Any]) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="F1-v17 preregistered context-reversal lifetime-plasticity selection")
    sub = parser.add_subparsers(dest="command", required=True)
    g = sub.add_parser("generate-target"); g.add_argument("--output", type=Path, required=True)
    v = sub.add_parser("verify-target"); v.add_argument("--target", type=Path, required=True)
    r = sub.add_parser("run-seed"); r.add_argument("--target", type=Path, required=True); r.add_argument("--output-root", type=Path, required=True); r.add_argument("--seed", type=int, required=True); r.add_argument("--overwrite", action="store_true")
    ra = sub.add_parser("run-all"); ra.add_argument("--target", type=Path, required=True); ra.add_argument("--output-root", type=Path, required=True); ra.add_argument("--max-workers", type=int, required=True)
    s = sub.add_parser("status"); s.add_argument("--target", type=Path, required=True); s.add_argument("--output-root", type=Path, required=True)
    a = sub.add_parser("assemble"); a.add_argument("--target", type=Path, required=True); a.add_argument("--output-root", type=Path, required=True); a.add_argument("--output", type=Path, required=True)
    ass = sub.add_parser("assess"); ass.add_argument("--summary", type=Path, required=True); ass.add_argument("--output", type=Path, required=True)
    p = sub.add_parser("pack-final"); p.add_argument("--target", type=Path, required=True); p.add_argument("--output-root", type=Path, required=True); p.add_argument("--summary", type=Path, required=True); p.add_argument("--assessment", type=Path, required=True); p.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.command == "generate-target":
        _stdout(generate_target(args.output))
    elif args.command == "verify-target":
        _stdout(verify_target(args.target))
    elif args.command == "run-seed":
        _stdout(run_seed(target=args.target, output_root=args.output_root, seed=args.seed, overwrite=args.overwrite))
    elif args.command == "run-all":
        _stdout(run_all(target=args.target, output_root=args.output_root, max_workers=args.max_workers))
    elif args.command == "status":
        _stdout(status(target=args.target, output_root=args.output_root))
    elif args.command == "assemble":
        _stdout(assemble(target=args.target, output_root=args.output_root, output=args.output))
    elif args.command == "assess":
        _stdout(assess_file(summary_path=args.summary, output=args.output))
    elif args.command == "pack-final":
        _stdout(pack_final(target=args.target, output_root=args.output_root, summary=args.summary, assessment=args.assessment, output=args.output))


if __name__ == "__main__":
    main()
