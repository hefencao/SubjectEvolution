from __future__ import annotations

from dataclasses import replace
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from studies.knowledge_compositional_donor_source_health_apparatus_preflight_v1.preflight import CUES
from studies.knowledge_compositional_donor_source_health_world_training_runner_preflight_v1.preflight import compose_v11_u0_config

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
TARGET = HERE / "target.json"
SOURCE_SNAPSHOT = HERE / "source_snapshot.npz"
SOURCE_MANIFEST = HERE / "source_snapshot_manifest.json"
BODY_BASELINE = HERE / "body_baseline.npz"
BODY_MANIFEST = HERE / "body_baseline_manifest.json"
FRESH_AUDIT = HERE / "fresh_identity_audit.json"
RESULT_ROOT = Path("/home/unkloser/projects/SubjectEvolution-results/knowledge_compositional_donor_multi_hit_u0_formal_v1")

STUDY_ID = "KNOWLEDGE-COMPOSITIONAL-DONOR-MULTI-HIT-U0-FORMAL-V1"
PREREG_EXPERIMENT_ID = "PREREGISTER_UNIFIED_SUBJECT_GRAPH_COMPOSITIONAL_KNOWLEDGE_MULTI_HIT_U0_DONOR_SOURCE_HEALTH_FORMAL"
EXECUTE_EXPERIMENT_ID = "EXECUTE_UNIFIED_SUBJECT_GRAPH_COMPOSITIONAL_KNOWLEDGE_MULTI_HIT_U0_DONOR_SOURCE_HEALTH_FORMAL_RAW"
ASSESS_EXPERIMENT_ID = "ASSESS_UNIFIED_SUBJECT_GRAPH_COMPOSITIONAL_KNOWLEDGE_MULTI_HIT_U0_DONOR_SOURCE_HEALTH_FORMAL_RAW"
TARGET_SCHEMA = "se-knowledge-compositional-donor-multi-hit-u0-formal-target-v1"
RAW_UNIT_SCHEMA = "se-knowledge-compositional-donor-multi-hit-u0-formal-raw-unit-v1"
PANEL_SCHEMA = "se-knowledge-compositional-donor-multi-hit-u0-formal-raw-panel-v1"
ASSESSMENT_SCHEMA = "se-knowledge-compositional-donor-multi-hit-u0-formal-assessment-v1"

SOURCE_COUNT = 136
H = 128
BODY_SEED = 834010001
E_TASK_SEEDS = tuple(range(834110001, 834110137))
F_TASK_SEEDS = tuple(range(834120001, 834120137))
MAX_WORKERS = 16
TRAINING_STEP_BUDGET = SOURCE_COUNT * 2 * H
E_READOUT_PER_SOURCE = 3
F_READOUT_PER_SOURCE = 18
READOUT_STEP_BUDGET = SOURCE_COUNT * (E_READOUT_PER_SOURCE + F_READOUT_PER_SOURCE)
TOTAL_STEP_BUDGET = TRAINING_STEP_BUDGET + READOUT_STEP_BUDGET

# Focal local identities are deliberately disjoint between E and F even though
# each task runs in an independent Simulation namespace.
E_LAYOUT = {"donor_row": 0, "training_rows": [2], "heldout_rows": [3]}
F_LAYOUT = {"donor_row": 1, "training_rows": [4, 5, 6, 7], "heldout_rows": [8, 9, 10, 11]}
LOCAL_BODY_SUBJECT_BASE = 1_000_000_000
INITIAL_ENTITIES = 64
MAX_ENTITIES = 128

OUTCOMES = (
    "D0R_HELDOUT_READOUT_NOT_EVALUABLE",
    "D0P_PREEXISTING_HELDOUT_COMPETENCE",
    "D0A_EXPERIENCE_NOT_IDENTIFYING",
    "D0B_IDENTIFYING_EXPERIENCE_NO_LEARNING_WRITE",
    "D0C_IDENTIFYING_WRITE_NO_CAUSAL_HELDOUT_COMPETENCE",
    "D1_COMPETENCE_WITHOUT_COMPETENCE_LINKED_CARRIER",
    "D2_COMPETENCE_LINKED_CARRIER_READY_FOR_T",
)


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def task_assignment(ordinal: int) -> dict[str, int]:
    if not 0 <= ordinal < SOURCE_COUNT:
        raise ValueError("source ordinal outside frozen denominator")
    block, within = divmod(ordinal, 4)
    return {
        "E_hidden_X": within,
        "F_hidden_Y": (within + block) % 4,
        "F_fixed_raw_coordinate": (within + 2 * block + 1) % 4,
    }


def local_entity_id(row: int) -> int:
    return int(row) + 1


def local_subject_id(row: int) -> int:
    return LOCAL_BODY_SUBJECT_BASE + 2 * int(row)


def identity_layout(task: str) -> dict[str, Any]:
    layout = E_LAYOUT if task == "E" else F_LAYOUT if task == "F" else None
    if layout is None:
        raise ValueError(task)
    return {
        **layout,
        "donor_entity_id": local_entity_id(layout["donor_row"]),
        "donor_subject_id": local_subject_id(layout["donor_row"]),
        "training_entity_ids": [local_entity_id(x) for x in layout["training_rows"]],
        "training_subject_ids": [local_subject_id(x) for x in layout["training_rows"]],
        "heldout_entity_ids": [local_entity_id(x) for x in layout["heldout_rows"]],
        "heldout_subject_ids": [local_subject_id(x) for x in layout["heldout_rows"]],
    }


def readout_keys(ordinal: int, task: str, hidden_y: int | None = None) -> list[str]:
    seed = E_TASK_SEEDS[ordinal] if task == "E" else F_TASK_SEEDS[ordinal]
    prefix = f"{seed}:{task}:source{ordinal:03d}"
    if task == "E":
        return [f"{prefix}:pre", f"{prefix}:post:intact", f"{prefix}:post:cut"]
    if hidden_y is None:
        raise ValueError("F readout keys require hidden_y")
    z_indices = [i for i in range(4) if i != hidden_y]
    keys = [f"{prefix}:pre:z{z}:o{o}" for z in z_indices for o in (0, 1)]
    keys += [f"{prefix}:post:z{z}:o{o}:{arm}" for z in z_indices for o in (0, 1) for arm in ("intact", "cut")]
    return keys


def task_units() -> list[dict[str, Any]]:
    source_manifest = json.loads(SOURCE_MANIFEST.read_text())
    endpoints = source_manifest["endpoint_indices"]
    out: list[dict[str, Any]] = []
    for ordinal, endpoint in enumerate(endpoints):
        assignment = task_assignment(ordinal)
        for task, seeds in (("E", E_TASK_SEEDS), ("F", F_TASK_SEEDS)):
            unit = {
                "source_ordinal": ordinal,
                "source_endpoint": int(endpoint),
                "task": task,
                "task_seed": seeds[ordinal],
                "body_baseline_ordinal": ordinal,
                "identity_namespace": f"task-seed:{seeds[ordinal]}",
                "identity_layout": identity_layout(task),
                "hidden_assignment": assignment,
                "readout_keys": readout_keys(ordinal, task, assignment["F_hidden_Y"] if task == "F" else None),
            }
            out.append(unit)
    return out


def task_config(seed: int):
    base = compose_v11_u0_config()
    return replace(
        base,
        world=replace(base.world, initial_entities=INITIAL_ENTITIES, max_entities=MAX_ENTITIES),
        run=replace(base.run, seed=int(seed), ticks=H + 64, metrics_period=H + 65, checkpoint_period=H + 65),
    )


def target_source_paths() -> tuple[str, ...]:
    base = "studies/knowledge_compositional_donor_multi_hit_u0_formal_v1"
    return (
        f"{base}/contract.py",
        f"{base}/run_panel.py",
        f"{base}/assessor.py",
        f"{base}/test_contract.py",
        f"{base}/preexec.py",
        f"{base}/freeze_assets.py",
        f"{base}/source_snapshot.npz",
        f"{base}/source_snapshot_manifest.json",
        f"{base}/body_baseline.npz",
        f"{base}/body_baseline_manifest.json",
        f"{base}/fresh_identity_audit.json",
        "docs/迭代/v0.833_compositional_knowledge_multi_hit_U0_formal_D_contract_source-first审查.md",
        "studies/knowledge_compositional_donor_formal_d_contract_review_v1/review.json",
        "studies/knowledge_compositional_donor_multi_hit_u0_source_binding_preflight_v1/preflight.py",
        "studies/knowledge_compositional_donor_source_health_end_to_end_training_smoke_v1/smoke.py",
        "studies/knowledge_compositional_donor_source_health_runner_readiness_review_v1/review.py",
        "studies/knowledge_compositional_donor_source_health_f_balanced_paired_swap_preflight_v1/preflight.py",
        "studies/knowledge_compositional_donor_source_health_apparatus_preflight_v1/preflight.py",
        "src/se/subjects/graph.py",
        "src/se/runtime/sim.py",
        "src/se/subject_vm/runtime.py",
    )


def build_target(*, project: Path = PROJECT) -> dict[str, Any]:
    source_manifest = json.loads(SOURCE_MANIFEST.read_text())
    body_manifest = json.loads(BODY_MANIFEST.read_text())
    audit = json.loads(FRESH_AUDIT.read_text())
    units = task_units()
    assignment_rows = [task_assignment(i) for i in range(SOURCE_COUNT)]
    x_counts = {str(i): sum(x["E_hidden_X"] == i for x in assignment_rows) for i in range(4)}
    y_counts = {str(i): sum(x["F_hidden_Y"] == i for x in assignment_rows) for i in range(4)}
    c_counts = {str(i): sum(x["F_fixed_raw_coordinate"] == i for x in assignment_rows) for i in range(4)}
    e_focal = set(identity_layout("E")["training_entity_ids"] + identity_layout("E")["heldout_entity_ids"] + [identity_layout("E")["donor_entity_id"]])
    f_focal = set(identity_layout("F")["training_entity_ids"] + identity_layout("F")["heldout_entity_ids"] + [identity_layout("F")["donor_entity_id"]])
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "PREREGISTRATION",
        "parent_experiment_id": "REVIEW_UNIFIED_SUBJECT_GRAPH_COMPOSITIONAL_KNOWLEDGE_DONOR_MULTI_HIT_U0_SOURCE_BINDING_RESULT_SOURCE_FIRST",
        "question": "Across every prospectively frozen topology_owner_hits>=2 U0 source, can ordinary lifetime Learning form E raw-coordinate or F cue-defined responsibility, manifest learned-delta-causal heldout competence, and couple that competence to an ordinary 24D carrier?",
        "source": {
            "count": SOURCE_COUNT,
            "eligibility": "v0.814 topology_owner_hits >= 2 only",
            "endpoint_indices": source_manifest["endpoint_indices"],
            "endpoint_indices_v0832_array_sha256": source_manifest["endpoint_indices_v0832_array_sha256"],
            "selected_owner_hits_v0832_array_sha256": source_manifest["selected_owner_hits_v0832_array_sha256"],
            "all_structural_sha256": source_manifest["all_structural_sha256"],
            "eligible_structural_sha256": source_manifest["eligible_structural_sha256"],
            "snapshot_file_sha256": source_manifest["snapshot_file_sha256"],
            "all_136_retained": True,
            "zero_node_sources_retained": 17,
            "zero_edge_sources_retained": 36,
        },
        "fresh_identity_audit": audit,
        "body_baseline": {
            "seed": BODY_SEED,
            "file_sha256": body_manifest["body_file_sha256"],
            "source_ordinal_mapping": "o -> body baseline row o",
            "paired_fields": body_manifest["paired_fields"],
            "identity_fields_excluded": body_manifest["excluded_identity_fields"],
            "E_F_exact_same_body_payload_before_task_fixture": True,
            "task_current_identity_not_copied_from_body_baseline": True,
            "Simulation_step_calls": 0,
        },
        "task_contract": {
            "tasks_per_source": ["E", "F"],
            "task_units": len(units),
            "E_task_seeds": list(E_TASK_SEEDS),
            "F_task_seeds": list(F_TASK_SEEDS),
            "E_identity_layout": identity_layout("E"),
            "F_identity_layout": identity_layout("F"),
            "E_F_focal_local_entity_ids_disjoint": e_focal.isdisjoint(f_focal),
            "global_identity_namespace": "(task_seed, local entity/subject id)",
            "E_F_task_seed_namespaces_disjoint": set(E_TASK_SEEDS).isdisjoint(F_TASK_SEEDS),
            "training_and_heldout_local_identities_disjoint_within_each_task": True,
            "task_units_sha256": canonical_sha256(units),
        },
        "hidden_assignment": {
            "formula": {
                "block": "o // 4",
                "within": "o % 4",
                "E_hidden_X": "within",
                "F_hidden_Y": "(within + block) % 4",
                "F_fixed_raw_coordinate": "(within + 2*block + 1) % 4",
            },
            "E_hidden_X_counts": x_counts,
            "F_hidden_Y_counts": y_counts,
            "F_fixed_raw_coordinate_counts": c_counts,
            "assignment_sha256": canonical_sha256(assignment_rows),
        },
        "training": {
            "H": H,
            "F_four_episode_cycles": H // 4,
            "real_Simulation_step_required": True,
            "ordinary_parameterized_SHARE_only": True,
            "ordinary_feedback_plasticity_only": True,
            "no_forced_action_candidate_or_working_set": True,
            "no_correct_choice_teacher": True,
            "no_result_conditioned_extension_retry_or_replacement": True,
            "authoritative_training_step_budget": TRAINING_STEP_BUDGET,
        },
        "readout": {
            "E_steps_per_source": E_READOUT_PER_SOURCE,
            "F_steps_per_source": F_READOUT_PER_SOURCE,
            "total_readout_step_budget": READOUT_STEP_BUDGET,
            "F_three_non_Y_contrasts_times_two_orientations": True,
            "pretraining_heldout_opportunity_required": True,
            "post_intact_cut_common_random_context": True,
            "post_intact_cut_observation_surface_exact_match_required": True,
            "surface_definition": "exact serialized ordinary partner_entity_ids + partner_mask + partner_energy on paired intact/cut readout clones",
            "surface_absence_or_pair_mismatch_outcome": OUTCOMES[0],
            "max_world_actions_per_clone": 1,
            "readout_feedback_writes": False,
            "readout_keys_sha256": canonical_sha256([x["readout_keys"] for x in units]),
            "D0R_extra_key_or_action_forbidden": True,
        },
        "typed_outcomes_in_precedence_order": list(OUTCOMES),
        "primary_estimand": {
            "E": "full 136-source seven-way typed histogram",
            "F": "full 136-source seven-way typed histogram",
            "numeric_source_inclusion_support_floor": None,
            "D0R_retained_in_denominator": True,
            "conditional_non_D0R_identifying_write_positive_are_descriptive_only": True,
        },
        "budget": {
            "training_step_calls": TRAINING_STEP_BUDGET,
            "readout_step_calls": READOUT_STEP_BUDGET,
            "total_logical_task_step_calls": TOTAL_STEP_BUDGET,
            "expected_total": 37672,
        },
        "execution_contract": {
            "max_workers": MAX_WORKERS,
            "single_cli_invocation": True,
            "single_use_external_result_root": str(RESULT_ROOT),
            "result_root_absent_at_freeze": not RESULT_ROOT.exists(),
            "root_creation_consumes_namespace_even_if_execution_invalid": True,
            "resume_forbidden": True,
            "retry_forbidden": True,
            "seed_replacement_forbidden": True,
            "source_replacement_forbidden": True,
            "horizon_extension_forbidden": True,
            "partial_to_final_atomic_replace": True,
            "every_unit_final_raw_or_explicit_execution_invalid": True,
            "raw_runner_performs_no_D_classification": True,
            "independent_raw_assessor_required": True,
            "fresh_execution_before_clean_prereg_commit": 0,
            "run_only_after_clean_prereg_commit": True,
        },
        "mechanism_boundary": {
            "resource_v11": True,
            "ordinary86D": True,
            "legacy_flat": True,
            "topology_owner_probability": 0.01,
            "NGLK": False,
            "GenomeOrganization": False,
            "legacy_Knowledge_assistance": False,
            "operation_ABI_change": False,
            "task_specific_observation_oracle": False,
            "T_P_R_C_G_fitness_Selection_V7": False,
        },
        "source_identity": [{"path": p, "sha256": file_sha256(project / p)} for p in target_source_paths()],
        "claim_boundary": "Formal D donor source-health only. D2 means learned-delta-causal heldout competence plus a learned-state-dependent ordinary 24D carrier on the same activation; it does not establish receiver-portable X/Y semantics, transfer, composition, fitness, Selection or V7.",
    }
    unsigned["runner_sha256"] = next(x["sha256"] for x in unsigned["source_identity"] if x["path"].endswith("/run_panel.py"))
    unsigned["assessor_sha256"] = next(x["sha256"] for x in unsigned["source_identity"] if x["path"].endswith("/assessor.py"))
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(*, target: Path = TARGET, project: Path = PROJECT, require_result_root_absent: bool = True) -> dict[str, Any]:
    data = json.loads(target.read_text())
    unsigned = {k: v for k, v in data.items() if k != "canonical_sha256"}
    if canonical_sha256(unsigned) != data.get("canonical_sha256"):
        raise ValueError("target canonical drift")
    if data["source"]["count"] != SOURCE_COUNT or len(data["task_contract"]["E_task_seeds"]) != SOURCE_COUNT or len(data["task_contract"]["F_task_seeds"]) != SOURCE_COUNT:
        raise ValueError("formal denominator drift")
    if data["budget"]["total_logical_task_step_calls"] != TOTAL_STEP_BUDGET != 37672:
        raise ValueError("formal step budget drift")
    if data["typed_outcomes_in_precedence_order"] != list(OUTCOMES):
        raise ValueError("D taxonomy drift")
    if not data["readout"]["post_intact_cut_observation_surface_exact_match_required"]:
        raise ValueError("v0.825 observation-surface equality contract missing")
    if not data["task_contract"]["E_F_focal_local_entity_ids_disjoint"] or not data["task_contract"]["E_F_task_seed_namespaces_disjoint"]:
        raise ValueError("E/F current identity isolation drift")
    for item in data["source_identity"]:
        p = project / item["path"]
        if not p.is_file() or file_sha256(p) != item["sha256"]:
            raise ValueError(f"source drift: {item['path']}")
    if require_result_root_absent and RESULT_ROOT.exists():
        raise ValueError("single-use formal result root already exists/consumed")
    return {
        "canonical_sha256": data["canonical_sha256"],
        "source_count": SOURCE_COUNT,
        "task_units": 2 * SOURCE_COUNT,
        "total_step_budget": TOTAL_STEP_BUDGET,
        "source_identity_count": len(data["source_identity"]),
        "result_root_absent": not RESULT_ROOT.exists(),
    }
