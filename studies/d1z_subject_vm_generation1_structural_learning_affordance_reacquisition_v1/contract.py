"""Frozen-contract helpers for generation>=1 structural Learning-affordance reacquisition v1."""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from typing import Any

import numpy as np

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
sys.path.insert(0, str(PROJECT / "src"))

from se.subject_vm.feedback_ingress import subject_vm_feedback_event_width
from se.subject_vm.feedback_plasticity import _fact_causal_modulation_nodes
from se.subject_vm.runtime import SubjectVMRuntime
from se.subject_vm.storage import LOCAL_ELIGIBILITY_FLAG

BASE_PATH = PROJECT / "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py"
BASE_SPEC = importlib.util.spec_from_file_location("generation1_affordance_natural_base", BASE_PATH)
if BASE_SPEC is None or BASE_SPEC.loader is None:
    raise RuntimeError("could not load natural trajectory observer")
BASE = importlib.util.module_from_spec(BASE_SPEC)
BASE_SPEC.loader.exec_module(BASE)

STUDY_ID = "SUBJECT-NN-GENERATION1-STRUCTURAL-LEARNING-AFFORDANCE-REACQUISITION-DIAGNOSTIC"
TARGET_SCHEMA = "se-subject-vm-generation1-structural-learning-affordance-reacquisition-target-v1"
RAW_SCHEMA = "se-subject-vm-generation1-structural-learning-affordance-reacquisition-raw-v1"
PANEL_SCHEMA = "se-subject-vm-generation1-structural-learning-affordance-reacquisition-panel-v1"
MANIFEST_SCHEMA = "se-subject-vm-generation1-structural-learning-affordance-reacquisition-manifest-v1"
RUN_MANIFEST_SCHEMA = "se-subject-vm-generation1-structural-learning-affordance-reacquisition-run-manifest-v1"
STATIC_AFFORDANCE_SCHEMA = "static-policy-learning-affordance-v1"
INITIAL_ENTITIES = 24
MAX_ENTITIES = 64
PANEL_TICKS = 256
THOUGHT_EVENT_CAPACITY = 64
THOUGHT_EVENT_RETENTION_TICKS = 48
RESULT_SUBDIR = "subject_vm_generation1_structural_learning_affordance_reacquisition_v1"
SUCCESS_LABEL = "REPEATABLE_GENERATION1_STRUCTURAL_LEARNING_AFFORDANCE_REACQUISITION"
STRUCTURE_CANDIDATE_SEEDS = {
    "P1": tuple(range(130101, 130117)),
    "P2": tuple(range(130117, 130133)),
}
WORLD_COHORTS = {
    "P1": {"A": tuple(range(130201, 130205)), "B": tuple(range(130205, 130209))},
    "P2": {"A": tuple(range(130209, 130213)), "B": tuple(range(130213, 130217))},
}
RUNS = tuple(
    {
        "id": f"{panel}{cohort}{ordinal}",
        "panel": panel,
        "cohort": cohort,
        "world_seed": int(seed),
    }
    for panel in ("P1", "P2")
    for cohort in ("A", "B")
    for ordinal, seed in enumerate(WORLD_COHORTS[panel][cohort], start=1)
)
RUN_IDS = tuple(item["id"] for item in RUNS)
FRESH_SEEDS = tuple(
    seed
    for panel in ("P1", "P2")
    for seed in STRUCTURE_CANDIDATE_SEEDS[panel]
) + tuple(item["world_seed"] for item in RUNS)
PREFREEZE_TEST_COUNT = 20


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def structural_hash(storage: Any, row: int) -> str:
    digest = hashlib.sha256()
    for name in storage.structural_array_names():
        digest.update(np.asarray(getattr(storage, name)[int(row)]).tobytes())
    return digest.hexdigest()


def run_by_id(run_id: str) -> dict[str, Any]:
    for item in RUNS:
        if item["id"] == run_id:
            return dict(item)
    raise KeyError(run_id)


def _candidate_runtime(seed: int) -> SubjectVMRuntime:
    cfg = BASE.subject_vm_config()
    rows = np.arange(INITIAL_ENTITIES, dtype=np.int32)
    entity_ids = np.arange(1, INITIAL_ENTITIES + 1, dtype=np.uint64)
    subject_ids = np.arange(1001, 1001 + INITIAL_ENTITIES, dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=INITIAL_ENTITIES,
        active_rows=rows,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    BASE.randomize_graph_structure(runtime, rows, seed=int(seed))
    return runtime


def static_affordance_record(storage: Any, row: int) -> dict[str, Any]:
    cfg = storage.cfg
    feedback = np.ones(subject_vm_feedback_event_width(cfg.feedback_ingress), dtype=np.float32)
    expressed = np.asarray(storage.node_expressed[int(row)], dtype=bool)
    policy_output = bool(
        np.any(
            expressed
            & (np.asarray(storage.node_output_port[int(row)]) >= 0)
            & (np.asarray(storage.node_output_gate[int(row)]) != 0.0)
        )
    )
    causal = _fact_causal_modulation_nodes(storage, row=int(row), feedback_row=feedback)
    fact_causal_modulation = bool(
        np.any(np.asarray(causal, dtype=bool) & (np.asarray(storage.node_modulation_gate[int(row)]) != 0.0))
    )
    node_eligibility = bool(
        np.any(
            expressed
            & ((np.asarray(storage.node_plasticity_flags[int(row)]) & LOCAL_ELIGIBILITY_FLAG) != 0)
            & (np.asarray(storage.node_eligibility_gate[int(row)]) != 0.0)
        )
    )
    edge_eligibility = bool(
        np.any(
            np.asarray(storage.edge_expressed[int(row)], dtype=bool)
            & ((np.asarray(storage.plasticity_flags[int(row)]) & LOCAL_ELIGIBILITY_FLAG) != 0)
            & (np.asarray(storage.edge_eligibility_gate[int(row)]) != 0.0)
        )
    )
    local_eligibility = bool(node_eligibility or edge_eligibility)
    static_write = bool(fact_causal_modulation and local_eligibility)
    return {
        "schema": STATIC_AFFORDANCE_SCHEMA,
        "policy_output_potential": policy_output,
        "fact_causal_modulation_potential": fact_causal_modulation,
        "local_eligibility_potential": local_eligibility,
        "static_write_affordance": static_write,
        "static_policy_learning_affordance": bool(static_write and policy_output),
    }


def candidate_positive_descriptors(panel: str) -> tuple[list[dict[str, Any]], dict[str, int]]:
    if panel not in STRUCTURE_CANDIDATE_SEEDS:
        raise KeyError(panel)
    positives: list[dict[str, Any]] = []
    counts: dict[str, int] = {}
    for seed in STRUCTURE_CANDIDATE_SEEDS[panel]:
        runtime = _candidate_runtime(seed)
        storage = runtime.storage
        if storage is None:
            raise RuntimeError("static candidate runtime lacks storage")
        count = 0
        for row in range(INITIAL_ENTITIES):
            record = static_affordance_record(storage, row)
            if record["static_policy_learning_affordance"] is not True:
                continue
            count += 1
            positives.append(
                {
                    "candidate_seed": int(seed),
                    "source_row": int(row),
                    "structural_sha256": structural_hash(storage, row),
                    "affordance_schema": STATIC_AFFORDANCE_SCHEMA,
                }
            )
        counts[str(int(seed))] = count
    return positives, counts


def selected_panel_descriptors(panel: str) -> tuple[list[dict[str, Any]], dict[str, int], int]:
    positives, counts = candidate_positive_descriptors(panel)
    if len(positives) < INITIAL_ENTITIES:
        raise RuntimeError(f"{panel} candidate pool lacks {INITIAL_ENTITIES} static-positive structures")
    selected = [dict(item) for item in positives[:INITIAL_ENTITIES]]
    hashes = [str(item["structural_sha256"]) for item in selected]
    if len(set(hashes)) != INITIAL_ENTITIES:
        raise RuntimeError(f"{panel} selected static-positive structure hashes are not unique")
    return selected, counts, len(positives)


def materialize_panel_arrays(panel: str, descriptors: list[dict[str, Any]]) -> tuple[dict[str, np.ndarray], list[str]]:
    if len(descriptors) != INITIAL_ENTITIES:
        raise ValueError("structure panel descriptor count mismatch")
    by_seed: dict[int, SubjectVMRuntime] = {}
    selected_rows: list[tuple[Any, int]] = []
    hashes: list[str] = []
    for item in descriptors:
        seed = int(item["candidate_seed"])
        row = int(item["source_row"])
        if seed not in STRUCTURE_CANDIDATE_SEEDS[panel]:
            raise ValueError("descriptor seed outside frozen panel candidate family")
        if not 0 <= row < INITIAL_ENTITIES:
            raise ValueError("descriptor source row outside candidate panel")
        runtime = by_seed.setdefault(seed, _candidate_runtime(seed))
        storage = runtime.storage
        if storage is None:
            raise RuntimeError("candidate storage missing")
        record = static_affordance_record(storage, row)
        if record["static_policy_learning_affordance"] is not True:
            raise ValueError("target descriptor is not static policy-learning affordance positive")
        digest = structural_hash(storage, row)
        if digest != str(item["structural_sha256"]):
            raise ValueError("target descriptor structural hash mismatch")
        selected_rows.append((storage, row))
        hashes.append(digest)
    first_storage = selected_rows[0][0]
    arrays: dict[str, np.ndarray] = {}
    for name in first_storage.structural_array_names():
        arrays[name] = np.stack(
            [np.asarray(getattr(storage, name)[row]).copy() for storage, row in selected_rows], axis=0
        )
    return arrays, hashes


def target_source_paths() -> tuple[str, ...]:
    base = "studies/d1z_subject_vm_generation1_structural_learning_affordance_reacquisition_v1"
    return (
        "docs/迭代/v0.338_integrated_Selection_batch_quantization_observer_source-first审查.md",
        "docs/迭代/v0.340_layered_persistent_write_integrated_Selection资格结果.md",
        "docs/迭代/v0.341_integrated_Selection_valid_non_support_structural_learnability_source-first审查.md",
        "docs/迭代/v0.342_generation1_structural_learning_affordance_reacquisition资格预注册.md",
        "docs/results/SUBJECT_NN_SELECTION_INTEGRATED_COLOCALIZATION_V3_NOT_QUALIFIED.md",
        "docs/results/FEEDBACK_INGRESS_RESULTS.md",
        "docs/迭代/v0.276_自然结构继承跨代consequence新鲜种子复现合同.md",
        "studies/d1z_subject_vm_selection_integrated_colocalization_v3/target.json",
        "studies/d1z_subject_vm_selection_integrated_colocalization_v3/run_probe.py",
        f"{base}/README.md",
        f"{base}/LOCAL_RUN_COMMANDS.md",
        f"{base}/contract.py",
        f"{base}/run_probe.py",
        f"{base}/run_panel.py",
        f"{base}/independent_assessment.py",
        f"{base}/study.json",
        f"{base}/fresh_seed_audit.json",
        f"{base}/test_contract.py",
        "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py",
        "configs/mvp_small.json",
        "src/se/subject_vm/storage.py",
        "src/se/subject_vm/runtime.py",
        "src/se/subject_vm/feedback_plasticity.py",
        "src/se/subject_vm/feedback_ingress.py",
        "src/se/subject_vm/lifecycle.py",
        "src/se/runtime/sim.py",
        "src/se/policy.py",
    )


def build_target(*, project: Path = PROJECT) -> dict[str, Any]:
    audit_path = project / STUDY.relative_to(PROJECT) / "fresh_seed_audit.json"
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    if audit.get("all_candidate_seeds_unused") is not True or audit.get("collisions") != []:
        raise ValueError("fresh seed audit is not clean")
    if tuple(int(x) for x in audit.get("candidate_seeds", ())) != FRESH_SEEDS:
        raise ValueError("fresh seed audit identity family mismatch")
    panels: dict[str, Any] = {}
    for panel in ("P1", "P2"):
        descriptors, counts, total = selected_panel_descriptors(panel)
        panels[panel] = {
            "candidate_seeds": list(STRUCTURE_CANDIDATE_SEEDS[panel]),
            "candidate_positive_counts_by_seed": counts,
            "candidate_positive_total": int(total),
            "selection_rule": "first 24 STATIC_POLICY_LEARNING_AFFORDANCE-positive descriptors in ascending (candidate_seed, source_row) order",
            "selected_descriptors": descriptors,
            "selected_panel_sha256": canonical_sha256(descriptors),
        }
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "DEVELOPMENT_PROBE",
        "parent_experiment_id": "SUBJECT-NN-SELECTION-STRUCTURAL-LEARNABILITY-AFFORDANCE-REVIEW",
        "question": (
            "Can role-neutral hereditary SubjectVM structures that satisfy a predeclared minimum static policy-learning "
            "affordance repeatedly reacquire an exact persistent learned-state write after generation>=1 newborn reset "
            "across disjoint ordinary world cohorts?"
        ),
        "frozen_boundaries": {
            "v0340_selection_verdict": "VALID_NOT_QUALIFIED_NO_REASSESSMENT_NO_RERUN",
            "learnability_positive_fitness_sign_assumed": False,
            "correlated_mutation_mechanism_admitted": False,
            "de_novo_enrichment_admitted": False,
            "selection_qualification_under_test": False,
        },
        "static_affordance": {
            "schema": STATIC_AFFORDANCE_SCHEMA,
            "classifier_reads_structural_arrays_only": True,
            "world_or_fitness_outcome_used": False,
            "policy_output_required": True,
            "fact_causal_graph_owned_modulation_required": True,
            "local_eligibility_required": True,
            "necessary_not_sufficient": True,
            "positive_fitness_trait": False,
        },
        "structure_panels": panels,
        "runs": [dict(item) for item in RUNS],
        "panel_contract": {
            "panels": ["P1", "P2"],
            "cohorts_per_panel": ["A", "B"],
            "worlds_per_cohort": 4,
            "ticks_per_run": PANEL_TICKS,
            "initial_entities": INITIAL_ENTITIES,
            "max_entities": MAX_ENTITIES,
            "world_seed_independent_unit": True,
            "same_exact_structure_panel_replayed_across_A_B_world_cohorts": True,
            "primary_endpoint": "generation>=1 stable owner exact persistent learned-array write while current structure identity equals its frozen hereditary treatment structure",
            "cohort_reacquired_structure_set": "union of exact structure indices with >=1 primary endpoint event across that cohort's four fresh worlds",
            "panel_recurrence": "intersection(A_reacquired_structure_set, B_reacquired_structure_set) is nonempty",
            "overall_support": "both P1 and P2 satisfy panel_recurrence with zero invalid runs",
            "reacquisition_rate": "DESCRIPTIVE_ONLY_NO_HISTORICAL_THRESHOLD",
            "historical_5_of_64_rate_used": False,
        },
        "lifecycle_contract": {
            "exact_structural_inheritance": True,
            "newborn_acquired_learned_delta_reset": True,
            "newborn_dynamic_eligibility_reset": True,
            "generation_requirement": ">=1",
            "thought_event_capacity_per_subject": THOUGHT_EVENT_CAPACITY,
            "thought_event_retention_ticks": THOUGHT_EVENT_RETENTION_TICKS,
            "horizon_basis": "reuse 256-tick independently exercised cross-generation structural-inheritance/Selection lifecycle horizon; not fitted from V3 opportunity rate",
            "mutation_evolution_enabled": False,
        },
        "observer_contract": {
            "source": "V3 layered pre-death persistent-write observer",
            "returned_batch_to_cumulative_accounting_exact": True,
            "persistent_write_truth": "exact pre/post float32 learned-array mutation with same-row batch-positive support",
            "quantized_nonpersistent_update_is_write": False,
            "capture_before_death_release": True,
            "observer_feedback_to_subject": False,
            "designer_fitness_or_reward": False,
            "B2_B4_reproduction_mediation_required": False,
        },
        "execution_contract": {
            "run_process_isolation": True,
            "run_count": len(RUNS),
            "max_workers_allowed": [0, 16],
            "max_workers_zero_semantics": "auto=min(16,cpu_count,run_count)",
            "worker_count_scientific_identity": False,
            "single_use_result_root": True,
            "first_child_failure_terminates_active_children": True,
            "runner_scientific_assessment": False,
            "independent_raw_only_assessment": True,
            "single_use_assessment": True,
            "mechanical_completeness_before_assessment": {
                "final_runs": len(RUNS),
                "observation_reports": len(RUNS),
                "run_manifests": len(RUNS),
                "partials": 0,
            },
        },
        "artifact_contract": {
            "result_subdir": RESULT_SUBDIR,
            "result_root_policy": "project-external",
            "partial_prefix": "_partial_run_",
            "final_run_dir": "run_<run_id>",
            "raw_report": "observation_report.json",
            "run_manifest": "run_manifest.json",
            "panel_report": "panel_report.json",
            "artifact_manifest": "artifact_manifest.json",
        },
        "fresh_seed_audit": {
            "schema": audit.get("schema"),
            "audit_head": audit.get("audit_head"),
            "candidate_seeds": audit.get("candidate_seeds"),
            "collisions": audit.get("collisions"),
            "all_candidate_seeds_unused": audit.get("all_candidate_seeds_unused"),
            "structure_candidate_seed_count": 32,
            "world_seed_count": 16,
        },
        "mechanical_preflight": {
            "preregistration_simulation_runs": 0,
            "synthetic_and_static_tests_passed": PREFREEZE_TEST_COUNT,
            "static_panel_selected_count": {"P1": INITIAL_ENTITIES, "P2": INITIAL_ENTITIES},
            "static_panel_unique_hashes": {"P1": INITIAL_ENTITIES, "P2": INITIAL_ENTITIES},
        },
        "source_identity": [
            {"path": path, "sha256": file_sha256(project / path)} for path in target_source_paths()
        ],
        "claim_boundary": (
            "Generation>=1 structural Learning-affordance reacquisition prerequisite only. No positive value is assigned to "
            "learnability; Selection/catalytic qualification, correlated mutation necessity and de-novo enrichment remain HOLD."
        ),
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(*, project: Path = PROJECT, target: Path) -> dict[str, Any]:
    payload = json.loads(target.read_text(encoding="utf-8"))
    if payload.get("schema") != TARGET_SCHEMA or payload.get("study_id") != STUDY_ID:
        raise ValueError("generation1 affordance target schema/study mismatch")
    canonical = payload.get("canonical_sha256")
    unsigned = {k: v for k, v in payload.items() if k != "canonical_sha256"}
    if not isinstance(canonical, str) or canonical_sha256(unsigned) != canonical:
        raise ValueError("generation1 affordance target canonical identity mismatch")
    if payload.get("runs") != [dict(item) for item in RUNS]:
        raise ValueError("generation1 affordance run list mismatch")
    if payload.get("execution_contract", {}).get("max_workers_allowed") != [0, 16]:
        raise ValueError("generation1 affordance max-workers contract drifted")
    if payload.get("mechanical_preflight", {}).get("preregistration_simulation_runs") != 0:
        raise ValueError("preregistration simulation count drifted")
    if payload.get("mechanical_preflight", {}).get("synthetic_and_static_tests_passed") != PREFREEZE_TEST_COUNT:
        raise ValueError("prefreeze test count drifted")
    if payload.get("static_affordance", {}).get("positive_fitness_trait") is not False:
        raise ValueError("static affordance unexpectedly became a positive fitness trait")
    for panel in ("P1", "P2"):
        expected, counts, total = selected_panel_descriptors(panel)
        frozen = payload.get("structure_panels", {}).get(panel, {})
        if frozen.get("selected_descriptors") != expected:
            raise ValueError(f"{panel} selected static structure panel drifted")
        if frozen.get("candidate_positive_counts_by_seed") != counts or int(frozen.get("candidate_positive_total", -1)) != total:
            raise ValueError(f"{panel} static candidate accounting drifted")
        if frozen.get("selected_panel_sha256") != canonical_sha256(expected):
            raise ValueError(f"{panel} selected structure panel identity drifted")
    audit = payload.get("fresh_seed_audit", {})
    if audit.get("all_candidate_seeds_unused") is not True or audit.get("collisions") != []:
        raise ValueError("target fresh seed audit not clean")
    if tuple(int(x) for x in audit.get("candidate_seeds", ())) != FRESH_SEEDS:
        raise ValueError("target fresh seed identities drifted")
    for entry in payload.get("source_identity", ()):
        path = project / str(entry.get("path", ""))
        if not path.is_file() or file_sha256(path) != entry.get("sha256"):
            raise ValueError(f"generation1 affordance source identity mismatch: {entry.get('path')}")
    return {
        "target_sha256": canonical,
        "source_identity_count": len(payload.get("source_identity", ())),
        "run_count": len(RUNS),
        "structure_panel_sha256": {
            panel: payload["structure_panels"][panel]["selected_panel_sha256"] for panel in ("P1", "P2")
        },
    }


def assess_run(raw: dict[str, Any], expected: dict[str, Any]) -> dict[str, Any]:
    if raw.get("schema") != RAW_SCHEMA:
        raise ValueError("raw report schema mismatch")
    if raw.get("run_id") != expected["id"] or raw.get("panel") != expected["panel"] or raw.get("cohort") != expected["cohort"]:
        raise ValueError("raw report run identity mismatch")
    if int(raw.get("world_seed", -1)) != int(expected["world_seed"]):
        raise ValueError("raw report world seed mismatch")
    integrity = bool(
        int(raw.get("ticks_recorded", -1)) == PANEL_TICKS
        and raw.get("initial_static_policy_learning_affordance_all") is True
        and raw.get("structural_inheritance_all") is True
        and raw.get("newborn_acquired_delta_zero_all") is True
        and raw.get("parent_child_identity_all") is True
        and raw.get("layered_capture_integrity_all") is True
        and raw.get("mutation_evolution_enabled") is False
        and raw.get("observer_feedback_to_subject") is False
        and raw.get("designer_fitness_or_reward") is False
    )
    reacquired = sorted({int(x) for x in raw.get("reacquired_structure_indices", ())})
    if any(x < 0 or x >= INITIAL_ENTITIES for x in reacquired):
        integrity = False
    return {
        "run_id": expected["id"],
        "panel": expected["panel"],
        "cohort": expected["cohort"],
        "world_seed": int(expected["world_seed"]),
        "valid": integrity,
        "reacquired_structure_indices": reacquired,
        "reacquired_structure_count": len(reacquired),
        "generation1_persistent_writer_event_count": int(raw.get("generation1_persistent_writer_event_count", 0)),
        "max_generation": int(raw.get("max_generation", 0)),
    }


def assemble_panel(run_results: list[dict[str, Any]]) -> dict[str, Any]:
    by_id = {x["run_id"]: x for x in run_results}
    if set(by_id) != set(RUN_IDS):
        raise ValueError("assessed run set mismatch")
    invalid_runs = sum(not bool(x["valid"]) for x in run_results)
    panels: dict[str, Any] = {}
    overall = invalid_runs == 0
    for panel in ("P1", "P2"):
        cohorts: dict[str, Any] = {}
        sets: dict[str, set[int]] = {}
        for cohort in ("A", "B"):
            rows = [by_id[x["id"]] for x in RUNS if x["panel"] == panel and x["cohort"] == cohort]
            union: set[int] = set()
            for row in rows:
                union.update(int(x) for x in row["reacquired_structure_indices"])
            sets[cohort] = union
            cohorts[cohort] = {
                "run_count": len(rows),
                "valid_run_count": sum(bool(x["valid"]) for x in rows),
                "reacquired_structure_indices": sorted(union),
                "reacquired_structure_count": len(union),
                "generation1_persistent_writer_event_count": sum(int(x["generation1_persistent_writer_event_count"]) for x in rows),
            }
        recurrent = sorted(sets["A"] & sets["B"])
        supported = bool(
            all(cohorts[c]["valid_run_count"] == cohorts[c]["run_count"] for c in ("A", "B"))
            and recurrent
        )
        panels[panel] = {
            "cohorts": cohorts,
            "recurrent_structure_indices": recurrent,
            "recurrent_structure_count": len(recurrent),
            "supported": supported,
        }
        overall = bool(overall and supported)
    status = "INVALID_FAIL_CLOSED" if invalid_runs else SUCCESS_LABEL if overall else "NOT_SUPPORTED_OR_INCONCLUSIVE"
    return {
        "schema": PANEL_SCHEMA,
        "study_id": STUDY_ID,
        "status": status,
        "repeatable_across_fresh_structure_panels": bool(overall),
        "generation1_structural_learning_affordance_reacquisition_supported": bool(overall),
        "invalid_run_count": int(invalid_runs),
        "structure_panels": panels,
        "historical_rate_threshold_applied": False,
        "static_affordance_positive_fitness_sign_assumed": False,
        "selection_qualification": False,
        "correlated_mutation_mechanism_admitted": False,
        "de_novo_enrichment_qualification": False,
        "observer_feedback_to_subject": False,
        "designer_fitness_or_reward": False,
        "catalytic_qualification": False,
    }
