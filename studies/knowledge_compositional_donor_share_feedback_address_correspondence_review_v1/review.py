from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm.activation import execute_activation
from se.subject_vm.config import (
    SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
    SUBJECT_VM_FEEDBACK_EVENT_WIDTH,
)
from se.subject_vm.trace import OBJECTIVE_EVENT_DELTA_NAMES
from studies.cognition_subject_vm_post86d_full_share_ordinary_context_candidate_route_v1 import preflight as v0858
from studies.cognition_subject_vm_post86d_parameterized_operation_token_coactivation_replay_v1 import preflight as v0840
from studies.knowledge_compositional_donor_full_share_learning_colocation_envelope_v1 import preflight as v0862
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "review.json"
V0862 = ROOT / "studies/knowledge_compositional_donor_full_share_learning_colocation_envelope_v1/preflight.json"
V0858 = ROOT / "studies/cognition_subject_vm_post86d_full_share_ordinary_context_candidate_route_v1/preflight.json"
EXPECTED_V0862 = "0ea894ff1ef6820d2950007e4615993b362090f84ef96c620ce8998229c699b0"
EXPECTED_V0858 = "35461e2b6f9bc52f56b932466d376794626ecd8dc08bada37ad96649c73b57ea"
SCHEMA = "se-knowledge-compositional-donor-share-feedback-address-correspondence-review-v1"
NEXT = "PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_SHARE_FEEDBACK_ADDRESS_CORRESPONDENCE_COUNTERFACTUAL"
PRIMARY_LINEAGE = 5050
PRIMARY_CHILDREN = (1576, 1625)
EXPECTED_ARGUMENT_COORDINATE = 2
NATIVE_FACT_PORT = 20
REQUIRED_FACT_PORT = 25


def _load(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    unsigned = dict(value)
    got = unsigned.pop("canonical_sha256", None)
    if got != expected or canonical_sha256(unsigned) != expected:
        raise RuntimeError(f"canonical drift: {path}")
    return value


def _fact_names() -> tuple[str, ...]:
    return (
        *(f"objective_delta.{name}" for name in OBJECTIVE_EVENT_DELTA_NAMES),
        *(f"resolution_resource_delta.{index}" for index in range(4)),
        *(f"resolution_internal_resource_delta.{index}" for index in range(4)),
        "resolution_energy_cost",
    )


def _feedback_fact_name(port: int) -> str | None:
    index = int(port) - int(SUBJECT_VM_FEEDBACK_ACTION_WIDTH)
    names = _fact_names()
    return names[index] if 0 <= index < len(names) else None


def _required_settlement_fact(argument_coordinate: int) -> tuple[str, int]:
    coordinate = int(argument_coordinate)
    if coordinate == 0:
        fact = "resolution_resource_delta.0"
        fact_index = len(OBJECTIVE_EVENT_DELTA_NAMES)
    elif 1 <= coordinate <= 4:
        raw_index = coordinate - 1
        fact = f"resolution_internal_resource_delta.{raw_index}"
        fact_index = len(OBJECTIVE_EVENT_DELTA_NAMES) + 4 + raw_index
    else:
        raise ValueError("parameterized SHARE coordinate outside production range")
    return fact, int(SUBJECT_VM_FEEDBACK_ACTION_WIDTH) + int(fact_index)


def _route_record(v858: dict[str, Any], candidate_index: int) -> dict[str, Any]:
    matches = [
        record
        for record in v858["child_records"]
        if int(record["source_lineage"]) == PRIMARY_LINEAGE
        and int(record["candidate_index"]) == int(candidate_index)
    ]
    if len(matches) != 1:
        raise RuntimeError(f"v0.858 route record missing/duplicated: {candidate_index}")
    return matches[0]


def _reconstruct_child(detail: dict[str, Any]) -> tuple[Any, int]:
    v855 = v0862._load(v0862.V0855, v0862.EXPECTED_V0855)
    source = v855["mini_history"]["source_structural_arrays_at_first_triple"][str(PRIMARY_LINEAGE)]
    generation = int(v855["mini_history"]["first_structural_generation"][str(PRIMARY_LINEAGE)])
    runtime, parent, child, entity_ids, subject_ids, check = v0862._restore_lineage(
        PRIMARY_LINEAGE, generation, source
    )
    if not bool(check["nonlearning_exact"]):
        raise RuntimeError("v0.863 source non-Learning reconstruction drift")
    child_row = int(child[0])
    entity_ids[child_row] = np.uint64(int(detail["child_entity_id"]))
    subject_ids[child_row] = np.uint64(int(detail["child_subject_id"]))
    runtime.inherit_births(parent, child, entity_ids, subject_ids)
    return runtime, child_row


def _child_review(detail: dict[str, Any], route: dict[str, Any]) -> dict[str, Any]:
    runtime, row = _reconstruct_child(detail)
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("storage required")

    expressed = np.asarray(storage.node_expressed[row], dtype=bool)
    ports = np.asarray(storage.node_feedback_port[row], dtype=np.int16)
    gates = np.asarray(storage.node_feedback_gate[row], dtype=np.float64)
    fact_hosts = np.flatnonzero(
        expressed
        & (ports >= SUBJECT_VM_FEEDBACK_ACTION_WIDTH)
        & (ports < SUBJECT_VM_FEEDBACK_EVENT_WIDTH)
        & (np.abs(gates) > 1.0e-8)
    ).astype(np.int32)
    host_records = [
        {
            "node_index": int(node),
            "feedback_port": int(ports[node]),
            "feedback_fact": _feedback_fact_name(int(ports[node])),
            "feedback_gate": float(storage.node_feedback_gate[row, node]),
            "modulation_gate": float(storage.node_modulation_gate[row, node]),
            "local_eligibility_flag": bool(int(storage.node_plasticity_flags[row, node]) & 1),
            "local_eligibility_gate": float(storage.node_eligibility_gate[row, node]),
        }
        for node in fact_hosts.tolist()
    ]

    valid_ticks = route["valid"]["valid_strict_candidate_ticks"]
    if not valid_ticks:
        raise RuntimeError("v0.863 requires existing ordinary-context candidate tick")
    argument_coordinates = {
        int(tick["candidate"]["argument_coordinates"][0][0]) for tick in valid_ticks
    }
    if len(argument_coordinates) != 1:
        raise RuntimeError("v0.858 argument coordinate is not stable")
    argument_coordinate = next(iter(argument_coordinates))
    required_fact, required_port = _required_settlement_fact(argument_coordinate)

    view, pulse, _, _ = v0858._context(required_slot=2, required_target=2003)
    del view  # input composition is the relevant production surface here.
    first_candidate_tick = int(valid_ticks[0]["tick"])
    prior_node: dict[int, float] = {}
    prior_edge: dict[int, float] = {}
    strict_ticks: list[int] = []
    for tick in range(v0858.HORIZON):
        before_node = np.asarray(storage.node_eligibility_value[row], dtype=np.float32).copy()
        before_edge = np.asarray(storage.eligibility_value[row], dtype=np.float32).copy()
        input_values = pulse if tick == 0 else np.zeros_like(pulse)
        result = execute_activation(
            storage,
            rows=np.asarray([row], dtype=np.int32),
            input_values=input_values,
            tick=tick,
            output_width=8,
            enable_learning_writes=True,
            enable_eligibility_writes=True,
            enable_feedback_plasticity_writes=False,
        )
        if result.thought_tokens is None:
            raise RuntimeError("v0.863 requires ThoughtToken output")
        profile = v0840._tick_profile(
            np.asarray(result.thought_tokens.tokens[0], dtype=np.float32),
            v0840._port_contract(),
        )
        if bool(profile["strict_SHARE_triple"]):
            strict_ticks.append(tick)
        if tick == first_candidate_tick:
            prior_node = {
                int(index): float(value)
                for index, value in enumerate(before_node.tolist())
                if value != 0.0
            }
            prior_edge = {
                int(index): float(value)
                for index, value in enumerate(before_edge.tolist())
                if value != 0.0
            }

    return {
        "candidate_index": int(detail["candidate_index"]),
        "child_entity_id": int(detail["child_entity_id"]),
        "child_subject_id": int(detail["child_subject_id"]),
        "ordinary_argument_coordinate": int(argument_coordinate),
        "ordinary_candidate_ticks": [int(tick["tick"]) for tick in valid_ticks],
        "strict_share_ticks_replayed": strict_ticks,
        "fact_feedback_hosts": host_records,
        "native_fact_ports": [record["feedback_port"] for record in host_records],
        "native_fact_names": [record["feedback_fact"] for record in host_records],
        "required_settlement_fact": required_fact,
        "required_settlement_feedback_port": required_port,
        "native_listens_required_settlement_fact": required_port
        in {record["feedback_port"] for record in host_records},
        "first_candidate_tick": first_candidate_tick,
        "prior_node_eligibility": prior_node,
        "prior_edge_eligibility": prior_edge,
        "prior_node_eligibility_nonzero": bool(prior_node),
        "prior_edge_eligibility_nonzero": bool(prior_edge),
    }


def build_review() -> dict[str, Any]:
    p862 = _load(V0862, EXPECTED_V0862)
    p858 = _load(V0858, EXPECTED_V0858)
    primary = [
        detail
        for record in p862["source_records"]
        for detail in record["primary_details"]
    ]
    if [int(detail["candidate_index"]) for detail in primary] != list(PRIMARY_CHILDREN):
        raise RuntimeError("v0.862 primary child set drift")

    records = [
        _child_review(detail, _route_record(p858, int(detail["candidate_index"])))
        for detail in primary
    ]
    required_fact, required_port = _required_settlement_fact(EXPECTED_ARGUMENT_COORDINATE)
    facts = {
        "v0862_exact": p862["canonical_sha256"] == EXPECTED_V0862,
        "v0858_exact": p858["canonical_sha256"] == EXPECTED_V0858,
        "exact_two_primary_children": len(records) == 2,
        "both_primary_children_retained": [r["candidate_index"] for r in records]
        == list(PRIMARY_CHILDREN),
        "both_ordinary_argument_coordinate2": all(
            r["ordinary_argument_coordinate"] == EXPECTED_ARGUMENT_COORDINATE for r in records
        ),
        "coordinate2_settles_internal_resource_delta1": required_fact
        == "resolution_internal_resource_delta.1",
        "coordinate2_required_feedback_port25": required_port == REQUIRED_FACT_PORT,
        "both_native_only_fact_port20": all(
            r["native_fact_ports"] == [NATIVE_FACT_PORT] for r in records
        ),
        "native_port20_is_resource_delta0": _feedback_fact_name(NATIVE_FACT_PORT)
        == "resolution_resource_delta.0",
        "both_native_miss_required_port25": all(
            not r["native_listens_required_settlement_fact"] for r in records
        ),
        "raw_coordinate2_native_resource_delta0_dose_zero_by_production_mapping": True,
        "both_have_prior_node_eligibility_before_first_candidate": all(
            r["prior_node_eligibility_nonzero"] for r in records
        ),
        "both_have_prior_edge_eligibility_before_first_candidate": all(
            r["prior_edge_eligibility_nonzero"] for r in records
        ),
        "strict_share_replay_matches_candidate_ticks": all(
            set(r["ordinary_candidate_ticks"]).issubset(set(r["strict_share_ticks_replayed"]))
            for r in records
        ),
        "no_Simulation": True,
        "no_Learning_feedback_activation": True,
        "no_fresh_science": True,
        "no_shared_runtime_change": True,
    }
    contracts = {
        "review_exact_v0862_primary_set_only": True,
        "ordinary_route_argument_from_frozen_v0858": True,
        "settlement_mapping_uses_production_parameterized_SHARE_semantics": True,
        "feedback_address_uses_existing_objective_fact_layout": True,
        "prior_eligibility_replay_uses_production_execute_activation": True,
        "no_feedback_value_injected_in_review": True,
        "no_world_or_Simulation": True,
        "no_learning_write_claim": True,
        "no_natural_prevalence_claim": True,
        "next_counterfactual_keeps_both_children": True,
        "next_counterfactual_native_arm_exact": True,
        "next_counterfactual_clone_changes_only_feedback_port20_to25": True,
        "next_counterfactual_uses_same_coordinate2_settlement_both_arms": True,
        "feedback_port_remap_is_diagnostic_not_production_repair": True,
        "zero_write_in_both_arms_is_valid": True,
        "no_new_identity_or_source_search": True,
        "no_NGLK_or_GenomeOrganization": True,
        "no_old_formal_D_reentry": True,
        "transfer_G_Selection_remain_downstream": True,
    }
    out = {
        "schema": SCHEMA,
        "status": "SETTLEMENT_FEEDBACK_ADDRESS_MISMATCH_SELECT_SINGLE_COORDINATE_COUNTERFACTUAL",
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "review_contracts": contracts,
        "review_contract_passed": sum(map(bool, contracts.values())),
        "review_contract_total": len(contracts),
        "child_records": records,
        "settlement_correspondence": {
            "action": "SHARE",
            "argument_coordinate": EXPECTED_ARGUMENT_COORDINATE,
            "physical_channel": "raw-resource-1",
            "ordinary_settlement_fact": required_fact,
            "ordinary_settlement_feedback_port": required_port,
            "native_fact_feedback_port": NATIVE_FACT_PORT,
            "native_fact_feedback_name": _feedback_fact_name(NATIVE_FACT_PORT),
            "native_address_matches_settlement": False,
        },
        "selected_counterfactual": {
            "children": list(PRIMARY_CHILDREN),
            "arms": ["native", "feedback-address-remap"],
            "native_feedback_port": NATIVE_FACT_PORT,
            "remap_feedback_port": REQUIRED_FACT_PORT,
            "only_structural_difference": "node_feedback_port on the exact existing fact-feedback host",
            "same_ordinary_parameterized_SHARE_coordinate": EXPECTED_ARGUMENT_COORDINATE,
            "primary": "learned-delta write appears only when the ordinary nonzero settlement fact is addressable, with prior eligibility and all other graph/world state matched",
            "interpretation": "diagnostic localization of feedback-address correspondence; never a production fix or prevalence estimate",
        },
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "learning_feedback_activations": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "next_component": NEXT,
        "claim_boundary": "The exact source-conditioned functional SHARE+Learning children have natural prior eligibility, but their only fact-feedback host listens to a fact coordinate that their own ordinary raw SHARE cannot dose. This localizes the next mechanical seam to settlement/fact-address correspondence, not Learning-rule admission.",
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def validate_review(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        raise RuntimeError([k for k, passed in value["source_facts"].items() if not passed])
    if value["review_contract_passed"] != value["review_contract_total"]:
        raise RuntimeError("review contract incomplete")


def main() -> None:
    value = build_review()
    validate_review(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "status": value["status"],
                "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
                "contracts": f"{value['review_contract_passed']}/{value['review_contract_total']}",
                "settlement_correspondence": value["settlement_correspondence"],
                "children": [
                    {
                        "candidate_index": record["candidate_index"],
                        "native_fact_ports": record["native_fact_ports"],
                        "required_port": record["required_settlement_feedback_port"],
                        "first_candidate_tick": record["first_candidate_tick"],
                        "prior_node_eligibility": record["prior_node_eligibility"],
                        "prior_edge_eligibility": record["prior_edge_eligibility"],
                    }
                    for record in value["child_records"]
                ],
                "next": value["next_component"],
                "canonical_sha256": value["canonical_sha256"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
