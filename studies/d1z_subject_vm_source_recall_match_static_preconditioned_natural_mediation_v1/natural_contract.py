"""Frozen contract for the static-preconditioned source-recall natural mediation panel."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]

STUDY_ID = "SUBJECT-NN-SOURCE-RECALL-MATCH-STATIC-PRECONDITIONED-NATURAL-MEDIATION-PANEL"
PREREG_EXPERIMENT_ID = "PREREGISTER_FRESH_SOURCE_RECALL_MATCH_STATIC_PRECONDITIONED_NATURAL_MEDIATION_PANEL"
EXECUTION_EXPERIMENT_ID = "EXECUTE_FRESH_SOURCE_RECALL_MATCH_STATIC_PRECONDITIONED_NATURAL_MEDIATION_PANEL"
TARGET_SCHEMA = "se-subject-vm-source-recall-static-preconditioned-natural-mediation-target-v1"
ARM_SCHEMA = "se-subject-vm-source-recall-static-preconditioned-natural-mediation-arm-v1"
PAIR_SCHEMA = "se-subject-vm-source-recall-static-preconditioned-natural-mediation-pair-v1"
PANEL_SCHEMA = "se-subject-vm-source-recall-static-preconditioned-natural-mediation-panel-v1"
CONDITIONS = ("intact", "source_recall_match_neural_cut")
PANEL_TICKS = 512
INITIAL_ENTITIES = 24
MAX_ENTITIES = 64
STRUCTURE_IDS = (
    "S1_P1_146124_r4",
    "S2_P2_146140_r14",
    "S3_P2_146149_r22",
)
WORLD_MAPPING = {
    "S1_P1_146124_r4": (162201, 162202, 162203, 162204),
    "S2_P2_146140_r14": (162205, 162206, 162207, 162208),
    "S3_P2_146149_r22": (162209, 162210, 162211, 162212),
}
PAIR_SPECS = tuple(
    {"pair_id": f"{structure_id}__world_{seed}", "structure_id": structure_id, "world_seed": int(seed)}
    for structure_id in STRUCTURE_IDS
    for seed in WORLD_MAPPING[structure_id]
)
RESULT_ROOT = Path(
    "/home/unkloser/projects/SubjectEvolution-results/subject_vm_source_recall_match_static_preconditioned_natural_mediation_v1_panel"
)
SELECTED_BUNDLE_CANONICAL = "096db6706cea2bf4331108c6c9a8cc71e3d0392eeda0ff214cb67463ce44caa2"
SELECTED_BUNDLE_FILE_SHA256 = "f4b358372f7530de3c83619f9d696caef60f1c3f6b43465148deb6343371bf56"
STATIC_SCREEN_SUMMARY_SHA256 = "6517236e6a3cfbff44d2ce0157fb79ebc099a60d3ddb6026b6d505ff2dca7d64"
STATIC_SCREEN_RESULT_CANONICAL = "a7b45cbbd167ddd68d0477cd4877e5d12e9659a2b5271d88dc763d16435b17e1"


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load_selected_bundle() -> dict[str, Any]:
    path = STUDY / "selected_structures.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    if file_sha256(path) != SELECTED_BUNDLE_FILE_SHA256:
        raise ValueError("selected structure bundle file hash drifted")
    unsigned = {k: v for k, v in payload.items() if k != "bundle_sha256"}
    if canonical_sha256(unsigned) != payload.get("bundle_sha256") or payload.get("bundle_sha256") != SELECTED_BUNDLE_CANONICAL:
        raise ValueError("selected structure bundle canonical identity drifted")
    if [str(item["structure_id"]) for item in payload.get("structures", [])] != list(STRUCTURE_IDS):
        raise ValueError("selected structure identity/order drifted")
    return payload


def selected_structure_map() -> dict[str, dict[str, Any]]:
    return {str(item["structure_id"]): item for item in load_selected_bundle()["structures"]}


def target_source_paths() -> tuple[str, ...]:
    base = "studies/d1z_subject_vm_source_recall_match_static_preconditioned_natural_mediation_v1"
    return (
        "docs/迭代/v0.421_source_recall_match_static_preconditioned_natural_mediation资格预注册.md",
        f"{base}/fresh_world_seed_audit.json",
        f"{base}/selected_structures.json",
        f"{base}/natural_contract.py",
        f"{base}/run_natural_panel.py",
        f"{base}/assess_natural.py",
        f"{base}/result_summary.json",
        "docs/迭代/v0.420_source_recall_match_static_preconditioned_natural_mediation候选筛选结果.md",
        "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py",
        "studies/d1z_subject_vm_objective_item_trajectory_panel_v1/run_observation.py",
        "src/se/subject_vm/storage.py",
        "src/se/subject_vm/activation.py",
        "src/se/subject_vm/runtime.py",
        "src/se/subject_vm/feedback_plasticity.py",
    )


def build_target(*, project: Path = PROJECT) -> dict[str, Any]:
    world_audit = json.loads((STUDY / "fresh_world_seed_audit.json").read_text(encoding="utf-8"))
    structures = selected_structure_map()
    selected = []
    for structure_id in STRUCTURE_IDS:
        item = structures[structure_id]
        selected.append({
            "structure_id": structure_id,
            "candidate_seed": int(item["candidate_seed"]),
            "source_row": int(item["source_row"]),
            "structural_sha256": str(item["structural_sha256"]),
            "reader_bindings": item["reader_bindings"],
            "designated_node_loci": item["designated_node_loci"],
            "designated_edge_loci": item["designated_edge_loci"],
        })
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "PREREGISTRATION",
        "parent_experiment_id": "EXECUTE_FRESH_SOURCE_RECALL_MATCH_STATIC_PRECONDITION_SCREEN",
        "runtime_baseline_version": "0.268.0",
        "question": (
            "Conditional on a fresh outcome-blind structure already containing the existing match-reader→eligible-writer→future-readback substrate, "
            "does an ordinary world naturally realize exact designated reader due exposure, designated eligibility causality, later ordinary persistent write, "
            "and strict-later designated-locus graph/output readback?"
        ),
        "selected_structure_bundle": {
            "canonical_sha256": SELECTED_BUNDLE_CANONICAL,
            "file_sha256": SELECTED_BUNDLE_FILE_SHA256,
            "source_static_screen_summary_sha256": STATIC_SCREEN_SUMMARY_SHA256,
            "source_static_screen_result_canonical_sha256": STATIC_SCREEN_RESULT_CANONICAL,
            "structure_count": len(STRUCTURE_IDS),
            "structures": selected,
        },
        "fresh_world_seed_audit": world_audit,
        "pair_specs": [dict(item) for item in PAIR_SPECS],
        "conditions": list(CONDITIONS),
        "ticks_per_arm": PANEL_TICKS,
        "pair_count": len(PAIR_SPECS),
        "arm_count": len(PAIR_SPECS) * len(CONDITIONS),
        "planned_simulation_step_calls": len(PAIR_SPECS) * len(CONDITIONS) * PANEL_TICKS,
        "world_contract": {
            "initial_entities": INITIAL_ENTITIES,
            "max_entities": MAX_ENTITIES,
            "ordinary_mvp_small_world": True,
            "ordinary_objective_item_shared_recall_feedback_lifecycle": True,
            "treated_initial_owner_count": 1,
            "other_initial_owners_remain_neutral_random_founders": INITIAL_ENTITIES - 1,
            "treated_structure_injected_after_neutral_founder_randomization": True,
            "treated_owner_tracked_by_stable_entity_subject_identity_not_row": True,
            "treated_owner_death_or_no_opportunity_is_censor": True,
            "birth_mutation_enabled": False,
        },
        "intervention": {
            "intact": "ordinary execution",
            "source_recall_match_neural_cut": "zero only the treated stable owner's source-recall match neural coordinates on a copy of activation input immediately before ordinary graph execution; all other owners are directly untouched",
            "treated_owner_only": True,
            "other_owners_directly_cut": False,
            "source_owner_cleared": False,
            "recall_selection_changed": False,
            "working_set_changed": False,
            "world_feedback_directly_changed_by_intervention": False,
            "graph_structure_changed_between_arms": False,
        },
        "designated_locus_observer": {
            "node_and_edge_loci_supported": True,
            "record_full_owner_base_learned_eligibility_hashes": True,
            "record_designated_eligibility_snapshot": True,
            "record_designated_learned_delta_snapshot": True,
            "record_learned_state_excluding_designated_locus_hash": True,
            "record_reader_port_value_and_due_state": True,
            "observer_feedback_to_subject_or_world": False,
        },
        "assessment": {
            "raw_only_after_all_pairs_complete": True,
            "no_prevalence_or_effect_threshold": True,
            "no_structure_replacement": True,
            "no_world_seed_replacement": True,
            "no_horizon_extension": True,
            "layer_1": "prefix-exact designated reader coordinate nonzero while its reader node is due",
            "layer_2": "prefix-exact designated-locus eligibility divergence attributable to the match cut",
            "layer_3": "strictly later aligned ordinary feedback write creates designated learned-delta divergence while learned state excluding designated locus remains aligned",
            "layer_4": "strictly later learned-only reentry has aligned raw context/input/base/eligibility and aligned learned state excluding designated locus, then designated learned delta causes graph/output divergence",
            "statuses": [
                "CENSOR_TREATED_OWNER_NOT_OBSERVED",
                "CENSOR_NO_EXACT_DESIGNATED_READER_DUE_MATCH",
                "EXACT_DUE_ACTION_CAUSAL_NO_DESIGNATED_ELIGIBILITY",
                "EXACT_DUE_NO_DESIGNATED_ELIGIBILITY_CAUSAL_MANIFESTATION",
                "DESIGNATED_ELIGIBILITY_NO_LATER_WRITE_MEDIATION",
                "LEARNED_LOCUS_DIVERGENCE_NO_STRICT_LATER_GRAPH_READBACK",
                "STRICT_LATER_GRAPH_READBACK_NO_OUTPUT_MANIFESTATION",
                "FULL_DESIGNATED_LOCUS_OUTPUT_MEDIATION_OBSERVED",
            ],
        },
        "execution_contract": {
            "single_use_result_root": str(RESULT_ROOT),
            "result_root_absent_at_freeze": True,
            "partial_prefix": "_partial_pair_",
            "pair_atomic_completion": True,
            "pair_process_isolation": True,
            "max_workers_allowed": [0, 12, 16],
            "worker_count_scientific_identity": False,
            "runner_scientific_assessment": False,
        },
        "claim_boundary": (
            "Conditional existing-mechanism mediation diagnostic only. It does not estimate neutral-population prevalence, positive value/fitness, Selection advantage, "
            "mutation enrichment, Goal/correctness, source-recall-specific learner necessity, correlated motif necessity, latent ownership necessity or catalytic qualification."
        ),
        "new_mechanism": False,
        "selection_qualification": False,
        "V7_authorized": False,
        "source_identity": [{"path": p, "sha256": file_sha256(project / p)} for p in target_source_paths()],
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(*, project: Path = PROJECT, target: Path | None = None) -> dict[str, Any]:
    path = target or (STUDY / "natural_target.json")
    payload = json.loads(path.read_text(encoding="utf-8"))
    unsigned = {k: v for k, v in payload.items() if k != "canonical_sha256"}
    if payload.get("schema") != TARGET_SCHEMA or canonical_sha256(unsigned) != payload.get("canonical_sha256"):
        raise ValueError("natural mediation target canonical identity mismatch")
    if payload.get("pair_specs") != [dict(item) for item in PAIR_SPECS]:
        raise ValueError("natural mediation pair mapping drifted")
    if int(payload.get("ticks_per_arm", -1)) != PANEL_TICKS:
        raise ValueError("natural mediation horizon drifted")
    if payload.get("conditions") != list(CONDITIONS):
        raise ValueError("natural mediation conditions drifted")
    if payload.get("selected_structure_bundle", {}).get("canonical_sha256") != SELECTED_BUNDLE_CANONICAL:
        raise ValueError("selected structure bundle identity drifted")
    for item in payload.get("source_identity", []):
        p = project / item["path"]
        if not p.is_file() or file_sha256(p) != item["sha256"]:
            raise ValueError(f"natural mediation source identity mismatch: {item['path']}")
    return {
        "target_sha256": payload["canonical_sha256"],
        "pair_count": len(payload["pair_specs"]),
        "arm_count": int(payload["arm_count"]),
    }


def _records(report: dict[str, Any]) -> list[dict[str, Any]]:
    records = list(report.get("treated_activation_records", ()))
    if [int(x["record_serial"]) for x in records] != list(range(len(records))):
        raise ValueError("treated activation records incomplete/reordered")
    return records


def _key(record: dict[str, Any]) -> tuple[int, int, int, int, int]:
    return (
        int(record["activation_call_serial"]),
        int(record["tick"]),
        int(record["cognition_ordinal"]),
        int(record["owner_entity_id"]),
        int(record["owner_subject_id"]),
    )


def assess_pair(intact: dict[str, Any], cut: dict[str, Any]) -> dict[str, Any]:
    for name, report, condition in (("intact", intact, "intact"), ("cut", cut, "source_recall_match_neural_cut")):
        if report.get("schema") != ARM_SCHEMA or report.get("condition") != condition:
            raise ValueError(f"{name} arm schema/condition mismatch")
    if intact.get("pair_id") != cut.get("pair_id") or intact.get("structure_id") != cut.get("structure_id") or int(intact.get("world_seed", -1)) != int(cut.get("world_seed", -2)):
        raise ValueError("natural mediation pair identity mismatch")
    if intact.get("final_initial_graph_sha256") != cut.get("final_initial_graph_sha256"):
        raise ValueError("natural mediation paired initial graph mismatch")
    if (int(intact["treated_owner_entity_id"]), int(intact["treated_owner_subject_id"])) != (int(cut["treated_owner_entity_id"]), int(cut["treated_owner_subject_id"])):
        raise ValueError("natural mediation treated owner mismatch")
    ir, cr = _records(intact), _records(cut)
    cut_by_key = {_key(x): x for x in cr}
    aligned_prefix = 0
    due_count = 0
    eligibility_root = None
    direct_action_root = None
    for left in ir:
        right = cut_by_key.get(_key(left))
        if right is None:
            break
        raw_aligned = all((
            left["raw_input_sha256"] == right["raw_input_sha256"],
            left["nonmatch_input_sha256"] == right["nonmatch_input_sha256"],
            left["raw_context_sha256"] == right["raw_context_sha256"],
            left["pre_base_state_sha256"] == right["pre_base_state_sha256"],
            left["pre_learned_state_sha256"] == right["pre_learned_state_sha256"],
            left["pre_eligibility_state_sha256"] == right["pre_eligibility_state_sha256"],
            left["pre_designated_eligibility_sha256"] == right["pre_designated_eligibility_sha256"],
            left["pre_designated_learned_sha256"] == right["pre_designated_learned_sha256"],
            left["pre_learned_excluding_designated_sha256"] == right["pre_learned_excluding_designated_sha256"],
            left["raw_match_values"] == right["raw_match_values"],
        ))
        if not raw_aligned:
            break
        aligned_prefix += 1
        exact_due = int(left["designated_reader_due_match_count"]) > 0
        due_count += int(exact_due)
        if not exact_due:
            continue
        action_diff = left["action_potential_sha256"] != right["action_potential_sha256"]
        eligibility_diff = left["post_designated_eligibility_sha256"] != right["post_designated_eligibility_sha256"]
        if action_diff and direct_action_root is None:
            direct_action_root = {
                "activation_call_serial": int(left["activation_call_serial"]),
                "tick": int(left["tick"]),
                "cognition_ordinal": int(left["cognition_ordinal"]),
            }
        if eligibility_diff:
            eligibility_root = {
                "activation_call_serial": int(left["activation_call_serial"]),
                "tick": int(left["tick"]),
                "cognition_ordinal": int(left["cognition_ordinal"]),
                "action_potential_also_diverged": bool(action_diff),
            }
            break
        if action_diff:
            break

    learned = None
    graph_readback = None
    output_readback = None
    if eligibility_root is not None:
        root_serial = int(eligibility_root["activation_call_serial"])
        for left in ir:
            if int(left["activation_call_serial"]) <= root_serial:
                continue
            right = cut_by_key.get(_key(left))
            if right is None:
                continue
            aligned_for_write = all((
                left["raw_input_sha256"] == right["raw_input_sha256"],
                left["raw_context_sha256"] == right["raw_context_sha256"],
                left["pre_base_state_sha256"] == right["pre_base_state_sha256"],
                left["pre_learned_state_sha256"] == right["pre_learned_state_sha256"],
                left["pre_designated_learned_sha256"] == right["pre_designated_learned_sha256"],
                left["pre_learned_excluding_designated_sha256"] == right["pre_learned_excluding_designated_sha256"],
            ))
            if not aligned_for_write:
                continue
            designated_write = bool(left["designated_locus_learned_changed"] or right["designated_locus_learned_changed"])
            designated_diverged = left["post_designated_learned_sha256"] != right["post_designated_learned_sha256"]
            other_learned_aligned = left["post_learned_excluding_designated_sha256"] == right["post_learned_excluding_designated_sha256"]
            if designated_write and designated_diverged and other_learned_aligned:
                learned = {
                    "activation_call_serial": int(left["activation_call_serial"]),
                    "tick": int(left["tick"]),
                    "cognition_ordinal": int(left["cognition_ordinal"]),
                }
                break
    if learned is not None:
        write_serial = int(learned["activation_call_serial"])
        for left in ir:
            if int(left["activation_call_serial"]) <= write_serial:
                continue
            right = cut_by_key.get(_key(left))
            if right is None:
                continue
            learned_only_reentry = all((
                left["raw_input_sha256"] == right["raw_input_sha256"],
                left["raw_context_sha256"] == right["raw_context_sha256"],
                left["pre_base_state_sha256"] == right["pre_base_state_sha256"],
                left["pre_eligibility_state_sha256"] == right["pre_eligibility_state_sha256"],
                left["pre_designated_eligibility_sha256"] == right["pre_designated_eligibility_sha256"],
                left["pre_learned_excluding_designated_sha256"] == right["pre_learned_excluding_designated_sha256"],
                left["pre_designated_learned_sha256"] != right["pre_designated_learned_sha256"],
            ))
            if not learned_only_reentry:
                continue
            if left["post_base_state_sha256"] != right["post_base_state_sha256"]:
                graph_readback = {
                    "activation_call_serial": int(left["activation_call_serial"]),
                    "tick": int(left["tick"]),
                    "cognition_ordinal": int(left["cognition_ordinal"]),
                }
                if left["action_potential_sha256"] != right["action_potential_sha256"]:
                    output_readback = dict(graph_readback)
                break

    if not ir:
        status = "CENSOR_TREATED_OWNER_NOT_OBSERVED"
    elif due_count <= 0:
        status = "CENSOR_NO_EXACT_DESIGNATED_READER_DUE_MATCH"
    elif eligibility_root is None and direct_action_root is not None:
        status = "EXACT_DUE_ACTION_CAUSAL_NO_DESIGNATED_ELIGIBILITY"
    elif eligibility_root is None:
        status = "EXACT_DUE_NO_DESIGNATED_ELIGIBILITY_CAUSAL_MANIFESTATION"
    elif learned is None:
        status = "DESIGNATED_ELIGIBILITY_NO_LATER_WRITE_MEDIATION"
    elif graph_readback is None:
        status = "LEARNED_LOCUS_DIVERGENCE_NO_STRICT_LATER_GRAPH_READBACK"
    elif output_readback is None:
        status = "STRICT_LATER_GRAPH_READBACK_NO_OUTPUT_MANIFESTATION"
    else:
        status = "FULL_DESIGNATED_LOCUS_OUTPUT_MEDIATION_OBSERVED"
    return {
        "schema": PAIR_SCHEMA,
        "pair_id": intact["pair_id"],
        "structure_id": intact["structure_id"],
        "world_seed": int(intact["world_seed"]),
        "status": status,
        "valid": True,
        "treated_owner_entity_id": int(intact["treated_owner_entity_id"]),
        "treated_owner_subject_id": int(intact["treated_owner_subject_id"]),
        "treated_activation_record_count_intact": len(ir),
        "treated_activation_record_count_cut": len(cr),
        "aligned_prefix_record_count": aligned_prefix,
        "exact_designated_reader_due_match_record_count": due_count,
        "prefix_exact_direct_action_root": direct_action_root,
        "prefix_exact_designated_eligibility_root": eligibility_root,
        "designated_locus_later_write_divergence": learned,
        "strict_later_designated_graph_readback": graph_readback,
        "strict_later_designated_output_readback": output_readback,
        "selection_qualification": False,
        "V7_authorized": False,
    }


def assemble_panel(pairs: list[dict[str, Any]]) -> dict[str, Any]:
    by_id = {str(x["pair_id"]): x for x in pairs}
    expected = [str(x["pair_id"]) for x in PAIR_SPECS]
    if sorted(by_id) != sorted(expected):
        raise ValueError("natural mediation pair coverage mismatch")
    ordered = [by_id[x] for x in expected]
    status_counts: dict[str, int] = {}
    for item in ordered:
        status_counts[item["status"]] = status_counts.get(item["status"], 0) + 1
    def count(key: str) -> int:
        return sum(x.get(key) is not None for x in ordered)
    return {
        "schema": PANEL_SCHEMA,
        "study_id": STUDY_ID,
        "pair_count": len(ordered),
        "arm_count": len(ordered) * 2,
        "ticks_per_arm": PANEL_TICKS,
        "planned_simulation_step_calls": len(ordered) * 2 * PANEL_TICKS,
        "exact_designated_reader_due_exposure_pair_count": sum(int(x["exact_designated_reader_due_match_record_count"]) > 0 for x in ordered),
        "designated_eligibility_causal_pair_count": count("prefix_exact_designated_eligibility_root"),
        "designated_locus_write_divergence_pair_count": count("designated_locus_later_write_divergence"),
        "strict_later_graph_readback_pair_count": count("strict_later_designated_graph_readback"),
        "strict_later_output_readback_pair_count": count("strict_later_designated_output_readback"),
        "status_counts": status_counts,
        "pairs": ordered,
        "historical_rate_threshold_applied": False,
        "prevalence_threshold_applied": False,
        "selection_qualification": False,
        "V7_authorized": False,
        "claim_boundary": "Conditional mediation among three outcome-blind preconditioned structures only; no population prevalence, fitness/Selection or new-mechanism claim.",
    }


__all__ = [
    "ARM_SCHEMA", "CONDITIONS", "EXECUTION_EXPERIMENT_ID", "INITIAL_ENTITIES", "MAX_ENTITIES",
    "PAIR_SPECS", "PANEL_SCHEMA", "PANEL_TICKS", "PREREG_EXPERIMENT_ID", "PROJECT", "RESULT_ROOT",
    "STUDY", "STUDY_ID", "STRUCTURE_IDS", "TARGET_SCHEMA", "WORLD_MAPPING", "assemble_panel",
    "assess_pair", "build_target", "canonical_sha256", "file_sha256", "load_selected_bundle",
    "selected_structure_map", "target_source_paths", "verify_target",
]
