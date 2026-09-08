from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np

from studies.knowledge_compositional_donor_multi_hit_u0_formal_v1 import contract
from studies.knowledge_compositional_donor_multi_hit_u0_source_binding_preflight_v1.preflight import replay_frozen_source

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "review.json"
ASSESSMENT = ROOT / "studies/knowledge_compositional_donor_multi_hit_u0_formal_v1/assessment.json"
V0823_BASIS = ROOT / "studies/knowledge_compositional_donor_source_health_design_v1/mechanical_basis.json"
SCHEMA = "se-knowledge-compositional-formal-d-zero-attempt-source-review-v1"
NEXT = "PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_PARAMETERIZED_OPERATION_ROLE_COHISTORY_GRID"

ACTION_PORTS = set(range(8, 16))
SHARE_PORTS = {12}
ENTITY_REFERENCE_PORTS = set(range(0, 5))
OBJECTIVE_ITEM_REFERENCE_PORTS = {6, 7, 19, 21}
ARGUMENT_PORTS = {16, 17, 18, 22, 23}
E_LEGAL_ARGUMENT_PORTS = {17, 18, 22, 23}


def canonical_sha256(value: Any) -> str:
    import hashlib
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _binomial_tail(n: int, p: float, minimum: int) -> float:
    return sum(math.comb(n, k) * p**k * (1.0 - p) ** (n - k) for k in range(minimum, n + 1))


def _source_ports(expressed: np.ndarray, trace_port: np.ndarray, ordinal: int) -> set[int]:
    mask = np.asarray(expressed[ordinal], dtype=bool) & (np.asarray(trace_port[ordinal], dtype=np.int16) >= 0)
    return set(map(int, np.asarray(trace_port[ordinal], dtype=np.int16)[mask].tolist()))


def _has(ports: set[int], family: set[int]) -> bool:
    return bool(ports & family)


def _active_argument(record: dict[str, Any] | None) -> tuple[int | None, float | None]:
    if not record:
        return None, None
    for coord, value in zip(record.get("argument_coordinates", []), record.get("argument_values", []), strict=True):
        if int(coord) >= 0:
            return int(coord), float(value)
    return None, None


def _raw_attribution() -> dict[str, Any]:
    panel_path = contract.RESULT_ROOT / "raw_panel.json"
    panel = json.loads(panel_path.read_text())
    assessment = json.loads(ASSESSMENT.read_text())
    if panel.get("status") != "FINAL_RAW_PANEL_COMPLETE_UNASSESSED":
        raise RuntimeError("v0.837 requires immutable complete formal raw")
    if assessment.get("canonical_sha256") != "929a7011e4f22b5dace88ea57073d38a0c247d13408a5b9e9d4b28569c670e78":
        raise RuntimeError("v0.836 assessment identity drift")

    result: dict[str, Any] = {}
    for task in ("E", "F"):
        candidate_positive_units: list[dict[str, Any]] = []
        counts = Counter()
        candidate_actions = Counter()
        route_rejections = Counter()
        for pointer in panel["finals"]:
            if pointer["task"] != task:
                continue
            raw_path = Path(pointer["path"])
            if contract.file_sha256(raw_path) != pointer["sha256"]:
                raise RuntimeError("formal raw file drift during source review")
            raw = json.loads(raw_path.read_text())
            training_ids = set(map(int, raw["identity_layout"]["training_entity_ids"]))
            fixed_coord = 1 + int(raw["hidden_assignment"]["F_fixed_raw_coordinate"]) if task == "F" else None
            local = Counter()
            for record in raw["training_records"]:
                candidate = record["candidate"]
                intent = record["intent"]
                observation = record["observation"]
                visible = {
                    int(entity_id)
                    for entity_id, mask in zip(observation.get("partner_entity_ids", []), observation.get("partner_mask", []), strict=True)
                    if bool(mask) and int(entity_id) != 0
                }
                visible_training = bool(visible & training_ids)
                if visible_training:
                    counts["training_target_visible_ticks"] += 1
                    local["training_target_visible_ticks"] += 1
                if candidate is not None:
                    counts["candidate_ticks"] += 1
                    local["candidate_ticks"] += 1
                    candidate_actions[int(candidate["action"])] += 1
                    coord, value = _active_argument(candidate)
                    if int(candidate.get("target_entity_id", 0)) == 0:
                        counts["candidate_target_zero_ticks"] += 1
                    if coord is None:
                        counts["candidate_argument_disabled_ticks"] += 1
                    if int(candidate["action"]) == 4:
                        counts["candidate_share_ticks"] += 1
                        local["candidate_share_ticks"] += 1
                        if visible_training:
                            counts["candidate_share_target_visible_ticks"] += 1
                if intent.get("present") and intent.get("candidate_route"):
                    counts["candidate_route_ticks"] += 1
                    local["candidate_route_ticks"] += 1
                    coord, value = _active_argument(intent)
                    if int(intent.get("target_entity_id", 0)) == 0:
                        counts["route_target_zero_ticks"] += 1
                    if coord is None:
                        counts["route_argument_disabled_ticks"] += 1
                    if int(intent["action"]) != 4:
                        route_rejections["wrong_action"] += 1
                    elif int(intent.get("target_entity_id", 0)) not in training_ids:
                        route_rejections["wrong_target"] += 1
                    elif coord is None:
                        route_rejections["no_argument"] += 1
                    elif value is None or value <= 0.0:
                        route_rejections["nonpositive_argument"] += 1
                    elif task == "E" and coord not in (1, 2, 3, 4):
                        route_rejections["wrong_argument_coordinate"] += 1
                    elif task == "F" and coord != fixed_coord:
                        route_rejections["wrong_argument_coordinate"] += 1
                    else:
                        route_rejections["would_be_attempt"] += 1
                if record["attempt"] is not None:
                    counts["training_attempt_ticks"] += 1
            if local["candidate_ticks"]:
                candidate_positive_units.append(
                    {
                        "source_ordinal": int(raw["source_ordinal"]),
                        "source_endpoint": int(raw["source_endpoint"]),
                        **dict(local),
                    }
                )
        result[task] = {
            "source_denominator": contract.SOURCE_COUNT,
            "candidate_positive_source_count": len(candidate_positive_units),
            "candidate_positive_sources": candidate_positive_units,
            "tick_counts": dict(counts),
            "candidate_action_histogram": {str(k): int(v) for k, v in sorted(candidate_actions.items())},
            "candidate_route_rejection_histogram": dict(route_rejections),
        }
    return result


def _structural_supply() -> dict[str, Any]:
    selected = np.load(contract.SOURCE_SNAPSHOT, allow_pickle=False)
    selected_expressed = selected["structural__node_expressed"]
    selected_trace = selected["structural__node_trace_port"]

    all_structural, owner_hits, meta = replay_frozen_source()
    all_expressed = all_structural["node_expressed"]
    all_trace = all_structural["node_trace_port"]

    def summary(expressed: np.ndarray, trace: np.ndarray) -> dict[str, Any]:
        n = int(expressed.shape[0])
        ports = [_source_ports(expressed, trace, i) for i in range(n)]
        node_counts = np.asarray(expressed, dtype=bool).sum(axis=1)
        return {
            "count": n,
            "expressed_node_histogram": {str(k): int(np.count_nonzero(node_counts == k)) for k in sorted(set(node_counts.tolist()))},
            "entity_reference_role_sources": sum(_has(p, ENTITY_REFERENCE_PORTS) for p in ports),
            "objective_item_reference_role_sources": sum(_has(p, OBJECTIVE_ITEM_REFERENCE_PORTS) for p in ports),
            "action_role_sources": sum(_has(p, ACTION_PORTS) for p in ports),
            "share_role_sources": sum(_has(p, SHARE_PORTS) for p in ports),
            "argument_role_sources": sum(_has(p, ARGUMENT_PORTS) for p in ports),
            "E_legal_argument_role_sources": sum(_has(p, E_LEGAL_ARGUMENT_PORTS) for p in ports),
            "action_entity_pair_sources": sum(_has(p, ACTION_PORTS) and _has(p, ENTITY_REFERENCE_PORTS) for p in ports),
            "action_argument_pair_sources": sum(_has(p, ACTION_PORTS) and _has(p, ARGUMENT_PORTS) for p in ports),
            "entity_argument_pair_sources": sum(_has(p, ENTITY_REFERENCE_PORTS) and _has(p, ARGUMENT_PORTS) for p in ports),
            "action_argument_entity_triple_sources": sum(_has(p, ACTION_PORTS) and _has(p, ARGUMENT_PORTS) and _has(p, ENTITY_REFERENCE_PORTS) for p in ports),
            "action_argument_target_reference_triple_sources": sum(_has(p, ACTION_PORTS) and _has(p, ARGUMENT_PORTS) and (_has(p, ENTITY_REFERENCE_PORTS) or _has(p, OBJECTIVE_ITEM_REFERENCE_PORTS)) for p in ports),
            "share_argument_target_reference_triple_sources": sum(_has(p, SHARE_PORTS) and _has(p, ARGUMENT_PORTS) and (_has(p, ENTITY_REFERENCE_PORTS) or _has(p, OBJECTIVE_ITEM_REFERENCE_PORTS)) for p in ports),
            "sources_with_at_least_3_expressed_nodes": int(np.count_nonzero(node_counts >= 3)),
            "sources_with_at_least_3_distinct_trace_ports": sum(len(p) >= 3 for p in ports),
        }

    all_summary = summary(all_expressed, all_trace)
    selected_summary = summary(selected_expressed, selected_trace)
    all_ports = [_source_ports(all_expressed, all_trace, i) for i in range(1024)]
    by_hits: dict[str, Any] = {}
    for hit in sorted(set(map(int, owner_hits.tolist()))):
        indices = np.flatnonzero(owner_hits == hit).tolist()
        by_hits[str(hit)] = {
            "lineages": len(indices),
            "action": sum(_has(all_ports[i], ACTION_PORTS) for i in indices),
            "entity_reference": sum(_has(all_ports[i], ENTITY_REFERENCE_PORTS) for i in indices),
            "argument": sum(_has(all_ports[i], ARGUMENT_PORTS) for i in indices),
            "triple": sum(_has(all_ports[i], ACTION_PORTS) and _has(all_ports[i], ARGUMENT_PORTS) and _has(all_ports[i], ENTITY_REFERENCE_PORTS) for i in indices),
        }
    all_summary["by_owner_hits"] = by_hits
    all_summary["v0814_structural_sha256"] = meta["structural_sha256"]
    all_summary["v0814_owner_hits_sha256"] = meta["owner_hits_sha256"]
    return {"formal_136": selected_summary, "v0814_all_1024": all_summary}


def build_review() -> dict[str, Any]:
    raw = _raw_attribution()
    structural = _structural_supply()
    basis = json.loads(V0823_BASIS.read_text())
    planning = {
        "new_generic_grid_candidate_lineages": 1024,
        "new_generic_grid_candidate_generations": 128,
        "topology_owner_probability": 0.01,
        "expected_lineages_ge2_hits_binomial": 1024 * _binomial_tail(128, 0.01, 2),
        "expected_lineages_ge3_hits_binomial": 1024 * _binomial_tail(128, 0.01, 3),
        "expected_lineages_ge4_hits_binomial": 1024 * _binomial_tail(128, 0.01, 4),
        "planning_only_not_success_gate": True,
        "must_use_new_identity_namespace_not_extend_v0814_family": True,
        "formal_D_rerun": False,
    }
    facts = {
        "formal_E_training_attempt_zero_all_sources": raw["E"]["tick_counts"].get("training_attempt_ticks", 0) == 0,
        "formal_F_training_attempt_zero_all_sources": raw["F"]["tick_counts"].get("training_attempt_ticks", 0) == 0,
        "candidate_positive_sources_have_visible_training_targets": all(x.get("training_target_visible_ticks", 0) > 0 for task in ("E", "F") for x in raw[task]["candidate_positive_sources"]),
        "all_formal_candidate_targets_zero": raw["E"]["tick_counts"]["candidate_target_zero_ticks"] == raw["E"]["tick_counts"]["candidate_ticks"] and raw["F"]["tick_counts"]["candidate_target_zero_ticks"] == raw["F"]["tick_counts"]["candidate_ticks"],
        "all_formal_candidate_arguments_disabled": raw["E"]["tick_counts"]["candidate_argument_disabled_ticks"] == raw["E"]["tick_counts"]["candidate_ticks"] and raw["F"]["tick_counts"]["candidate_argument_disabled_ticks"] == raw["F"]["tick_counts"]["candidate_ticks"],
        "formal_136_parameterized_role_triple_zero": structural["formal_136"]["action_argument_target_reference_triple_sources"] == 0,
        "v0814_all1024_parameterized_role_triple_zero": structural["v0814_all_1024"]["action_argument_target_reference_triple_sources"] == 0,
        "v0814_all1024_pairwise_role_coformation_nonzero": all(structural["v0814_all_1024"][k] > 0 for k in ("action_entity_pair_sources", "action_argument_pair_sources", "entity_argument_pair_sources")),
        "v0814_has_multi_node_capacity": structural["v0814_all_1024"]["sources_with_at_least_3_expressed_nodes"] > 0,
        "v0823_basis_never_claimed_U0_supply": "does not prove U0 donor candidate supply" in basis["claim_boundary"],
        "no_operation_ABI_negative": True,
        "no_learning_negative": True,
        "no_new_mechanism_admitted": True,
    }
    value: dict[str, Any] = {
        "schema": SCHEMA,
        "status": "ZERO_ATTEMPT_ATTRIBUTED_TO_PARAMETERIZED_OPERATION_ROLE_COHISTORY_UNDEREXPOSURE_GENERIC_GRID_PREFLIGHT_NEXT",
        "source_facts": facts,
        "formal_raw_attribution": raw,
        "structural_supply": structural,
        "v0823_mechanical_basis_canonical_sha256": basis["canonical_sha256"],
        "v0823_claim_boundary": basis["claim_boundary"],
        "planning": planning,
        "interpretation": {
            "earliest_cutoff": "generic U0 parameterized-operation role coformation before task experience",
            "not_sensor_visibility_cutoff": True,
            "not_resolver_cutoff": True,
            "not_learning_or_representation_cutoff": True,
            "not_24D_operation_ABI_cutoff": True,
            "all1024_zero_means_formal_multi_hit_stratum_not_unique_cause": True,
            "pairwise_nonzero_plus_triple_zero_is_compatible_with_sparse_combinatorial_supply": True,
            "next_question": "Can a prospectively fixed larger generic U0 accumulation window, using a new deterministic identity namespace, naturally coform Action + target-reference + argument trace roles without task screening or assistance?",
        },
        "forbidden_rescues": [
            "rerun fresh83411/83412 formal D",
            "filter/reuse only candidate-positive or role-positive formal sources",
            "extend v0.814 exact lineage family after outcome",
            "force SHARE/target/argument or inject X/Y teacher",
            "change 24D operation ABI before generic role supply exists",
            "enable NGLK/GenomeOrganization/factorized prior as result rescue",
            "add Goal/Knowledge-specific controller",
        ],
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "next_component": NEXT,
    }
    value["canonical_sha256"] = canonical_sha256(value)
    return value


def validate_review(value: dict[str, Any]) -> None:
    facts = value["source_facts"]
    if not all(facts.values()):
        raise RuntimeError(f"v0.837 source fact failed: {[k for k,v in facts.items() if not v]}")
    formal = value["structural_supply"]["formal_136"]
    all1024 = value["structural_supply"]["v0814_all_1024"]
    if formal["count"] != 136 or all1024["count"] != 1024:
        raise RuntimeError("source denominator drift")
    if all1024["action_argument_target_reference_triple_sources"] != 0:
        raise RuntimeError("v0.837 classification assumes frozen all1024 triple-zero result")
    if value["simulation_runs"] or value["simulation_step_calls"] or value["fresh_scientific_runs"]:
        raise RuntimeError("v0.837 must be zero-run source review")


def main() -> None:
    value = build_review()
    validate_review(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": value["status"],
        "facts": f"{sum(value['source_facts'].values())}/{len(value['source_facts'])}",
        "formal_136": value["structural_supply"]["formal_136"],
        "all1024_triple": value["structural_supply"]["v0814_all_1024"]["action_argument_target_reference_triple_sources"],
        "next": value["next_component"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
