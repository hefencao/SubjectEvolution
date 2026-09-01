"""Frozen contract for natural ObjectiveItem-source × Shared-Recall match use."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parents[2]
STUDY_ID = "SUBJECT-NN-OBJECTIVE-ITEM-SOURCE-RECALL-MATCH-NATURAL-USE"
PREREG_EXPERIMENT_ID = "PREREGISTER_OBJECTIVE_ITEM_SOURCE_RECALL_MATCH_NATURAL_USE_OBSERVATION"
EXECUTION_EXPERIMENT_ID = "EXECUTE_OBJECTIVE_ITEM_SOURCE_RECALL_MATCH_NATURAL_USE_OBSERVATION"
TARGET_SCHEMA = "se-subject-vm-objective-item-source-recall-match-natural-use-target-v1"
ARM_SCHEMA = "se-subject-vm-objective-item-source-recall-match-natural-use-arm-v1"
PAIR_SCHEMA = "se-subject-vm-objective-item-source-recall-match-natural-use-pair-v1"
PANEL_SCHEMA = "se-subject-vm-objective-item-source-recall-match-natural-use-panel-v1"
CONDITIONS = ("intact", "source_recall_match_neural_cut")
PANEL_SEEDS = tuple(range(131501, 131517))
PANEL_TICKS = 256
INITIAL_ENTITIES = 24
MAX_ENTITIES = 64
THOUGHT_EVENT_CAPACITY = 64
THOUGHT_EVENT_RETENTION_TICKS = 48
MULTI_EVIDENCE_K = 2
OBJECTIVE_ITEM_CAPACITY = 4
OBJECTIVE_ITEM_REFERENCE_TOKEN_PORTS = (6, 7, 19, 21)
MATCH_POSITION_COUNT = 4
EFFECTIVE_MATCH_POSITIONS = tuple(range(MULTI_EVIDENCE_K))
RESULT_ROOT = "/home/unkloser/projects/SubjectEvolution-results/subject_vm_objective_item_source_recall_match_natural_use_v1"


def canonical_sha256(value: Any) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def target_source_paths() -> tuple[str, ...]:
    return (
        "docs/迭代/v0.413_source_recall_match自然消费观测预注册.md",
        "studies/d1z_subject_vm_objective_item_source_recall_match_natural_use_v1/README.md",
        "studies/d1z_subject_vm_objective_item_source_recall_match_natural_use_v1/LOCAL_RUN_COMMANDS.md",
        "studies/d1z_subject_vm_objective_item_source_recall_match_natural_use_v1/study.json",
        "studies/d1z_subject_vm_objective_item_source_recall_match_natural_use_v1/fresh_seed_audit.json",
        "studies/d1z_subject_vm_objective_item_source_recall_match_natural_use_v1/contract.py",
        "studies/d1z_subject_vm_objective_item_source_recall_match_natural_use_v1/run_panel.py",
        "studies/d1z_subject_vm_objective_item_source_recall_match_natural_use_v1/assess.py",
        "studies/d1z_subject_vm_objective_item_source_recall_match_natural_use_v1/test_contract.py",
        "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py",
        "studies/d1z_subject_vm_objective_item_trajectory_panel_v1/run_observation.py",
        "src/se/subject_vm/config.py",
        "src/se/subject_vm/ports.py",
        "src/se/subject_vm/runtime.py",
        "src/se/subject_vm/activation.py",
    )


def build_target(*, project: Path = PROJECT) -> dict[str, Any]:
    source_identity = [
        {"path": path, "sha256": file_sha256(project / path)}
        for path in target_source_paths()
    ]
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "DEVELOPMENT_NATURAL_PAIRED_CAUSAL_OBSERVATION",
        "runtime_baseline_version": "0.268.0",
        "question": (
            "Under the existing role-neutral natural substrate, how often does the FULL-supported "
            "ObjectiveItem source-event × current Shared-Recall-position equality relation obtain "
            "ordinary graph wiring, exact nonzero exposure, paired causal manifestation, ordinary "
            "eligibility-to-write mediation, and strict-later learned-state readback?"
        ),
        "panel": {
            "seeds": list(PANEL_SEEDS),
            "ticks_per_arm": PANEL_TICKS,
            "conditions": list(CONDITIONS),
            "initial_entities": INITIAL_ENTITIES,
            "max_entities": MAX_ENTITIES,
            "backend": "cpu",
            "planned_arm_runs": len(PANEL_SEEDS) * len(CONDITIONS),
            "budget_basis": (
                "16 fresh sources × 256 ticks reuses the historical ObjectiveItem natural-exposure "
                "panel budget; neither source count nor horizon is chosen from source-recall outcomes"
            ),
            "worker_count_not_scientific_identity": True,
        },
        "fresh_seed_contract": {
            "family": [PANEL_SEEDS[0], PANEL_SEEDS[-1]],
            "selection_rule": (
                "first complete 16-seed consecutive block after 131401..131416 with zero exact "
                "integer-token occurrence in Git-tracked authority at audit HEAD"
            ),
            "result_root_absent_at_freeze": True,
            "result_root": RESULT_ROOT,
        },
        "configuration": {
            "input_schema": "objective-entity-relation-objective-item-context-feedback-source-recall-match-input-ports-v1",
            "objective_item_capacity": OBJECTIVE_ITEM_CAPACITY,
            "objective_item_reference_token_ports": list(OBJECTIVE_ITEM_REFERENCE_TOKEN_PORTS),
            "thought_event_capacity_per_subject": THOUGHT_EVENT_CAPACITY,
            "thought_event_retention_ticks": THOUGHT_EVENT_RETENTION_TICKS,
            "multi_evidence_max_results": MULTI_EVIDENCE_K,
            "match_position_count_in_abi": MATCH_POSITION_COUNT,
            "effective_match_positions_in_this_panel": list(EFFECTIVE_MATCH_POSITIONS),
            "inactive_match_positions_are_not_exposure_failures": list(range(MULTI_EVIDENCE_K, MATCH_POSITION_COUNT)),
            "k2_reason": (
                "preserve the established natural ObjectiveItem/ordered-fact substrate and its parent "
                "capacity; raising K to 4 would also require changing ThoughtEvent parent capacity"
            ),
            "graph_initializer": "existing v0.226 role-neutral seeded Bernoulli/uniform bounded initializer",
            "reserved_match_nodes": False,
            "match_port_sampling_bias": False,
        },
        "paired_intervention": {
            "shared_schema_and_input_width": True,
            "shared_seed_world_and_graph_initializer": True,
            "shared_objective_item_source_and_recall_owners": True,
            "intact": "normal current-head activation-local source-recall overlay",
            "source_recall_match_neural_cut": (
                "study-local wrapper observes the post-overlay ordinary input, then zeros only all "
                "source-recall-match neural input coordinates immediately before execute_activation"
            ),
            "source_owner_cleared": False,
            "recall_selection_changed": False,
            "working_set_changed": False,
            "input_width_changed": False,
            "observer_feedback_to_subject_or_world": False,
        },
        "layered_estimands": [
            "L0 lifetime structural supply to configured-effective match ports: expressed node, nonzero input gate, matching input port",
            "L1 exact nonzero source-recall match exposure on configured-effective positions",
            "L2 prefix-exact paired causal graph manifestation: identical pre-state/raw context, match cut only, differing action potentials",
            "L3 prefix-exact match-conditioned eligibility manifestation",
            "L4 later eligibility-to-feedback-write learned-state divergence with same base/context and equal pre-learned state",
            "L5 strict-later learned-state readback: learned state differs while base state, eligibility and raw context re-align, then action potentials differ",
        ],
        "censor_taxonomy": [
            "CENSOR_NO_EFFECTIVE_STRUCTURAL_SUPPLY",
            "CENSOR_NO_EXACT_MATCH_EXPOSURE",
            "MATCH_EXPOSURE_NO_PREFIX_EXACT_CAUSAL_MANIFESTATION",
            "CAUSAL_MANIFESTATION_NO_ELIGIBILITY_TO_WRITE_MEDIATION",
            "LEARNED_STATE_DIVERGENCE_NO_STRICT_LATER_READBACK",
            "FULL_MATCH_CONDITIONED_LIFETIME_MEDIATION_OBSERVED",
        ],
        "assessment": {
            "no_effect_size_floor": True,
            "no_prevalence_threshold": True,
            "no_panel_rescue": True,
            "zero_and_censored_sources_retained": True,
            "paired_prefix_alignment_required_for_direct_causal_claim": True,
            "panel_result_is_descriptive_mechanism-incidence_evidence_not_capability_qualification": True,
        },
        "stop_conditions": [
            "Do not execute a formal seed before this target is frozen in a clean preregistration commit.",
            "Do not modify target/source identities, seeds, horizon, K, graph density, capacities or port sampling after reading a formal result.",
            "Do not reserve match-reading nodes or increase match-port founder/mutation probability.",
            "Do not clear or mutate ObjectiveItem source owner, Shared Recall selection, working set, world state or non-match inputs in the cut arm.",
            "Do not use Goal/value/reward/correctness/priority/winner/fitness/Selection labels to choose or assess sources.",
            "Do not infer a missing learner from low wiring/exposure incidence; return to source-first review after the frozen panel.",
            "Do not start Selection V7 or catalytic qualification from this study.",
        ],
        "selection_qualification": False,
        "V7_authorized": False,
        "new_shared_runtime_mechanism": False,
        "source_recall_specific_learner": False,
        "claim_boundary": (
            "Fresh role-neutral incidence and paired causal-use evidence for the already-supported relation only. "
            "No Goal/value/solver correctness, no universal natural-use claim, no Selection/catalytic qualification, "
            "and no authorization to tune wiring or add a relation-specific learner."
        ),
        "source_identity": source_identity,
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(*, project: Path = PROJECT, target: Path) -> dict[str, Any]:
    payload = json.loads(target.read_text(encoding="utf-8"))
    if payload.get("schema") != TARGET_SCHEMA or payload.get("study_id") != STUDY_ID:
        raise ValueError("source-recall natural-use target schema/study mismatch")
    canonical = payload.get("canonical_sha256")
    unsigned = {key: value for key, value in payload.items() if key != "canonical_sha256"}
    if not isinstance(canonical, str) or canonical_sha256(unsigned) != canonical:
        raise ValueError("source-recall natural-use target canonical identity mismatch")
    if tuple(int(v) for v in payload["panel"]["seeds"]) != PANEL_SEEDS:
        raise ValueError("source-recall natural-use target seed panel mismatch")
    if int(payload["panel"]["ticks_per_arm"]) != PANEL_TICKS:
        raise ValueError("source-recall natural-use target horizon mismatch")
    if tuple(payload["panel"]["conditions"]) != CONDITIONS:
        raise ValueError("source-recall natural-use target conditions mismatch")
    for item in payload.get("source_identity", ()):
        path = project / str(item.get("path", ""))
        if not path.is_file() or file_sha256(path) != item.get("sha256"):
            raise ValueError(f"source-recall natural-use source identity mismatch: {item.get(path)}")
    return {"target_sha256": canonical, "seeds": list(PANEL_SEEDS), "conditions": list(CONDITIONS)}


def _activation_records(report: dict[str, Any]) -> list[dict[str, Any]]:
    records = list(report.get("activation_records", ()))
    serials = [int(item["record_serial"]) for item in records]
    if serials != list(range(len(records))):
        raise ValueError("activation record serials are incomplete or reordered")
    return records


def _pair_key(record: dict[str, Any]) -> tuple[int, int, int, int, int, int]:
    return (
        int(record["activation_serial"]), int(record["batch_position"]), int(record["tick"]),
        int(record["cognition_ordinal"]), int(record["owner_entity_id"]), int(record["owner_subject_id"]),
    )


def assess_pair(intact: dict[str, Any], cut: dict[str, Any]) -> dict[str, Any]:
    seed = int(intact.get("seed", -1))
    if seed != int(cut.get("seed", -2)) or seed not in PANEL_SEEDS:
        raise ValueError("source-recall natural-use pair seed mismatch")
    if intact.get("schema") != ARM_SCHEMA or cut.get("schema") != ARM_SCHEMA:
        raise ValueError("source-recall natural-use arm schema mismatch")
    if intact.get("condition") != "intact" or cut.get("condition") != "source_recall_match_neural_cut":
        raise ValueError("source-recall natural-use arm ordering mismatch")
    if intact.get("graph_initializer_sha256") != cut.get("graph_initializer_sha256"):
        raise ValueError("source-recall natural-use initial graph mismatch")
    if intact.get("input_port_schema") != cut.get("input_port_schema") or intact.get("input_port_width") != cut.get("input_port_width"):
        raise ValueError("source-recall natural-use paired ABI mismatch")
    ir, cr = _activation_records(intact), _activation_records(cut)
    if len(ir) != len(cr):
        # A cut-caused trajectory may change later activation count; direct claims use only aligned prefix.
        pass

    founder_effective = int(intact["founder_structural_supply"]["effective_binding_count"])
    lifetime_effective = max(
        [founder_effective] + [int(item["effective_structural_binding_count"]) for item in ir]
    )
    exact_match_records = [item for item in ir if int(item["effective_match_nonzero_count"]) > 0]

    direct = None
    eligibility = None
    aligned_prefix = 0
    for left, right in zip(ir, cr):
        if _pair_key(left) != _pair_key(right):
            break
        raw_aligned = (
            left["raw_input_sha256"] == right["raw_input_sha256"]
            and left["raw_context_sha256"] == right["raw_context_sha256"]
            and left["pre_base_state_sha256"] == right["pre_base_state_sha256"]
            and left["pre_learned_state_sha256"] == right["pre_learned_state_sha256"]
            and left["pre_eligibility_state_sha256"] == right["pre_eligibility_state_sha256"]
            and left["raw_match_values"] == right["raw_match_values"]
            and left["nonmatch_input_sha256"] == right["nonmatch_input_sha256"]
        )
        if not raw_aligned:
            break
        aligned_prefix += 1
        has_match = int(left["effective_match_nonzero_count"]) > 0
        if has_match and direct is None and left["action_potential_sha256"] != right["action_potential_sha256"]:
            direct = {
                "record_serial": int(left["record_serial"]),
                "activation_serial": int(left["activation_serial"]),
                "tick": int(left["tick"]),
                "owner_entity_id": int(left["owner_entity_id"]),
                "owner_subject_id": int(left["owner_subject_id"]),
            }
        if has_match and eligibility is None and left["post_eligibility_state_sha256"] != right["post_eligibility_state_sha256"]:
            eligibility = {
                "record_serial": int(left["record_serial"]),
                "activation_serial": int(left["activation_serial"]),
                "tick": int(left["tick"]),
                "owner_entity_id": int(left["owner_entity_id"]),
                "owner_subject_id": int(left["owner_subject_id"]),
            }
        if direct is not None or eligibility is not None:
            # Once a causal split exists, later records are downstream and no longer prefix-exact.
            break

    causal_root = eligibility or direct
    learned = None
    readback = None
    if causal_root is not None:
        owner = (int(causal_root["owner_entity_id"]), int(causal_root["owner_subject_id"]))
        root_serial = int(causal_root["activation_serial"])
        for left, right in zip(ir, cr):
            if _pair_key(left) != _pair_key(right):
                continue
            if (int(left["owner_entity_id"]), int(left["owner_subject_id"])) != owner:
                continue
            if int(left["activation_serial"]) <= root_serial:
                continue
            if learned is None:
                aligned_except_eligibility = (
                    left["raw_context_sha256"] == right["raw_context_sha256"]
                    and left["pre_base_state_sha256"] == right["pre_base_state_sha256"]
                    and left["pre_learned_state_sha256"] == right["pre_learned_state_sha256"]
                    and left["raw_input_sha256"] == right["raw_input_sha256"]
                )
                write_happened = int(left["feedback_updated_targets"]) + int(right["feedback_updated_targets"]) > 0
                if aligned_except_eligibility and write_happened and left["post_learned_state_sha256"] != right["post_learned_state_sha256"]:
                    learned = {
                        "activation_serial": int(left["activation_serial"]),
                        "tick": int(left["tick"]),
                        "owner_entity_id": owner[0],
                        "owner_subject_id": owner[1],
                    }
                    continue
            elif int(left["activation_serial"]) > int(learned["activation_serial"]):
                learned_only_reentry = (
                    left["raw_context_sha256"] == right["raw_context_sha256"]
                    and left["raw_input_sha256"] == right["raw_input_sha256"]
                    and left["pre_base_state_sha256"] == right["pre_base_state_sha256"]
                    and left["pre_eligibility_state_sha256"] == right["pre_eligibility_state_sha256"]
                    and left["pre_learned_state_sha256"] != right["pre_learned_state_sha256"]
                )
                if learned_only_reentry and left["action_potential_sha256"] != right["action_potential_sha256"]:
                    readback = {
                        "activation_serial": int(left["activation_serial"]),
                        "tick": int(left["tick"]),
                        "owner_entity_id": owner[0],
                        "owner_subject_id": owner[1],
                    }
                    break

    if lifetime_effective <= 0:
        status = "CENSOR_NO_EFFECTIVE_STRUCTURAL_SUPPLY"
    elif not exact_match_records:
        status = "CENSOR_NO_EXACT_MATCH_EXPOSURE"
    elif direct is None and eligibility is None:
        status = "MATCH_EXPOSURE_NO_PREFIX_EXACT_CAUSAL_MANIFESTATION"
    elif learned is None:
        status = "CAUSAL_MANIFESTATION_NO_ELIGIBILITY_TO_WRITE_MEDIATION"
    elif readback is None:
        status = "LEARNED_STATE_DIVERGENCE_NO_STRICT_LATER_READBACK"
    else:
        status = "FULL_MATCH_CONDITIONED_LIFETIME_MEDIATION_OBSERVED"
    return {
        "schema": PAIR_SCHEMA,
        "seed": seed,
        "valid": True,
        "status": status,
        "same_initial_graph": True,
        "founder_effective_structural_binding_count": founder_effective,
        "lifetime_effective_structural_binding_max": lifetime_effective,
        "exact_match_activation_record_count": len(exact_match_records),
        "aligned_prefix_record_count": aligned_prefix,
        "prefix_exact_direct_action_potential_manifestation": direct,
        "prefix_exact_eligibility_manifestation": eligibility,
        "eligibility_to_write_learned_state_divergence": learned,
        "strict_later_learned_state_readback": readback,
        "selection_qualification": False,
        "V7_authorized": False,
    }


def assemble_panel(pairs: list[dict[str, Any]]) -> dict[str, Any]:
    ordered = sorted(pairs, key=lambda item: int(item["seed"]))
    if [int(item["seed"]) for item in ordered] != list(PANEL_SEEDS):
        raise ValueError("source-recall natural-use panel seed coverage mismatch")
    if any(not bool(item.get("valid", False)) for item in ordered):
        raise ValueError("source-recall natural-use panel contains invalid pair")
    def count(key: str) -> int:
        return sum(item.get(key) is not None for item in ordered)
    status_counts: dict[str, int] = {}
    for item in ordered:
        status_counts[str(item["status"])] = status_counts.get(str(item["status"]), 0) + 1
    return {
        "schema": PANEL_SCHEMA,
        "study_id": STUDY_ID,
        "panel_seed_count": len(ordered),
        "ticks_per_arm": PANEL_TICKS,
        "conditions": list(CONDITIONS),
        "structural_supply_source_count": sum(int(item["lifetime_effective_structural_binding_max"]) > 0 for item in ordered),
        "exact_match_exposure_source_count": sum(int(item["exact_match_activation_record_count"]) > 0 for item in ordered),
        "direct_action_potential_manifestation_source_count": count("prefix_exact_direct_action_potential_manifestation"),
        "eligibility_manifestation_source_count": count("prefix_exact_eligibility_manifestation"),
        "learned_state_divergence_source_count": count("eligibility_to_write_learned_state_divergence"),
        "strict_later_readback_source_count": count("strict_later_learned_state_readback"),
        "status_counts": status_counts,
        "pairs": ordered,
        "historical_rate_threshold_applied": False,
        "prevalence_threshold_applied": False,
        "source_recall_specific_learner_added": False,
        "selection_qualification": False,
        "V7_authorized": False,
        "claim_boundary": (
            "Descriptive fresh incidence plus paired causal-use audit for the existing relation only; "
            "zero/censored sources remain evidence and do not authorize result rescue or new learner/Selection mechanisms."
        ),
    }


__all__ = [
    "ARM_SCHEMA", "CONDITIONS", "EFFECTIVE_MATCH_POSITIONS", "EXECUTION_EXPERIMENT_ID",
    "INITIAL_ENTITIES", "MATCH_POSITION_COUNT", "MAX_ENTITIES", "MULTI_EVIDENCE_K",
    "OBJECTIVE_ITEM_CAPACITY", "OBJECTIVE_ITEM_REFERENCE_TOKEN_PORTS", "PANEL_SCHEMA",
    "PANEL_SEEDS", "PANEL_TICKS", "PAIR_SCHEMA", "PREREG_EXPERIMENT_ID", "PROJECT",
    "RESULT_ROOT", "STUDY_ID", "TARGET_SCHEMA", "THOUGHT_EVENT_CAPACITY",
    "THOUGHT_EVENT_RETENTION_TICKS", "assemble_panel", "assess_pair", "build_target",
    "canonical_sha256", "file_sha256", "target_source_paths", "verify_target",
]
