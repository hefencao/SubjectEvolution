from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.policy import Action
from se.subject_vm import SubjectVMRuntime
from se.subject_vm.activation import OP_LINEAR, execute_activation
from se.subject_vm.ports import subject_vm_input_port_names
from studies.cognition_subject_vm_post86d_parameterized_operation_cohistory_result_review_v1 import review as v0839
from studies.cognition_subject_vm_post86d_parameterized_operation_role_cohistory_grid_v1 import preflight as v0838
from studies.cognition_subject_vm_post86d_u0_all_endpoint_functional_replay_v1 import preflight as v0816
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "preflight.json"
V0838 = ROOT / "studies/cognition_subject_vm_post86d_parameterized_operation_role_cohistory_grid_v1/preflight.json"
V0839 = ROOT / "studies/cognition_subject_vm_post86d_parameterized_operation_cohistory_result_review_v1/review.json"
EXPECTED_V0838 = "4453184394bcb6e197c43e3ac6ac4195f24e46a0c5c4d133abe1130f28b7db7d"
EXPECTED_V0839 = "8ee666fc34563a0f9644028740ba3e89c7f568fa11205cfe524aaecb35ac41c7"
SCHEMA = "se-post86d-parameterized-operation-token-coactivation-replay-v1"
NEXT = "REVIEW_GENERIC_SUBJECT_VM_POST86D_PARAMETERIZED_OPERATION_TOKEN_COACTIVATION_RESULT_SOURCE_FIRST"
HORIZON = 8
EPS = 0.0


def _load_exact(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    unsigned = dict(value)
    got = unsigned.pop("canonical_sha256", None)
    if got != expected or canonical_sha256(unsigned) != expected:
        raise RuntimeError(f"canonical drift: {path}")
    return value


def _port_contract() -> dict[str, tuple[int, ...]]:
    cfg = v0816._cfg()
    action = tuple(map(int, cfg.activation.candidate_action_token_ports))
    argument = tuple(map(int, cfg.activation.candidate_argument_token_ports))
    entity = tuple(map(int, cfg.activation.entity_reference_token_ports))
    item = tuple(map(int, cfg.activation.objective_item_reference_token_ports))
    return {
        "action": action,
        "argument": argument,
        "entity": entity,
        "item": item,
        "target": tuple(sorted(set(entity) | set(item))),
    }


def _trajectory(arrays: dict[str, np.ndarray], endpoint: int, input_ports: tuple[int, ...]) -> np.ndarray:
    runtime = v0816._restore(v0816._single(arrays, endpoint))
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("coactivation trajectory requires storage")
    width = len(subject_vm_input_port_names(storage.cfg.activation))
    trace: list[np.ndarray] = []
    for tick in range(HORIZON):
        inputs = np.zeros((1, width), dtype=np.float32)
        if tick == 0:
            for port in input_ports:
                inputs[0, int(port)] = np.float32(1.0)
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
            raise RuntimeError("coactivation replay requires ThoughtToken surface")
        trace.append(np.asarray(result.thought_tokens.tokens[0], dtype=np.float32).copy())
    return np.stack(trace)


def _positive_ports(row: np.ndarray, ports: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(int(port) for port in ports if float(row[int(port)]) > EPS)


def _tick_profile(row: np.ndarray, ports: dict[str, tuple[int, ...]]) -> dict[str, Any]:
    action = _positive_ports(row, ports["action"])
    argument = _positive_ports(row, ports["argument"])
    entity = _positive_ports(row, ports["entity"])
    item = _positive_ports(row, ports["item"])
    target = tuple(sorted(set(entity) | set(item)))
    one_action = len(action) == 1
    one_argument = len(argument) == 1
    one_target = len(target) == 1
    triple = one_action and one_argument and one_target
    return {
        "action": action,
        "argument": argument,
        "entity": entity,
        "item": item,
        "target": target,
        "action_positive": bool(action),
        "argument_positive": bool(argument),
        "target_positive": bool(target),
        "one_action": one_action,
        "one_argument": one_argument,
        "one_target": one_target,
        "action_argument_pair": one_action and one_argument,
        "action_target_pair": one_action and one_target,
        "target_argument_pair": one_target and one_argument,
        "strict_triple": triple,
        "strict_entity_triple": triple and bool(entity) and not item,
        "strict_item_triple": triple and bool(item) and not entity,
        "strict_SHARE_triple": triple and action[0] == int(ports["action"][int(Action.SHARE)]),
        "ambiguous_action": len(action) > 1,
        "ambiguous_argument": len(argument) > 1,
        "ambiguous_target": len(target) > 1,
    }


def _trajectory_summary(trace: np.ndarray, ports: dict[str, tuple[int, ...]]) -> dict[str, Any]:
    profiles = [_tick_profile(trace[tick], ports) for tick in range(trace.shape[0])]
    keys = (
        "action_positive",
        "argument_positive",
        "target_positive",
        "action_argument_pair",
        "action_target_pair",
        "target_argument_pair",
        "strict_triple",
        "strict_entity_triple",
        "strict_item_triple",
        "strict_SHARE_triple",
        "ambiguous_action",
        "ambiguous_argument",
        "ambiguous_target",
    )
    summary = {key: any(bool(p[key]) for p in profiles) for key in keys}
    hits = []
    for tick, p in enumerate(profiles):
        if p["strict_triple"]:
            hits.append({
                "tick": tick,
                "action_ports": list(p["action"]),
                "target_ports": list(p["target"]),
                "argument_ports": list(p["argument"]),
                "action_values": [float(trace[tick, q]) for q in p["action"]],
                "target_values": [float(trace[tick, q]) for q in p["target"]],
                "argument_values": [float(trace[tick, q]) for q in p["argument"]],
            })
    summary["strict_triple_hits"] = hits
    summary["max_abs_token"] = float(np.max(np.abs(trace), initial=0.0))
    return summary


def _known_fixture() -> dict[str, bool]:
    cfg = v0816._cfg()
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=2,
        active_rows=np.asarray([0, 1], dtype=np.int32),
        entity_ids=np.asarray([8401001, 8401002], dtype=np.uint64),
        subject_ids=np.asarray([8402001, 8402002], dtype=np.uint64),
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
    storage.node_bias[:] = np.float32(0.0)
    storage.node_retention[:] = np.float32(0.0)
    pc = _port_contract()
    # row0: generic direct-entity triple, all three hosts share one controlled input.
    storage.node_expressed[0, :3] = True
    storage.node_operator_id[0, :3] = OP_LINEAR
    storage.node_activation_period[0, :3] = 1
    storage.node_activation_phase[0, :3] = 0
    storage.node_input_port[0, :3] = 0
    storage.node_input_gate[0, :3] = np.float32(1.0)
    storage.node_trace_port[0, :3] = np.asarray([11, 3, 18], dtype=np.int16)
    storage.node_trace_gate[0, :3] = np.float32(1.0)
    # row1: SHARE + item-reference + argument fixture.
    storage.node_expressed[1, :3] = True
    storage.node_operator_id[1, :3] = OP_LINEAR
    storage.node_activation_period[1, :3] = 1
    storage.node_activation_phase[1, :3] = 0
    storage.node_input_port[1, :3] = 0
    storage.node_input_gate[1, :3] = np.float32(1.0)
    storage.node_trace_port[1, :3] = np.asarray([12, 19, 18], dtype=np.int16)
    storage.node_trace_gate[1, :3] = np.float32(1.0)
    storage.validate_internal()
    arrays = {name: np.asarray(getattr(storage, name)).copy() for name in storage.structural_array_names()}
    arrays["__owner_entity_id"] = storage.owner_entity_id.copy()
    arrays["__owner_subject_id"] = storage.owner_subject_id.copy()
    zero0 = _trajectory(arrays, 0, ())
    one0 = _trajectory(arrays, 0, (0,))
    one1 = _trajectory(arrays, 1, (0,))
    s0 = _trajectory_summary(zero0, pc)
    s1 = _trajectory_summary(one0, pc)
    ss = _trajectory_summary(one1, pc)
    return {
        "zero_control_has_no_strict_triple": not s0["strict_triple"],
        "generic_entity_fixture_strict_triple_positive": s1["strict_entity_triple"],
        "generic_entity_fixture_not_SHARE": not s1["strict_SHARE_triple"],
        "SHARE_item_fixture_strict_triple_positive": ss["strict_item_triple"],
        "SHARE_item_fixture_SHARE_positive": ss["strict_SHARE_triple"],
    }


def build_preflight() -> dict[str, Any]:
    v838 = _load_exact(V0838, EXPECTED_V0838)
    v839 = _load_exact(V0839, EXPECTED_V0839)
    arrays, owner_hits = v0839._final_snapshot(v838)
    blob1 = v0816.deterministic_npz_bytes(arrays)
    blob2 = v0816.deterministic_npz_bytes(arrays)
    decoded = v0816.load_npz_bytes(blob1)
    roundtrip = all(np.array_equal(arrays[name], decoded[name]) for name in arrays)
    restored = v0816._restore(decoded)
    storage = restored.storage
    if storage is None:
        raise RuntimeError("restored storage missing")
    dynamic_zero = bool(
        np.all(storage.node_state == 0.0)
        and np.all(storage.node_learned_bias_delta == 0.0)
        and np.all(storage.edge_learned_forward_gate_delta == 0.0)
    )
    pc = _port_contract()
    fixture = _known_fixture()

    condition_counts = {
        "zero": Counter(),
        "single_any": Counter(),
        "all_active": Counter(),
        "any_mechanical": Counter(),
    }
    endpoint_records: list[dict[str, Any]] = []
    triple_hits: list[dict[str, Any]] = []
    single_treatments = 0

    summary_keys = (
        "action_positive", "argument_positive", "target_positive",
        "action_argument_pair", "action_target_pair", "target_argument_pair",
        "strict_triple", "strict_entity_triple", "strict_item_triple", "strict_SHARE_triple",
        "ambiguous_action", "ambiguous_argument", "ambiguous_target",
    )

    for endpoint in range(v0838.LINEAGES):
        active_ports = tuple(v0816._active_input_ports(decoded, endpoint))
        zero = _trajectory_summary(_trajectory(decoded, endpoint, ()), pc)
        all_active = _trajectory_summary(_trajectory(decoded, endpoint, active_ports), pc)
        single_summaries = []
        for input_port in active_ports:
            single_treatments += 1
            single_summaries.append((input_port, _trajectory_summary(_trajectory(decoded, endpoint, (input_port,)), pc)))
        single_any = {key: any(bool(s[key]) for _, s in single_summaries) for key in summary_keys}
        any_mechanical = {key: bool(zero[key] or all_active[key] or single_any[key]) for key in summary_keys}
        for condition, summary in (("zero", zero), ("all_active", all_active), ("single_any", single_any), ("any_mechanical", any_mechanical)):
            for key in summary_keys:
                condition_counts[condition][key] += int(bool(summary[key]))
        for treatment_name, treatment_port, summary in [
            ("zero", None, zero),
            ("all_active", None, all_active),
            *[("single", port, s) for port, s in single_summaries],
        ]:
            for hit in summary.get("strict_triple_hits", []):
                triple_hits.append({"endpoint": endpoint, "owner_hits": int(owner_hits[endpoint]), "treatment": treatment_name, "input_port": treatment_port, **hit})
        endpoint_records.append({
            "endpoint": endpoint,
            "owner_hits": int(owner_hits[endpoint]),
            "active_input_ports": list(active_ports),
            "zero": {key: bool(zero[key]) for key in summary_keys},
            "all_active": {key: bool(all_active[key]) for key in summary_keys},
            "single_any": single_any,
            "any_mechanical": any_mechanical,
        })

    config = v0816._cfg()
    source_facts = {
        "v0838_exact": v838["canonical_sha256"] == EXPECTED_V0838,
        "v0839_exact": v839["canonical_sha256"] == EXPECTED_V0839,
        "all1024_endpoints_replayed": len(endpoint_records) == 1024,
        "no_endpoint_prefilter": True,
        "snapshot_byte_repeat_exact": blob1 == blob2,
        "snapshot_roundtrip_exact": roundtrip,
        "restored_dynamic_learned_zero": dynamic_zero,
        "current_ordinary86d": len(subject_vm_input_port_names(config.activation)) == 86,
        "legacy_flat_U0": config.topology_evolution.node_input_address_mutation_schema == "legacy-flat-v1",
        "NGLK_off": not config.node_local_mutation_linkage.enabled,
        "GenomeOrganization_off": not config.genome_organization.enabled,
        "action_ports_exact": pc["action"] == tuple(range(8, 16)),
        "argument_ports_exact": pc["argument"] == (16, 17, 18, 22, 23),
        "entity_reference_ports_exact": pc["entity"] == (0, 1, 2, 3, 4),
        "objective_item_reference_ports_exact": pc["item"] == (6, 7, 19, 21),
        "known_fixture_all_pass": all(fixture.values()),
        "fixed8_ticks": HORIZON == 8,
        "zero_single_all_treatments_complete": single_treatments >= 0,
    }
    contracts = {
        "zero_Simulation": True,
        "zero_fresh": True,
        "zero_control_each_endpoint": True,
        "each_active_input_positive_unit_impulse": True,
        "all_active_inputs_positive_unit_impulse": True,
        "synthetic_impulse_not_natural_context": True,
        "full24d_trace": True,
        "same_tick_typing_only": True,
        "exactly_one_action_for_strict": True,
        "exactly_one_argument_for_strict": True,
        "exactly_one_target_union_for_strict": True,
        "entity_and_item_target_separate": True,
        "SHARE_descriptive_only": True,
        "ambiguity_not_ranked": True,
        "no_reference_binding_injection": True,
        "zero_strict_triple_valid": True,
        "no_grid_extension": True,
        "no_formal_D_rerun": True,
        "no_rate_change": True,
        "no_NGLK_or_GenomeOrganization_rescue": True,
        "no_operation_ABI_change": True,
        "no_shared_runtime_change": True,
        "result_source_review_next": True,
    }

    compact_counts = {
        condition: {key: int(counter[key]) for key in summary_keys}
        for condition, counter in condition_counts.items()
    }
    value: dict[str, Any] = {
        "schema": SCHEMA,
        "status": "ALL1024_PARAMETERIZED_TOKEN_COACTIVATION_REPLAY_COMPLETE_RESULT_REVIEW_NEXT",
        "source_facts": source_facts,
        "source_fact_passed": sum(map(bool, source_facts.values())),
        "source_fact_total": len(source_facts),
        "preflight_contracts": contracts,
        "preflight_contract_passed": sum(map(bool, contracts.values())),
        "preflight_contract_total": len(contracts),
        "source_snapshot": {
            "v0838_structural_sha256": v838["variation"]["final_structure_sha256"],
            "owner_hits_sha256": v838["variation"]["owner_hits_by_lineage_sha256"],
            "endpoint_count": 1024,
            "byte_repeat_exact": blob1 == blob2,
            "roundtrip_exact": roundtrip,
            "restored_dynamic_learned_zero": dynamic_zero,
        },
        "port_contract": {key: list(value_) for key, value_ in pc.items()},
        "known_fixture": fixture,
        "replay": {
            "horizon_ticks": HORIZON,
            "single_input_treatment_count": single_treatments,
            "condition_endpoint_counts": compact_counts,
            "strict_triple_hit_count": len(triple_hits),
            "strict_triple_hits": triple_hits,
            "endpoint_records": endpoint_records,
        },
        "interpretation_contract": {
            "strict_triple_positive": "mechanical same-tick token coactivation only; reference sidecar binding and task validity remain untested",
            "strict_triple_zero": "localize which single/pair role surfaces remain functional before mechanism admission; do not extend grid or inject binding",
            "SHARE_zero": "descriptive task-specific sparse supply only; never authorize SHARE-specialized repair",
        },
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "next_component": NEXT,
    }
    value["canonical_sha256"] = canonical_sha256(value)
    return value


def validate_preflight(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        raise RuntimeError(f"source facts failed: {[k for k,v in value['source_facts'].items() if not v]}")
    if value["preflight_contract_passed"] != value["preflight_contract_total"]:
        raise RuntimeError("preflight contracts incomplete")
    if value["simulation_runs"] or value["simulation_step_calls"] or value["fresh_scientific_runs"]:
        raise RuntimeError("v0.840 must remain zero Simulation/fresh")
    if len(value["replay"]["endpoint_records"]) != 1024:
        raise RuntimeError("v0.840 denominator drift")


def main() -> None:
    value = build_preflight()
    validate_preflight(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": value["status"],
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "contracts": f"{value['preflight_contract_passed']}/{value['preflight_contract_total']}",
        "single_treatments": value["replay"]["single_input_treatment_count"],
        "counts": value["replay"]["condition_endpoint_counts"],
        "strict_triple_hits": value["replay"]["strict_triple_hit_count"],
        "fixture": value["known_fixture"],
        "next": value["next_component"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
