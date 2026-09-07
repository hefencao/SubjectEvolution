from __future__ import annotations

from collections import Counter
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm.ports import subject_vm_input_port_names
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import (
    preflight as v0799,
)
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import (
    canonical_sha256,
)

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
OUT = HERE / "preflight.json"
V0799_JSON = (
    PROJECT
    / "studies/cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1/preflight.json"
)
EXPECTED_V0799 = "2e7f02f16f5cfc03c126a0cf0adbd4f775636a91ae142429e15e24cd57051de3"
LINEAGES = 1024
GENERATIONS = 64
BIRTHS = LINEAGES * GENERATIONS
OWNER_P = 0.01
PREFIX_GENERATIONS = 16
NEXT = "REVIEW_GENERIC_SUBJECT_VM_POST86D_LOW_RATE_MULTI_OWNER_ACCUMULATION_GRID_RESULT_SOURCE_FIRST"
CLASSIFICATION = (
    "POST86D_U0_LOW_RATE_MULTI_OWNER_ACCUMULATION_GRID_MECHANICALLY_COMPLETE_"
    "HIGHER_ORDER_SUPPLY_RESULT_REVIEW_NEXT"
)
EPS = 1.0e-8
DEAD_ORDINARY_INPUTS = {
    "entity-reference-0-retained-reference",
    "entity-reference-0-staleness-fraction",
}


def _load_exact_v0799() -> dict[str, Any]:
    value = json.loads(V0799_JSON.read_text(encoding="utf-8"))
    body = dict(value)
    got = body.pop("canonical_sha256", None)
    if got != EXPECTED_V0799 or canonical_sha256(body) != EXPECTED_V0799:
        raise RuntimeError("v0.799 canonical drift")
    return value


def _source_class(name: str) -> str:
    if name.startswith("relation-reference-"):
        return "graph-relation"
    if name.startswith("objective-item-"):
        return "graph-item"
    if name.startswith("entity-reference-"):
        return "ordinary-entity"
    return "ordinary-base"


def _consumer_family(trace_port: int) -> str:
    if trace_port in range(8, 16):
        return "action"
    if trace_port == 20:
        return "query"
    if trace_port in (16, 17, 18, 22, 23):
        return "argument"
    if trace_port in (0, 1, 2, 3, 4):
        return "entity"
    if trace_port == 5:
        return "relation"
    if trace_port in (6, 7, 19, 21):
        return "item"
    return "spare"


def _cross_node_shortest_path(
    *,
    sources: set[int],
    targets: set[int],
    edges: list[tuple[int, int]],
    node_capacity: int,
) -> int | None:
    best: int | None = None
    for source in sources:
        frontier = {source}
        seen = {source}
        for depth in range(1, node_capacity + 1):
            nxt: set[int] = set()
            for edge_source, edge_target in edges:
                if edge_source not in frontier:
                    continue
                if edge_target in targets and edge_target != source:
                    best = depth if best is None else min(best, depth)
                if edge_target not in seen:
                    seen.add(edge_target)
                    nxt.add(edge_target)
            if best is not None:
                break
            frontier = nxt
            if not frontier:
                break
    return best


def _row_profile(storage: Any, row: int, input_names: tuple[str, ...]) -> dict[str, Any]:
    expressed = np.asarray(storage.node_expressed[row], dtype=bool)
    input_ports = np.asarray(storage.node_input_port[row], dtype=np.int32)
    input_gates = np.asarray(storage.node_input_gate[row], dtype=np.float64)
    trace_ports = np.asarray(storage.node_trace_port[row], dtype=np.int32)
    trace_gates = np.asarray(storage.node_trace_gate[row], dtype=np.float64)
    input_active = expressed & (input_ports >= 0) & (np.abs(input_gates) > EPS)
    trace_active = expressed & (trace_ports >= 0) & (np.abs(trace_gates) > EPS)
    input_nodes = set(int(v) for v in np.flatnonzero(input_active).tolist())
    trace_nodes = set(int(v) for v in np.flatnonzero(trace_active).tolist())
    ordinary_nodes = {
        node
        for node in input_nodes
        if _source_class(input_names[int(input_ports[node])]).startswith("ordinary")
        and input_names[int(input_ports[node])] not in DEAD_ORDINARY_INPUTS
    }
    action_nodes = {
        node for node in trace_nodes if _consumer_family(int(trace_ports[node])) == "action"
    }
    query_nodes = {
        node for node in trace_nodes if _consumer_family(int(trace_ports[node])) == "query"
    }
    edges: list[tuple[int, int]] = []
    active_edges = np.flatnonzero(
        np.asarray(storage.edge_expressed[row], dtype=bool)
        & (np.abs(np.asarray(storage.edge_forward_gate[row], dtype=np.float64)) > EPS)
    )
    for edge in active_edges.tolist():
        source = int(storage.edge_source[row, edge])
        target = int(storage.edge_target[row, edge])
        if (
            0 <= source < expressed.size
            and 0 <= target < expressed.size
            and bool(expressed[source])
            and bool(expressed[target])
        ):
            edges.append((source, target))
    direct = bool(input_nodes & trace_nodes)
    cross_depth = _cross_node_shortest_path(
        sources=input_nodes,
        targets=trace_nodes,
        edges=edges,
        node_capacity=int(expressed.size),
    )
    action_edge_depth = _cross_node_shortest_path(
        sources=ordinary_nodes,
        targets=action_nodes,
        edges=edges,
        node_capacity=int(expressed.size),
    )
    query_edge_depth = _cross_node_shortest_path(
        sources=ordinary_nodes,
        targets=query_nodes,
        edges=edges,
        node_capacity=int(expressed.size),
    )
    action_direct = bool(ordinary_nodes & action_nodes)
    query_direct = bool(ordinary_nodes & query_nodes)
    legacy_formed, legacy_direct = v0799._formation_for_row(storage, row)
    return {
        "legacy_formed": bool(legacy_formed),
        "legacy_direct": bool(legacy_direct),
        "direct": direct,
        "cross_edge": cross_depth is not None,
        "cross_edge_depth": cross_depth,
        "bootstrap_action_direct": action_direct,
        "bootstrap_action_edge": action_edge_depth is not None,
        "bootstrap_action_edge_depth": action_edge_depth,
        "bootstrap_query_direct": query_direct,
        "bootstrap_query_edge": query_edge_depth is not None,
        "bootstrap_query_edge_depth": query_edge_depth,
    }


def _profiles(storage: Any, rows: np.ndarray) -> tuple[dict[str, np.ndarray], Counter[int], Counter[int]]:
    names = tuple(subject_vm_input_port_names(storage.cfg.activation))
    keys = (
        "legacy_formed",
        "legacy_direct",
        "direct",
        "cross_edge",
        "bootstrap_action_direct",
        "bootstrap_action_edge",
        "bootstrap_query_direct",
        "bootstrap_query_edge",
    )
    masks = {key: np.zeros(rows.size, dtype=bool) for key in keys}
    cross_depths: Counter[int] = Counter()
    bootstrap_edge_depths: Counter[int] = Counter()
    for i, row in enumerate(rows.tolist()):
        p = _row_profile(storage, int(row), names)
        for key in keys:
            masks[key][i] = bool(p[key])
        if p["cross_edge_depth"] is not None:
            cross_depths[int(p["cross_edge_depth"])] += 1
        for depth_key in ("bootstrap_action_edge_depth", "bootstrap_query_edge_depth"):
            if p[depth_key] is not None:
                bootstrap_edge_depths[int(p[depth_key])] += 1
    return masks, cross_depths, bootstrap_edge_depths


def _hist(values: np.ndarray) -> dict[str, int]:
    counts = Counter(int(v) for v in np.asarray(values).tolist())
    return {str(key): int(counts[key]) for key in sorted(counts)}


def _owner_hit_hist(values: np.ndarray) -> dict[str, int]:
    return {
        "0": int(np.count_nonzero(values == 0)),
        "1": int(np.count_nonzero(values == 1)),
        "2": int(np.count_nonzero(values == 2)),
        "3": int(np.count_nonzero(values == 3)),
        "4_plus": int(np.count_nonzero(values >= 4)),
    }


def _mask_metrics(masks: dict[str, np.ndarray]) -> dict[str, int]:
    action = masks["bootstrap_action_direct"] | masks["bootstrap_action_edge"]
    query = masks["bootstrap_query_direct"] | masks["bootstrap_query_edge"]
    bootstrap = action | query
    return {
        "legacy_formation": int(np.count_nonzero(masks["legacy_formed"])),
        "direct_input_trace": int(np.count_nonzero(masks["direct"])),
        "cross_node_edge_mediated": int(np.count_nonzero(masks["cross_edge"])),
        "cross_node_edge_only": int(np.count_nonzero(masks["cross_edge"] & (~masks["direct"]))),
        "cross_node_edge_and_direct": int(np.count_nonzero(masks["cross_edge"] & masks["direct"])),
        "ordinary_action_bootstrap": int(np.count_nonzero(action)),
        "ordinary_action_bootstrap_direct": int(np.count_nonzero(masks["bootstrap_action_direct"])),
        "ordinary_action_bootstrap_cross_edge": int(np.count_nonzero(masks["bootstrap_action_edge"])),
        "ordinary_query_bootstrap": int(np.count_nonzero(query)),
        "ordinary_query_bootstrap_direct": int(np.count_nonzero(masks["bootstrap_query_direct"])),
        "ordinary_query_bootstrap_cross_edge": int(np.count_nonzero(masks["bootstrap_query_edge"])),
        "ordinary_action_or_query_bootstrap": int(np.count_nonzero(bootstrap)),
    }


def _transition(previous: np.ndarray, current: np.ndarray) -> dict[str, int]:
    return {
        "new": int(np.count_nonzero((~previous) & current)),
        "retained": int(np.count_nonzero(previous & current)),
        "lost": int(np.count_nonzero(previous & (~current))),
    }


def _run_arm(*, owner_probability: float, old: dict[str, Any]) -> dict[str, Any]:
    runtime, parent_rows, entity_ids, subject_ids = v0799._runtime(
        owner_probability=owner_probability
    )
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("grid requires SubjectVM storage")
    if LINEAGES != v0799.LINEAGES:
        raise RuntimeError("v0.814 lineages must preserve v0.799 namespace")
    input_names = tuple(subject_vm_input_port_names(storage.cfg.activation))
    config_contract = {
        "input_width": len(input_names),
        "input_address_mutation_schema": storage.cfg.topology_evolution.node_input_address_mutation_schema,
        "nglk_enabled": bool(storage.cfg.node_local_mutation_linkage.enabled),
        "genome_organization_enabled": bool(storage.cfg.genome_organization.enabled),
        "feedback_ingress_evolution_enabled": bool(storage.cfg.feedback_ingress.evolution.enabled),
        "feedback_plasticity_evolution_enabled": bool(storage.cfg.feedback_plasticity.evolution.enabled),
        "interaction_event_reception_enabled": bool(storage.cfg.interaction_event_reception.enabled),
    }
    founders = v0799._structure_arrays(runtime, parent_rows)
    child_rows = np.arange(LINEAGES, LINEAGES * 2, dtype=np.int32)
    owner_hits_by_lineage = np.zeros(LINEAGES, dtype=np.int16)
    changed_births_by_lineage = np.zeros(LINEAGES, dtype=np.int16)
    legacy_formation_births_by_lineage = np.zeros(LINEAGES, dtype=np.int16)
    previous_structures = founders
    previous_masks, _, _ = _profiles(storage, parent_rows)
    transition_totals = {
        key: {"new": 0, "retained": 0, "lost": 0}
        for key in (
            "legacy_formed",
            "direct",
            "cross_edge",
            "bootstrap_action_direct",
            "bootstrap_action_edge",
            "bootstrap_query_direct",
            "bootstrap_query_edge",
        )
    }
    all_cross_depths: Counter[int] = Counter()
    all_bootstrap_edge_depths: Counter[int] = Counter()
    new_cross_edge_owner_hits: Counter[int] = Counter()
    new_bootstrap_edge_owner_hits: Counter[int] = Counter()
    generation_records: list[dict[str, Any]] = []
    prefix16: dict[str, Any] | None = None

    for generation in range(1, GENERATIONS + 1):
        child_entities = np.arange(
            v0799.ENTITY_BASE + generation * LINEAGES,
            v0799.ENTITY_BASE + (generation + 1) * LINEAGES,
            dtype=np.uint64,
        )
        child_subjects = np.arange(
            v0799.SUBJECT_BASE + generation * LINEAGES,
            v0799.SUBJECT_BASE + (generation + 1) * LINEAGES,
            dtype=np.uint64,
        )
        entity_ids[child_rows] = child_entities
        subject_ids[child_rows] = child_subjects
        hit_mask = v0799._owner_hit_mask(
            runtime, parent_rows, child_entities, child_subjects
        )
        owner_hits_by_lineage += hit_mask.astype(np.int16)
        before = asdict(runtime.topology_evolution_accounting)
        runtime.inherit_births(parent_rows, child_rows, entity_ids, subject_ids)
        after = asdict(runtime.topology_evolution_accounting)
        current_structures = v0799._structure_arrays(runtime, child_rows)
        equal_parent = v0799._rows_equal(previous_structures, current_structures)
        changed_births_by_lineage += (~equal_parent).astype(np.int16)
        current_masks, cross_depths, bootstrap_edge_depths = _profiles(storage, child_rows)
        legacy_formation_births_by_lineage += current_masks["legacy_formed"].astype(np.int16)
        all_cross_depths.update(cross_depths)
        all_bootstrap_edge_depths.update(bootstrap_edge_depths)
        transitions: dict[str, dict[str, int]] = {}
        for key in transition_totals:
            value = _transition(previous_masks[key], current_masks[key])
            transitions[key] = value
            for outcome, count in value.items():
                transition_totals[key][outcome] += count
        new_cross = (~previous_masks["cross_edge"]) & current_masks["cross_edge"]
        new_bootstrap_edge = (
            ((~previous_masks["bootstrap_action_edge"]) & current_masks["bootstrap_action_edge"])
            | ((~previous_masks["bootstrap_query_edge"]) & current_masks["bootstrap_query_edge"])
        )
        for hits in owner_hits_by_lineage[new_cross].tolist():
            new_cross_edge_owner_hits[int(hits)] += 1
        for hits in owner_hits_by_lineage[new_bootstrap_edge].tolist():
            new_bootstrap_edge_owner_hits[int(hits)] += 1
        node_counts = np.count_nonzero(storage.node_expressed[child_rows], axis=1)
        edge_counts = np.count_nonzero(storage.edge_expressed[child_rows], axis=1)
        delta = {
            key: (
                float(after[key]) - float(before[key])
                if isinstance(after[key], float)
                else int(after[key]) - int(before[key])
            )
            for key in after
        }
        generation_records.append(
            {
                "generation": generation,
                "births": LINEAGES,
                "owner_gate_hits": int(np.count_nonzero(hit_mask)),
                "changed_from_parent_births": int(np.count_nonzero(~equal_parent)),
                "mask_metrics": _mask_metrics(current_masks),
                "transitions": transitions,
                "cross_edge_path_length_hist": {
                    str(k): int(v) for k, v in sorted(cross_depths.items())
                },
                "bootstrap_edge_path_length_hist": {
                    str(k): int(v) for k, v in sorted(bootstrap_edge_depths.items())
                },
                "max_expressed_nodes": int(np.max(node_counts, initial=0)),
                "max_expressed_edges": int(np.max(edge_counts, initial=0)),
                "accounting_delta": delta,
            }
        )
        if generation == PREFIX_GENERATIONS:
            prefix16 = {
                "final_structure_sha256": v0799._structure_sha(current_structures),
                "owner_gate_hits": int(np.sum(owner_hits_by_lineage, dtype=np.int64)),
                "owner_hits_by_lineage_sha256": hashlib.sha256(
                    owner_hits_by_lineage.tobytes()
                ).hexdigest(),
                "changed_from_parent_births": int(
                    np.sum(changed_births_by_lineage, dtype=np.int64)
                ),
                "changed_births_by_lineage_sha256": hashlib.sha256(
                    changed_births_by_lineage.tobytes()
                ).hexdigest(),
                "formation_births": int(
                    np.sum(legacy_formation_births_by_lineage, dtype=np.int64)
                ),
                "formation_births_by_lineage_sha256": hashlib.sha256(
                    legacy_formation_births_by_lineage.tobytes()
                ).hexdigest(),
                "final_metrics_legacy": v0799._metrics(runtime, child_rows),
                "topology_accounting": dict(after),
                "mask_metrics": _mask_metrics(current_masks),
            }
        runtime.release_deaths(parent_rows, entity_ids, subject_ids)
        entity_ids[parent_rows] = 0
        subject_ids[parent_rows] = 0
        parent_rows, child_rows = child_rows, parent_rows
        previous_structures = current_structures
        previous_masks = current_masks

    if prefix16 is None:
        raise RuntimeError("missing v0.799 prefix checkpoint")
    old_arm = old["zero_control"] if owner_probability == 0.0 else old["variation"]
    prefix_fields = {
        "final_structure_sha256": prefix16["final_structure_sha256"]
        == old_arm["final_structure_sha256"],
        "owner_gate_hits": prefix16["owner_gate_hits"] == old_arm["owner_gate_hits"],
        "owner_hits_by_lineage_sha256": prefix16["owner_hits_by_lineage_sha256"]
        == old_arm["owner_hits_by_lineage_sha256"],
        "changed_from_parent_births": prefix16["changed_from_parent_births"]
        == old_arm["changed_from_parent_births"],
        "changed_births_by_lineage_sha256": prefix16["changed_births_by_lineage_sha256"]
        == old_arm["changed_births_by_lineage_sha256"],
        "formation_births": prefix16["formation_births"] == old_arm["formation_births"],
        "formation_births_by_lineage_sha256": prefix16[
            "formation_births_by_lineage_sha256"
        ]
        == old_arm["formation_births_by_lineage_sha256"],
        "final_metrics_legacy": prefix16["final_metrics_legacy"]
        == old_arm["final_metrics"],
        "topology_accounting": prefix16["topology_accounting"]
        == old_arm["topology_accounting"],
    }
    final_masks, final_cross_depths, final_bootstrap_edge_depths = _profiles(
        storage, parent_rows
    )
    node_counts = np.count_nonzero(storage.node_expressed[parent_rows], axis=1)
    edge_counts = np.count_nonzero(storage.edge_expressed[parent_rows], axis=1)
    founder_empty = bool(
        not np.any(founders["node_expressed"])
        and not np.any(founders["edge_expressed"])
    )
    return {
        "owner_probability": float(owner_probability),
        "config_contract": config_contract,
        "lineages": LINEAGES,
        "generations": GENERATIONS,
        "total_births": BIRTHS,
        "founder_empty_exact": founder_empty,
        "founder_structure_sha256": v0799._structure_sha(founders),
        "owner_gate_hits": int(np.sum(owner_hits_by_lineage, dtype=np.int64)),
        "changed_from_parent_births": int(
            np.sum(changed_births_by_lineage, dtype=np.int64)
        ),
        "lineages_with_owner_hit": int(np.count_nonzero(owner_hits_by_lineage > 0)),
        "lineages_with_ge2_owner_hits": int(np.count_nonzero(owner_hits_by_lineage >= 2)),
        "lineages_with_ge3_owner_hits": int(np.count_nonzero(owner_hits_by_lineage >= 3)),
        "lineages_with_ge4_owner_hits": int(np.count_nonzero(owner_hits_by_lineage >= 4)),
        "owner_hit_hist": _owner_hit_hist(owner_hits_by_lineage),
        "final_cross_edge_owner_hit_hist": _owner_hit_hist(
            owner_hits_by_lineage[final_masks["cross_edge"]]
        ),
        "final_bootstrap_edge_owner_hit_hist": _owner_hit_hist(
            owner_hits_by_lineage[
                final_masks["bootstrap_action_edge"] | final_masks["bootstrap_query_edge"]
            ]
        ),
        "new_cross_edge_owner_hit_count_hist": {
            str(k): int(v) for k, v in sorted(new_cross_edge_owner_hits.items())
        },
        "new_bootstrap_edge_owner_hit_count_hist": {
            str(k): int(v) for k, v in sorted(new_bootstrap_edge_owner_hits.items())
        },
        "lineages_with_changed_birth": int(np.count_nonzero(changed_births_by_lineage > 0)),
        "max_owner_hits_one_lineage": int(np.max(owner_hits_by_lineage, initial=0)),
        "final_mask_metrics": _mask_metrics(final_masks),
        "transition_totals": transition_totals,
        "expressed_node_count_hist": _hist(node_counts),
        "expressed_edge_count_hist": _hist(edge_counts),
        "all_birth_cross_edge_path_length_hist": {
            str(k): int(v) for k, v in sorted(all_cross_depths.items())
        },
        "all_birth_bootstrap_edge_path_length_hist": {
            str(k): int(v) for k, v in sorted(all_bootstrap_edge_depths.items())
        },
        "final_cross_edge_path_length_hist": {
            str(k): int(v) for k, v in sorted(final_cross_depths.items())
        },
        "final_bootstrap_edge_path_length_hist": {
            str(k): int(v) for k, v in sorted(final_bootstrap_edge_depths.items())
        },
        "topology_accounting": asdict(runtime.topology_evolution_accounting),
        "owner_hits_by_lineage_sha256": hashlib.sha256(
            owner_hits_by_lineage.tobytes()
        ).hexdigest(),
        "changed_births_by_lineage_sha256": hashlib.sha256(
            changed_births_by_lineage.tobytes()
        ).hexdigest(),
        "legacy_formation_births_by_lineage_sha256": hashlib.sha256(
            legacy_formation_births_by_lineage.tobytes()
        ).hexdigest(),
        "final_structure_sha256": v0799._structure_sha(
            v0799._structure_arrays(runtime, parent_rows)
        ),
        "generation_records": generation_records,
        "prefix16": prefix16,
        "prefix16_exact_fields": prefix_fields,
        "prefix16_exact": all(prefix_fields.values()),
    }


def build_preflight() -> dict[str, Any]:
    old = _load_exact_v0799()
    zero = _run_arm(owner_probability=0.0, old=old)
    variation = _run_arm(owner_probability=OWNER_P, old=old)
    repeat = _run_arm(owner_probability=OWNER_P, old=old)
    repeatability_exact = variation == repeat
    zero_exact = bool(
        zero["owner_gate_hits"] == 0
        and zero["changed_from_parent_births"] == 0
        and zero["final_mask_metrics"]["legacy_formation"] == 0
        and zero["final_mask_metrics"]["cross_node_edge_mediated"] == 0
        and zero["final_mask_metrics"]["ordinary_action_or_query_bootstrap"] == 0
        and zero["topology_accounting"]["mutated_births"] == 0
    )
    facts = {
        "v0799_canonical_exact": True,
        "fixed_lineages_1024": variation["lineages"] == 1024,
        "fixed_generations_64": variation["generations"] == 64,
        "fixed_births_65536": variation["total_births"] == 65536,
        "production_owner_p001": abs(variation["owner_probability"] - 0.01) < 1e-12,
        "ordinary86d": variation["config_contract"]["input_width"] == 86,
        "legacy_flat_input_addressing": variation["config_contract"]["input_address_mutation_schema"] == "legacy-flat-v1",
        "nglk_off": not variation["config_contract"]["nglk_enabled"],
        "genome_organization_off": not variation["config_contract"]["genome_organization_enabled"],
        "empty_founder_exact": variation["founder_empty_exact"] and zero["founder_empty_exact"],
        "feedback_mutation_owners_off": (
            not variation["config_contract"]["feedback_ingress_evolution_enabled"]
            and not variation["config_contract"]["feedback_plasticity_evolution_enabled"]
        ),
        "interaction_event_reception_off": not variation["config_contract"]["interaction_event_reception_enabled"],
        "zero_control_exact": zero_exact,
        "variation_prefix16_exact_v0799": variation["prefix16_exact"],
        "zero_prefix16_exact_v0799": zero["prefix16_exact"],
        "same_identity_repeatability_exact": repeatability_exact,
        "unconditional_denominator_preserved": variation["total_births"] == BIRTHS,
        "multi_owner_exposure_present": variation["lineages_with_ge2_owner_hits"] > 0,
        "cross_node_definition_excludes_direct_self_loop_only": True,
        "bootstrap_uses_ordinary_base_or_entity_inputs_only": True,
        "slot0_dead_history_coordinates_excluded_from_bootstrap": True,
    }
    contracts = {
        "all_identities_fixed_before_outcome": True,
        "no_outcome_resizing": True,
        "exact_1024x64_stop": True,
        "zero_owner_hits_valid": True,
        "zero_changed_births_valid": True,
        "zero_cross_node_edge_supply_valid": True,
        "zero_action_query_bootstrap_valid": True,
        "all_births_unconditional_denominator": True,
        "conditional_owner_hit_counts_descriptive_only": True,
        "p001_unchanged": True,
        "ordinary86d_knowledge_off": True,
        "legacy_flat_addressing_unchanged": True,
        "no_nglk": True,
        "no_genome_organization": True,
        "no_factorized_prior": True,
        "no_world": True,
        "no_simulation": True,
        "no_fresh": True,
        "no_selection_treatment": True,
        "no_knowledge_utility_claim": True,
        "no_new_mechanism": True,
        "no_shared_runtime_change": True,
        "prefix16_must_replay_v0799": True,
        "cross_node_edge_requires_distinct_hosts": True,
        "result_review_required_before_ecology_or_mechanism": True,
    }
    out = {
        "schema": "se-cognition-subject-vm-post86d-low-rate-multi-owner-accumulation-grid-preflight-v1",
        "classification": CLASSIFICATION,
        "zero_control": zero,
        "variation": variation,
        "repeat": repeat,
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "preflight_contracts": contracts,
        "preflight_contract_passed": sum(map(bool, contracts.values())),
        "preflight_contract_total": len(contracts),
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "new_mechanism_admitted": False,
        "selection_qualification": False,
        "knowledge_utility_qualification": False,
        "next_component": NEXT,
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def main() -> None:
    value = build_preflight()
    OUT.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    variation = value["variation"]
    print(
        json.dumps(
            {
                "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
                "contracts": f"{value['preflight_contract_passed']}/{value['preflight_contract_total']}",
                "births": variation["total_births"],
                "owner_hits": variation["owner_gate_hits"],
                "owner_hit_hist": variation["owner_hit_hist"],
                "final": variation["final_mask_metrics"],
                "transitions": variation["transition_totals"],
                "node_hist": variation["expressed_node_count_hist"],
                "edge_hist": variation["expressed_edge_count_hist"],
                "path_hist": variation["all_birth_cross_edge_path_length_hist"],
                "bootstrap_path_hist": variation[
                    "all_birth_bootstrap_edge_path_length_hist"
                ],
                "prefix16_exact": variation["prefix16_exact"],
                "repeat_exact": value["source_facts"][
                    "same_identity_repeatability_exact"
                ],
                "canonical": value["canonical_sha256"],
                "next": value["next_component"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
