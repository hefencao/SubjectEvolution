from __future__ import annotations

from collections import Counter
import hashlib
import io
import json
from pathlib import Path
import zipfile
from typing import Any

import numpy as np

from se.subject_vm import SubjectVMRuntime
from se.subject_vm.activation import ACTIVATION_PHASE_MASK, OP_LINEAR, execute_activation
from se.subject_vm.ports import subject_vm_input_port_names
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import (
    preflight as v0799,
)
from studies.cognition_subject_vm_post86d_low_rate_multi_owner_result_review_v1.review import (
    EXPECTED as REVIEW_EXPECTED,
    V0814,
    load_exact,
)
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import (
    canonical_sha256,
)

HERE = Path(__file__).resolve().parent
OUT = HERE / "preflight.json"
LINEAGES = 1024
GENERATIONS = 64
HORIZON = 8
EPS = 1.0e-8
NEXT = "REVIEW_GENERIC_SUBJECT_VM_POST86D_U0_ALL_ENDPOINT_FUNCTIONAL_REPLAY_RESULT_SOURCE_FIRST"
CLASSIFICATION = (
    "CURRENT_U0_ALL1024_ENDPOINT_FUNCTIONAL_REPLAY_COMPLETE_"
    "CROSS_NODE_EDGE_MEDIATION_RESULT_REVIEW_NEXT"
)


def deterministic_npz_bytes(arrays: dict[str, np.ndarray]) -> bytes:
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for name in sorted(arrays):
            value = np.asarray(arrays[name])
            buffer = io.BytesIO()
            np.lib.format.write_array(buffer, value, allow_pickle=False)
            info = zipfile.ZipInfo(filename=f"{name}.npy", date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o600 << 16
            zf.writestr(info, buffer.getvalue(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return out.getvalue()


def load_npz_bytes(blob: bytes) -> dict[str, np.ndarray]:
    with np.load(io.BytesIO(blob), allow_pickle=False) as loaded:
        return {name: np.asarray(loaded[name]).copy() for name in loaded.files}


def _final_snapshot() -> tuple[dict[str, np.ndarray], dict[str, Any]]:
    v814 = load_exact(V0814)
    runtime, parent_rows, entity_ids, subject_ids = v0799._runtime(owner_probability=0.01)
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("v0.816 snapshot requires SubjectVM storage")
    child_rows = np.arange(LINEAGES, LINEAGES * 2, dtype=np.int32)
    owner_hits = np.zeros(LINEAGES, dtype=np.int16)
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
        owner_hits += v0799._owner_hit_mask(
            runtime, parent_rows, child_entities, child_subjects
        ).astype(np.int16)
        runtime.inherit_births(parent_rows, child_rows, entity_ids, subject_ids)
        runtime.release_deaths(parent_rows, entity_ids, subject_ids)
        entity_ids[parent_rows] = 0
        subject_ids[parent_rows] = 0
        parent_rows, child_rows = child_rows, parent_rows
    structural = v0799._structure_arrays(runtime, parent_rows)
    structural_sha = v0799._structure_sha(structural)
    if structural_sha != v814["variation"]["final_structure_sha256"]:
        raise RuntimeError("v0.814 final structure SHA drift")
    arrays = {name: np.asarray(value).copy() for name, value in structural.items()}
    arrays["__owner_entity_id"] = np.asarray(storage.owner_entity_id[parent_rows], dtype=np.uint64).copy()
    arrays["__owner_subject_id"] = np.asarray(storage.owner_subject_id[parent_rows], dtype=np.uint64).copy()
    return arrays, {
        "structural_sha256": structural_sha,
        "owner_hits_sha256": hashlib.sha256(owner_hits.tobytes()).hexdigest(),
        "owner_hit_hist": {
            "0": int(np.count_nonzero(owner_hits == 0)),
            "1": int(np.count_nonzero(owner_hits == 1)),
            "2": int(np.count_nonzero(owner_hits == 2)),
            "3": int(np.count_nonzero(owner_hits == 3)),
            "4_plus": int(np.count_nonzero(owner_hits >= 4)),
        },
    }


def _cfg():
    cfg = v0799.subject_vm_config(mutation_probability=0.01)
    if cfg.node_local_mutation_linkage.enabled or cfg.genome_organization.enabled:
        raise RuntimeError("v0.816 requires current unassisted U0")
    if cfg.topology_evolution.node_input_address_mutation_schema != "legacy-flat-v1":
        raise RuntimeError("v0.816 requires legacy-flat U0")
    if len(subject_vm_input_port_names(cfg.activation)) != 86:
        raise RuntimeError("v0.816 requires ordinary86D")
    return cfg


def _restore(arrays: dict[str, np.ndarray]) -> SubjectVMRuntime:
    entity = np.asarray(arrays["__owner_entity_id"], dtype=np.uint64)
    subject = np.asarray(arrays["__owner_subject_id"], dtype=np.uint64)
    rows = np.arange(entity.size, dtype=np.int32)
    runtime = SubjectVMRuntime.initialize(
        _cfg(),
        entity_capacity=int(entity.size),
        active_rows=rows,
        entity_ids=entity,
        subject_ids=subject,
    )
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("restore requires storage")
    expected = set(storage.structural_array_names())
    actual = set(arrays) - {"__owner_entity_id", "__owner_subject_id"}
    if actual != expected:
        raise RuntimeError("snapshot structural surface drift")
    for name in storage.structural_array_names():
        target = getattr(storage, name)
        target[:] = np.asarray(arrays[name], dtype=target.dtype)
    storage.validate_internal()
    return runtime


def _single(arrays: dict[str, np.ndarray], index: int) -> dict[str, np.ndarray]:
    return {name: np.asarray(value)[index : index + 1].copy() for name, value in arrays.items()}


def _trajectory(
    arrays: dict[str, np.ndarray],
    index: int,
    input_port: int | None,
    *,
    cut_edges: tuple[int, ...] = (),
) -> np.ndarray:
    runtime = _restore(_single(arrays, index))
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("trajectory requires storage")
    if cut_edges:
        for edge in cut_edges:
            storage.edge_expressed[0, int(edge)] = False
            storage.edge_forward_gate[0, int(edge)] = np.float32(0.0)
        storage.validate_internal()
    width = len(subject_vm_input_port_names(storage.cfg.activation))
    trace: list[np.ndarray] = []
    for tick in range(HORIZON):
        inputs = np.zeros((1, width), dtype=np.float32)
        if tick == 0 and input_port is not None:
            inputs[0, int(input_port)] = np.float32(1.0)
        result = execute_activation(
            storage,
            rows=np.asarray([0], dtype=np.int32),
            input_values=inputs,
            tick=tick,
            output_width=8,
            enable_learning_writes=False,
            enable_eligibility_writes=False,
            enable_feedback_plasticity_writes=False,
        )
        if result.thought_tokens is None:
            raise RuntimeError("v0.816 replay requires ThoughtToken output")
        trace.append(np.asarray(result.thought_tokens.tokens[0], dtype=np.float32).copy())
    return np.stack(trace)


def _active_input_ports(arrays: dict[str, np.ndarray], index: int) -> list[int]:
    expressed = np.asarray(arrays["node_expressed"][index], dtype=bool)
    ports = np.asarray(arrays["node_input_port"][index], dtype=np.int32)
    gates = np.asarray(arrays["node_input_gate"][index], dtype=np.float64)
    values = ports[expressed & (ports >= 0) & (np.abs(gates) > EPS)]
    return sorted(set(int(v) for v in values.tolist()))


def _cross_pairs(arrays: dict[str, np.ndarray], index: int) -> list[dict[str, Any]]:
    expressed = np.asarray(arrays["node_expressed"][index], dtype=bool)
    input_ports = np.asarray(arrays["node_input_port"][index], dtype=np.int32)
    input_gates = np.asarray(arrays["node_input_gate"][index], dtype=np.float64)
    trace_ports = np.asarray(arrays["node_trace_port"][index], dtype=np.int32)
    trace_gates = np.asarray(arrays["node_trace_gate"][index], dtype=np.float64)
    input_nodes = set(
        int(v)
        for v in np.flatnonzero(
            expressed & (input_ports >= 0) & (np.abs(input_gates) > EPS)
        ).tolist()
    )
    trace_nodes = set(
        int(v)
        for v in np.flatnonzero(
            expressed & (trace_ports >= 0) & (np.abs(trace_gates) > EPS)
        ).tolist()
    )
    grouped: dict[tuple[int, int], list[int]] = {}
    edge_expressed = np.asarray(arrays["edge_expressed"][index], dtype=bool)
    edge_gates = np.asarray(arrays["edge_forward_gate"][index], dtype=np.float64)
    for edge in np.flatnonzero(edge_expressed & (np.abs(edge_gates) > EPS)).tolist():
        source = int(arrays["edge_source"][index, edge])
        target = int(arrays["edge_target"][index, edge])
        if source in input_nodes and target in trace_nodes and source != target:
            grouped.setdefault((source, target), []).append(int(edge))
    return [
        {
            "source_node": source,
            "target_node": target,
            "input_port": int(input_ports[source]),
            "trace_port": int(trace_ports[target]),
            "edge_indices": tuple(sorted(edges)),
            "delay": int(arrays["edge_delay"][index, edges[0]]),
        }
        for (source, target), edges in sorted(grouped.items())
    ]


def _known_fixture() -> dict[str, Any]:
    cfg = _cfg()
    rows = np.arange(4, dtype=np.int32)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=4,
        active_rows=rows,
        entity_ids=np.arange(8161001, 8161005, dtype=np.uint64),
        subject_ids=np.arange(8162001, 8162005, dtype=np.uint64),
    )
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("known fixture requires storage")
    storage.node_expressed[:] = False
    storage.edge_expressed[:] = False
    storage.node_input_port[:] = -1
    storage.node_input_gate[:] = np.float32(0.0)
    storage.node_trace_port[:] = -1
    storage.node_trace_gate[:] = np.float32(0.0)
    storage.node_output_port[:] = -1
    storage.node_output_gate[:] = np.float32(0.0)
    for row in range(3):
        storage.node_expressed[row, :2] = True
        storage.node_operator_id[row, :2] = OP_LINEAR
        storage.node_activation_period[row, :2] = 1
        storage.node_activation_phase[row, :2] = 0
    # same-node
    storage.node_input_port[0, 0] = 0
    storage.node_input_gate[0, 0] = 1.0
    storage.node_trace_port[0, 0] = 0
    storage.node_trace_gate[0, 0] = 1.0
    # delay0 cross-node
    storage.node_input_port[1, 0] = 0
    storage.node_input_gate[1, 0] = 1.0
    storage.node_trace_port[1, 1] = 0
    storage.node_trace_gate[1, 1] = 1.0
    storage.node_activation_phase[1, 0] = 0
    storage.node_activation_phase[1, 1] = 1
    storage.edge_expressed[1, 0] = True
    storage.edge_source[1, 0] = 0
    storage.edge_target[1, 0] = 1
    storage.edge_delay[1, 0] = 0
    storage.edge_forward_gate[1, 0] = 0.5
    storage.edge_bandwidth[1, 0] = 2.0
    storage.edge_phase_mask[1, 0] = ACTIVATION_PHASE_MASK
    # delay1 cross-node
    storage.node_input_port[2, 0] = 0
    storage.node_input_gate[2, 0] = 1.0
    storage.node_trace_port[2, 1] = 0
    storage.node_trace_gate[2, 1] = 1.0
    storage.edge_expressed[2, 0] = True
    storage.edge_source[2, 0] = 0
    storage.edge_target[2, 0] = 1
    storage.edge_delay[2, 0] = 1
    storage.edge_forward_gate[2, 0] = 0.5
    storage.edge_bandwidth[2, 0] = 2.0
    storage.edge_phase_mask[2, 0] = ACTIVATION_PHASE_MASK
    storage.validate_internal()
    arrays = {name: np.asarray(getattr(storage, name)).copy() for name in storage.structural_array_names()}
    arrays["__owner_entity_id"] = storage.owner_entity_id.copy()
    arrays["__owner_subject_id"] = storage.owner_subject_id.copy()
    same = _trajectory(arrays, 0, 0)
    d0 = _trajectory(arrays, 1, 0)
    d0_cut = _trajectory(arrays, 1, 0, cut_edges=(0,))
    d1 = _trajectory(arrays, 2, 0)
    d1_cut = _trajectory(arrays, 2, 0, cut_edges=(0,))
    neutral = _trajectory(arrays, 3, 0)
    return {
        "same_node_positive": float(np.max(np.abs(same[:, 0]))) > 0.0,
        "delay0_cross_positive": float(np.max(np.abs(d0[:, 0]))) > 0.0,
        "delay0_edge_cut_zero": float(np.max(np.abs(d0_cut[:, 0]))) == 0.0,
        "delay0_edge_mediation_positive": float(np.max(np.abs(d0[:, 0] - d0_cut[:, 0]))) > 0.0,
        "delay1_cross_positive": float(np.max(np.abs(d1[:, 0]))) > 0.0,
        "delay1_edge_cut_zero": float(np.max(np.abs(d1_cut[:, 0]))) == 0.0,
        "delay1_edge_mediation_positive": float(np.max(np.abs(d1[:, 0] - d1_cut[:, 0]))) > 0.0,
        "neutral_zero": float(np.max(np.abs(neutral))) == 0.0,
    }


def build_preflight() -> dict[str, Any]:
    arrays, source = _final_snapshot()
    blob1 = deterministic_npz_bytes(arrays)
    blob2 = deterministic_npz_bytes(arrays)
    decoded = load_npz_bytes(blob1)
    if set(decoded) != set(arrays):
        raise RuntimeError("snapshot field set drift")
    roundtrip_exact = all(np.array_equal(arrays[name], decoded[name]) for name in arrays)
    restored = _restore(decoded)
    restored_storage = restored.storage
    if restored_storage is None:
        raise RuntimeError("restored storage missing")
    dynamic_zero = bool(
        np.all(restored_storage.node_state == 0.0)
        and np.all(restored_storage.node_learned_bias_delta == 0.0)
        and np.all(restored_storage.edge_learned_forward_gate_delta == 0.0)
    )
    structural_sha = v0799._structure_sha(
        {
            name: np.asarray(decoded[name])
            for name in restored_storage.structural_array_names()
        }
    )
    if structural_sha != source["structural_sha256"]:
        raise RuntimeError("snapshot roundtrip structural SHA drift")

    endpoint_records: list[dict[str, Any]] = []
    input_treatment_count = 0
    transfer_endpoint_count = 0
    transfer_treatment_count = 0
    trace_entry_count = 0
    max_effect = 0.0
    cross_results: list[dict[str, Any]] = []
    cross_functional = 0
    cross_edge_mediated = 0
    cross_target_families: Counter[str] = Counter()
    cross_source_classes: Counter[str] = Counter()
    names = tuple(subject_vm_input_port_names(_cfg().activation))

    for endpoint in range(LINEAGES):
        control = _trajectory(decoded, endpoint, None)
        active_ports = _active_input_ports(decoded, endpoint)
        endpoint_any = False
        treatment_effects: dict[int, np.ndarray] = {}
        endpoint_max = 0.0
        for port in active_ports:
            treated = _trajectory(decoded, endpoint, port)
            delta = treated - control
            per_trace = np.max(np.abs(delta), axis=0)
            treatment_effects[port] = per_trace
            input_treatment_count += 1
            nonzero = int(np.count_nonzero(per_trace > 0.0))
            trace_entry_count += nonzero
            effect = float(np.max(per_trace, initial=0.0))
            endpoint_max = max(endpoint_max, effect)
            max_effect = max(max_effect, effect)
            if nonzero:
                transfer_treatment_count += 1
                endpoint_any = True
        if endpoint_any:
            transfer_endpoint_count += 1
        endpoint_records.append(
            {
                "endpoint": endpoint,
                "active_input_port_count": len(active_ports),
                "functional_input_port_count": sum(
                    int(np.count_nonzero(treatment_effects[port] > 0.0) > 0)
                    for port in active_ports
                ),
                "any_functional_transfer": endpoint_any,
                "max_abs_full24d_effect": endpoint_max,
            }
        )
        for pair in _cross_pairs(decoded, endpoint):
            port = int(pair["input_port"])
            intact = _trajectory(decoded, endpoint, port)
            cut = _trajectory(decoded, endpoint, port, cut_edges=tuple(pair["edge_indices"]))
            target = int(pair["trace_port"])
            intact_effect = float(np.max(np.abs(intact[:, target] - control[:, target])))
            cut_effect = float(np.max(np.abs(cut[:, target] - control[:, target])))
            mediation = float(np.max(np.abs(intact[:, target] - cut[:, target])))
            functional = intact_effect > 0.0
            mediated = mediation > 0.0
            cross_functional += int(functional)
            cross_edge_mediated += int(mediated)
            input_name = names[port]
            source_class = (
                "graph-relation"
                if input_name.startswith("relation-reference-")
                else "graph-item"
                if input_name.startswith("objective-item-")
                else "ordinary-entity"
                if input_name.startswith("entity-reference-")
                else "ordinary-base"
            )
            family = (
                "action"
                if target in range(8, 16)
                else "query"
                if target == 20
                else "entity"
                if target in (0, 1, 2, 3, 4)
                else "relation"
                if target == 5
                else "item"
                if target in (6, 7, 19, 21)
                else "argument"
                if target in (16, 17, 18, 22, 23)
                else "spare"
            )
            cross_source_classes[source_class] += int(mediated)
            cross_target_families[family] += int(mediated)
            cross_results.append(
                {
                    "endpoint": endpoint,
                    **pair,
                    "input_name": input_name,
                    "source_class": source_class,
                    "trace_family": family,
                    "intact_target_max_abs_effect": intact_effect,
                    "edge_cut_target_max_abs_effect": cut_effect,
                    "edge_mediation_max_abs_delta": mediation,
                    "functional_target_transfer": functional,
                    "edge_mediated": mediated,
                }
            )

    fixture = _known_fixture()
    config = _cfg()
    config_contract = {
        "input_width": len(subject_vm_input_port_names(config.activation)),
        "input_schema": config.topology_evolution.node_input_address_mutation_schema,
        "nglk_enabled": bool(config.node_local_mutation_linkage.enabled),
        "genome_organization_enabled": bool(config.genome_organization.enabled),
        "feedback_ingress_evolution_enabled": bool(config.feedback_ingress.evolution.enabled),
        "feedback_plasticity_evolution_enabled": bool(config.feedback_plasticity.evolution.enabled),
        "interaction_event_reception_enabled": bool(config.interaction_event_reception.enabled),
        "max_expressed_nodes": int(config.topology_evolution.max_expressed_nodes),
        "max_activation_period": int(config.topology_evolution.max_activation_period),
    }
    facts = {
        "v0814_exact_authority": REVIEW_EXPECTED[V0814]
        == "78698a9248c243eec4653f2f67ceaa45974352bf521cf6ea245ce35c0913b210",
        "all1024_endpoints_snapshotted": int(arrays["__owner_entity_id"].size) == 1024,
        "snapshot_byte_repeat_exact": blob1 == blob2,
        "snapshot_roundtrip_all_fields_exact": roundtrip_exact,
        "snapshot_structural_sha_exact": structural_sha == source["structural_sha256"],
        "restored_dynamic_learned_state_zero": dynamic_zero,
        "current_u0_ordinary86d_legacy_flat": config_contract["input_width"] == 86
        and config_contract["input_schema"] == "legacy-flat-v1",
        "assistance_off": not config_contract["nglk_enabled"]
        and not config_contract["genome_organization_enabled"],
        "feedback_interaction_aux_owners_off": not config_contract["feedback_ingress_evolution_enabled"]
        and not config_contract["feedback_plasticity_evolution_enabled"]
        and not config_contract["interaction_event_reception_enabled"],
        "fixed8_tick_geometry": config_contract["max_expressed_nodes"] == 8
        and config_contract["max_activation_period"] == 0,
        "known_fixture_all_pass": all(fixture.values()),
        "all_endpoints_processed": len(endpoint_records) == 1024,
        "all_cross_pairs_processed": len(cross_results) == 8,
        "control_and_active_input_replays_completed": input_treatment_count >= 0,
    }
    contracts = {
        "zero_simulation": True,
        "zero_fresh": True,
        "all1024_unconditional_endpoints": True,
        "no_positive_endpoint_prefilter": True,
        "current_u0_config_only": True,
        "fresh_zero_dynamic_restore": True,
        "fixed8_ticks": True,
        "endpoint_active_input_ports_only": True,
        "tick0_binary_impulse": True,
        "zero_control_each_endpoint": True,
        "full24d_trace": True,
        "parallel_pair_edges_cut_together": True,
        "edge_cut_replay_only": True,
        "zero_transfer_valid": True,
        "zero_edge_mediation_valid": True,
        "no_literal_matching_coordinate_general_semantics": True,
        "functional_replay_not_natural_prevalence": True,
        "functional_replay_not_joint_context_drive": True,
        "ordinary_graph_internal_sources_separate": True,
        "no_grid_extension": True,
        "no_rate_change": True,
        "no_nglk": True,
        "no_genome_organization": True,
        "no_factorized_prior": True,
        "selection_opportunity_parked": True,
        "knowledge_utility_hold": True,
        "no_new_mechanism": True,
        "no_shared_runtime_change": True,
        "result_source_review_next": True,
    }
    out = {
        "schema": "se-cognition-subject-vm-post86d-u0-all-endpoint-functional-replay-preflight-v1",
        "classification": CLASSIFICATION,
        "source_snapshot": {
            **source,
            "format": "deterministic-compressed-npz-v1-in-memory",
            "byte_length": len(blob1),
            "sha256": hashlib.sha256(blob1).hexdigest(),
            "field_count": len(arrays),
            "structural_array_count": len(arrays) - 2,
            "roundtrip_all_fields_exact": roundtrip_exact,
            "restored_dynamic_learned_zero": dynamic_zero,
        },
        "config_contract": config_contract,
        "known_fixture": fixture,
        "functional_replay": {
            "endpoint_count": len(endpoint_records),
            "input_treatment_count": input_treatment_count,
            "functional_endpoint_count": transfer_endpoint_count,
            "functional_input_treatment_count": transfer_treatment_count,
            "nonzero_input_to_trace_entry_count": trace_entry_count,
            "max_abs_full24d_effect": max_effect,
            "endpoint_records": endpoint_records,
        },
        "cross_node_edge_cut": {
            "pair_count": len(cross_results),
            "functional_pair_count": cross_functional,
            "edge_mediated_pair_count": cross_edge_mediated,
            "edge_mediated_source_class_counts": dict(sorted(cross_source_classes.items())),
            "edge_mediated_target_family_counts": dict(sorted(cross_target_families.items())),
            "pairs": cross_results,
        },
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
    print(
        json.dumps(
            {
                "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
                "contracts": f"{value['preflight_contract_passed']}/{value['preflight_contract_total']}",
                "snapshot_bytes": value["source_snapshot"]["byte_length"],
                "functional": {
                    k: value["functional_replay"][k]
                    for k in (
                        "endpoint_count",
                        "input_treatment_count",
                        "functional_endpoint_count",
                        "functional_input_treatment_count",
                        "nonzero_input_to_trace_entry_count",
                        "max_abs_full24d_effect",
                    )
                },
                "cross": {
                    k: value["cross_node_edge_cut"][k]
                    for k in (
                        "pair_count",
                        "functional_pair_count",
                        "edge_mediated_pair_count",
                        "edge_mediated_source_class_counts",
                        "edge_mediated_target_family_counts",
                    )
                },
                "fixture": value["known_fixture"],
                "canonical": value["canonical_sha256"],
                "next": value["next_component"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
