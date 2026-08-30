"""Frozen contract for repaired integrated randomized-structure Selection co-localization."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
STUDY_ID = "SUBJECT-NN-SELECTION-INTEGRATED-COLOCALIZATION-QUALIFICATION-V3"
TARGET_SCHEMA = "se-subject-vm-selection-integrated-colocalization-target-v3"
ARM_SCHEMA = "se-subject-vm-selection-integrated-colocalization-arm-v3"
BRANCH_SCHEMA = "se-subject-vm-selection-integrated-colocalization-branch-v3"
PANEL_SCHEMA = "se-subject-vm-selection-integrated-colocalization-panel-v3"

STRUCTURE_PANELS = {"P1": 90101, "P2": 90102}
MEDIATION_PAIR_SAMPLE_SEEDS = {"P1": 90051, "P2": 90052}
BLOCKS = (
    {"id": "P1A1", "panel": "P1", "cohort": "A", "world_seed": 90201, "assignment_seed": 90301, "replacement_seed": 90401},
    {"id": "P1A2", "panel": "P1", "cohort": "A", "world_seed": 90202, "assignment_seed": 90302, "replacement_seed": 90402},
    {"id": "P1B1", "panel": "P1", "cohort": "B", "world_seed": 90203, "assignment_seed": 90303, "replacement_seed": 90403},
    {"id": "P1B2", "panel": "P1", "cohort": "B", "world_seed": 90204, "assignment_seed": 90304, "replacement_seed": 90404},
    {"id": "P2A1", "panel": "P2", "cohort": "A", "world_seed": 90205, "assignment_seed": 90305, "replacement_seed": 90405},
    {"id": "P2A2", "panel": "P2", "cohort": "A", "world_seed": 90206, "assignment_seed": 90306, "replacement_seed": 90406},
    {"id": "P2B1", "panel": "P2", "cohort": "B", "world_seed": 90207, "assignment_seed": 90307, "replacement_seed": 90407},
    {"id": "P2B2", "panel": "P2", "cohort": "B", "world_seed": 90208, "assignment_seed": 90308, "replacement_seed": 90408},
)
ASSIGNMENTS = ("A", "B")
CELLS = ("H1", "H0")
PANEL_TICKS = 256
INITIAL_ENTITIES = 24
MAX_ENTITIES = 64
THOUGHT_EVENT_CAPACITY = 64
THOUGHT_EVENT_RETENTION_TICKS = 48
MEDIATION_PAIRS_PER_PANEL = 2
RESULT_SUBDIR = "subject_vm_selection_integrated_colocalization_v3"
IDENTIFIED_LABEL = "RANDOMIZED_HERITABLE_STRUCTURE_EXACT_FIRST_WRITE_SELECTION_COLOCALIZATION_IDENTIFIED"
SUCCESS_LABEL = "REPEATABLE_RANDOMIZED_HERITABLE_STRUCTURE_EXACT_FIRST_WRITE_SELECTION_COLOCALIZATION"
EPS = 1e-12

PREINTENT_PROJECTION_SCHEMA = "se-exact-branch-preintent-physical-world-body-v1"
PREINTENT_ENTITY_ARRAY_FIELDS = (
    "entity_id", "alive", "x", "y", "vx", "vy", "energy", "integrity",
    "oxygenation", "tissue_condition", "structure_condition", "metabolic_fatigue",
    "mobilization_messenger", "maintenance_messenger", "messenger_precursor",
    "physiology_sensor_multiplier", "material", "information_store", "fertility",
    "age", "generation", "lineage_id", "primary_subject_id", "lineage_subject_id",
    "genotype", "working_memory_capacity", "knowledge_capacity_bytes",
    "relation_capacity", "knowledge_attention_capacity", "harvested_energy_total",
    "shared_energy_received_total", "recent_contest_pressure",
)
PREINTENT_OPTIONAL_ENTITY_ARRAY_FIELDS = ("resource_store",)
PREINTENT_ENTITY_SCALAR_FIELDS = ("next_entity_id", "free_slots", "free_slot_version")
PREINTENT_EXCLUDED_ENTITY_COGNITIVE_FIELDS = ("memory", "working_memory_q", "working_memory_previous_observation_q")
PREINTENT_SPATIAL_FIELDS = ("grid_x", "grid_y", "width", "height", "periodic", "sorted_entity_indices", "cell_starts", "cell_sizes", "entity_cells")
PREINTENT_SOCIAL_ARRAY_FIELDS = (
    "target", "effective_capacity", "trust", "familiarity", "last_interaction",
    "last_decay_tick", "interest_given", "interest_received", "interest_window_start",
    "interest_knowledge_value", "interest_knowledge_evidence",
    "interest_knowledge_window_start", "group_id", "group_age", "group_dir_x", "group_dir_y",
)
PREINTENT_SOCIAL_SCALAR_FIELDS = ("group_labels_dirty", "last_group_update_tick", "next_group_decay_due_tick", "last_group_update_reason", "last_group_dirty_reason")
PREINTENT_TOP_LEVEL_OWNERS = ("tick", "entities", "environment", "information", "signal_scheduler", "spatial", "social", "subjects")


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def structure_pairs() -> list[tuple[int, int]]:
    return [(i, i + 1) for i in range(0, INITIAL_ENTITIES, 2)]


def mediation_pair_ordinals(panel: str) -> list[int]:
    if panel not in STRUCTURE_PANELS:
        raise ValueError(panel)
    rng = np.random.default_rng(int(MEDIATION_PAIR_SAMPLE_SEEDS[panel]))
    return sorted(int(x) for x in rng.choice(len(structure_pairs()), size=MEDIATION_PAIRS_PER_PANEL, replace=False).tolist())


def mediation_pairs(panel: str) -> list[tuple[int, int]]:
    pairs = structure_pairs()
    return [pairs[i] for i in mediation_pair_ordinals(panel)]


def block_by_id(block_id: str) -> dict[str, Any]:
    for block in BLOCKS:
        if block["id"] == block_id:
            return dict(block)
    raise ValueError(block_id)


def heredity_on(cell: str) -> bool:
    if cell not in CELLS:
        raise ValueError(cell)
    return cell == "H1"


def sign(value: float) -> int:
    return 1 if value > EPS else -1 if value < -EPS else 0


def D(a: int, b: int) -> float:
    total = int(a) + int(b)
    return 0.0 if total <= 0 else float((int(a) - int(b)) / total)


def C(da: float, db: float) -> float:
    return float((da + db) / 2.0)


def I(da: float, db: float) -> float:
    return float((da - db) / 2.0)


def aligned_nonzero(effect: float, reference: float) -> bool:
    return sign(effect) != 0 and sign(effect) == sign(reference)


def owner_key(item: dict[str, Any]) -> str:
    return f"{int(item['entity_id'])}:{int(item['subject_id'])}"


def _intent_tuple(item: dict[str, Any]) -> tuple[Any, ...]:
    return (
        int(item["final_action"]), int(item["controller_kind"]), int(item["target_index"]), int(item["target_entity_id"]),
        int(item["direction_x"]), int(item["direction_y"]),
        tuple(item["argument_coordinates"] or ()), tuple(item["argument_values"] or ()),
    )


def intent_map(branch_record: dict[str, Any]) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for item in branch_record.get("canonical_intents", []):
        key = owner_key(item)
        if key in result:
            raise ValueError(f"duplicate canonical intent owner: {key}")
        result[key] = item
    return result


def owner_map(branch_record: dict[str, Any]) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for item in branch_record.get("owners", []):
        key = owner_key(item)
        if key in result:
            raise ValueError(f"duplicate branch owner: {key}")
        result[key] = item
    return result


def differing_intent_owners(a: dict[str, Any], b: dict[str, Any]) -> tuple[str, ...]:
    ma, mb = intent_map(a), intent_map(b)
    keys = sorted(set(ma) | set(mb))
    return tuple(k for k in keys if k not in ma or k not in mb or _intent_tuple(ma[k]) != _intent_tuple(mb[k]))


def _reproduction_state_diff(a: dict[str, Any], b: dict[str, Any]) -> bool:
    if bool(a["reproduction_eligible"]) != bool(b["reproduction_eligible"]):
        return True
    for field in ("pre_energy", "pre_fertility", "post_energy", "post_fertility"):
        av, bv = a.get(field), b.get(field)
        if av is None or bv is None:
            if av != bv:
                return True
        elif abs(float(av) - float(bv)) > EPS:
            return True
    if bool(a["reproduction_eligible"]) and bool(b["reproduction_eligible"]):
        if abs(float(a["reproduction_probability"]) - float(b["reproduction_probability"])) > EPS:
            return True
    return False


def assess_branch(branch: dict[str, Any]) -> dict[str, Any]:
    if branch.get("schema") != BRANCH_SCHEMA:
        raise ValueError("branch schema mismatch")
    base = {
        "pair_ordinal": int(branch["pair_ordinal"]),
        "structures": [int(x) for x in branch["structures"]],
        "structure_side": int(branch["structure_side"]),
        "side_orientation": int(branch["side_orientation"]),
    }
    raw_status = str(branch.get("raw_status"))
    if raw_status in {
        "CENSOR_NO_GENERATION1_FIRST_WRITE_OPPORTUNITY",
        "CENSOR_FIRST_WRITE_OWNER_NOT_BRANCHABLE",
        "CENSOR_NO_POST_ANCHOR_ENDPOINT_WINDOW",
    }:
        return {**base, "valid": True, "evaluable": False, "identified": False, "status": raw_status}
    if raw_status != "BRANCH_COMPLETE_ASSESSMENT_NOT_RUN":
        raise ValueError("branch raw status mismatch")
    boundary = branch.get("boundary", {})
    treated = tuple(sorted(str(x) for x in boundary.get("treated_owner_keys", [])))
    if not treated or len(set(treated)) != len(treated):
        return {**base, "valid": False, "evaluable": False, "identified": False, "status": "INVALID_EMPTY_OR_DUPLICATE_TREATMENT_OWNER_SET"}
    if int(boundary.get("treated_owner_count", -1)) != len(treated):
        return {**base, "valid": False, "evaluable": False, "identified": False, "status": "INVALID_TREATMENT_OWNER_COUNT"}
    write_rows = list(boundary.get("write_rows", []))
    write_keys = tuple(sorted(str(x.get("owner_key")) for x in write_rows))
    if write_keys != treated:
        return {**base, "valid": False, "evaluable": False, "identified": False, "status": "INVALID_TREATMENT_WRITE_SET_MISMATCH"}
    if any(int(x.get("generation", -1)) < 1 or int(x.get("treatment_structure_index", -1)) != int(base["structure_side"]) or int(x.get("current_structure_index", -1)) != int(base["structure_side"]) for x in write_rows):
        return {**base, "valid": False, "evaluable": False, "identified": False, "status": "INVALID_ANCHOR_SCOPE"}
    if boundary.get("neutral_clone_exact_before_intervention") is not True:
        return {**base, "valid": False, "evaluable": False, "identified": False, "status": "INVALID_BRANCH_CLONE_IDENTITY"}
    if boundary.get("neutral_intervention_scope_exact") is not True or boundary.get("neutral_masked_post_intervention_matches_source") is not True:
        return {**base, "valid": False, "evaluable": False, "identified": False, "status": "INVALID_INTERVENTION_SCOPE"}
    if boundary.get("future_learning_enabled_both_branches") is not True:
        return {**base, "valid": False, "evaluable": False, "identified": False, "status": "INVALID_FUTURE_LEARNING_DISABLED"}
    if int(boundary.get("owner_generation_requirement", -1)) != 1 or boundary.get("structure_identity_exact") is not True:
        return {**base, "valid": False, "evaluable": False, "identified": False, "status": "INVALID_ANCHOR_SCOPE"}
    records = list(branch.get("branch_records", []))
    if int(branch.get("anchor_tick", -1)) >= PANEL_TICKS and not records:
        return {**base, "valid": True, "evaluable": False, "identified": False, "status": "CENSOR_NO_POST_ANCHOR_ENDPOINT_WINDOW"}
    first_div: int | None = None
    div_owners: tuple[str, ...] = ()
    for rec in records:
        i = int(rec["record_index"])
        learned, neutral = rec["learned"], rec["neutral"]
        if first_div is None and learned["pre_world_body_sha256"] != neutral["pre_world_body_sha256"]:
            return {**base, "valid": False, "evaluable": True, "identified": False, "status": "INVALID_PREINTENT_WORLD_DIVERGENCE", "record": i}
        diff = differing_intent_owners(learned, neutral)
        if diff:
            first_div = i
            div_owners = diff
            break
    if first_div is None:
        return {**base, "valid": True, "evaluable": True, "identified": False, "status": "EVALUABLE_NO_CANONICAL_INTENT_DIVERGENCE", "treated_owner_keys": list(treated)}
    if not set(div_owners).issubset(set(treated)):
        return {**base, "valid": False, "evaluable": True, "identified": False, "status": "FIRST_INTENT_DIVERGENCE_OWNER_MISMATCH", "first_divergence_record": first_div, "treated_owner_keys": list(treated), "first_divergent_owner_keys": list(div_owners)}
    witnesses = []
    for key in div_owners:
        m3 = None
        m4 = None
        b4_direction = 0
        aligned = True
        for rec in records:
            i = int(rec["record_index"])
            if i < first_div:
                continue
            la, na = owner_map(rec["learned"]), owner_map(rec["neutral"])
            if key not in la or key not in na:
                aligned = False
                break
            if m3 is None and _reproduction_state_diff(la[key], na[key]):
                m3 = i
            lacc, nacc = bool(la[key]["accepted_reproduction"]), bool(na[key]["accepted_reproduction"])
            if lacc != nacc:
                m4 = i
                b4_direction = 1 if lacc and not nacc else -1
                if m3 is None:
                    m3 = i
                break
        if aligned and m3 is not None and m4 is not None:
            oriented = int(base["side_orientation"]) * int(b4_direction)
            witnesses.append({"owner_key": key, "B2_record": first_div, "B3_record": m3, "B4_record": m4, "branch_B4_direction": b4_direction, "structure_oriented_M": oriented})
    identified = bool(witnesses)
    return {
        **base, "valid": True, "evaluable": True, "identified": identified,
        "status": IDENTIFIED_LABEL if identified else "EVALUABLE_NO_COMPLETE_B0_B4_BRIDGE",
        "first_divergence_record": first_div, "treated_owner_keys": list(treated), "first_divergent_owner_keys": list(div_owners), "witnesses": witnesses,
    }


def assess_block(reports: dict[tuple[str, str], dict[str, Any]], block_id: str) -> dict[str, Any]:
    block = block_by_id(block_id)
    missing = [(a, c) for a in ASSIGNMENTS for c in CELLS if (a, c) not in reports]
    if missing:
        raise ValueError(f"missing arms {missing}")
    first = reports[("A", "H1")]
    same_world = all(r.get("world_identity_sha256") == first.get("world_identity_sha256") and int(r.get("world_seed", -1)) == int(block["world_seed"]) for r in reports.values())
    same_panel = all(r.get("structure_panel_sha256") == first.get("structure_panel_sha256") and int(r.get("structure_seed", -1)) == int(STRUCTURE_PANELS[block["panel"]]) for r in reports.values())
    assignment_ok = all(reports[(a, c)].get("treatment_structure_index_by_lineage") == reports[(a, "H1")].get("treatment_structure_index_by_lineage") for a in ASSIGNMENTS for c in CELLS) and all(bool(reports[(a, c)].get("reciprocal_assignment_integrity", False)) for a in ASSIGNMENTS for c in CELLS)
    common = all(int(r.get("ticks_recorded", -1)) == PANEL_TICKS and bool(r.get("parent_child_identity_all", False)) and bool(r.get("newborn_acquired_delta_zero_all", False)) and bool(r.get("inherit_structure_on_birth", False)) and not bool(r.get("observer_lineage_or_structure_feedback", True)) and not bool(r.get("designer_fitness_or_reward", True)) for r in reports.values())
    h1_exact = all(bool(reports[(a, "H1")].get("parent_copy_pre_replacement_all", False)) and int(reports[(a, "H1")].get("neutral_replacement_count", -1)) == 0 for a in ASSIGNMENTS)
    h0_neutral = all(bool(reports[(a, "H0")].get("parent_copy_pre_replacement_all", False)) and int(reports[(a, "H0")].get("neutral_replacement_count", -1)) == int(reports[(a, "H0")].get("birth_count", -2)) and bool(reports[(a, "H0")].get("neutral_replacement_parent_identity_different_all", False)) and bool(reports[(a, "H0")].get("neutral_replacement_source_panel_all", False)) and bool(reports[(a, "H0")].get("neutral_replacement_nonstructural_unchanged_all", False)) and bool(reports[(a, "H0")].get("neutral_replacement_before_next_activation_all", False)) for a in ASSIGNMENTS)
    integrity = bool(same_world and same_panel and assignment_ok and common and h1_exact and h0_neutral)
    pairs = []
    selected = set(mediation_pair_ordinals(block["panel"]))
    all_pairs = structure_pairs()
    for pi, (s1, s2) in enumerate(all_pairs):
        row: dict[str, Any] = {"pair_ordinal": pi, "structures": [s1, s2], "mediation_selected": pi in selected}
        for cell in CELLS:
            ds = []
            for assignment in ASSIGNMENTS:
                counts = reports[(assignment, cell)].get("descendant_parent_births_by_treatment_structure_index", {})
                ds.append(D(counts.get(str(s1), 0), counts.get(str(s2), 0)))
            row[f"D_{cell}"] = ds
            row[f"C_{cell}"] = C(*ds)
            row[f"I_{cell}"] = I(*ds)
        branches = []
        if pi in selected:
            for assignment in ASSIGNMENTS:
                arm = reports[(assignment, "H1")]
                raw_by_side = {int(x["structure_side"]): x for x in arm.get("mediation_branches", []) if int(x.get("pair_ordinal", -1)) == pi}
                for side in (s1, s2):
                    if side not in raw_by_side:
                        raise ValueError(f"missing selected mediation side {block_id}/{assignment}/{pi}/{side}")
                    assessed = assess_branch(raw_by_side[side])
                    assessed["assignment"] = assignment
                    branches.append(assessed)
        row["mediation_branches"] = branches
        pairs.append(row)
    return {
        "block_id": block_id, "panel": block["panel"], "cohort": block["cohort"],
        "world_seed": block["world_seed"], "assignment_seed": block["assignment_seed"], "replacement_seed": block["replacement_seed"],
        "integrity_ok": integrity, "same_world": same_world, "same_structure_panel": same_panel, "assignment_ok": assignment_ok,
        "H1_exact_copy_valid": h1_exact, "H0_neutral_replacement_valid": h0_neutral,
        "invalid_branch_count": sum(not bool(x["valid"]) for p in pairs for x in p["mediation_branches"]),
        "pair_results": pairs,
    }


def assemble_panel(block_results: list[dict[str, Any]]) -> dict[str, Any]:
    by = {x["block_id"]: x for x in block_results}
    if set(by) != {x["id"] for x in BLOCKS}:
        raise ValueError("block set mismatch")
    panels: dict[str, Any] = {}
    identified_total = 0
    invalid_blocks = sum(not bool(x["integrity_ok"]) for x in block_results)
    invalid_branches = sum(int(x["invalid_branch_count"]) for x in block_results)
    overall = invalid_blocks == 0 and invalid_branches == 0
    for panel in STRUCTURE_PANELS:
        blocks = [by[x["id"]] for x in BLOCKS if x["panel"] == panel]
        integ = all(x["integrity_ok"] for x in blocks)
        selected = set(mediation_pair_ordinals(panel))
        pair_out = []
        for pi in sorted(selected):
            s1, s2 = structure_pairs()[pi]
            cohorts: dict[str, Any] = {}
            for cohort in ("A", "B"):
                bs = [x for x in blocks if x["cohort"] == cohort]
                h1 = float(sum(x["pair_results"][pi]["C_H1"] for x in bs) / len(bs))
                h0 = float(sum(x["pair_results"][pi]["C_H0"] for x in bs) / len(bs))
                dh = h1 - h0
                branches = [br for x in bs for br in x["pair_results"][pi]["mediation_branches"]]
                valid = all(bool(br["valid"]) for br in branches)
                evaluable = sum(bool(br["evaluable"]) for br in branches)
                identified = [br for br in branches if bool(br["identified"])]
                aligned_witnesses = [
                    {**w, "assignment": br["assignment"], "structure_side": br["structure_side"]}
                    for br in identified for w in br.get("witnesses", []) if sign(float(w["structure_oriented_M"])) == sign(h1) and sign(h1) != 0
                ]
                cohorts[cohort] = {
                    "C_H1": h1, "C_H0": h0, "DeltaH": dh,
                    "branch_valid": valid, "branch_evaluable_count": evaluable,
                    "branch_identified_count": len(identified), "aligned_witnesses": aligned_witnesses,
                    "mediation_aligned": bool(valid and aligned_witnesses),
                }
            ca, cb = cohorts["A"]["C_H1"], cohorts["B"]["C_H1"]
            primary = sign(ca) != 0 and sign(ca) == sign(cb)
            hdep = all(aligned_nonzero(cohorts[h]["DeltaH"], cohorts[h]["C_H1"]) for h in ("A", "B"))
            med = all(bool(cohorts[h]["mediation_aligned"]) for h in ("A", "B"))
            branch_valid = all(bool(cohorts[h]["branch_valid"]) for h in ("A", "B"))
            identified = bool(integ and branch_valid and primary and hdep and med)
            identified_total += int(identified)
            pair_out.append({
                "pair_ordinal": pi, "structures": [s1, s2], "cohorts": cohorts,
                "primary_C_H1_recurrence": primary, "identity_heredity_contribution": hdep,
                "exact_first_write_colocalization": med, "identified": identified,
                "status": IDENTIFIED_LABEL if identified else "NOT_IDENTIFIED",
            })
        supported = bool(integ and invalid_branches == 0 and any(x["identified"] for x in pair_out))
        overall = bool(overall and supported)
        panels[panel] = {
            "integrity_ok": integ, "mediation_pair_ordinals": sorted(selected), "mediation_pairs": [list(x) for x in mediation_pairs(panel)],
            "supported": supported, "identified_pair_count": sum(bool(x["identified"]) for x in pair_out), "pairs": pair_out,
        }
    if invalid_blocks or invalid_branches:
        status = "INVALID_FAIL_CLOSED"
        overall = False
    else:
        status = SUCCESS_LABEL if overall else "NOT_QUALIFIED_OR_INCONCLUSIVE"
    result = {
        "schema": PANEL_SCHEMA, "study_id": STUDY_ID, "status": status,
        "repeatable_across_fresh_structure_panels": overall, "selection_qualification": bool(overall),
        "identified_pair_count": identified_total, "invalid_block_count": invalid_blocks, "invalid_branch_count": invalid_branches,
        "structure_panels": panels, "world_block_independent_unit": True, "within_world_pairs_clustered": True,
        "all_predeclared_blocks_used": True, "mediation_opportunity_primary_censor": False,
        "historical_effect_threshold_applied": False, "selection_feedback_to_subject": False,
        "designer_fitness_or_reward": False, "catalytic_qualification": False,
    }
    result["panel_report_sha256"] = canonical_sha256(result)
    return result


def target_source_paths() -> tuple[str, ...]:
    base = "studies/d1z_subject_vm_selection_integrated_colocalization_v3"
    return (
        "docs/迭代/v0.308_Selection_estimand随机化context可识别性source-first审查.md",
        "docs/迭代/v0.311_Selection_joint_mediation_owner_source-first审查.md",
        "docs/迭代/v0.312_Selection_joint_mediation_2x2资格预注册.md",
        "docs/迭代/v0.313_Selection_joint_mediation_2x2资格结果.md",
        "docs/迭代/v0.314_Learning_to_fitness_owner_mediation_source-first审查.md",
        "docs/迭代/v0.330_phase_correct_preintent_projection与fresh_exact_branch预注册.md",
        "docs/迭代/v0.331_exact_first_write_branch_v5_Learning_to_fitness资格结果.md",
        "docs/迭代/v0.332_Selection_integrated_colocalization_source-first审查.md",
        "docs/迭代/v0.333_integrated_Selection_colocalization资格预注册.md",
        "docs/迭代/v0.334_integrated_Selection_colocalization执行中止与write-death观察边界.md",
        "docs/迭代/v0.335_integrated_Selection_first_write_observer_lifecycle_source-first审查.md",
        "docs/迭代/v0.336_predeath_first_write_capture_repaired_integrated_Selection资格预注册.md",
        "docs/迭代/v0.337_repaired_integrated_Selection执行中止与batch_quantization观察边界.md",
        "docs/迭代/v0.338_integrated_Selection_batch_quantization_observer_source-first审查.md",
        "docs/迭代/v0.339_layered_persistent_first_write_integrated_Selection资格预注册.md",
        "docs/results/SUBJECT_NN_SELECTION_INTEGRATED_COLOCALIZATION_EXECUTION_HALTED.md",
        "docs/results/SUBJECT_NN_SELECTION_INTEGRATED_COLOCALIZATION_V2_EXECUTION_HALTED.md",
        "docs/results/SUBJECT_NN_SELECTION_JOINT_MEDIATION_2X2_QUALIFICATION.md",
        "docs/results/SUBJECT_NN_EXACT_FIRST_WRITE_BRANCH_LEARNING_FITNESS_V5_QUALIFIED.md",
        "studies/d1z_subject_vm_selection_joint_mediation_2x2_v1/target.json",
        "studies/d1z_subject_vm_selection_joint_mediation_2x2_v1/contract.py",
        "studies/d1z_subject_vm_selection_joint_mediation_2x2_v1/run_probe.py",
        "studies/d1z_subject_vm_exact_first_write_learning_fitness_branch_v5/target.json",
        "studies/d1z_subject_vm_exact_first_write_learning_fitness_branch_v5/contract.py",
        "studies/d1z_subject_vm_exact_first_write_learning_fitness_branch_v5/run_probe.py",
        "studies/d1z_subject_vm_selection_integrated_colocalization_v1/target.json",
        "studies/d1z_subject_vm_selection_integrated_colocalization_v1/contract.py",
        "studies/d1z_subject_vm_selection_integrated_colocalization_v1/run_probe.py",
        "studies/d1z_subject_vm_selection_integrated_colocalization_v1/independent_assessment.py",
        "studies/d1z_subject_vm_selection_integrated_colocalization_v1/test_contract.py",
        "studies/d1z_subject_vm_selection_integrated_colocalization_v2/target.json",
        "studies/d1z_subject_vm_selection_integrated_colocalization_v2/contract.py",
        "studies/d1z_subject_vm_selection_integrated_colocalization_v2/run_probe.py",
        "studies/d1z_subject_vm_selection_integrated_colocalization_v2/independent_assessment.py",
        "studies/d1z_subject_vm_selection_integrated_colocalization_v2/test_contract.py",
        f"{base}/README.md", f"{base}/LOCAL_RUN_COMMANDS.md", f"{base}/contract.py", f"{base}/run_probe.py",
        f"{base}/run_panel.py", f"{base}/independent_assessment.py", f"{base}/study.json", f"{base}/fresh_seed_audit.json", f"{base}/test_contract.py",
        "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py",
        "pyproject.toml", "src/se/__init__.py", "configs/mvp_small.json", "src/se/cfg.py", "src/se/policy.py", "src/se/execution.py",
        "src/se/runtime/reproduction.py", "src/se/runtime/state.py", "src/se/runtime/sim.py", "src/se/runtime/checkpointing.py", "src/se/runtime/harvest_commit.py",
        "src/se/runtime/subject_vm_activation.py", "src/se/subject_vm/runtime.py", "src/se/subject_vm/activation.py", "src/se/subject_vm/feedback_plasticity.py",
        "src/se/subject_vm/storage.py", "src/se/subject_vm/lifecycle.py",
    )


def build_target(*, project: Path = PROJECT) -> dict[str, Any]:
    audit_path = project / "studies/d1z_subject_vm_selection_integrated_colocalization_v3/fresh_seed_audit.json"
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    if audit.get("all_candidate_seeds_unused") is not True or audit.get("collisions"):
        raise ValueError("fresh seed audit is not clean")
    unsigned = {
        "schema": TARGET_SCHEMA, "study_id": STUDY_ID, "evidence_class": "QUALIFICATION",
        "parent_experiment_id": "SUBJECT-NN-SELECTION-INTEGRATED-BATCH-QUANTIZATION-OBSERVER-REVIEW",
        "runtime_baseline_version": "0.263.0",
        "question": "Does a randomized exact-heritable natural SubjectVM structure descendant-fitness effect contain a recurrent same-pair, same-lineage, endpoint-aligned first persistent learned-state write causal contribution?",
        "structure_panels": dict(STRUCTURE_PANELS), "mediation_pair_sample_seeds": dict(MEDIATION_PAIR_SAMPLE_SEEDS),
        "mediation_pair_ordinals_by_panel": {p: mediation_pair_ordinals(p) for p in STRUCTURE_PANELS},
        "mediation_pairs_by_panel": {p: [list(x) for x in mediation_pairs(p)] for p in STRUCTURE_PANELS},
        "blocks": [dict(x) for x in BLOCKS],
        "panel": {
            "ticks_per_arm": PANEL_TICKS, "initial_entities": INITIAL_ENTITIES, "max_entities": MAX_ENTITIES,
            "assignments": list(ASSIGNMENTS), "cells": list(CELLS), "primary_arm_count": len(BLOCKS) * len(ASSIGNMENTS) * len(CELLS),
            "mediation_pairs_per_panel": MEDIATION_PAIRS_PER_PANEL,
            "max_neutral_branches_per_H1_arm": MEDIATION_PAIRS_PER_PANEL * 2,
            "budget_basis": "Primary geometry reuses the pre-existing Selection identifiability contract: 2 independent structure panels x 4 world blocks x reciprocal A/B x H1/H0 = 32 primary arms, T=256, 24 founders. Mediation cost is bounded prospectively by independently sampling exactly 2 of 12 role-neutral pairs per panel and monitoring both sides; H1 source is the learned path and creates at most four neutral continuation clones. No historical ACF pair, V5 witness, rate or timing selects the budget.",
        },
        "lifecycle_preflight": {"thought_event_capacity_per_subject": THOUGHT_EVENT_CAPACITY, "thought_event_retention_ticks": THOUGHT_EVENT_RETENTION_TICKS},
        "randomization_contract": {
            "structure_seed_owner": "natural graph structure only", "world_seed_owner": "world initial state and ordinary run randomness",
            "assignment_seed_owner": "founder structure-to-lineage placement only", "replacement_seed_owner": "newborn H0 donor rank only",
            "mediation_pair_sample_seed_owner": "outcome-independent selection of two role-neutral structure pairs per panel only",
            "all_seed_owners_decoupled": True, "reciprocal_B": "swap holders within frozen structure-index pairs after assignment-A permutation",
            "historical_pair_or_witness_selection": False,
        },
        "primary_selection_contract": {
            "cells": ["H1 exact parent structure identity heredity, ordinary Learning enabled", "H0 functional-neutral parent identity replacement, ordinary Learning enabled"],
            "fitness_endpoint": "generation>=1 parent accepted reproduction by randomized founder treatment structure lineage within ticks 1..256",
            "D": "(W(S1)-W(S2))/(W(S1)+W(S2)); zero denominator contributes 0",
            "C_H1": "(D_A_H1+D_B_H1)/2", "C_H0": "(D_A_H0+D_B_H0)/2", "DeltaH": "C_H1-C_H0",
            "all_predeclared_blocks_in_primary_ITT": True, "realized_learning_or_mediation_opportunity_primary_censor": False,
            "world_block_independent_unit": True, "within_world_pairs_clustered": True,
        },
        "heredity_off_contract": {
            "runtime_inherit_structure_on_birth": True, "timing": "after birth commit and before newborn next SubjectVM activation",
            "surface": "SubjectVMStorage.structural_array_names only", "donor_family": "same frozen natural structure panel",
            "donor_rule": "stable child entity ID plus block replacement seed selects among 23 structure indices excluding parent current structure index",
            "parent_exact_identity_preserved": False, "general_natural_neural_function_preserved": True,
            "nonstructural_subjectvm_and_entity_state_byte_exact": True, "outcome_fitness_lineage_success_read": False,
        },
        "mediation_contract": {
            "scope": "exactly two independently preregistered role-neutral pairs per structure panel; both structure sides monitored in every H1 world/assignment trajectory",
            "owner_key": "stable entity_id + subject_id", "generation_requirement": "generation>=1",
            "structure_identity_requirement": "current structural hash equals exact inherited H1 treatment structure identity",
            "anchor": "earliest owner-lifetime first persistent float32 learned-state write for the preregistered structure side, identified from study-local pre-death ordinary execute_activation capture",
            "writer_observer": "layered study-local scoped se.subject_vm.runtime.execute_activation wrapper bound only to H1 source storage during source.step",
            "ordinary_batch_capture_timing": "immediately around ordinary execute_activation before later world birth/death release",
            "internal_microstep_feedback_plasticity_batch_allowed": False,
            "batch_rows_exact_activation_rows": True,
            "batch_accounting_semantics": "returned batch records mathematically nonzero bounded updates before float32 store; cumulative accounting must match returned ordinary batch aggregate",
            "persistent_write_semantics": "exact pre/post float32 learned-array bit-pattern mutation",
            "persistent_changed_counts_must_not_exceed_batch_counts": True,
            "batch_count_equals_persistent_changed_count_required": False,
            "batch_l1_equals_persistent_array_l1_required": False,
            "quantized_nonpersistent_status": "QUANTIZED_NONPERSISTENT_UPDATE",
            "quantized_nonpersistent_consumes_first_persistent_write": False,
            "batch_accounting_l1_match_rtol": 1e-5,
            "batch_accounting_l1_match_atol": 1e-7,
            "whole_tick_cumulative_accounting_matches_returned_ordinary_batch": True,
            "write_then_same_tick_death": "first persistent event remains observed; if treated owner is not branchable after settlement, censor without later-event search",
            "post_step_persistent_survivor_recovery_as_writer_observer": False,
            "last_feedback_plasticity_batch_as_post_step_writer_observer": False,
            "no_skip_unbranchable_first_event": True, "same_side_same_tick_treated_set": "all qualifying same-side owners whose lifetime-first persistent write occurs on the anchor tick",
            "outside_side_same_tick_writes_neutralized": False,
            "neutral_intervention": "restore treated owners node_learned_bias_delta and edge_learned_forward_gate_delta to exact pre-write arrays only",
            "learned_path": "the unchanged H1 primary source trajectory", "neutral_path": "trusted exact clone at anchor with scoped learned-array rollback",
            "future_feedback_plasticity_enabled_both_paths": True,
            "preintent_projection_schema": PREINTENT_PROJECTION_SCHEMA, "preintent_positive_allowlist": True,
            "B2": "first global canonical-intent divergence must be a nonempty subset of treated owners",
            "B3": "same B2 owner reproduction-relevant body/policy state differs",
            "B4": "same B2 owner exact accepted reproduction differs via last_birth_allocation before or at T=256",
            "opportunity_or_no_witness_never_censors_primary_block": True,
        },
        "structure_oriented_mediation": {
            "pair_orientation": "frozen structure index order S1<S2", "owner_orientation": "S1=+1; S2=-1",
            "branch_B4_direction": "learned accepted/neutral not=+1; neutral accepted/learned not=-1",
            "M": "owner_orientation * branch_B4_direction", "witness_alignment": "sign(M)==sign(C_H1 for owner cohort)",
            "designer_positive_fitness_direction_assumed": False,
        },
        "qualification_contract": {
            "same_exact_pair_across_all_gates": True,
            "primary_acf_recurrence": "cohort A/B C_H1 both nonzero and same sign",
            "identity_heredity_contribution": "cohort A/B DeltaH both nonzero and aligned with corresponding C_H1",
            "exact_learning_fitness_colocalization": "each cohort has >=1 valid generation>=1 B0-B4 witness for the same selected pair, within T=256, with structure-oriented M aligned with cohort C_H1",
            "branch_invalidity": "any selected-side branch mechanical invalidity fails closed integrated panel; primary ACF remains reportable but cannot qualify integrated Selection",
            "mediation_no_opportunity_or_no_witness": "valid non-support; never primary sample censor",
            "panel_support": "at least one fully integrated identified sampled pair per independent structure panel",
            "overall": "both P1 and P2 supported and zero invalid blocks/branches",
            "effect_floor": "ZERO_ONLY_NO_HISTORICAL_RATE_OR_MAGNITUDE_THRESHOLD", "identified_rate": "DESCRIPTIVE_ONLY",
        },
        "mechanical_preflight": {
            "preregistration_simulation_runs": 0, "synthetic_contract_required": True, "synthetic_and_finalization_tests_passed": 28,
            "pair_sampling_outcome_independent": True, "all_block_primary_non_censoring_regression": True,
            "structure_oriented_mediation_regression": True, "branch_fail_closed_regression": True,
            "predeath_layered_persistent_writer_regressions": 11,
            "write_then_same_tick_death_no_skip_regression": True,
            "internal_microstep_feedback_batch_fail_closed_regression": True,
            "batch_accounting_integrity_regressions": True,
            "quantized_nonpersistent_no_first_write_regression": True,
            "persistent_count_le_batch_count_regression": True,
            "scientific_assessor_ast_exact_equal_to_v2": True,
            "primary_and_B2_B4_science_ast_exact_equal_to_v2": True,
            "B0_changed_only_to_first_persistent_write_per_v0338": True,
        },
        "execution_contract": {
            "primary_arm_process_isolation": True, "max_workers_allowed": [0, 16], "max_workers_zero_semantics": "auto bounded by 16 and job count",
            "worker_count_scientific_identity": False, "first_child_failure_fail_closed": True, "partial_resume_or_rerun": False,
            "runner_assesses_science": False, "independent_raw_only_assessment": True, "result_subdir": RESULT_SUBDIR,
        },
        "historical_boundary": {
            "v0313_chronic_DeltaL_H": "frozen 0-of-24 recurrence negative; not reassessed or substituted by this event-anchored estimand",
            "v0331_exact_first_write_mediation": "development-qualified parent evidence only; no historical witness/pair/seed reused",
            "v0334_integrated_v1_execution": "halted mechanically at observer lifecycle gate with 0 final/16 partial/0 raw reports and no assessor; no scientific verdict; 986xx..990xx identity family retired",
            "v0335_observer_lifecycle_review": "study-local pre-death ordinary execute_activation capture admitted; branch timing and science unchanged",
            "v0337_integrated_v2_execution": "halted mechanically at over-strong batch-count versus persistent float32 changed-coordinate equality; 0 final/16 partial/0 raw reports and no assessor; full V2 identity family retired",
            "v0338_batch_quantization_review": "layered batch/accounting provenance plus exact persistent float32 write semantics admitted; quantized nonpersistent updates are not causal B0 treatments",
            "acquired_learned_state_heredity": False, "selection_before_execution": "HOLD", "catalytic": "HOLD",
        },
        "claim_boundary": "A pass supports a randomized exact-heritable natural-structure descendant-fitness ACF containing recurrent same-pair, same-lineage, endpoint-aligned first-persistent-learned-write causal contribution. It does not support chronic whole-life Learning necessity, acquired-state heredity, context-universal ranking, de-novo enrichment/fixation, Value/Goal/general solver or catalytic end-state.",
        "source_identity": [{"path": p, "sha256": file_sha256(project / p)} for p in target_source_paths()],
    }
    unsigned["canonical_sha256"] = canonical_sha256(unsigned)
    return unsigned


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    payload = json.loads(target.read_text(encoding="utf-8"))
    expected = build_target(project=project)
    if payload != expected:
        raise ValueError("target differs from frozen source identity")
    return {
        "target_sha256": payload["canonical_sha256"], "source_identity_count": len(payload["source_identity"]),
        "primary_arm_count": payload["panel"]["primary_arm_count"], "mediation_pairs_by_panel": payload["mediation_pairs_by_panel"],
    }
