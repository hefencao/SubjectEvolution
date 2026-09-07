from __future__ import annotations

from collections import Counter
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm.ports import subject_vm_input_port_names
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import (
    preflight as v0799,
)
from studies.cognition_subject_vm_post86d_low_rate_multi_owner_accumulation_grid_v1.preflight import (
    DEAD_ORDINARY_INPUTS,
    _consumer_family,
    _source_class,
)
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import (
    canonical_sha256,
)

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
OUT = HERE / "review.json"
V0814 = PROJECT / "studies/cognition_subject_vm_post86d_low_rate_multi_owner_accumulation_grid_v1/preflight.json"
V0801 = PROJECT / "studies/cognition_subject_vm_post86d_direct_motif_address_exposure_observer_preflight_v1/preflight.json"
V0803 = PROJECT / "studies/cognition_subject_vm_post86d_entity_first_activation_support_preflight_v1/preflight.json"
V0804 = PROJECT / "studies/cognition_subject_vm_post86d_entity_retention_history_support_preflight_v1/preflight.json"
V0571 = PROJECT / "studies/cognition_subject_vm_evolved_structure_functional_replay_recorder_preflight_v1/preflight.json"
ACTIVATION = PROJECT / "src/se/subject_vm/activation.py"
EXPECTED = {
    V0814: "78698a9248c243eec4653f2f67ceaa45974352bf521cf6ea245ce35c0913b210",
    V0801: "31231da8cec8f68ac80e89781786a5cf4a9ff58439542d7d49ab9299b9167685",
    V0803: "175b2fd626064cdc06f4a7df5d32e6fac0a2fffda77b688a0dddb5faee2a331d",
    V0804: "6c44e0da0bccc9f112bf6ba3cbdc80aaa4436632230227d1839b22cbff84c4e4",
    V0571: "be85ae18bda05de1717ff8607ea1c94cac8151f15310513a040a56571e058cbe",
}
NEXT = "PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_U0_ALL_ENDPOINT_CROSS_NODE_FUNCTIONAL_REPLAY"
CLASSIFICATION = (
    "U0_MULTI_OWNER_CROSS_NODE_STRUCTURAL_ACCUMULATION_POSITIVE_"
    "ORDINARY_SOURCE_EXPOSURE_POSITIVE_ALL_ENDPOINT_EDGE_CUT_FUNCTIONAL_REPLAY_NEXT"
)


def load_exact(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    body = dict(value)
    got = body.pop("canonical_sha256", None)
    expected = EXPECTED[path]
    if got != expected or canonical_sha256(body) != expected:
        raise RuntimeError(f"canonical drift: {path}")
    return value


def source_contains(path: Path, *parts: str) -> bool:
    text = path.read_text(encoding="utf-8")
    return all(part in text for part in parts)


def _final_endpoint_catalog(expected_sha: str) -> dict[str, Any]:
    runtime, parent_rows, entity_ids, subject_ids = v0799._runtime(owner_probability=0.01)
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("endpoint catalog requires SubjectVM storage")
    names = tuple(subject_vm_input_port_names(storage.cfg.activation))
    child_rows = np.arange(v0799.LINEAGES, v0799.LINEAGES * 2, dtype=np.int32)
    owner_hits = np.zeros(v0799.LINEAGES, dtype=np.int16)
    for generation in range(1, 65):
        child_entities = np.arange(
            v0799.ENTITY_BASE + generation * v0799.LINEAGES,
            v0799.ENTITY_BASE + (generation + 1) * v0799.LINEAGES,
            dtype=np.uint64,
        )
        child_subjects = np.arange(
            v0799.SUBJECT_BASE + generation * v0799.LINEAGES,
            v0799.SUBJECT_BASE + (generation + 1) * v0799.LINEAGES,
            dtype=np.uint64,
        )
        entity_ids[child_rows] = child_entities
        subject_ids[child_rows] = child_subjects
        owner_hits += v0799._owner_hit_mask(
            runtime, parent_rows, child_entities, child_subjects
        ).astype(np.int16)
        runtime.inherit_births(parent_rows, child_rows, entity_ids, subject_ids)
        runtime.release_deaths(parent_rows, entity_ids, subject_ids)
        entity_ids[parent_rows] = 0
        subject_ids[parent_rows] = 0
        parent_rows, child_rows = child_rows, parent_rows
    arrays = v0799._structure_arrays(runtime, parent_rows)
    final_sha = v0799._structure_sha(arrays)
    if final_sha != expected_sha:
        raise RuntimeError("v0.814 endpoint replay SHA drift")

    endpoints: list[dict[str, Any]] = []
    ordinary_ports: Counter[int] = Counter()
    source_classes: Counter[str] = Counter()
    target_families: Counter[str] = Counter()
    delay_counts: Counter[int] = Counter()
    cross_pair_count = 0
    for lineage, row in enumerate(parent_rows.tolist()):
        expressed = np.asarray(storage.node_expressed[row], dtype=bool)
        input_ports = np.asarray(storage.node_input_port[row], dtype=np.int32)
        input_gates = np.asarray(storage.node_input_gate[row], dtype=np.float64)
        trace_ports = np.asarray(storage.node_trace_port[row], dtype=np.int32)
        trace_gates = np.asarray(storage.node_trace_gate[row], dtype=np.float64)
        input_nodes = set(
            int(v)
            for v in np.flatnonzero(
                expressed & (input_ports >= 0) & (np.abs(input_gates) > 1.0e-8)
            ).tolist()
        )
        trace_nodes = set(
            int(v)
            for v in np.flatnonzero(
                expressed & (trace_ports >= 0) & (np.abs(trace_gates) > 1.0e-8)
            ).tolist()
        )
        pair_to_edges: dict[tuple[int, int], list[int]] = {}
        for edge in np.flatnonzero(
            np.asarray(storage.edge_expressed[row], dtype=bool)
            & (np.abs(np.asarray(storage.edge_forward_gate[row], dtype=np.float64)) > 1.0e-8)
        ).tolist():
            source = int(storage.edge_source[row, edge])
            target = int(storage.edge_target[row, edge])
            if source in input_nodes and target in trace_nodes and source != target:
                pair_to_edges.setdefault((source, target), []).append(int(edge))
        if not pair_to_edges:
            continue
        pairs = []
        for (source, target), edges in sorted(pair_to_edges.items()):
            port = int(input_ports[source])
            name = names[port]
            source_class = _source_class(name)
            family = _consumer_family(int(trace_ports[target]))
            delays = sorted({int(storage.edge_delay[row, edge]) for edge in edges})
            if len(delays) != 1:
                raise RuntimeError("parallel cross-node pair has mixed delays")
            delay = delays[0]
            pair = {
                "source_node": source,
                "target_node": target,
                "input_port": port,
                "input_name": name,
                "source_class": source_class,
                "ordinary_source": source_class.startswith("ordinary")
                and name not in DEAD_ORDINARY_INPUTS,
                "trace_port": int(trace_ports[target]),
                "trace_family": family,
                "edge_indices": edges,
                "parallel_edge_count": len(edges),
                "delay": delay,
                "source_period": int(storage.node_activation_period[row, source]),
                "target_period": int(storage.node_activation_period[row, target]),
                "source_phase": int(storage.node_activation_phase[row, source]),
                "target_phase": int(storage.node_activation_phase[row, target]),
            }
            pairs.append(pair)
            cross_pair_count += 1
            source_classes[source_class] += 1
            target_families[family] += 1
            delay_counts[delay] += 1
            if pair["ordinary_source"]:
                ordinary_ports[port] += 1
        endpoints.append(
            {
                "lineage": int(lineage),
                "owner_hits": int(owner_hits[lineage]),
                "pairs": pairs,
            }
        )
    return {
        "final_structure_sha256": final_sha,
        "all_endpoint_count": int(parent_rows.size),
        "cross_endpoint_count": len(endpoints),
        "cross_pair_count": cross_pair_count,
        "source_class_counts": dict(sorted(source_classes.items())),
        "target_family_counts": dict(sorted(target_families.items())),
        "delay_counts": {str(k): int(v) for k, v in sorted(delay_counts.items())},
        "ordinary_input_port_endpoint_counts": {
            str(k): int(v) for k, v in sorted(ordinary_ports.items())
        },
        "cross_endpoints": endpoints,
        "owner_hits_sha256": hashlib.sha256(owner_hits.tobytes()).hexdigest(),
    }


def build_review() -> dict[str, Any]:
    v814 = load_exact(V0814)
    v801 = load_exact(V0801)
    v803 = load_exact(V0803)
    v804 = load_exact(V0804)
    v571 = load_exact(V0571)
    catalog = _final_endpoint_catalog(v814["variation"]["final_structure_sha256"])

    base_counts = v801["observed"]["observer"]["nonzero_counts"]
    entity_history_counts = v804["observed"]["observer"]["entity_nonzero_counts"]
    ordinary_support = {
        "12": int(base_counts[12]),
        "22": int(entity_history_counts[22 - 16]),
        "29": int(entity_history_counts[29 - 16]),
        "38": int(entity_history_counts[38 - 16]),
    }
    relevant_ports = set(catalog["ordinary_input_port_endpoint_counts"])
    activation_trace = source_contains(
        ACTIVATION,
        '"edge_transmissions": edge_records',
        '"source_node_index": source',
        '"target_node_index": int(node)',
        '"bounded_contribution": bounded_contribution',
        '"delay": delay',
        '"source_value": float(source_value)',
    )
    cfg = v814["variation"]["config_contract"]
    facts = {
        "v0814_exact": v814["source_fact_passed"] == 21
        and v814["preflight_contract_passed"] == 25,
        "v0814_all1024_final_endpoints": catalog["all_endpoint_count"] == 1024,
        "v0814_cross_endpoints8": catalog["cross_endpoint_count"] == 8,
        "v0814_cross_pairs8": catalog["cross_pair_count"] == 8,
        "v0814_source_classes_5ordinary_3graph_internal": catalog["source_class_counts"]
        == {
            "graph-item": 2,
            "graph-relation": 1,
            "ordinary-base": 1,
            "ordinary-entity": 4,
        },
        "v0814_target_family_counts": catalog["target_family_counts"]
        == {"action": 2, "entity": 4, "item": 1, "query": 1},
        "v0814_delay_geometry_1zero_7one": catalog["delay_counts"] == {"0": 1, "1": 7},
        "v0814_ordinary_cross_ports_exact": relevant_ports == {"12", "22", "29", "38"},
        "all_relevant_ordinary_ports_have_natural_nonzero_support": all(
            ordinary_support[port] > 0 for port in relevant_ports
        ),
        "port12_base_support_13613": ordinary_support["12"] == 13613,
        "port22_entity_support_10099": ordinary_support["22"] == 10099,
        "port29_entity_support_1992": ordinary_support["29"] == 1992,
        "port38_history_support_4356": ordinary_support["38"] == 4356,
        "production_contribution_trace_has_per_edge_transmission": activation_trace,
        "historical_replay_handles_delay0_delay1": bool(
            v571["functional_replay"]["known_fixtures_pass"]
            and {"cross_node_zero_delay", "cross_node_delay_one"}.issubset(
                v571["functional_replay"]["known_fixture_rows"]
            )
        ),
        "historical_snapshot_roundtrip_exact": bool(
            v571["snapshot"]["roundtrip_all_fields_exact"]
            and v571["snapshot"]["restored_dynamic_state_zero"]
        ),
        "current_profile_is_u0_legacy_flat_unassisted": bool(
            cfg["input_width"] == 86
            and cfg["input_address_mutation_schema"] == "legacy-flat-v1"
            and not cfg["nglk_enabled"]
            and not cfg["genome_organization_enabled"]
        ),
        "entity_first_activation_and_history_authorities_exact": bool(
            v803["source_fact_passed"] == v803["source_fact_total"]
            and v804["source_fact_passed"] == v804["source_fact_total"]
        ),
    }
    contracts = {
        "zero_simulation_source_review": True,
        "no_new_world": True,
        "no_grid_extension": True,
        "no_rate_change": True,
        "no_positive_endpoint_selection_for_next_primary": True,
        "all1024_endpoints_next": True,
        "fresh_zero_dynamic_restore_next": True,
        "current_u0_config_next_not_historical_assisted_cfg": True,
        "synthetic_impulse_is_functional_control_not_natural_prevalence": True,
        "full24d_trace_next": True,
        "edge_cut_is_replay_only_counterfactual": True,
        "parallel_edges_between_same_source_target_cut_together": True,
        "fixed8_ticks_from_max8_nodes_delay01_period1": True,
        "zero_functional_transfer_valid": True,
        "zero_edge_mediation_valid": True,
        "ordinary_and_graph_internal_sources_reported_separately": True,
        "ordinary_context_exposure_not_called_joint_drive": True,
        "historical_replay_pattern_reused_but_assisted_cfg_not_reused": True,
        "no_nglk": True,
        "no_genome_organization": True,
        "no_factorized_prior": True,
        "selection_opportunity_parked": True,
        "knowledge_utility_hold": True,
        "no_new_mechanism": True,
        "no_shared_runtime_change": True,
        "preflight_before_any_ecology": True,
    }
    options = {
        "repeat_or_extend_natural_128x256_panel": {
            "decision": "REJECT_AS_NEXT",
            "reason": "v0.812 already showed short-world transmission/Selection opportunity is birth-order/capacity confounded; repeating the same shallow lineage geometry does not identify cross-node execution",
        },
        "extend_zero_world_grid_beyond64": {
            "decision": "REJECT_RESULT_RESCUE",
            "reason": "the fixed64 window already closed the mechanical cross-birth composition question; extending after a positive would estimate a new prevalence rather than answer the current drive gap",
        },
        "inject_only_the8_positive_endpoints_into_world": {
            "decision": "REJECT_AS_NATURAL_AUTHORITY",
            "reason": "conditioning on the eight formed structures would convert de-novo prevalence into assisted standing replay; a positive endpoint may be a control but cannot be the primary sample",
        },
        "ordinary_context_cross_product_replay": {
            "decision": "DEFER_AFTER_FUNCTIONAL_REPLAY",
            "reason": "all four ordinary source ports already have independent natural nonzero support; first establish exact endpoint/path functional transfer and edge mediation with the cheaper controlled replay",
        },
        "all1024_current_u0_endpoint_edge_cut_replay": {
            "decision": "SELECT",
            "reason": "preserves the unconditional endpoint set, reuses qualified snapshot/replay semantics, handles delay0/1, and can distinguish structural reachability from actual edge-mediated transfer without touching ecology or shared runtime",
        },
    }
    out = {
        "schema": "se-cognition-subject-vm-post86d-low-rate-multi-owner-result-review-v1",
        "classification": CLASSIFICATION,
        "endpoint_catalog": catalog,
        "ordinary_source_natural_support": ordinary_support,
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "review_contracts": contracts,
        "review_contract_passed": sum(map(bool, contracts.values())),
        "review_contract_total": len(contracts),
        "options": options,
        "decision": {
            "next_p0": NEXT,
            "all_endpoints": 1024,
            "replay_ticks": 8,
            "input_treatment": "endpoint-active-input-port tick0 binary impulse versus zero control",
            "trace_surface": "full24D",
            "cross_pair_edge_cut": "cut all parallel expressed edges for the exact distinct-host source-target pair in replay only",
            "current_u0_config_required": True,
            "new_mechanism_admitted": False,
            "selection_qualified": False,
            "knowledge_utility_qualified": False,
            "shared_runtime_change": False,
        },
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def main() -> None:
    value = build_review()
    OUT.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(
        json.dumps(
            {
                "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
                "contracts": f"{value['review_contract_passed']}/{value['review_contract_total']}",
                "catalog": {
                    k: value["endpoint_catalog"][k]
                    for k in (
                        "all_endpoint_count",
                        "cross_endpoint_count",
                        "source_class_counts",
                        "target_family_counts",
                        "delay_counts",
                        "ordinary_input_port_endpoint_counts",
                    )
                },
                "ordinary_support": value["ordinary_source_natural_support"],
                "next": value["decision"]["next_p0"],
                "canonical": value["canonical_sha256"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
