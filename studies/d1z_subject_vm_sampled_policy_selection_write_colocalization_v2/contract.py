"""Frozen contract for sampled-policy causal-eligibility Selection write co-localization replication diagnostic v2."""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
from typing import Any

import numpy as np

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
STUDY_ID = "SUBJECT-NN-SAMPLED-POLICY-CAUSAL-ELIGIBILITY-SELECTION-WRITE-COLOCALIZATION-DIAGNOSTIC-V2"
TARGET_SCHEMA = "se-subject-vm-sampled-policy-selection-write-colocalization-target-v2"
ARM_SCHEMA = "se-subject-vm-sampled-policy-selection-write-colocalization-arm-v2"
PANEL_SCHEMA = "se-subject-vm-sampled-policy-selection-write-colocalization-panel-v2"
RESULT_SUBDIR = "subject_vm_sampled_policy_selection_write_colocalization_v2"
STATIC_AFFORDANCE_SCHEMA = "static-policy-learning-affordance-v1"
POLICY_DECISION_ELIGIBILITY_SCHEMA = "sampled-categorical-causal-ancestry-score-v1"
FEEDBACK_PLASTICITY_ELIGIBILITY_SOURCE_SCHEMA = "sampled-policy-decision-v1"
RUNTIME_BASELINE_VERSION = "0.263.0"
INITIAL_ENTITIES = 24
MAX_ENTITIES = 64
PANEL_TICKS = 256
THOUGHT_EVENT_CAPACITY = 64
THOUGHT_EVENT_RETENTION_TICKS = 48
ASSIGNMENTS = ("A", "B")
CELLS = ("H1", "H0")
EPS = 1e-12
PREREG_TEST_COUNT = 29

# Fixed, symmetric static-supply capacity selected before any world Simulation.
STRUCTURE_CANDIDATE_SEEDS = {
    "P1": tuple(range(135101, 135125)),
    "P2": tuple(range(135125, 135149)),
}
BLOCKS = (
    {"id": "P1A1", "panel": "P1", "cohort": "A", "world_seed": 135201, "assignment_seed": 135301, "replacement_seed": 135401},
    {"id": "P1A2", "panel": "P1", "cohort": "A", "world_seed": 135202, "assignment_seed": 135302, "replacement_seed": 135402},
    {"id": "P1B1", "panel": "P1", "cohort": "B", "world_seed": 135203, "assignment_seed": 135303, "replacement_seed": 135403},
    {"id": "P1B2", "panel": "P1", "cohort": "B", "world_seed": 135204, "assignment_seed": 135304, "replacement_seed": 135404},
    {"id": "P2A1", "panel": "P2", "cohort": "A", "world_seed": 135205, "assignment_seed": 135305, "replacement_seed": 135405},
    {"id": "P2A2", "panel": "P2", "cohort": "A", "world_seed": 135206, "assignment_seed": 135306, "replacement_seed": 135406},
    {"id": "P2B1", "panel": "P2", "cohort": "B", "world_seed": 135207, "assignment_seed": 135307, "replacement_seed": 135407},
    {"id": "P2B2", "panel": "P2", "cohort": "B", "world_seed": 135208, "assignment_seed": 135308, "replacement_seed": 135408},
)

STATIC_PATH = PROJECT / "studies/d1z_subject_vm_generation1_structural_learning_affordance_reacquisition_v1/contract.py"
_spec = importlib.util.spec_from_file_location("sampled_policy_write_colocalization_static_owner", STATIC_PATH)
if _spec is None or _spec.loader is None:
    raise RuntimeError("could not load static affordance owner")
STATIC = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(STATIC)


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def structure_pairs()->list[tuple[int,int]]: return [(i,i+1) for i in range(0,INITIAL_ENTITIES,2)]
def block_by_id(block_id:str)->dict[str,Any]:
 for b in BLOCKS:
  if b['id']==block_id:return dict(b)
 raise ValueError(block_id)
def heredity_on(cell:str)->bool:
 if cell not in CELLS: raise ValueError(cell)
 return cell=='H1'
def sign(value:float)->int: return 1 if value>EPS else -1 if value < -EPS else 0
def D(a:int,b:int)->float:
 total=int(a)+int(b); return 0.0 if total<=0 else float((int(a)-int(b))/total)
def C(da:float,db:float)->float:return float((da+db)/2.0)
def I(da:float,db:float)->float:return float((da-db)/2.0)
def aligned_nonzero(effect:float,reference:float)->bool:return sign(effect)!=0 and sign(effect)==sign(reference)


def candidate_positive_descriptors(panel: str) -> tuple[list[dict[str, Any]], dict[str, int]]:
    if panel not in STRUCTURE_CANDIDATE_SEEDS:
        raise KeyError(panel)
    positives: list[dict[str, Any]] = []
    counts: dict[str, int] = {}
    for seed in STRUCTURE_CANDIDATE_SEEDS[panel]:
        runtime = STATIC._candidate_runtime(seed)
        storage = runtime.storage
        if storage is None:
            raise RuntimeError("candidate storage missing")
        n = 0
        for row in range(INITIAL_ENTITIES):
            rec = STATIC.static_affordance_record(storage, row)
            if rec["static_policy_learning_affordance"] is not True:
                continue
            n += 1
            positives.append(
                {
                    "candidate_seed": int(seed),
                    "source_row": int(row),
                    "structural_sha256": STATIC.structural_hash(storage, row),
                    "affordance_schema": STATIC_AFFORDANCE_SCHEMA,
                }
            )
        counts[str(int(seed))] = n
    return positives, counts


def selected_panel_descriptors(panel: str) -> tuple[list[dict[str, Any]], dict[str, int], int]:
    positives, counts = candidate_positive_descriptors(panel)
    if len(positives) < INITIAL_ENTITIES:
        raise RuntimeError("static-positive candidate supply insufficient")
    selected = [dict(x) for x in positives[:INITIAL_ENTITIES]]
    if len({x["structural_sha256"] for x in selected}) != INITIAL_ENTITIES:
        raise RuntimeError("selected structure hashes not unique")
    return selected, counts, len(positives)


def materialize_panel_arrays(panel: str, descriptors: list[dict[str, Any]]) -> tuple[dict[str, np.ndarray], list[str]]:
    if len(descriptors) != INITIAL_ENTITIES:
        raise ValueError("descriptor count")
    cache: dict[int, Any] = {}
    selected: list[tuple[Any, int]] = []
    hashes: list[str] = []
    for item in descriptors:
        seed = int(item["candidate_seed"])
        row = int(item["source_row"])
        if seed not in STRUCTURE_CANDIDATE_SEEDS[panel]:
            raise ValueError("seed outside panel")
        runtime = cache.setdefault(seed, STATIC._candidate_runtime(seed))
        storage = runtime.storage
        if storage is None:
            raise RuntimeError("candidate storage missing")
        if STATIC.static_affordance_record(storage, row)["static_policy_learning_affordance"] is not True:
            raise ValueError("descriptor not static-positive")
        digest = STATIC.structural_hash(storage, row)
        if digest != item["structural_sha256"]:
            raise ValueError("descriptor hash drift")
        selected.append((storage, row))
        hashes.append(digest)
    names = selected[0][0].structural_array_names()
    arrays = {name: np.stack([np.asarray(getattr(st, name)[row]).copy() for st, row in selected], axis=0) for name in names}
    return arrays, hashes


def panel_descriptor_sha(panel: str) -> str:
    d, _, _ = selected_panel_descriptors(panel)
    return canonical_sha256(d)


def assignment_indices(seed:int,assignment:str)->list[int]:
 if assignment not in ASSIGNMENTS: raise ValueError(assignment)
 p=np.random.default_rng(int(seed)).permutation(INITIAL_ENTITIES).astype(np.int32).tolist()
 if assignment=='A': return [int(x) for x in p]
 q=list(map(int,p)); pos={s:i for i,s in enumerate(q)}
 for a,b in structure_pairs():
  ia,ib=pos[a],pos[b]; q[ia],q[ib]=q[ib],q[ia]; pos[a],pos[b]=ib,ia
 return q


def reciprocal_ok(a: list[int], b: list[int]) -> bool:
    if sorted(a) != list(range(INITIAL_ENTITIES)) or sorted(b) != list(range(INITIAL_ENTITIES)):
        return False
    posa = {s: i for i, s in enumerate(a)}; posb = {s: i for i, s in enumerate(b)}
    return all(posb[x] == posa[y] and posb[y] == posa[x] for x, y in structure_pairs())
def replacement_index(*,child_entity_id:int,replacement_seed:int,parent_structure_index:int)->int:
 if not 0<=parent_structure_index<INITIAL_ENTITIES: raise ValueError('parent structure index')
 digest=hashlib.sha256(f"{int(replacement_seed)}:{int(child_entity_id)}".encode()).digest(); rank=int.from_bytes(digest[:8],'little')%(INITIAL_ENTITIES-1)
 return int(rank if rank<parent_structure_index else rank+1)


def _write_pair_present(report: dict[str, Any], s1: int, s2: int) -> bool:
    counts = report.get("generation1_first_persistent_write_owner_count_by_treatment_structure_index", {})
    return bool(int(counts.get(str(s1), 0)) + int(counts.get(str(s2), 0)) > 0)


def assess_block(reports: dict[tuple[str, str], dict[str, Any]], block_id: str) -> dict[str, Any]:
    block = block_by_id(block_id)
    missing = [(a, c) for a in ASSIGNMENTS for c in CELLS if (a, c) not in reports]
    if missing:
        raise ValueError(f"missing arms {missing}")
    first = reports[("A", "H1")]
    same_world = all(
        r.get("world_identity_sha256") == first.get("world_identity_sha256")
        and int(r.get("world_seed", -1)) == int(block["world_seed"])
        for r in reports.values()
    )
    same_panel = all(
        r.get("structure_panel_sha256") == first.get("structure_panel_sha256")
        and r.get("structure_panel_descriptor_sha256") == first.get("structure_panel_descriptor_sha256")
        for r in reports.values()
    )
    assignment_ok = all(
        reports[(a, c)].get("treatment_structure_index_by_lineage") == reports[(a, "H1")].get("treatment_structure_index_by_lineage")
        for a in ASSIGNMENTS for c in CELLS
    ) and all(bool(reports[(a, c)].get("reciprocal_assignment_integrity", False)) for a in ASSIGNMENTS for c in CELLS)
    sampled_policy_ok = all(
        r.get("policy_decision_eligibility_schema") == POLICY_DECISION_ELIGIBILITY_SCHEMA
        and r.get("feedback_plasticity_eligibility_source_schema") == FEEDBACK_PLASTICITY_ELIGIBILITY_SOURCE_SCHEMA
        and not bool(r.get("E6_binding_or_consumption_enabled", True))
        for r in reports.values()
    )
    capture_ok = all(bool(r.get("persistent_write_capture_integrity_all", False)) for r in reports.values())
    common = all(
        int(r.get("ticks_recorded", -1)) == PANEL_TICKS
        and bool(r.get("initial_static_policy_learning_affordance_all", False))
        and bool(r.get("parent_child_identity_all", False))
        and bool(r.get("newborn_acquired_delta_zero_all", False))
        and bool(r.get("inherit_structure_on_birth", False))
        and not bool(r.get("observer_lineage_or_structure_feedback", True))
        and not bool(r.get("designer_fitness_or_reward", True))
        and not bool(r.get("mutation_evolution_enabled", True))
        for r in reports.values()
    )
    h1_exact = all(
        bool(reports[(a, "H1")].get("parent_copy_pre_replacement_all", False))
        and int(reports[(a, "H1")].get("neutral_replacement_count", -1)) == 0
        and bool(reports[(a, "H1")].get("generation1_H1_first_write_structure_identity_exact_all", False))
        for a in ASSIGNMENTS
    )
    h0_neutral = all(
        bool(reports[(a, "H0")].get("parent_copy_pre_replacement_all", False))
        and int(reports[(a, "H0")].get("neutral_replacement_count", -1)) == int(reports[(a, "H0")].get("birth_count", -2))
        and bool(reports[(a, "H0")].get("neutral_replacement_parent_identity_different_all", False))
        and bool(reports[(a, "H0")].get("neutral_replacement_source_panel_all", False))
        and bool(reports[(a, "H0")].get("neutral_replacement_static_positive_all", False))
        and bool(reports[(a, "H0")].get("neutral_replacement_nonstructural_unchanged_all", False))
        and bool(reports[(a, "H0")].get("neutral_replacement_before_next_activation_all", False))
        for a in ASSIGNMENTS
    )
    integrity = bool(same_world and same_panel and assignment_ok and sampled_policy_ok and capture_ok and common and h1_exact and h0_neutral)
    pairs: list[dict[str, Any]] = []
    for pi, (s1, s2) in enumerate(structure_pairs()):
        row: dict[str, Any] = {"pair_ordinal": pi, "structures": [s1, s2]}
        for cell in CELLS:
            ds: list[float] = []
            write_by_assignment: list[bool] = []
            for assignment in ASSIGNMENTS:
                counts = reports[(assignment, cell)].get("descendant_parent_births_by_treatment_structure_index", {})
                ds.append(D(counts.get(str(s1), 0), counts.get(str(s2), 0)))
                write_by_assignment.append(_write_pair_present(reports[(assignment, cell)], s1, s2))
            row[f"D_{cell}"] = ds
            row[f"C_{cell}"] = C(*ds)
            row[f"I_{cell}"] = I(*ds)
            row[f"{cell}_generation1_first_persistent_write_opportunity_by_assignment"] = write_by_assignment
        pairs.append(row)
    return {
        "block_id": block_id,
        "panel": block["panel"],
        "cohort": block["cohort"],
        "world_seed": block["world_seed"],
        "assignment_seed": block["assignment_seed"],
        "replacement_seed": block["replacement_seed"],
        "integrity_ok": integrity,
        "same_world": same_world,
        "same_structure_panel": same_panel,
        "assignment_ok": assignment_ok,
        "sampled_policy_credit_config_ok": sampled_policy_ok,
        "persistent_write_capture_integrity_ok": capture_ok,
        "H1_exact_copy_valid": h1_exact,
        "H0_static_positive_neutral_replacement_valid": h0_neutral,
        "pair_results": pairs,
    }


def assemble_panel(block_results: list[dict[str, Any]]) -> dict[str, Any]:
    by = {x["block_id"]: x for x in block_results}
    if set(by) != {x["id"] for x in BLOCKS}:
        raise ValueError("block set mismatch")
    invalid = sum(not bool(x["integrity_ok"]) for x in block_results)
    panels: dict[str, Any] = {}
    identified_total = 0
    primary_heredity_total = 0
    overall = invalid == 0
    for panel in ("P1", "P2"):
        blocks = [by[x["id"]] for x in BLOCKS if x["panel"] == panel]
        integ = all(x["integrity_ok"] for x in blocks)
        pair_out: list[dict[str, Any]] = []
        for pi, (s1, s2) in enumerate(structure_pairs()):
            cohorts: dict[str, Any] = {}
            for cohort in ("A", "B"):
                bs = [x for x in blocks if x["cohort"] == cohort]
                h1 = float(sum(x["pair_results"][pi]["C_H1"] for x in bs) / len(bs))
                h0 = float(sum(x["pair_results"][pi]["C_H0"] for x in bs) / len(bs))
                dh = h1 - h0
                write_opportunity = any(
                    any(bool(v) for v in x["pair_results"][pi]["H1_generation1_first_persistent_write_opportunity_by_assignment"])
                    for x in bs
                )
                cohorts[cohort] = {
                    "C_H1": h1,
                    "C_H0": h0,
                    "DeltaH": dh,
                    "H1_generation1_first_persistent_write_opportunity": bool(write_opportunity),
                }
            primary = sign(cohorts["A"]["C_H1"]) != 0 and sign(cohorts["A"]["C_H1"]) == sign(cohorts["B"]["C_H1"])
            hdep = all(aligned_nonzero(cohorts[c]["DeltaH"], cohorts[c]["C_H1"]) for c in ("A", "B"))
            primary_heredity = bool(integ and primary and hdep)
            write_recurrence = all(bool(cohorts[c]["H1_generation1_first_persistent_write_opportunity"]) for c in ("A", "B"))
            identified = bool(primary_heredity and write_recurrence)
            primary_heredity_total += int(primary_heredity)
            identified_total += int(identified)
            pair_out.append(
                {
                    "pair_ordinal": pi,
                    "structures": [s1, s2],
                    "cohorts": cohorts,
                    "primary_C_H1_recurrence": primary,
                    "identity_heredity_contribution": hdep,
                    "primary_and_heredity": primary_heredity,
                    "A_B_H1_generation1_first_persistent_write_recurrence": write_recurrence,
                    "identified": identified,
                    "status": "SAMPLED_POLICY_WRITE_COLOCALIZATION_IDENTIFIED" if identified else "NOT_IDENTIFIED",
                }
            )
        supported = bool(integ and any(x["identified"] for x in pair_out))
        overall = bool(overall and supported)
        panels[panel] = {
            "integrity_ok": integ,
            "supported": supported,
            "primary_and_heredity_pair_count": sum(bool(x["primary_and_heredity"]) for x in pair_out),
            "identified_pair_count": sum(bool(x["identified"]) for x in pair_out),
            "pairs": pair_out,
        }
    status = "INVALID_FAIL_CLOSED" if invalid else ("REPEATABLE_SAMPLED_POLICY_CAUSAL_ELIGIBILITY_WRITE_COLOCALIZATION" if overall else "NOT_SUPPORTED_OR_INCONCLUSIVE")
    result = {
        "schema": PANEL_SCHEMA,
        "study_id": STUDY_ID,
        "status": status,
        "repeatable_across_fresh_structure_panels": overall,
        "sampled_policy_write_colocalization_supported": bool(overall),
        "selection_qualification": False,
        "identified_pair_count": identified_total,
        "primary_and_heredity_pair_count": primary_heredity_total,
        "invalid_block_count": invalid,
        "structure_panels": panels,
        "world_block_independent_unit": True,
        "within_world_pairs_clustered": True,
        "all_predeclared_blocks_used": True,
        "realized_write_opportunity_primary_censor": False,
        "historical_effect_threshold_applied": False,
        "static_affordance_positive_fitness_sign_assumed": False,
        "sampled_policy_credit_superiority_claimed": False,
        "exact_B0_B4_branch_performed": False,
        "correlated_mutation_mechanism_admitted": False,
        "de_novo_enrichment_qualification": False,
        "selection_feedback_to_subject": False,
        "designer_fitness_or_reward": False,
        "catalytic_qualification": False,
    }
    result["panel_report_sha256"] = canonical_sha256(result)
    return result


def target_source_paths() -> tuple[str, ...]:
    base = "studies/d1z_subject_vm_sampled_policy_selection_write_colocalization_v2"
    return (
        "docs/alignment/SUBJECT_GRAPH_UNIFIED_CAPABILITY_ALIGNMENT.md",
        "docs/alignment/SUBJECT_GENOME_DEVELOPMENT_ALIGNMENT.md",
        "docs/alignment/SUBJECT_GRAPH_OWNERSHIP_ARCHITECTURE_ALIGNMENT.md",
        "docs/迭代/v0.344_capability_qualified_standing_variation_Selection_source-first审查.md",
        "docs/迭代/v0.345_capability_qualified_standing_variation_Selection_leverage资格预注册.md",
        "docs/迭代/v0.346_capability_qualified_standing_variation_Selection_leverage资格结果.md",
        "docs/迭代/v0.349_balanced_all_pair_capability_qualified_integrated_Selection资格结果.md",
        "docs/迭代/v0.350_integrated_Selection_colocalization_mismatch_credit_source-first审查.md",
        "docs/迭代/v0.351_sampled_policy_causal_eligibility_write_colocalization资格预注册.md",
        "docs/迭代/v0.352_sampled_policy_causal_eligibility_write_colocalization资格结果.md",
        "docs/迭代/v0.353_sampled_policy_write_colocalization_repeatability_source-first审查.md",
        "docs/迭代/v0.354_sampled_policy_write_colocalization_fresh_replication_v2资格预注册.md",
        "docs/results/SUBJECT_NN_SAMPLED_POLICY_CAUSAL_ELIGIBILITY_WRITE_COLOCALIZATION_MIXED_RESULT.md",
        "studies/d1z_subject_vm_generation1_structural_learning_affordance_reacquisition_v1/contract.py",
        "studies/d1z_subject_vm_selection_capability_qualified_leverage_v1/contract.py",
        "studies/d1z_subject_vm_sampled_policy_selection_write_colocalization_v1/contract.py",
        "studies/d1z_subject_vm_sampled_policy_selection_write_colocalization_v1/run_probe.py",
        "studies/d1z_subject_vm_sampled_policy_selection_write_colocalization_v1/target.json",
        f"{base}/README.md",
        f"{base}/LOCAL_RUN_COMMANDS.md",
        f"{base}/contract.py",
        f"{base}/fresh_seed_audit.json",
        f"{base}/run_probe.py",
        f"{base}/run_panel.py",
        f"{base}/independent_assessment.py",
        f"{base}/study.json",
        f"{base}/test_contract.py",
        "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py",
        "configs/mvp_small.json",
        "src/se/__init__.py",
        "src/se/policy.py",
        "src/se/runtime/sim.py",
        "src/se/runtime/reproduction.py",
        "src/se/subject_vm/config.py",
        "src/se/subject_vm/runtime.py",
        "src/se/subject_vm/storage.py",
        "src/se/subject_vm/activation.py",
        "src/se/subject_vm/policy_decision_eligibility.py",
        "src/se/subject_vm/feedback_plasticity.py",
    )


def build_target(*, project: Path = PROJECT) -> dict[str, Any]:
    audit = json.loads((project / "studies/d1z_subject_vm_sampled_policy_selection_write_colocalization_v2/fresh_seed_audit.json").read_text())
    expected = [
        *range(135101, 135149),
        *range(135201, 135209),
        *range(135301, 135309),
        *range(135401, 135409),
    ]
    if audit.get("candidate_seeds") != expected or audit.get("all_candidate_seeds_unused") is not True or audit.get("collisions") != []:
        raise ValueError("fresh audit")
    panels: dict[str, Any] = {}
    for panel in ("P1", "P2"):
        selected, counts, total = selected_panel_descriptors(panel)
        arrays, hashes = materialize_panel_arrays(panel, selected)
        panels[panel] = {
            "candidate_seeds": list(STRUCTURE_CANDIDATE_SEEDS[panel]),
            "candidate_positive_count": total,
            "candidate_positive_count_by_seed": counts,
            "selected_descriptors": selected,
            "selected_panel_sha256": canonical_sha256(selected),
            "selected_structure_hashes": hashes,
            "selected_count": len(selected),
            "all_static_positive": True,
            "arrays_materialized_for_verification_only": list(arrays),
        }
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "PREREGISTRATION",
        "parent_experiment_id": "SUBJECT-NN-SAMPLED-POLICY-WRITE-COLOCALIZATION-REPEATABILITY-REVIEW",
        "runtime_baseline_version": RUNTIME_BASELINE_VERSION,
        "question": "Does the v0.352 one-panel sampled-policy primary+exact-heredity+first-write co-localization result repeat across two entirely fresh capability-qualified structure panels under the identical prerequisite protocol?",
        "frozen_boundaries": {
            "v0352_mixed_result_frozen": True,
            "v0353_one_fresh_replication_admitted": True,
            "protocol_exact_replication_of_v0351": True,
            "selection_qualification_under_test": False,
            "exact_B0_B4_branch_included": False,
            "static_affordance_positive_fitness_sign_assumed": False,
            "sampled_policy_superiority_assumed": False,
            "correlated_mutation_mechanism_admitted": False,
            "latent_ownership_mechanism_admitted": False,
            "de_novo_enrichment_admitted": False,
        },
        "structure_supply_contract": {
            "classifier": STATIC_AFFORDANCE_SCHEMA,
            "candidate_seeds_per_panel": 24,
            "selection_rule": "ascending candidate seed then source row; take first 24 static-positive unique structures",
            "supply_capacity_changed_after_world_outcome": False,
            "outcome_or_fitness_used_for_structure_selection": False,
        },
        "structure_panels": panels,
        "blocks": [dict(x) for x in BLOCKS],
        "credit_source_contract": {
            "policy_decision_schema": POLICY_DECISION_ELIGIBILITY_SCHEMA,
            "feedback_plasticity_eligibility_source_schema": FEEDBACK_PLASTICITY_ELIGIBILITY_SOURCE_SCHEMA,
            "ordinary_feedback_plasticity_modulation_unchanged": True,
            "E6_binding_consumption_enabled": False,
            "canonical_decision_causal_carrier_required": False,
            "shared_runtime_change": False,
            "new_mechanism": False,
        },
        "persistent_write_observer_contract": {
            "surface": "study-local scoped se.subject_vm.runtime.execute_activation wrapper",
            "capture_timing": "ordinary activation pre/post learned arrays before later birth/death release",
            "persistent_write_truth": "exact float32 learned-array bit-pattern mutation",
            "batch_accounting_provenance_required": True,
            "quantized_nonpersistent_update_is_write": False,
            "owner_lifetime_first_write_only_for_opportunity": True,
            "generation_min": 1,
            "H1_exact_treatment_structure_identity_required_for_gate": True,
            "same_tick_death_write_remains_observable": True,
            "branchability_required": False,
            "neutral_branch_created": False,
        },
        "primary_contract": {
            "pairs": [list(x) for x in structure_pairs()],
            "assignments": list(ASSIGNMENTS),
            "cells": list(CELLS),
            "ticks": PANEL_TICKS,
            "H0_replacement_donor_from_same_static_positive_panel": True,
            "H0_replacement_excludes_parent_structure_identity": True,
            "all_predeclared_blocks_in_ITT": True,
            "pair_primary_recurrence": "A/B cohort C_H1 both nonzero same sign",
            "pair_identity_heredity_contribution": "A/B cohort DeltaH nonzero and aligned with C_H1",
            "pair_write_colocalization": "A/B each has at least one H1 generation>=1 owner-lifetime first persistent-write opportunity on either structure side",
            "panel_support": "at least one exact pair satisfies all three gates",
            "overall_support": "both independent panels supported",
            "write_opportunity_never_censors_primary": True,
        },
        "lifecycle_contract": {
            "initial_entities": INITIAL_ENTITIES,
            "max_entities": MAX_ENTITIES,
            "thought_event_capacity": THOUGHT_EVENT_CAPACITY,
            "thought_event_retention_ticks": THOUGHT_EVENT_RETENTION_TICKS,
            "ordinary_learning_enabled_both_cells": True,
            "exact_structural_inheritance_H1": True,
            "newborn_acquired_delta_reset": True,
            "mutation_evolution_enabled": False,
        },
        "execution_contract": {
            "arm_process_isolation": True,
            "arm_count": 32,
            "max_workers_allowed": [0, 16],
            "worker_count_scientific_identity": False,
            "single_use_result_root": True,
            "first_child_failure_terminates_active_children": True,
            "runner_scientific_assessment": False,
            "independent_raw_only_assessment": True,
            "single_use_assessment": True,
            "partial_resume_or_rerun": False,
            "mechanical_completeness_before_assessment": {
                "final_arms": 32,
                "observation_reports": 32,
                "arm_manifests": 32,
                "partials": 0,
            },
        },
        "artifact_contract": {
            "result_subdir": RESULT_SUBDIR,
            "result_root_policy": "project-external",
            "partial_prefix": "_partial_",
            "panel_report": "panel_report.json",
            "artifact_manifest": "artifact_manifest.json",
        },
        "fresh_seed_audit": audit,
        "mechanical_preflight": {
            "preregistration_simulation_runs": 0,
            "synthetic_and_static_tests_passed": PREREG_TEST_COUNT,
            "shared_runtime_change": False,
        },
        "source_identity": [{"path": p, "sha256": file_sha256(project / p)} for p in target_source_paths()],
        "claim_boundary": "Protocol-exact independent replication prerequisite only. Support means the v0.352 sampled-policy three-layer co-localization repeats with at least one qualifying exact pair in each of two entirely fresh panels; it does not establish B2-B4 Learning-to-fitness mediation, Selection qualification, sampled-policy superiority in general, latent ownership necessity, correlated mutation, de-novo enrichment, value or catalytic screening.",
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    d = json.loads(target.read_text())
    can = d.get("canonical_sha256")
    unsigned = {k: v for k, v in d.items() if k != "canonical_sha256"}
    if d.get("schema") != TARGET_SCHEMA or d.get("study_id") != STUDY_ID or canonical_sha256(unsigned) != can:
        raise ValueError("target identity")
    if d.get("runtime_baseline_version") != RUNTIME_BASELINE_VERSION:
        raise ValueError("runtime baseline drift")
    if d.get("credit_source_contract", {}).get("policy_decision_schema") != POLICY_DECISION_ELIGIBILITY_SCHEMA:
        raise ValueError("policy eligibility drift")
    if d.get("credit_source_contract", {}).get("feedback_plasticity_eligibility_source_schema") != FEEDBACK_PLASTICITY_ELIGIBILITY_SOURCE_SCHEMA:
        raise ValueError("feedback eligibility source drift")
    if d.get("execution_contract", {}).get("arm_count") != 32 or d.get("execution_contract", {}).get("max_workers_allowed") != [0, 16]:
        raise ValueError("execution drift")
    if d.get("frozen_boundaries", {}).get("exact_B0_B4_branch_included") is not False:
        raise ValueError("branch scope drift")
    if d.get("mechanical_preflight", {}).get("preregistration_simulation_runs") != 0:
        raise ValueError("simulation preflight")
    for e in d.get("source_identity", []):
        p = project / e["path"]
        if not p.is_file() or file_sha256(p) != e["sha256"]:
            raise ValueError(f"source drift {e['path']}")
    return {
        "study_id": STUDY_ID,
        "target_sha256": can,
        "source_identity_count": len(d["source_identity"]),
        "arm_count": 32,
        "panel_sha256": {p: d["structure_panels"][p]["selected_panel_sha256"] for p in ("P1", "P2")},
    }
