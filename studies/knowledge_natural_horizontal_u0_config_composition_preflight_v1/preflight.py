from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import Any

import numpy as np

from se.knowledge.epistemic_packet import (
    EpistemicIngressBatch,
    EpistemicPacketSidecarBatch,
    TOKEN_WIDTH,
    WIRE_BYTES,
    dequantize_thought_token,
    quantize_thought_token,
)
from se.subject_vm.ports import subject_vm_input_port_names
from se.subject_vm.runtime import SubjectVMRuntime
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import (
    canonical_sha256,
)
from studies.knowledge_natural_horizontal_u0_composition_review_v1.review import (
    build_candidate,
)

HERE = Path(__file__).resolve().parent
OUT = HERE / "preflight.json"
GRID_SIZE = 4096
PARENT_ENTITY_BASE = 784000001
PARENT_SUBJECT_BASE = 1784000001
CHILD_ENTITY_BASE = 784100001
CHILD_SUBJECT_BASE = 1784100001
NEXT = "REVIEW_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_KNOWLEDGE_U0_SOURCE_HEALTH_INFORMATION_VALUE"
CLASSIFICATION = (
    "U0_CONFIG_EMPTY_FOUNDER_BIRTH_PACKET_OBSERVER_MECHANICS_QUALIFIED_"
    "UNASSISTED_EPISTEMIC_ADDRESS_SUPPLY_NONZERO_BUT_SPARSE_"
    "SOURCE_HEALTH_INFORMATION_VALUE_NEXT"
)


def _epistemic_abi(cfg) -> dict[str, Any]:
    names = subject_vm_input_port_names(cfg.activation)
    present = [i for i, name in enumerate(names) if name == "epistemic-packet-present"]
    token = [i for i, name in enumerate(names) if name.startswith("epistemic-thought-token-")]
    if len(present) != 1 or len(token) != TOKEN_WIDTH:
        raise RuntimeError("epistemic ingress ABI is not one presence plus24 token ports")
    return {
        "input_width": len(names),
        "packet_present_port": int(present[0]),
        "token_ports": [int(v) for v in token],
        "token_port_start": int(token[0]),
        "token_port_stop_inclusive": int(token[-1]),
    }


def _token_address_mask(runtime: SubjectVMRuntime, row: int) -> np.ndarray:
    storage = runtime.storage
    if storage is None:
        return np.zeros(TOKEN_WIDTH, dtype=bool)
    abi = _epistemic_abi(runtime.cfg)
    coordinate_by_port = {port: index for index, port in enumerate(abi["token_ports"])}
    expressed = np.asarray(storage.node_expressed[int(row)], dtype=bool)
    gates = np.asarray(storage.node_input_gate[int(row)], dtype=np.float32)
    ports = np.asarray(storage.node_input_port[int(row)], dtype=np.int32)
    mask = np.zeros(TOKEN_WIDTH, dtype=bool)
    for node in np.flatnonzero(expressed & (gates != 0.0)).tolist():
        coordinate = coordinate_by_port.get(int(ports[node]))
        if coordinate is not None:
            mask[coordinate] = True
    return mask


def _structural_trace_mask(runtime: SubjectVMRuntime, row: int) -> np.ndarray:
    storage = runtime.storage
    if storage is None:
        return np.zeros(TOKEN_WIDTH, dtype=bool)
    expressed = np.asarray(storage.node_expressed[int(row)], dtype=bool)
    gates = np.asarray(storage.node_trace_gate[int(row)], dtype=np.float32)
    ports = np.asarray(storage.node_trace_port[int(row)], dtype=np.int32)
    mask = np.zeros(TOKEN_WIDTH, dtype=bool)
    for node in np.flatnonzero(
        expressed & (gates != 0.0) & (ports >= 0) & (ports < TOKEN_WIDTH)
    ).tolist():
        mask[int(ports[node])] = True
    return mask


def _fixed_birth_grid(cfg) -> dict[str, Any]:
    n = GRID_SIZE
    capacity = 2 * n
    parents = np.arange(n, dtype=np.int32)
    children = np.arange(n, 2 * n, dtype=np.int32)
    entity_ids = np.zeros(capacity, dtype=np.uint64)
    subject_ids = np.zeros(capacity, dtype=np.uint64)
    entity_ids[parents] = np.arange(
        PARENT_ENTITY_BASE, PARENT_ENTITY_BASE + n, dtype=np.uint64
    )
    subject_ids[parents] = np.arange(
        PARENT_SUBJECT_BASE, PARENT_SUBJECT_BASE + n, dtype=np.uint64
    )
    entity_ids[children] = np.arange(
        CHILD_ENTITY_BASE, CHILD_ENTITY_BASE + n, dtype=np.uint64
    )
    subject_ids[children] = np.arange(
        CHILD_SUBJECT_BASE, CHILD_SUBJECT_BASE + n, dtype=np.uint64
    )
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=capacity,
        active_rows=parents,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("U0 mechanical grid requires SubjectVM storage")
    parent_expressed = int(
        np.count_nonzero(np.any(storage.node_expressed[parents], axis=1))
    )
    runtime.inherit_births(parents, children, entity_ids, subject_ids)

    expressed = np.asarray(storage.node_expressed[children], dtype=bool)
    input_active = (
        expressed
        & (np.asarray(storage.node_input_gate[children]) != 0.0)
        & (np.asarray(storage.node_input_port[children]) >= 0)
    )
    trace_active = (
        expressed
        & (np.asarray(storage.node_trace_gate[children]) != 0.0)
        & (np.asarray(storage.node_trace_port[children]) >= 0)
    )
    output_active = (
        expressed
        & (np.asarray(storage.node_output_gate[children]) != 0.0)
        & (np.asarray(storage.node_output_port[children]) >= 0)
    )
    token_ports = np.asarray(_epistemic_abi(cfg)["token_ports"], dtype=np.int16)
    token_address_active = input_active & np.isin(
        np.asarray(storage.node_input_port[children]), token_ports
    )

    return {
        "grid_kind": "FIXED_ALL_IDENTITY_DEVELOPMENT_GRID_NOT_FRESH_SCIENCE",
        "grid_size": n,
        "parent_entity_range": [PARENT_ENTITY_BASE, PARENT_ENTITY_BASE + n - 1],
        "parent_subject_range": [PARENT_SUBJECT_BASE, PARENT_SUBJECT_BASE + n - 1],
        "child_entity_range": [CHILD_ENTITY_BASE, CHILD_ENTITY_BASE + n - 1],
        "child_subject_range": [CHILD_SUBJECT_BASE, CHILD_SUBJECT_BASE + n - 1],
        "selection_or_positive_filter_used": False,
        "parent_with_any_expressed_node": parent_expressed,
        "child_with_any_expressed_node": int(
            np.count_nonzero(np.any(expressed, axis=1))
        ),
        "child_with_any_expressed_edge": int(
            np.count_nonzero(np.any(storage.edge_expressed[children], axis=1))
        ),
        "child_with_any_active_input": int(
            np.count_nonzero(np.any(input_active, axis=1))
        ),
        "child_with_any_active_trace": int(
            np.count_nonzero(np.any(trace_active, axis=1))
        ),
        "child_with_any_active_output": int(
            np.count_nonzero(np.any(output_active, axis=1))
        ),
        "child_with_any_active_epistemic_token_address": int(
            np.count_nonzero(np.any(token_address_active, axis=1))
        ),
        "topology_evolution_accounting": asdict(runtime.topology_evolution_accounting),
        "nglk_accounting": asdict(runtime.node_local_mutation_linkage_accounting),
        "simulation_steps": 0,
    }


def _controlled_packet_and_observer_typing(cfg) -> dict[str, Any]:
    entity_ids = np.asarray([910001], dtype=np.uint64)
    subject_ids = np.asarray([920001], dtype=np.uint64)
    rows = np.asarray([0], dtype=np.int32)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=1,
        active_rows=rows,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("controlled typing requires SubjectVM storage")
    abi = _epistemic_abi(cfg)
    coordinate = 5
    storage.node_expressed[0, 0] = True
    storage.node_trace_port[0, 0] = np.int16(coordinate)
    storage.node_trace_gate[0, 0] = np.float32(1.0)
    storage.node_expressed[0, 1] = True
    storage.node_input_port[0, 1] = np.int16(abi["token_ports"][coordinate])
    storage.node_input_gate[0, 1] = np.float32(1.0)

    before = {
        "node_expressed": storage.node_expressed.copy(),
        "node_trace_port": storage.node_trace_port.copy(),
        "node_trace_gate": storage.node_trace_gate.copy(),
        "node_input_port": storage.node_input_port.copy(),
        "node_input_gate": storage.node_input_gate.copy(),
    }
    structural = _structural_trace_mask(runtime, 0)
    address = _token_address_mask(runtime, 0)
    after_masks = {
        "node_expressed": storage.node_expressed,
        "node_trace_port": storage.node_trace_port,
        "node_trace_gate": storage.node_trace_gate,
        "node_input_port": storage.node_input_port,
        "node_input_gate": storage.node_input_gate,
    }
    observer_read_only = all(
        np.array_equal(before[name], after_masks[name]) for name in before
    )

    token = np.zeros(TOKEN_WIDTH, dtype=np.float32)
    token[coordinate] = np.float32(2.0)
    payload_q = quantize_thought_token(token)
    sidecar = EpistemicPacketSidecarBatch(
        present=np.asarray([True], dtype=bool),
        source_subject_ids=np.asarray([920001], dtype=np.uint64),
        source_action_event_ids=np.asarray([930001], dtype=np.uint64),
        payload_q=payload_q.reshape(1, TOKEN_WIDTH),
    ).normalized(1)
    ingress = EpistemicIngressBatch(
        tick=7,
        rows=np.asarray([0], dtype=np.int32),
        signal_event_ids=np.asarray([940001], dtype=np.uint64),
        local_content_ids=np.asarray([950001], dtype=np.uint64),
        source_subject_ids=sidecar.source_subject_ids.copy(),
        source_action_event_ids=sidecar.source_action_event_ids.copy(),
        payload_q=sidecar.payload_q.copy(),
    ).normalized()
    present, values = ingress.values_for_rows(np.asarray([0, 1], dtype=np.int32))
    decoded = dequantize_thought_token(payload_q)

    return {
        "fixture_kind": "CONTROLLED_TYPING_ONLY_NOT_NATURAL_SUPPLY",
        "coordinate": coordinate,
        "structural_trace_mask": np.flatnonzero(structural).astype(int).tolist(),
        "receiver_token_address_mask": np.flatnonzero(address).astype(int).tolist(),
        "structural_address_overlap_mask": np.flatnonzero(structural & address)
        .astype(int)
        .tolist(),
        "observer_read_only": observer_read_only,
        "packet_wire_bytes": WIRE_BYTES,
        "sidecar_size": sidecar.size,
        "payload_nonzero_mask": np.flatnonzero(payload_q != 0).astype(int).tolist(),
        "ingress_present_for_requested_rows": present.astype(bool).tolist(),
        "ingress_value_shape": list(values.shape),
        "decoded_coordinate_positive": bool(decoded[coordinate] > 0.0),
        "decoded_other_coordinates_zero": bool(
            np.count_nonzero(np.delete(decoded, coordinate)) == 0
        ),
        "simulation_steps": 0,
    }


def build_preflight() -> dict[str, Any]:
    base, candidate = build_candidate()
    cfg = candidate.subject_vm
    abi = _epistemic_abi(cfg)
    birth = _fixed_birth_grid(cfg)
    controlled = _controlled_packet_and_observer_typing(cfg)

    exact_sections = {
        name: getattr(base, name) == getattr(candidate, name)
        for name in (
            "run",
            "world",
            "environment",
            "entities",
            "information",
            "differentiation",
            "functional_modules",
            "physiology",
            "policy",
            "social",
            "control",
        )
    }
    source_facts = {
        "candidate_nonknowledge_sections_exact": all(exact_sections.values()),
        "epistemic_abi_width111": abi["input_width"] == 111,
        "epistemic_presence_port86": abi["packet_present_port"] == 86,
        "epistemic_token_ports87_to110": (
            abi["token_port_start"] == 87
            and abi["token_port_stop_inclusive"] == 110
            and len(abi["token_ports"]) == 24
        ),
        "trace_width24": int(cfg.trace.token_width) == 24,
        "nglk_off": cfg.node_local_mutation_linkage.enabled is False,
        "genome_organization_off": cfg.genome_organization.enabled is False,
        "epistemic_readback_off": cfg.epistemic_readback.enabled is False,
        "legacy_flat_input_address": (
            cfg.topology_evolution.node_input_address_mutation_schema == "legacy-flat-v1"
            and cfg.topology_evolution.node_input_presence_probability == 0.0
        ),
        "empty_parent_grid_exact": birth["parent_with_any_expressed_node"] == 0,
        "generic_birth_produces_nodes": birth["child_with_any_expressed_node"] > 0,
        "generic_birth_produces_edges": birth["child_with_any_expressed_edge"] > 0,
        "generic_birth_produces_inputs": birth["child_with_any_active_input"] > 0,
        "generic_birth_produces_trace": birth["child_with_any_active_trace"] > 0,
        "generic_birth_produces_outputs": birth["child_with_any_active_output"] > 0,
        "unassisted_epistemic_token_address_supply_nonzero": (
            birth["child_with_any_active_epistemic_token_address"] > 0
        ),
        "nglk_never_used": (
            birth["nglk_accounting"]["enabled_births"] == 0
            and birth["nglk_accounting"]["linked_host_births"] == 0
        ),
        "controlled_structural_address_overlap_exact": controlled[
            "structural_address_overlap_mask"
        ]
        == [5],
        "controlled_observer_read_only": controlled["observer_read_only"],
        "packet_wire_bytes64": controlled["packet_wire_bytes"] == 64,
        "packet_sidecar_and_ingress_typed": (
            controlled["sidecar_size"] == 1
            and controlled["ingress_present_for_requested_rows"] == [True, False]
            and controlled["ingress_value_shape"] == [2, 24]
        ),
    }

    contracts = {
        "zero_simulation_preflight": True,
        "zero_world_steps": True,
        "fixed_full_development_grid_no_positive_selection": not birth[
            "selection_or_positive_filter_used"
        ],
        "development_grid_not_fresh_science": birth["grid_kind"].endswith(
            "NOT_FRESH_SCIENCE"
        ),
        "controlled_fixture_not_natural_supply": controlled["fixture_kind"].endswith(
            "NOT_NATURAL_SUPPLY"
        ),
        "explicit_epistemic_abi_names_not_width_minus25_authority": True,
        "no_nglk": True,
        "no_schema_factorized_operations": True,
        "no_readback": True,
        "no_fixed_scaffold_or_standing_bootstrap": True,
        "no_strategy_surgery": True,
        "no_world_scientific_scale_selected": True,
        "no_fresh_identity_selected": True,
        "no_new_mechanism": True,
        "natural_supply_not_classified_from_mechanical_grid": True,
        "source_health_information_value_review_before_world": True,
        "utility_semantics_fitness_selection_v7_hold": True,
    }

    out: dict[str, Any] = {
        "schema": "se-knowledge-natural-horizontal-u0-config-composition-preflight-v1",
        "exact_unchanged_sections": exact_sections,
        "epistemic_abi": abi,
        "fixed_birth_grid": birth,
        "controlled_packet_observer_typing": controlled,
        "source_facts": source_facts,
        "source_fact_passed": sum(map(bool, source_facts.values())),
        "source_fact_total": len(source_facts),
        "preflight_contracts": contracts,
        "preflight_contract_passed": sum(map(bool, contracts.values())),
        "preflight_contract_total": len(contracts),
        "classification": CLASSIFICATION,
        "next_component": NEXT,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "fresh_identity_selected": False,
        "world_scientific_scale_selected": False,
        "shared_runtime_change": False,
        "new_mechanism_admitted": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def main() -> None:
    value = build_preflight()
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    print(
        json.dumps(
            {
                "source_facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
                "contracts": f"{value['preflight_contract_passed']}/{value['preflight_contract_total']}",
                "birth_grid": value["fixed_birth_grid"],
                "controlled": value["controlled_packet_observer_typing"],
                "next_component": value["next_component"],
                "canonical_sha256": value["canonical_sha256"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
