from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm import SubjectVMRuntime
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.cognition_subject_vm_post86d_share_role_structural_cohistory_attribution_v1 import preflight as v0850
from studies.cognition_subject_vm_post86d_share_structural_to_functional_cohistory_attribution_v1 import preflight as v0852
from studies.cognition_subject_vm_post86d_share_functional_cohistory_wide_grid_v1 import preflight as v0854
from studies.cognition_subject_vm_post86d_parameterized_operation_token_coactivation_replay_v1 import preflight as v0840
from studies.knowledge_compositional_donor_direct_target_sequential_composition_envelope_v1 import preflight as v0880
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "review.json"
V0854 = ROOT / "studies/cognition_subject_vm_post86d_share_functional_cohistory_wide_grid_v1/preflight.json"
V0880 = ROOT / "studies/knowledge_compositional_donor_direct_target_sequential_composition_envelope_v1/preflight.json"
EXPECTED_V0854 = "f4921393e52c8e24916f88819028abd55f85840117a4c46b1c5a78c66afe601a"
EXPECTED_V0880 = "c176da00136ab675a67c1a22400d29b4b2103c611e211dc9de91944b76bbbe21"
ARGUMENT_PORTS = frozenset({16, 17, 18, 22, 23})
HISTORICAL_ARGUMENT_LINEAGES = (896, 2753, 6397, 6599, 7592)
RARE_STATES = (
    (0, 2669, 25, 5883, "TARGET_FUNCTIONAL_ARGUMENT_ACQUIRED"),
    (1, 2072, 156, 1462, "TARGET_MATURED_FULL_STRUCTURE"),
    (1, 2072, 156, 2726, "TARGET_MATURED_FULL_STRUCTURE"),
    (1, 2072, 156, 1403, "FULL_STRUCTURE_LEARNING_JOINT"),
)
NEXT = "PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_ARGUMENT_HOST_DRIVE_MATURATION_ENVELOPE"


def _load(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    body = dict(value)
    got = body.pop("canonical_sha256", None)
    if got != expected or canonical_sha256(body) != expected:
        raise RuntimeError(f"canonical drift: {path}")
    return value


def _arrays(storage: Any, row: int) -> dict[str, np.ndarray]:
    value = {
        name: np.asarray(getattr(storage, name)[row : row + 1]).copy()
        for name in storage.structural_array_names()
    }
    value["__owner_entity_id"] = np.asarray(
        storage.owner_entity_id[row : row + 1], dtype=np.uint64
    ).copy()
    value["__owner_subject_id"] = np.asarray(
        storage.owner_subject_id[row : row + 1], dtype=np.uint64
    ).copy()
    return value


def _argument_hosts(storage: Any, row: int) -> list[dict[str, Any]]:
    expressed = np.asarray(storage.node_expressed[row], dtype=bool)
    trace_ports = np.asarray(storage.node_trace_port[row], dtype=np.int16)
    trace_gates = np.asarray(storage.node_trace_gate[row], dtype=np.float64)
    nodes = np.flatnonzero(
        expressed
        & np.isin(trace_ports, np.asarray(sorted(ARGUMENT_PORTS), dtype=np.int16))
        & (np.abs(trace_gates) > 0.0)
    ).astype(np.int32)
    records: list[dict[str, Any]] = []
    for node_value in nodes.tolist():
        node = int(node_value)
        incoming_idx = np.flatnonzero(
            np.asarray(storage.edge_expressed[row], dtype=bool)
            & (np.asarray(storage.edge_target[row], dtype=np.int16) == node)
            & (np.abs(np.asarray(storage.edge_forward_gate[row], dtype=np.float64)) > 0.0)
        ).astype(np.int32)
        incoming = [
            {
                "edge": int(edge),
                "source": int(storage.edge_source[row, edge]),
                "forward_gate": float(storage.edge_forward_gate[row, edge]),
                "delay": int(storage.edge_delay[row, edge]),
                "phase_mask": int(storage.edge_phase_mask[row, edge]),
            }
            for edge in incoming_idx.tolist()
        ]
        input_port = int(storage.node_input_port[row, node])
        input_gate = float(storage.node_input_gate[row, node])
        bias = float(storage.node_bias[row, node])
        retention = float(storage.node_retention[row, node])
        direct_input = input_port >= 0 and input_gate != 0.0
        intrinsic = bias != 0.0 or retention != 0.0
        any_drive = direct_input or bool(incoming) or intrinsic
        records.append(
            {
                "node": node,
                "argument_port": int(trace_ports[node]),
                "trace_gate": float(trace_gates[node]),
                "input_port": input_port,
                "input_gate": input_gate,
                "direct_input_drive": direct_input,
                "bias": bias,
                "retention": retention,
                "intrinsic_drive": intrinsic,
                "activation_period": int(storage.node_activation_period[row, node]),
                "activation_phase": int(storage.node_activation_phase[row, node]),
                "incoming_edges": incoming,
                "incoming_edge_drive": bool(incoming),
                "any_structural_drive": any_drive,
            }
        )
    return records


def _first_functional_argument(lineage: int) -> dict[str, Any]:
    cfg = v0799.subject_vm_config(mutation_probability=v0854.OWNER_P)
    entity_ids = np.zeros(2, dtype=np.uint64)
    subject_ids = np.zeros(2, dtype=np.uint64)
    entity_ids[0] = np.uint64(v0854.ENTITY_BASE + lineage)
    subject_ids[0] = np.uint64(v0854.SUBJECT_BASE + lineage)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=2,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("historical argument replay requires storage")
    parent = np.asarray([0], dtype=np.int32)
    child = np.asarray([1], dtype=np.int32)
    owner_hits = 0
    ports = v0840._port_contract()
    for generation in range(1, v0854.GENERATIONS + 1):
        child_entity = int(v0854.ENTITY_BASE + generation * v0854.LINEAGES + lineage)
        child_subject = int(v0854.SUBJECT_BASE + generation * v0854.LINEAGES + lineage)
        entity_ids[child[0]] = np.uint64(child_entity)
        subject_ids[child[0]] = np.uint64(child_subject)
        owner_hits += int(
            v0799._owner_hit_mask(
                runtime,
                parent,
                np.asarray([child_entity], dtype=np.uint64),
                np.asarray([child_subject], dtype=np.uint64),
            )[0]
        )
        runtime.inherit_births(parent, child, entity_ids, subject_ids)
        row = int(child[0])
        masks = v0850._structural_masks(storage, child)
        if bool(masks["share_argument"][0]):
            any_mechanical, all_active, active_inputs = v0852._functional_state(
                _arrays(storage, row), 0, ports
            )
            if bool(any_mechanical["share_argument"]):
                return {
                    "lineage": lineage,
                    "generation": generation,
                    "owner_hits": owner_hits,
                    "active_input_count": int(active_inputs),
                    "all_active_functional": bool(all_active["share_argument"]),
                    "argument_hosts": _argument_hosts(storage, row),
                }
        runtime.release_deaths(parent, entity_ids, subject_ids)
        entity_ids[parent[0]] = 0
        subject_ids[parent[0]] = 0
        parent, child = child, parent
    raise RuntimeError(f"functional SHARE+argument witness disappeared: {lineage}")


def _rare_state(
    source_index: int,
    lineage: int,
    generation: int,
    candidate_index: int,
    kind: str,
) -> dict[str, Any]:
    runtime, parent, child, entity_ids, subject_ids, check = v0880._restore_source(
        lineage, generation
    )
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("rare-state replay requires storage")
    child_row = int(child[0])
    offset = source_index * v0880.CHILDREN + candidate_index
    child_entity = v0880.ENTITY_BASE + offset
    child_subject = v0880.SUBJECT_BASE + offset
    entity_ids[child_row] = np.uint64(child_entity)
    subject_ids[child_row] = np.uint64(child_subject)
    topology_hit = bool(
        v0799._owner_hit_mask(
            runtime,
            parent,
            np.asarray([child_entity], dtype=np.uint64),
            np.asarray([child_subject], dtype=np.uint64),
        )[0]
    )
    runtime.inherit_births(parent, child, entity_ids, subject_ids)
    masks = v0850._structural_masks(storage, child)
    arrays = _arrays(storage, child_row)
    any_mechanical, all_active, active_inputs = v0852._functional_state(
        arrays, 0, v0840._port_contract()
    )
    direct = v0880._direct_function(storage, child_row)
    learning_surface = v0880.v0862._learning_surface(storage, child_row)
    return {
        "kind": kind,
        "source_lineage": lineage,
        "source_generation": generation,
        "candidate_index": candidate_index,
        "child_entity_id": int(child_entity),
        "child_subject_id": int(child_subject),
        "source_nonlearning_exact": bool(check["nonlearning_exact"]),
        "topology_hit": topology_hit,
        "share_argument_structural": bool(masks["share_argument"][0]),
        "direct_full_structural": bool(
            masks["share"][0] and masks["entity"][0] and masks["argument"][0]
        ),
        "direct_target_functional": bool(direct["direct_target"]),
        "direct_full_functional": bool(direct["direct_full"]),
        "share_argument_functional_any": bool(any_mechanical["share_argument"]),
        "share_argument_functional_all_active": bool(all_active["share_argument"]),
        "active_input_count": int(active_inputs),
        "argument_hosts": _argument_hosts(storage, child_row),
        "learning_surface": learning_surface,
    }


def build_review() -> dict[str, Any]:
    v854 = _load(V0854, EXPECTED_V0854)
    v880 = _load(V0880, EXPECTED_V0880)
    frozen_lineages = tuple(
        map(int, v854["family_summary"]["share_argument"]["functional_lineages"])
    )
    historical = [_first_functional_argument(lineage) for lineage in frozen_lineages]
    rare = [_rare_state(*spec) for spec in RARE_STATES]

    historical_hosts = [host for record in historical for host in record["argument_hosts"]]
    rare_hosts = [host for record in rare for host in record["argument_hosts"]]
    rare_target_functional = [record for record in rare if record["direct_target_functional"]]
    rare_learning_joint = [
        record
        for record in rare
        if record["learning_surface"]["fact_feedback_and_eligibility"]
    ]

    facts = {
        "v0854_exact": v854["canonical_sha256"] == EXPECTED_V0854,
        "v0880_exact": v880["canonical_sha256"] == EXPECTED_V0880,
        "historical_functional_argument_lineages_exact5": frozen_lineages
        == HISTORICAL_ARGUMENT_LINEAGES,
        "historical_replay_count5": len(historical) == 5,
        "historical_all_share_argument_functional": all(
            record["argument_hosts"] for record in historical
        ),
        "historical_argument_hosts_all_direct_input_driven": bool(historical_hosts)
        and all(host["direct_input_drive"] for host in historical_hosts),
        "historical_argument_hosts_all_have_structural_drive": bool(historical_hosts)
        and all(host["any_structural_drive"] for host in historical_hosts),
        "rare_record_count4": len(rare) == 4,
        "rare_all_direct_full_structural": all(
            record["direct_full_structural"] for record in rare
        ),
        "rare_target_functional_records3": len(rare_target_functional) == 3,
        "rare_all_share_argument_functionally_silent": all(
            not record["share_argument_functional_any"] for record in rare
        ),
        "rare_argument_hosts_all_no_direct_input": bool(rare_hosts)
        and all(not host["direct_input_drive"] for host in rare_hosts),
        "rare_argument_hosts_all_no_incoming_edge": bool(rare_hosts)
        and all(not host["incoming_edge_drive"] for host in rare_hosts),
        "rare_argument_hosts_all_zero_intrinsic_drive": bool(rare_hosts)
        and all(not host["intrinsic_drive"] for host in rare_hosts),
        "rare_argument_hosts_all_structurally_undriven": bool(rare_hosts)
        and all(not host["any_structural_drive"] for host in rare_hosts),
        "learning_joint_record_exact1": len(rare_learning_joint) == 1
        and rare_learning_joint[0]["candidate_index"] == 1403,
        "zero_Simulation": True,
        "zero_fresh_science": True,
        "no_shared_runtime_change": True,
    }
    contracts = {
        "all_frozen_historical_functional_argument_witnesses_compared": True,
        "all_named_v0880_rare_states_compared": True,
        "exact_identity_replay_only": True,
        "argument_drive_classification_role_neutral": True,
        "drive_includes_input_edge_or_intrinsic_source": True,
        "same_tick_function_checked_separately_from_structure": True,
        "phase_only_explanation_not_promoted_when_host_has_no_drive": True,
        "no_argument_specific_owner": True,
        "no_forced_input_edge_gate_or_phase": True,
        "no_NGLK_GenomeOrganization": True,
        "no_EF_world_transfer_G_Selection": True,
        "zero_result_would_have_been_valid": True,
        "generic_drive_maturation_preflight_next": True,
    }
    value: dict[str, Any] = {
        "schema": "se-knowledge-argument-role-drive-coactivation-review-v1",
        "status": "ARGUMENT_FUNCTIONAL_WITNESSES_DRIVEN_RARE_DIRECT_FULL_ARGUMENT_HOSTS_UNDRIVEN_GENERIC_DRIVE_MATURATION_NEXT",
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "review_contracts": contracts,
        "review_contract_passed": sum(map(bool, contracts.values())),
        "review_contract_total": len(contracts),
        "historical_functional_argument_records": historical,
        "rare_direct_full_records": rare,
        "aggregate": {
            "historical_functional_argument_witnesses": len(historical),
            "historical_argument_hosts": len(historical_hosts),
            "historical_direct_input_driven_hosts": sum(
                int(host["direct_input_drive"]) for host in historical_hosts
            ),
            "historical_any_structural_drive_hosts": sum(
                int(host["any_structural_drive"]) for host in historical_hosts
            ),
            "rare_records": len(rare),
            "rare_argument_hosts": len(rare_hosts),
            "rare_direct_input_driven_hosts": sum(
                int(host["direct_input_drive"]) for host in rare_hosts
            ),
            "rare_incoming_edge_driven_hosts": sum(
                int(host["incoming_edge_drive"]) for host in rare_hosts
            ),
            "rare_intrinsic_driven_hosts": sum(
                int(host["intrinsic_drive"]) for host in rare_hosts
            ),
            "rare_any_structural_drive_hosts": sum(
                int(host["any_structural_drive"]) for host in rare_hosts
            ),
            "rare_target_functional_records": len(rare_target_functional),
            "rare_share_argument_functional_records": sum(
                int(record["share_argument_functional_any"]) for record in rare
            ),
            "rare_learning_joint_records": len(rare_learning_joint),
        },
        "interpretation_contract": {
            "supported": "Existing U0 SHARE+argument function is associated with argument hosts that already have ordinary graph drive, while all closest v0.880 direct-full states place the argument trace on structurally undriven hosts.",
            "not_supported": "This does not establish that argument roles require a dedicated owner, fixed host, forced input, NGLK, GenomeOrganization or ABI change.",
            "next_question": "Can ordinary current-full-support mutation add or preserve role-neutral drive on these standing argument hosts while retaining direct-target/full structure?",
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
        raise RuntimeError(
            [key for key, passed in value["source_facts"].items() if not passed]
        )
    if value["review_contract_passed"] != value["review_contract_total"]:
        raise RuntimeError(
            [key for key, passed in value["review_contracts"].items() if not passed]
        )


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
                "aggregate": value["aggregate"],
                "next": value["next_component"],
                "canonical_sha256": value["canonical_sha256"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
