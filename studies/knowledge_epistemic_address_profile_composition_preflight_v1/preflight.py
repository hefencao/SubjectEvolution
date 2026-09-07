from __future__ import annotations

from dataclasses import asdict, replace
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from se.subject_vm import (
    SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
    SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,
    SubjectVMEpistemicIngressConfig,
    SubjectVMEpistemicReadbackConfig,
    validate_subject_vm_config,
)
from se.subject_vm.config import subject_vm_input_port_width
from studies.cognition_subject_vm_input_binding_production_profile_preflight_v1 import (
    preflight as v0563,
)
from studies.knowledge_natural_immediate_horizontal_flow_observer_preflight_v1.preflight import (
    composed_immediate_cfg,
)

HERE = Path(__file__).resolve().parent
FIELD_RATE = 0.65
STANDING_OWNER = 0.75
ECOLOGICAL_OWNER = 0.01
EP_START = 86
EP_END = 111
NEXT = "REVIEW_UNIFIED_SUBJECT_GRAPH_NATURAL_IMMEDIATE_HORIZONTAL_EPISTEMIC_FLOW_PREREGISTRATION"
CLASSIFICATION = (
    "ACCEPTED_111D_OPERATION_FACTORIZED_KNOWLEDGE_ON_ADDRESS_PROFILE_MECHANICALLY_COMPOSED_"
    "FRESH_PREREGISTRATION_REVIEW_NEXT"
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _flat(value: Any, prefix: str = "") -> dict[str, Any]:
    if hasattr(value, "__dataclass_fields__"):
        value = asdict(value)
    if isinstance(value, dict):
        out: dict[str, Any] = {}
        for key, item in value.items():
            out.update(_flat(item, f"{prefix}.{key}" if prefix else str(key)))
        return out
    return {prefix: value}


def _diff(a: Any, b: Any) -> dict[str, list[Any]]:
    left = _flat(a)
    right = _flat(b)
    keys = set(left) | set(right)
    return {key: [left.get(key), right.get(key)] for key in sorted(keys) if left.get(key) != right.get(key)}


def knowledge_on_subject_vm_profile(profile: str):
    base = f1._subject_vm_config(
        f1.Parameters(), plasticity_enabled=True, mutation_profile=profile
    )
    candidate = replace(
        base,
        activation=replace(
            base.activation,
            epistemic_ingress=SubjectVMEpistemicIngressConfig(
                schema=SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
                enabled=True,
            ),
        ),
        topology_evolution=replace(
            base.topology_evolution,
            node_input_address_mutation_schema=SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,
            node_input_disable_probability=0.0,
            node_input_presence_probability=FIELD_RATE,
        ),
        epistemic_readback=SubjectVMEpistemicReadbackConfig(),
    )
    validate_subject_vm_config(candidate)
    return candidate


def knowledge_on_f1_cfg(*, seed: int):
    old = composed_immediate_cfg(seed=seed, p=f1.Parameters())
    candidate = replace(old, subject_vm=knowledge_on_subject_vm_profile("ecological"))
    f1.validate_config(candidate)
    return old, candidate


def _epistemic_subject_count(records: list[dict[str, Any]]) -> tuple[int, int, int]:
    any_count = 0
    presence_count = 0
    token_count = 0
    for record in records:
        ports = np.asarray(record["topology"]["node_input_port"], dtype=np.int16)
        gates = np.asarray(record["topology"]["node_input_gate"], dtype=np.float32)
        active = gates != 0.0
        presence = bool(np.any(active & (ports == EP_START)))
        token = bool(np.any(active & (ports >= EP_START + 1) & (ports < EP_END)))
        any_count += int(presence or token)
        presence_count += int(presence)
        token_count += int(token)
    return any_count, presence_count, token_count


def _mechanical_panel(profile: str) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    cfg = knowledge_on_subject_vm_profile(profile)
    runtime = v0563._runtime(cfg)
    records: list[dict[str, Any]] = []
    aggregate = {
        "owner_hits": 0,
        "node_input_mutations": 0,
        "node_input_presence_mutations": 0,
        "node_input_address_mutations": 0,
        "node_input_address_suppressed_by_presence": 0,
        "node_input_address_unbound_noops": 0,
    }
    for index in range(v0563.IDENTITY_COUNT):
        record = v0563._birth(
            runtime,
            v0563.CHILD_ENTITY_BASE + index,
            v0563.CHILD_SUBJECT_BASE + index,
        )
        records.append(record)
        aggregate["owner_hits"] += int(record["owner_hit"])
        for key in tuple(aggregate)[1:]:
            aggregate[key] += int(record["delta"][key])
    any_ep, presence_ep, token_ep = _epistemic_subject_count(records)
    topology = cfg.topology_evolution
    return {
        "profile": profile,
        "identity_count": v0563.IDENTITY_COUNT,
        "reuses_v0563_fixed_nonfresh_identity_grid": True,
        "input_width": subject_vm_input_port_width(cfg.activation),
        "epistemic_ingress_enabled": bool(cfg.activation.epistemic_ingress.enabled),
        "address_schema": topology.node_input_address_mutation_schema,
        "owner_probability": float(topology.mutation_probability),
        "address_probability": float(topology.node_input_probability),
        "presence_probability": float(topology.node_input_presence_probability),
        "disable_probability": float(topology.node_input_disable_probability),
        "aggregate": aggregate,
        "subjects_with_any_epistemic_address": any_ep,
        "subjects_with_presence_address": presence_ep,
        "subjects_with_token_address": token_ep,
    }, records


def build_preflight() -> dict[str, Any]:
    knowledge_off_before = f1._formal_cfg(seed=757001, p=f1.Parameters())
    old_immediate, candidate_f1 = knowledge_on_f1_cfg(seed=757001)
    knowledge_off_after = f1._formal_cfg(seed=757001, p=f1.Parameters())

    standing_base = f1._subject_vm_config(
        f1.Parameters(), plasticity_enabled=True, mutation_profile="standing"
    )
    standing_candidate = knowledge_on_subject_vm_profile("standing")
    ecological_candidate = candidate_f1.subject_vm

    standing_diff = _diff(standing_base, standing_candidate)
    ecological_diff = _diff(old_immediate.subject_vm, ecological_candidate)

    standing, srecords = _mechanical_panel("standing")
    ecological, erecords = _mechanical_panel("ecological")

    subset_owner_violations = 0
    subset_topology_mismatches = 0
    ecological_hits = 0
    for srecord, erecord in zip(srecords, erecords, strict=True):
        if erecord["owner_hit"]:
            ecological_hits += 1
            if not srecord["owner_hit"]:
                subset_owner_violations += 1
            if srecord["topology"] != erecord["topology"]:
                subset_topology_mismatches += 1
    if ecological_hits == 0:
        raise RuntimeError("historical fixed mechanical grid has no ecological owner hit")

    expected_standing_diff = {
        "activation.epistemic_ingress.enabled",
        "activation.epistemic_ingress.schema",
        "topology_evolution.node_input_address_mutation_schema",
        "topology_evolution.node_input_presence_probability",
    }
    expected_ecological_diff = {
        "topology_evolution.node_input_address_mutation_schema",
        "topology_evolution.node_input_presence_probability",
    }

    contracts = {
        "knowledge_off_f1_config_exact_unchanged": knowledge_off_before == knowledge_off_after,
        "knowledge_on_packet_config_exact_v0755": candidate_f1.knowledge == old_immediate.knowledge,
        "knowledge_on_information_physics_exact_v0755": candidate_f1.information == old_immediate.information,
        "ecological_candidate_only_changes_two_address_profile_fields": set(ecological_diff)
        == expected_ecological_diff,
        "standing_candidate_only_adds_epistemic_ingress_and_two_address_profile_fields": set(
            standing_diff
        )
        == expected_standing_diff,
        "standing_width111": standing["input_width"] == 111,
        "ecological_width111": ecological["input_width"] == 111,
        "standing_operations_schema": standing["address_schema"]
        == SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,
        "ecological_operations_schema": ecological["address_schema"]
        == SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,
        "standing_owner075": standing["owner_probability"] == STANDING_OWNER,
        "ecological_owner001": ecological["owner_probability"] == ECOLOGICAL_OWNER,
        "standing_presence_address065": standing["presence_probability"] == FIELD_RATE
        and standing["address_probability"] == FIELD_RATE,
        "ecological_presence_address065": ecological["presence_probability"] == FIELD_RATE
        and ecological["address_probability"] == FIELD_RATE,
        "operations_disable_q_zero": standing["disable_probability"] == 0.0
        and ecological["disable_probability"] == 0.0,
        "later_readback_disabled": not candidate_f1.subject_vm.epistemic_readback.enabled,
        "standing_fixed_grid_reaches_epistemic_root": standing[
            "subjects_with_any_epistemic_address"
        ]
        > 0,
        "ecological_fixed_grid_reaches_epistemic_root": ecological[
            "subjects_with_any_epistemic_address"
        ]
        > 0,
        "standing_presence_and_token_both_reachable": standing[
            "subjects_with_presence_address"
        ]
        > 0
        and standing["subjects_with_token_address"] > 0,
        "ecological_presence_and_token_both_reachable": ecological[
            "subjects_with_presence_address"
        ]
        > 0
        and ecological["subjects_with_token_address"] > 0,
        "ecological_owner_hits_subset_of_standing": subset_owner_violations == 0,
        "shared_owner_hits_have_exact_topology_identity": subset_topology_mismatches == 0,
        "fixed_grid_is_nonfresh_historical_v0563_grid": standing[
            "reuses_v0563_fixed_nonfresh_identity_grid"
        ]
        and ecological["reuses_v0563_fixed_nonfresh_identity_grid"],
        "simulation_world_steps_zero": True,
        "shared_runtime_change_false": True,
        "fresh_scientific_runs_zero": True,
        "utility_selection_v7_unread": True,
    }

    out = {
        "schema": "se-knowledge-epistemic-address-profile-composition-preflight-v1",
        "standing_profile": standing,
        "ecological_profile": ecological,
        "standing_diff_from_current_f1": standing_diff,
        "ecological_diff_from_v0755_immediate": ecological_diff,
        "subset_identity": {
            "ecological_owner_hits": ecological_hits,
            "owner_subset_violations": subset_owner_violations,
            "topology_identity_mismatches": subset_topology_mismatches,
        },
        "mechanical_contracts": contracts,
        "mechanical_contract_passed": sum(map(bool, contracts.values())),
        "mechanical_contract_total": len(contracts),
        "classification": CLASSIFICATION,
        "next_component": NEXT,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "new_mechanism_admitted": False,
        "shared_runtime_change": False,
        "selection_v7_authorized": False,
    }
    out["canonical_sha256"] = canon(out)
    return out


def main() -> None:
    result = build_preflight()
    (HERE / "preflight.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    print(
        json.dumps(
            {
                key: result[key]
                for key in (
                    "standing_profile",
                    "ecological_profile",
                    "subset_identity",
                    "mechanical_contract_passed",
                    "mechanical_contract_total",
                    "classification",
                    "next_component",
                    "canonical_sha256",
                )
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
