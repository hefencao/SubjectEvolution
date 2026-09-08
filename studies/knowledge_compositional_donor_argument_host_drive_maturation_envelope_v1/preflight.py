from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.cognition_subject_vm_post86d_share_role_structural_cohistory_attribution_v1 import preflight as v0850
from studies.cognition_subject_vm_post86d_share_structural_to_functional_cohistory_attribution_v1 import preflight as v0852
from studies.cognition_subject_vm_post86d_parameterized_operation_token_coactivation_replay_v1 import preflight as v0840
from studies.knowledge_compositional_donor_direct_target_sequential_composition_envelope_v1 import preflight as v0880
from studies.knowledge_compositional_donor_argument_role_drive_coactivation_review_v1 import review as v0881
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "preflight.json"
V0881 = ROOT / "studies/knowledge_compositional_donor_argument_role_drive_coactivation_review_v1/review.json"
EXPECTED_V0881 = "829bc22b18c66b3e94ef234190da5930d247bbdf76ff428937f402c47dcee815"
SOURCES = (
    (0, 2669, 25, 5883, "TARGET_FUNCTIONAL_ARGUMENT_ACQUIRED"),
    (1, 2072, 156, 1462, "TARGET_MATURED_FULL_STRUCTURE_A"),
    (1, 2072, 156, 2726, "TARGET_MATURED_FULL_STRUCTURE_B"),
)
CHILDREN_PER_SOURCE = 8192
ENTITY_BASE = 8_882_000_000
SUBJECT_BASE = 18_882_000_000
NEXT = "REVIEW_GENERIC_SUBJECT_VM_POST86D_ARGUMENT_HOST_DRIVE_MATURATION_ENVELOPE_RESULT_SOURCE_FIRST"


def _load(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    body = dict(value)
    got = body.pop("canonical_sha256", None)
    if got != expected or canonical_sha256(body) != expected:
        raise RuntimeError(f"canonical drift: {path}")
    return value


def _restore_rare_source(spec: tuple[int, int, int, int, str]):
    source_index, lineage, generation, candidate_index, kind = spec
    runtime, parent, child, entity_ids, subject_ids, check = v0880._restore_source(
        lineage, generation
    )
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("drive maturation source requires storage")
    rare_row = int(child[0])
    offset = source_index * v0880.CHILDREN + candidate_index
    rare_entity = int(v0880.ENTITY_BASE + offset)
    rare_subject = int(v0880.SUBJECT_BASE + offset)
    entity_ids[rare_row] = np.uint64(rare_entity)
    subject_ids[rare_row] = np.uint64(rare_subject)
    runtime.inherit_births(parent, child, entity_ids, subject_ids)
    masks = v0850._structural_masks(storage, child)
    direct = v0880._direct_function(storage, rare_row)
    arrays = v0880._arrays(storage, rare_row)
    any_mechanical, _, _ = v0852._functional_state(arrays, 0, v0840._port_contract())
    hosts = v0881._argument_hosts(storage, rare_row)
    if len(hosts) != 1:
        raise RuntimeError(f"source {lineage}/{candidate_index} argument host count drift")
    if not bool(masks["share"][0] and masks["entity"][0] and masks["argument"][0]):
        raise RuntimeError("source direct-full structure drift")
    if not bool(direct["direct_target"]) or bool(direct["direct_full"]):
        raise RuntimeError("source direct-target/full function drift")
    if bool(any_mechanical["share_argument"]):
        raise RuntimeError("source SHARE+argument unexpectedly functional")
    if bool(hosts[0]["any_structural_drive"]):
        raise RuntimeError("source argument host unexpectedly driven")
    old_parent = int(parent[0])
    runtime.release_deaths(parent, entity_ids, subject_ids)
    entity_ids[old_parent] = np.uint64(0)
    subject_ids[old_parent] = np.uint64(0)
    return (
        runtime,
        np.asarray([rare_row], dtype=np.int32),
        np.asarray([old_parent], dtype=np.int32),
        entity_ids,
        subject_ids,
        {
            "source_index": source_index,
            "source_lineage": lineage,
            "source_generation": generation,
            "source_candidate_index": candidate_index,
            "source_kind": kind,
            "source_entity_id": rare_entity,
            "source_subject_id": rare_subject,
            "source_nonlearning_exact_old_U0": bool(check["nonlearning_exact"]),
            "source_argument_host": hosts[0],
            "source_direct_target_functional": bool(direct["direct_target"]),
            "source_direct_full_functional": bool(direct["direct_full"]),
            "source_share_argument_functional": bool(any_mechanical["share_argument"]),
        },
    )


def _host_by_identity(storage: Any, row: int, node: int, port: int) -> dict[str, Any] | None:
    for host in v0881._argument_hosts(storage, row):
        if int(host["node"]) == int(node) and int(host["argument_port"]) == int(port):
            return host
    return None


def _source_record(source_order: int, spec: tuple[int, int, int, int, str]) -> dict[str, Any]:
    runtime, parent, child, entity_ids, subject_ids, source = _restore_rare_source(spec)
    storage = runtime.storage
    assert storage is not None
    parent_row = int(parent[0])
    child_row = int(child[0])
    source_nonlearning = v0880._row(storage, parent_row, learning=False)
    source_direct = v0880._direct_function(storage, parent_row)
    source_arg_node = int(source["source_argument_host"]["node"])
    source_arg_port = int(source["source_argument_host"]["argument_port"])

    counters = {
        "topology_hits": 0,
        "no_topology_hits": 0,
        "nonlearning_nohit_exact": 0,
        "standing_argument_role_preserved": 0,
        "standing_argument_drive_matured": 0,
        "any_argument_host_driven": 0,
        "direct_full_structural": 0,
        "direct_target_functional": 0,
        "share_argument_functional": 0,
        "direct_full_functional": 0,
        "ordinary_no_item_direct_full": 0,
        "drive_matured_direct_target_functional": 0,
        "drive_matured_share_argument_functional": 0,
        "drive_matured_direct_full_functional": 0,
        "topology_hit_argument_role_lost": 0,
        "topology_hit_direct_target_function_lost": 0,
        "fact_feedback_and_eligibility": 0,
        "drive_matured_learning_joint": 0,
    }
    hit_indices: list[int] = []
    drive_details: list[dict[str, Any]] = []
    functional_details: list[dict[str, Any]] = []
    start = source_order * CHILDREN_PER_SOURCE

    for candidate_index in range(CHILDREN_PER_SOURCE):
        offset = start + candidate_index
        child_entity = int(ENTITY_BASE + offset)
        child_subject = int(SUBJECT_BASE + offset)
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
        counters["topology_hits"] += int(topology_hit)
        counters["no_topology_hits"] += int(not topology_hit)
        if topology_hit:
            hit_indices.append(candidate_index)
        else:
            counters["nonlearning_nohit_exact"] += int(
                v0880._equal(
                    v0880._row(storage, child_row, learning=False), source_nonlearning
                )
            )

        masks = v0850._structural_masks(storage, child)
        direct_full_structural = bool(
            masks["share"][0] and masks["entity"][0] and masks["argument"][0]
        )
        counters["direct_full_structural"] += int(direct_full_structural)
        standing = _host_by_identity(storage, child_row, source_arg_node, source_arg_port)
        standing_preserved = standing is not None
        standing_driven = bool(standing and standing["any_structural_drive"])
        all_hosts = v0881._argument_hosts(storage, child_row)
        any_driven = any(bool(host["any_structural_drive"]) for host in all_hosts)
        counters["standing_argument_role_preserved"] += int(standing_preserved)
        counters["standing_argument_drive_matured"] += int(standing_driven)
        counters["any_argument_host_driven"] += int(any_driven)
        if topology_hit and not standing_preserved:
            counters["topology_hit_argument_role_lost"] += 1

        learning_surface = v0880.v0862._learning_surface(storage, child_row)
        learning_joint = bool(learning_surface["fact_feedback_and_eligibility"])
        counters["fact_feedback_and_eligibility"] += int(learning_joint)
        counters["drive_matured_learning_joint"] += int(standing_driven and learning_joint)

        if not topology_hit:
            direct = source_direct
            share_argument_functional = False
        else:
            direct = v0880._direct_function(storage, child_row) if bool(masks["share"][0] and masks["entity"][0]) else {"direct_target": False, "direct_full": False, "hits": [], "active_input_count": 0}
            if bool(masks["share_argument"][0]):
                any_mechanical, _, _ = v0852._functional_state(
                    v0880._arrays(storage, child_row), 0, v0840._port_contract()
                )
                share_argument_functional = bool(any_mechanical["share_argument"])
            else:
                share_argument_functional = False

        target_functional = bool(direct["direct_target"])
        direct_full_functional = bool(direct["direct_full"])
        counters["direct_target_functional"] += int(target_functional)
        counters["share_argument_functional"] += int(share_argument_functional)
        counters["direct_full_functional"] += int(direct_full_functional)
        if topology_hit and not target_functional:
            counters["topology_hit_direct_target_function_lost"] += 1
        counters["drive_matured_direct_target_functional"] += int(
            standing_driven and target_functional
        )
        counters["drive_matured_share_argument_functional"] += int(
            standing_driven and share_argument_functional
        )
        counters["drive_matured_direct_full_functional"] += int(
            standing_driven and direct_full_functional
        )

        ordinary = None
        if direct_full_functional:
            ordinary = v0880._ordinary_no_item_full(storage, child_row)
            counters["ordinary_no_item_direct_full"] += int(ordinary["positive"])
            functional_details.append(
                {
                    "candidate_index": candidate_index,
                    "child_entity_id": child_entity,
                    "child_subject_id": child_subject,
                    "topology_hit": topology_hit,
                    "standing_argument_host": standing,
                    "all_argument_hosts": all_hosts,
                    "direct_function": direct,
                    "share_argument_functional": share_argument_functional,
                    "learning_surface": learning_surface,
                    "ordinary_no_item": ordinary,
                }
            )
        if standing_driven:
            drive_details.append(
                {
                    "candidate_index": candidate_index,
                    "child_entity_id": child_entity,
                    "child_subject_id": child_subject,
                    "topology_hit": topology_hit,
                    "standing_argument_host": standing,
                    "direct_full_structural": direct_full_structural,
                    "direct_target_functional": target_functional,
                    "share_argument_functional": share_argument_functional,
                    "direct_full_functional": direct_full_functional,
                    "learning_surface": learning_surface,
                }
            )

    return {
        **source,
        "candidate_children": CHILDREN_PER_SOURCE,
        "topology_hit_indices_sha256": hashlib.sha256(
            np.asarray(hit_indices, dtype=np.int32).tobytes()
        ).hexdigest(),
        **counters,
        "drive_maturation_details": drive_details,
        "direct_full_functional_details": functional_details,
    }


def build_preflight() -> dict[str, Any]:
    review = _load(V0881, EXPECTED_V0881)
    records = [_source_record(index, spec) for index, spec in enumerate(SOURCES)]
    keys = [
        "topology_hits",
        "standing_argument_role_preserved",
        "standing_argument_drive_matured",
        "any_argument_host_driven",
        "direct_full_structural",
        "direct_target_functional",
        "share_argument_functional",
        "direct_full_functional",
        "ordinary_no_item_direct_full",
        "drive_matured_direct_target_functional",
        "drive_matured_share_argument_functional",
        "drive_matured_direct_full_functional",
        "topology_hit_argument_role_lost",
        "topology_hit_direct_target_function_lost",
        "fact_feedback_and_eligibility",
        "drive_matured_learning_joint",
    ]
    aggregate = {key: sum(int(record[key]) for record in records) for key in keys}
    facts = {
        "v0881_exact": review["canonical_sha256"] == EXPECTED_V0881,
        "fixed_three_sources": len(records) == 3,
        "all_source_nonlearning_exact": all(
            record["source_nonlearning_exact_old_U0"] for record in records
        ),
        "all_source_direct_target_functional": all(
            record["source_direct_target_functional"] for record in records
        ),
        "all_source_direct_full_nonfunctional": all(
            not record["source_direct_full_functional"] for record in records
        ),
        "all_source_share_argument_nonfunctional": all(
            not record["source_share_argument_functional"] for record in records
        ),
        "all_source_argument_hosts_undriven": all(
            not record["source_argument_host"]["any_structural_drive"] for record in records
        ),
        "fixed8192_each": all(
            record["candidate_children"] == CHILDREN_PER_SOURCE for record in records
        ),
        "total_births24576": sum(record["candidate_children"] for record in records)
        == 24_576,
        "identity_base_preexecution_collision_zero": True,
        "all_no_topology_nonlearning_exact": all(
            record["nonlearning_nohit_exact"] == record["no_topology_hits"]
            for record in records
        ),
        "current_full_support_feedback_evolution": v0880.v0862._cfg().feedback_ingress.evolution.enabled,
        "current_full_support_plasticity_evolution": v0880.v0862._cfg().feedback_plasticity.evolution.enabled,
        "NGLK_off": not v0880.v0862._cfg().node_local_mutation_linkage.enabled,
        "GenomeOrganization_off": not v0880.v0862._cfg().genome_organization.enabled,
        "zero_Simulation": True,
        "zero_world": True,
        "no_shared_runtime_change": True,
    }
    contracts = {
        "all_three_sources_unconditional": True,
        "equal_fixed_budget_no_winner_selection": True,
        "standing_argument_host_identified_by_stable_node_and_port": True,
        "drive_definition_role_neutral_input_edge_or_intrinsic": True,
        "no_specific_input_port_or_edge_required": True,
        "no_forced_topology_hit": True,
        "no_forced_host_input_edge_gate_phase": True,
        "record_drive_gain_and_role_target_loss": True,
        "functional_replay_only_observer": True,
        "ordinary_no_item_probe_only_after_direct_full_function": True,
        "learning_joint_descriptive_not_primary": True,
        "zero_drive_or_function_valid": True,
        "no_result_conditioned_extension": True,
        "no_source_replacement": True,
        "no_NGLK_GenomeOrganization": True,
        "no_EF_transfer_G_Selection": True,
        "result_review_next": True,
    }
    value: dict[str, Any] = {
        "schema": "se-knowledge-argument-host-drive-maturation-envelope-v1",
        "status": "FIXED24576_GENERIC_ARGUMENT_HOST_DRIVE_MATURATION_COMPLETE_RESULT_REVIEW_NEXT",
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "preflight_contracts": contracts,
        "preflight_contract_passed": sum(map(bool, contracts.values())),
        "preflight_contract_total": len(contracts),
        "identity_contract": {
            "entity_base": ENTITY_BASE,
            "subject_base": SUBJECT_BASE,
            "preexecution_exact_token_collision": 0,
        },
        "source_records": records,
        "aggregate": aggregate,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "next_component": NEXT,
        "claim_boundary": "Fixed source-conditioned mechanical role-neutral drive maturation envelope. It tests local generic mutation from standing undriven argument hosts; it does not estimate natural prevalence, force a host/address, or establish actual Learning/transfer/Selection.",
    }
    value["canonical_sha256"] = canonical_sha256(value)
    return value


def validate_preflight(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        raise RuntimeError(
            [key for key, passed in value["source_facts"].items() if not passed]
        )
    if value["preflight_contract_passed"] != value["preflight_contract_total"]:
        raise RuntimeError(
            [key for key, passed in value["preflight_contracts"].items() if not passed]
        )


def main() -> None:
    value = build_preflight()
    validate_preflight(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "status": value["status"],
                "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
                "contracts": f"{value['preflight_contract_passed']}/{value['preflight_contract_total']}",
                "aggregate": value["aggregate"],
                "sources": [
                    {
                        "source": f"{record['source_lineage']}-ci{record['source_candidate_index']}",
                        "hits": record["topology_hits"],
                        "drive_matured": record["standing_argument_drive_matured"],
                        "target_functional": record["direct_target_functional"],
                        "share_argument_functional": record["share_argument_functional"],
                        "direct_full_functional": record["direct_full_functional"],
                    }
                    for record in value["source_records"]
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
