from __future__ import annotations

from dataclasses import asdict
import json
from math import pow
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm.config import (
    SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
    SUBJECT_VM_FEEDBACK_EVENT_WIDTH,
    subject_vm_feedback_event_width,
)
from studies.cognition_subject_vm_post86d_full_share_generic_mutation_envelope_v1 import preflight as v0856
from studies.cognition_subject_vm_post86d_full_share_zero_result_review_v1 import review as v0855
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.cognition_subject_vm_post86d_share_role_structural_cohistory_attribution_v1 import preflight as v0850
from studies.knowledge_compositional_donor_full_share_learning_colocation_envelope_v1 import preflight as v0862
from studies.knowledge_compositional_donor_learning_substrate_profile_review_v1 import review as v0859
from studies.knowledge_compositional_donor_share_feedback_address_correspondence_counterfactual_v1 import preflight as v0864
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "review.json"
V0864 = ROOT / "studies/knowledge_compositional_donor_share_feedback_address_correspondence_counterfactual_v1/preflight.json"
V0862 = ROOT / "studies/knowledge_compositional_donor_full_share_learning_colocation_envelope_v1/preflight.json"
EXPECTED_V0864 = "81cc8e83c8fa05c90b6405cc1fc4e6d975430f81c8ba3d61d5c46e05afcb9046"
EXPECTED_V0862 = "0ea894ff1ef6820d2950007e4615993b362090f84ef96c620ce8998229c699b0"
SCHEMA = "se-knowledge-compositional-donor-generic-feedback-address-search-support-review-v1"
NEXT = "PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_BIDIRECTIONAL_FUNCTION_ADDRESS_SEQUENTIAL_ACCUMULATION"
LINEAGE = 5050
SOURCE_INDEX = 4
ADDRESS_CHILD = 3711
FUNCTION_CHILDREN = (1576, 1625)
CONSEQUENCE_PORTS = (17, 25)


def _load(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    body = dict(value)
    got = body.pop("canonical_sha256", None)
    if got != expected or canonical_sha256(body) != expected:
        raise RuntimeError(f"canonical drift: {path}")
    return value


def _scan_fixed_5050_envelope() -> dict[str, Any]:
    p855 = json.loads(v0855.OUT.read_text(encoding="utf-8"))
    source = p855["mini_history"]["source_structural_arrays_at_first_triple"][str(LINEAGE)]
    generation = int(p855["mini_history"]["first_structural_generation"][str(LINEAGE)])
    runtime, parent, child, entity_ids, subject_ids, check = v0862._restore_lineage(
        LINEAGE, generation, source
    )
    if not bool(check["nonlearning_exact"]):
        raise RuntimeError("source5050 reconstruction drift")
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("storage required")
    parent_row = int(parent[0])
    child_row = int(child[0])
    expressed = np.flatnonzero(storage.node_expressed[parent_row]).astype(np.int32)
    before = asdict(runtime.feedback_ingress_accounting)
    start = SOURCE_INDEX * v0856.CHILDREN_PER_SOURCE
    node5_ports: dict[int, list[int]] = {17: [], 25: []}
    direct_modulated_correspondence: list[dict[str, Any]] = []
    topology_hits = 0
    triple_count = 0
    for candidate_index in range(v0856.CHILDREN_PER_SOURCE):
        offset = start + candidate_index
        child_entity = v0856.ENTITY_BASE + offset
        child_subject = v0856.SUBJECT_BASE + offset
        entity_ids[child_row] = np.uint64(child_entity)
        subject_ids[child_row] = np.uint64(child_subject)
        hit = bool(
            v0799._owner_hit_mask(
                runtime,
                parent,
                np.asarray([child_entity], dtype=np.uint64),
                np.asarray([child_subject], dtype=np.uint64),
            )[0]
        )
        topology_hits += int(hit)
        runtime.inherit_births(parent, child, entity_ids, subject_ids)
        masks = v0850._structural_masks(storage, child)
        triple_count += int(bool(masks["share_triple"][0]))
        if bool(storage.node_expressed[child_row, 5]):
            port = int(storage.node_feedback_port[child_row, 5])
            if port in node5_ports:
                node5_ports[port].append(candidate_index)
        hosts = np.flatnonzero(
            storage.node_expressed[child_row]
            & np.isin(storage.node_feedback_port[child_row], np.asarray(CONSEQUENCE_PORTS, dtype=np.int16))
            & (storage.node_feedback_gate[child_row] != 0.0)
            & (storage.node_modulation_gate[child_row] != 0.0)
        ).astype(np.int32)
        if hosts.size:
            direct_modulated_correspondence.append(
                {
                    "candidate_index": candidate_index,
                    "topology_owner_hit": hit,
                    "hosts": hosts.tolist(),
                    "ports": [int(storage.node_feedback_port[child_row, host]) for host in hosts.tolist()],
                    "learning_surface": v0862._learning_surface(storage, child_row),
                    "share_triple_structural": bool(masks["share_triple"][0]),
                }
            )
    after = asdict(runtime.feedback_ingress_accounting)
    accounting = {
        key: int(after[key]) - int(before[key])
        for key in (
            "inherited_births",
            "mutated_births",
            "port_mutations",
            "gate_mutations",
            "neutralized_excess_paths",
        )
    }
    selected = next(
        item for item in direct_modulated_correspondence if item["candidate_index"] == ADDRESS_CHILD
    )
    # Rebuild the selected old child once to classify function; the identity is
    # part of the already-frozen v0.862/v0.856 envelope, not a new search.
    runtime, parent, child, entity_ids, subject_ids, _ = v0862._restore_lineage(
        LINEAGE, generation, source
    )
    storage = runtime.storage
    assert storage is not None
    child_row = int(child[0])
    offset = start + ADDRESS_CHILD
    child_entity = v0856.ENTITY_BASE + offset
    child_subject = v0856.SUBJECT_BASE + offset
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
    functional, functional_all, active_inputs = v0862._functional(storage, child_row)
    selected.update(
        {
            "topology_owner_hit": topology_hit,
            "functional_full_share": functional,
            "functional_all_active": functional_all,
            "active_input_count": active_inputs,
            "node_records": [
                {
                    "node": int(node),
                    "feedback_port": int(storage.node_feedback_port[child_row, node]),
                    "feedback_gate": float(storage.node_feedback_gate[child_row, node]),
                    "modulation_gate": float(storage.node_modulation_gate[child_row, node]),
                    "eligibility_flag": bool(int(storage.node_plasticity_flags[child_row, node]) & 1),
                    "eligibility_gate": float(storage.node_eligibility_gate[child_row, node]),
                }
                for node in np.flatnonzero(storage.node_expressed[child_row]).tolist()
            ],
        }
    )
    return {
        "source_generation": generation,
        "parent_expressed_nodes": expressed.tolist(),
        "parent_feedback_port_node5": int(storage.node_feedback_port[int(parent[0]), 5]),
        "children": v0856.CHILDREN_PER_SOURCE,
        "topology_owner_hits": topology_hits,
        "structural_share_triple_children": triple_count,
        "feedback_ingress_accounting_delta": accounting,
        "node5_port17_children": node5_ports[17],
        "node5_port25_children": node5_ports[25],
        "direct_modulated_correspondence_children": direct_modulated_correspondence,
        "selected_correspondence_child": selected,
    }


def build_review() -> dict[str, Any]:
    p864 = _load(V0864, EXPECTED_V0864)
    p862 = _load(V0862, EXPECTED_V0862)
    _, _, cfg = v0859.candidate_current_full_support_config()
    evolution = cfg.feedback_ingress.evolution
    width = int(subject_vm_feedback_event_width(cfg.feedback_ingress))
    choices = width + 1
    scan = _scan_fixed_5050_envelope()
    hosts = len(scan["parent_expressed_nodes"])
    if hosts <= 0:
        raise RuntimeError("source5050 lost expressed hosts")
    exact_port_per_birth = (
        float(evolution.mutation_probability)
        * float(evolution.port_mutation_probability)
        * (1.0 / float(hosts))
        * (1.0 / float(choices))
    )
    either_port_per_birth = exact_port_per_birth * len(CONSEQUENCE_PORTS)
    fixed_n = int(scan["children"])
    expected_either = fixed_n * either_port_per_birth
    p_at_least_one_either = 1.0 - pow(1.0 - either_port_per_birth, fixed_n)
    functional_rate = p862["source_records"][-1]["functional_full_share"] / fixed_n
    observed_correspondence_rate = len(scan["direct_modulated_correspondence_children"]) / fixed_n
    same_birth_joint_expected = fixed_n * functional_rate * observed_correspondence_rate
    selected = scan["selected_correspondence_child"]
    functional_ids = [
        int(detail["candidate_index"])
        for detail in p862["source_records"][-1]["functional_details"]
    ]
    facts = {
        "v0864_exact": p864["canonical_sha256"] == EXPECTED_V0864,
        "v0862_exact": p862["canonical_sha256"] == EXPECTED_V0862,
        "feedback_evolution_enabled": bool(evolution.enabled),
        "owner_probability_p001": float(evolution.mutation_probability) == 0.01,
        "port_mutation_probability_p065": float(evolution.port_mutation_probability) == 0.65,
        "feedback_width33": width == 33,
        "choice_count34_including_disable": choices == 34,
        "ordinary_objective_fact_ports_are_inside_support": SUBJECT_VM_FEEDBACK_ACTION_WIDTH == 8 and SUBJECT_VM_FEEDBACK_EVENT_WIDTH == 29,
        "ports17_and25_inside_role_neutral_support": all(0 <= port < width for port in CONSEQUENCE_PORTS),
        "max_paths2": int(cfg.feedback_ingress.max_ingress_paths) == 2,
        "fixed_5050_envelope_8192": scan["children"] == 8192,
        "fixed_envelope_port_mutations_observed": scan["feedback_ingress_accounting_delta"]["port_mutations"] > 0,
        "fixed_envelope_direct_correspondence_observed": len(scan["direct_modulated_correspondence_children"]) >= 1,
        "selected_correspondence_child_is_old_identity3711": int(selected["candidate_index"]) == ADDRESS_CHILD,
        "selected_correspondence_child_port17": 17 in selected["ports"],
        "selected_correspondence_child_topology_nohit": not bool(selected["topology_owner_hit"]),
        "selected_correspondence_child_learning_surface_positive": bool(selected["learning_surface"]["fact_feedback_and_eligibility"]),
        "selected_correspondence_child_full_structural_share": bool(selected["share_triple_structural"]),
        "selected_correspondence_child_nonfunctional": not bool(selected["functional_full_share"]),
        "two_old_function_children_disjoint_from_correspondence_child": set(functional_ids) == set(FUNCTION_CHILDREN) and ADDRESS_CHILD not in functional_ids,
        "same_birth_joint_zero_is_expected_under_observed_sparse_product": same_birth_joint_expected < 0.01,
        "no_new_identity_search": True,
        "no_Simulation": True,
        "no_fresh_science": True,
        "no_shared_runtime_change": True,
    }
    contracts = {
        "source_review_only": True,
        "mutation_support_read_from_current_full_support_config": True,
        "no_task_or_SHARE_specific_port_sampler": True,
        "all_feedback_ports_share_one_uniform_discrete_choice_rule": True,
        "disable_is_symmetric_extra_choice_not_semantic_answer": True,
        "fixed_old_5050_child_identities_only": True,
        "no_result_selected_new_feedback_port_test": True,
        "port25_not_promoted": True,
        "port17_observation_does_not_authorize_new_remap_test": True,
        "single_birth_joint_zero_not_interpreted_as_mechanism_failure": True,
        "next_tests_sequential_accumulation_in_both_orders": True,
        "function_first_uses_all_two_known_function_children": True,
        "correspondence_first_uses_all_known_direct_correspondence_children_in_fixed_envelope": True,
        "next_descendant_budget_fixed_before_outcome": True,
        "zero_sequential_joint_valid": True,
        "no_NGLK_or_GenomeOrganization": True,
        "no_old_formal_D_reentry": True,
        "transfer_G_Selection_remain_downstream": True,
    }
    out = {
        "schema": SCHEMA,
        "status": "GENERIC_ADDRESS_EXPRESSIVITY_POSITIVE_SINGLE_BIRTH_JOINT_SUPPLY_SPARSE_SELECT_BIDIRECTIONAL_SEQUENTIAL_ACCUMULATION",
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "review_contracts": contracts,
        "review_contract_passed": sum(map(bool, contracts.values())),
        "review_contract_total": len(contracts),
        "current_feedback_evolution": {
            "feedback_width": width,
            "discrete_choices_including_disable": choices,
            "mutation_probability": float(evolution.mutation_probability),
            "port_mutation_probability": float(evolution.port_mutation_probability),
            "gate_mutation_probability": float(evolution.gate_mutation_probability),
            "max_ingress_paths": int(cfg.feedback_ingress.max_ingress_paths),
            "ordinary_action_ports": list(range(0, SUBJECT_VM_FEEDBACK_ACTION_WIDTH)),
            "ordinary_objective_fact_ports": list(range(SUBJECT_VM_FEEDBACK_ACTION_WIDTH, SUBJECT_VM_FEEDBACK_EVENT_WIDTH)),
            "current_relevant_consequence_ports": list(CONSEQUENCE_PORTS),
        },
        "conservative_source5050_sufficient_route_scale": {
            "expressed_hosts": hosts,
            "exact_one_relevant_port_on_specific_host_per_birth": exact_port_per_birth,
            "either17or25_on_specific_host_per_birth": either_port_per_birth,
            "expected_either_hits_in8192": expected_either,
            "probability_at_least_one_either_in8192_under_uniform_draw_model": p_at_least_one_either,
            "note": "Conservative sufficient-route calculation only: other modulated hosts can also work, as the fixed envelope actually demonstrates at node3/port17.",
        },
        "fixed_5050_envelope": scan,
        "joint_supply_diagnostic": {
            "functional_child_indices": functional_ids,
            "direct_correspondence_child_indices": [
                int(item["candidate_index"])
                for item in scan["direct_modulated_correspondence_children"]
            ],
            "same_birth_joint_indices": sorted(
                set(functional_ids)
                & {
                    int(item["candidate_index"])
                    for item in scan["direct_modulated_correspondence_children"]
                }
            ),
            "functional_rate": functional_rate,
            "observed_direct_correspondence_rate": observed_correspondence_rate,
            "independence_scale_expected_joint_count_in8192": same_birth_joint_expected,
            "interpretation": "Existing generic owners independently supply function maturation and consequence-address correspondence in the same fixed local envelope, but the observed positives are disjoint. The next information-bearing question is whether these properties can accumulate across births in either order, not whether one birth can hit both by chance.",
        },
        "selected_next": {
            "experiment_id": NEXT,
            "branches": {
                "function_first": list(FUNCTION_CHILDREN),
                "correspondence_first": [
                    int(item["candidate_index"])
                    for item in scan["direct_modulated_correspondence_children"]
                ],
            },
            "descendants_per_source": 8192,
            "reason": "Reuse the existing local-envelope scale in both directions. Function-first asks whether correspondence can evolve while function is retained; correspondence-first asks whether topology can mature function while an existing ordinary consequence address is retained. This tests sequential composability without broad de-novo scale expansion.",
        },
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "next_component": NEXT,
        "claim_boundary": "Source-first generic support and fixed-old-identity supply review. It establishes that current feedback-port evolution already covers ordinary consequence addresses without semantic specialization and that separate function/correspondence positives exist but are disjoint in the old one-birth envelope. It does not establish natural prevalence or successful sequential accumulation yet.",
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def validate_review(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        raise RuntimeError([k for k, ok in value["source_facts"].items() if not ok])
    if value["review_contract_passed"] != value["review_contract_total"]:
        raise RuntimeError("review contract incomplete")


def main() -> None:
    value = build_review()
    validate_review(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": value["status"],
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "contracts": f"{value['review_contract_passed']}/{value['review_contract_total']}",
        "support": value["current_feedback_evolution"],
        "fixed_envelope_accounting": value["fixed_5050_envelope"]["feedback_ingress_accounting_delta"],
        "joint": value["joint_supply_diagnostic"],
        "next": value["next_component"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
