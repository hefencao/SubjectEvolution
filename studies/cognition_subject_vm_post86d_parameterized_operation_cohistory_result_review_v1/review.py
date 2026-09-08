from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.cognition_subject_vm_post86d_parameterized_operation_role_cohistory_grid_v1 import preflight as v0838
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "review.json"
V0838 = ROOT / "studies/cognition_subject_vm_post86d_parameterized_operation_role_cohistory_grid_v1/preflight.json"
V0816 = ROOT / "studies/cognition_subject_vm_post86d_u0_all_endpoint_functional_replay_v1/preflight.json"
EXPECTED_V0838 = "4453184394bcb6e197c43e3ac6ac4195f24e46a0c5c4d133abe1130f28b7db7d"
EXPECTED_V0816 = "e83c5639f92e0ab987aa9357b3ad9d6e77f6ce09c3680c9c350f5a3d00b58052"
SCHEMA = "se-post86d-parameterized-operation-cohistory-result-review-v1"
NEXT = "PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_PARAMETERIZED_OPERATION_TOKEN_COACTIVATION_REPLAY"
WITNESS_LINEAGE = 94
EPS = 1.0e-8


def _load_exact(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    unsigned = dict(value)
    got = unsigned.pop("canonical_sha256", None)
    if got != expected or canonical_sha256(unsigned) != expected:
        raise RuntimeError(f"canonical drift: {path}")
    return value


def _final_snapshot(v838: dict[str, Any]) -> tuple[dict[str, np.ndarray], np.ndarray]:
    runtime, parent_rows, entity_ids, subject_ids = v0838._runtime(owner_probability=v0838.OWNER_P)
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("v0.839 witness review requires SubjectVM storage")
    child_rows = np.arange(v0838.LINEAGES, v0838.LINEAGES * 2, dtype=np.int32)
    owner_hits = np.zeros(v0838.LINEAGES, dtype=np.int16)
    for generation in range(1, v0838.GENERATIONS + 1):
        child_entities = np.arange(
            v0838.ENTITY_BASE + generation * v0838.LINEAGES,
            v0838.ENTITY_BASE + (generation + 1) * v0838.LINEAGES,
            dtype=np.uint64,
        )
        child_subjects = np.arange(
            v0838.SUBJECT_BASE + generation * v0838.LINEAGES,
            v0838.SUBJECT_BASE + (generation + 1) * v0838.LINEAGES,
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
    expected_sha = v838["variation"]["final_structure_sha256"]
    if v0799._structure_sha(structural) != expected_sha:
        raise RuntimeError("v0.838 final structure replay drift")
    structural["__owner_entity_id"] = np.asarray(storage.owner_entity_id[parent_rows], dtype=np.uint64).copy()
    structural["__owner_subject_id"] = np.asarray(storage.owner_subject_id[parent_rows], dtype=np.uint64).copy()
    return structural, owner_hits


def _host_record(arrays: dict[str, np.ndarray], lineage: int, trace_port: int) -> dict[str, Any]:
    expressed = np.asarray(arrays["node_expressed"][lineage], dtype=bool)
    ports = np.asarray(arrays["node_trace_port"][lineage], dtype=np.int16)
    gates = np.asarray(arrays["node_trace_gate"][lineage], dtype=np.float64)
    hosts = np.flatnonzero(expressed & (ports == int(trace_port)) & (np.abs(gates) > EPS)).astype(np.int32)
    if hosts.size != 1:
        raise RuntimeError(f"expected exactly one active host for trace port {trace_port}, got {hosts.tolist()}")
    node = int(hosts[0])
    edge_expressed = np.asarray(arrays["edge_expressed"][lineage], dtype=bool)
    edge_gates = np.asarray(arrays["edge_forward_gate"][lineage], dtype=np.float64)
    incoming = [
        int(edge)
        for edge in np.flatnonzero(edge_expressed & (np.abs(edge_gates) > EPS)).tolist()
        if int(arrays["edge_target"][lineage, edge]) == node
    ]
    input_port = int(arrays["node_input_port"][lineage, node])
    input_gate = float(arrays["node_input_gate"][lineage, node])
    bias = float(arrays["node_bias"][lineage, node])
    retention = float(arrays["node_retention"][lineage, node])
    return {
        "trace_port": int(trace_port),
        "node_index": node,
        "trace_gate": float(arrays["node_trace_gate"][lineage, node]),
        "input_port": input_port,
        "input_gate": input_gate,
        "direct_input_active": bool(input_port >= 0 and abs(input_gate) > EPS),
        "incoming_edge_indices": incoming,
        "incoming_edge_count": len(incoming),
        "bias": bias,
        "retention": retention,
        "fresh_zero_static_drive_absent": bool(
            not (input_port >= 0 and abs(input_gate) > EPS)
            and not incoming
            and abs(bias) <= EPS
        ),
    }


def build_review() -> dict[str, Any]:
    v838 = _load_exact(V0838, EXPECTED_V0838)
    v816 = _load_exact(V0816, EXPECTED_V0816)
    arrays, owner_hits = _final_snapshot(v838)
    witness = v838["variation"]["triple_witnesses"]
    if len(witness) != 1 or int(witness[0]["lineage_index"]) != WITNESS_LINEAGE:
        raise RuntimeError("v0.838 sole witness identity drift")
    ports = list(map(int, witness[0]["active_trace_ports"]))
    hosts = {str(port): _host_record(arrays, WITNESS_LINEAGE, port) for port in ports}
    target = hosts["19"]
    action = hosts["11"]
    argument = hosts["18"]

    facts = {
        "v0838_exact": v838["canonical_sha256"] == EXPECTED_V0838,
        "v0838_generic_triple_one": v838["variation"]["final_role_profile"]["action_argument_target_triple_sources"] == 1,
        "v0838_direct_entity_triple_zero": v838["variation"]["final_role_profile"]["action_argument_entity_triple_sources"] == 0,
        "v0838_SHARE_triple_zero": v838["variation"]["final_role_profile"]["share_argument_target_triple_sources"] == 0,
        "sole_witness_ports_11_18_19": ports == [11, 18, 19],
        "sole_witness_owner_hits5": int(owner_hits[WITNESS_LINEAGE]) == 5,
        "action_host_has_direct_or_edge_drive": bool(action["direct_input_active"] or action["incoming_edge_count"] > 0 or abs(action["bias"]) > EPS),
        "argument_host_has_direct_or_edge_drive": bool(argument["direct_input_active"] or argument["incoming_edge_count"] > 0 or abs(argument["bias"]) > EPS),
        "target_item19_host_fresh_zero_static_drive_absent": bool(target["fresh_zero_static_drive_absent"]),
        "v0816_exact": v816["canonical_sha256"] == EXPECTED_V0816,
        "v0816_all1024_replay_qualified": v816["functional_replay"]["endpoint_count"] == 1024,
        "v0816_known_fixture_all_pass": all(v816["known_fixture"].values()),
        "v0816_fresh_zero_restore": bool(v816["source_snapshot"]["restored_dynamic_learned_zero"]),
        "no_shared_runtime_needed_for_token_replay": True,
        "binding_is_downstream_of_target_token_formation": True,
    }

    options = {
        "extend_v0838_to_192_or_256": {
            "decision": "REJECT_RESULT_RESCUE",
            "reason": "128 generations were prospectively fixed and already answered generic structural coformation; extending after seeing SHARE=0 would become run-until-task-role-positive.",
        },
        "replay_only_lineage94": {
            "decision": "REJECT_AS_PRIMARY",
            "reason": "conditioning primary functional evidence on the sole structural triple would discard the1024 denominator and can miss dynamically coactivated role combinations not visible in the final static triple count.",
        },
        "inject_retained_item_or_live_target_before_token_test": {
            "decision": "DEFER",
            "reason": "the sole target-role host is fresh-zero undriven. Supplying an ObjectiveItem/live target before demonstrating a nonzero target-reference token would mix downstream binding assistance into the upstream token-formation question.",
        },
        "all1024_fresh_zero_token_coactivation_replay": {
            "decision": "SELECT",
            "reason": "v0.816 already qualifies exact endpoint restore and current-U0 full24D activation replay. Applying zero, each-active-input, and all-active-input synthetic treatments to the fixed v0.8381024 endpoints directly distinguishes structural role presence from same-activation token coexpression without world or shared-runtime changes.",
        },
        "add_binder_nglk_genomeorganization_or_operation_abi": {
            "decision": "REJECT_NOT_ADMITTED",
            "reason": "generic three-role structural coformation is already positive and no functional coactivation result yet demonstrates a missing mechanism.",
        },
    }

    contracts = {
        "next_uses_exact_v0838_all1024_endpoints": True,
        "no_positive_endpoint_prefilter": True,
        "current_u0_ordinary86d_legacy_flat": True,
        "NGLK_off": True,
        "GenomeOrganization_off": True,
        "fresh_zero_dynamic_restore": True,
        "fixed8_ticks": True,
        "zero_control_each_endpoint": True,
        "single_active_input_impulse_each_endpoint": True,
        "all_active_inputs_impulse_each_endpoint": True,
        "full24d_token_trace": True,
        "same_tick_role_coactivation_reported": True,
        "action_target_argument_exact_one_positive_decomposition": True,
        "direct_entity_vs_item_target_reported_separately": True,
        "SHARE_specific_count_descriptive_only": True,
        "no_reference_binding_injection_before_target_token_positive": True,
        "zero_coactivation_valid": True,
        "synthetic_impulse_not_natural_prevalence": True,
        "no_grid_extension": True,
        "no_formal_D_rerun": True,
        "no_new_mechanism": True,
        "no_shared_runtime_change": True,
        "D_transfer_G_selection_hold": True,
    }

    value: dict[str, Any] = {
        "schema": SCHEMA,
        "status": "GENERIC_THREE_ROLE_STRUCTURE_POSITIVE_TARGET_ROLE_FRESH_ZERO_UNDRIVEN_TOKEN_COACTIVATION_PREFLIGHT_NEXT",
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "witness_static_drive": {
            "lineage_index": WITNESS_LINEAGE,
            "owner_hits": int(owner_hits[WITNESS_LINEAGE]),
            "active_trace_ports": ports,
            "hosts": hosts,
            "interpretation": "Action11 and argument18 have ordinary/edge drive, while ObjectiveItem-reference19 host has no active input, incoming edge or bias; structural triple therefore does not imply a fresh-zero parameterized token.",
        },
        "v0816_replay_authority": {
            "canonical_sha256": v816["canonical_sha256"],
            "endpoint_count": v816["functional_replay"]["endpoint_count"],
            "functional_endpoint_count": v816["functional_replay"]["functional_endpoint_count"],
            "known_fixture": v816["known_fixture"],
            "restored_dynamic_learned_zero": v816["source_snapshot"]["restored_dynamic_learned_zero"],
        },
        "options": options,
        "review_contracts": contracts,
        "review_contract_passed": sum(map(bool, contracts.values())),
        "review_contract_total": len(contracts),
        "decision": {
            "next_p0": NEXT,
            "primary_denominator": 1024,
            "treatments": ["zero", "each-active-input-positive-unit-impulse", "all-active-inputs-positive-unit-impulse"],
            "horizon_ticks": 8,
            "trace_surface": "full24D ThoughtToken",
            "primary_question": "Does any fixed v0.838 U0 endpoint coactivate exactly-one Action, exactly-one target-reference and exactly-one argument token in the same activation under generic mechanical drive?",
            "reference_binding": "defer until a target-reference token is actually positive; do not inject a retained item/live target to manufacture upstream token formation",
            "new_mechanism_admitted": False,
            "formal_D_reentry": False,
            "shared_runtime_change": False,
        },
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "next_component": NEXT,
    }
    value["canonical_sha256"] = canonical_sha256(value)
    return value


def validate_review(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        failed = [key for key, ok in value["source_facts"].items() if not ok]
        raise RuntimeError(f"v0.839 source facts failed: {failed}")
    if value["review_contract_passed"] != value["review_contract_total"]:
        raise RuntimeError("v0.839 review contract incomplete")
    if value["simulation_runs"] or value["simulation_step_calls"] or value["fresh_scientific_runs"]:
        raise RuntimeError("v0.839 must remain zero Simulation/fresh")


def main() -> None:
    value = build_review()
    validate_review(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": value["status"],
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "contracts": f"{value['review_contract_passed']}/{value['review_contract_total']}",
        "witness": value["witness_static_drive"],
        "selected": value["options"]["all1024_fresh_zero_token_coactivation_replay"],
        "next": value["next_component"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
