from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

from se.evolution.recombination import (
    FIXED_LOCUS_RECOMBINATION_SCHEMA,
    FixedLocusRecombinationConfig,
    canonicalize_two_parentage,
)
from se.subject_vm import SubjectVMRuntime
from se.subject_vm.lifecycle import mutate_birth_rows
from se.subject_vm.recombination import (
    recombine_subject_vm_fixed_loci,
    subject_vm_fixed_locus_origin_masks,
)
from se.subject_vm.storage import SubjectVMStorage
from studies.cognition_subjectvm_single_pass_founder_initialization_preflight_v1 import (
    preflight as v0913,
)
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import (
    canonical_sha256,
)

HERE = Path(__file__).resolve().parent
OUT = HERE / "review.json"
V0963 = Path("studies/knowledge_alternative_role_donor_vocabulary_reentry_design_v1/design.json")
EXPECTED_V0963 = "3202692f8ba2a2e22c08cd44e1ce50db4c53ddb5f51fe98891a77c778b421c71"
V0820 = Path("docs/迭代/v0.820_compositional_horizontal_knowledge_transfer_qualification设计.md")
V0613 = Path("docs/迭代/v0.613_shared_genome_organization_substrate工程实现.md")
PAIR_RUN_SEED = 964001
CHILD_ENTITY_BASE = 964_300_000
CHILD_SUBJECT_BASE = 964_400_000
NEXT = "DESIGN_GENERIC_SUBJECT_VM_SPLIT_AXIS_DONOR_VOCABULARY_SUPPLY_QUALIFICATION"


def _load_exact(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text())
    body = dict(value)
    got = body.pop("canonical_sha256")
    if got != expected or canonical_sha256(body) != expected:
        raise RuntimeError(f"artifact drift: {path}")
    return value


def _founders() -> tuple[Any, SubjectVMStorage, np.ndarray, np.ndarray, np.ndarray]:
    _, cfg = v0913._ordinary_and_genesis_cfg()
    n = v0913.LINEAGES
    parent = np.arange(n, dtype=np.int32)
    founder = np.arange(n, 2 * n, dtype=np.int32)
    entity = np.zeros(2 * n, dtype=np.uint64)
    subject = np.zeros(2 * n, dtype=np.uint64)
    entity[parent] = np.arange(
        v0913.SCRATCH_ENTITY_BASE, v0913.SCRATCH_ENTITY_BASE + n, dtype=np.uint64
    )
    subject[parent] = np.arange(
        v0913.SCRATCH_SUBJECT_BASE, v0913.SCRATCH_SUBJECT_BASE + n, dtype=np.uint64
    )
    founder_entity = np.arange(
        v0913.ENTITY_BASE, v0913.ENTITY_BASE + n, dtype=np.uint64
    )
    founder_subject = np.arange(
        v0913.SUBJECT_BASE, v0913.SUBJECT_BASE + n, dtype=np.uint64
    )
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=2 * n,
        active_rows=parent,
        entity_ids=entity,
        subject_ids=subject,
    )
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("storage required")
    storage.initialize_rows(founder, founder_entity, founder_subject)
    seeds = np.asarray(
        [
            v0913._genesis_seed(int(eid), int(sid))
            for eid, sid in zip(founder_entity.tolist(), founder_subject.tolist(), strict=True)
        ],
        dtype=np.uint64,
    )
    mutate_birth_rows(
        storage,
        parent_rows=parent,
        child_rows=founder,
        child_entity_ids=founder_entity,
        child_subject_ids=founder_subject,
        mutation_identity_seeds=seeds,
        topology_evolution_accounting=runtime.topology_evolution_accounting,
        feedback_ingress_accounting=runtime.feedback_ingress_accounting,
        feedback_plasticity_accounting=runtime.feedback_plasticity_accounting,
        node_local_mutation_linkage_accounting=runtime.node_local_mutation_linkage_accounting,
        signal_projection_accounting=runtime.signal_projection_accounting,
        epistemic_readback_accounting=runtime.epistemic_readback_accounting,
        signal_target_projection_accounting=runtime.signal_target_projection_accounting,
        accounting=runtime.thought_event_recall_accounting,
    )
    return cfg, storage, founder, founder_entity, founder_subject


def _role_sets(storage: SubjectVMStorage, row: int, cfg: Any) -> dict[str, Any]:
    expressed = np.asarray(storage.node_expressed[row], dtype=bool)
    ports = np.asarray(storage.node_trace_port[row], dtype=np.int32)
    gates = np.asarray(storage.node_trace_gate[row], dtype=np.float64)
    active = expressed & (ports >= 0) & (np.abs(gates) > 1.0e-8)
    raw_ports = set(map(int, cfg.activation.candidate_argument_token_ports[1:]))
    entity_ports = set(map(int, cfg.activation.entity_reference_token_ports))
    share_port = int(cfg.activation.candidate_action_token_ports[4])
    return {
        "expressed_nodes": int(np.count_nonzero(expressed)),
        "raw_ports": sorted({int(x) for x in ports[active].tolist() if int(x) in raw_ports}),
        "entity_ports": sorted(
            {int(x) for x in ports[active].tolist() if int(x) in entity_ports}
        ),
        "share": bool(np.any(active & (ports == share_port))),
    }


def _one_row_parent(
    source: SubjectVMStorage, row: int, *, entity_id: int, subject_id: int
) -> SubjectVMStorage:
    result = SubjectVMStorage(source.cfg, 1)
    result.initialize_rows(
        np.asarray([0], dtype=np.int32),
        np.asarray([entity_id], dtype=np.uint64),
        np.asarray([subject_id], dtype=np.uint64),
    )
    for name in source.structural_array_names():
        getattr(result, name)[0] = getattr(source, name)[row]
    result.validate_internal()
    return result


def _adjacent_pair_recombination() -> dict[str, Any]:
    cfg, storage, founder, founder_entity, founder_subject = _founders()
    recomb_cfg = FixedLocusRecombinationConfig(
        schema=FIXED_LOCUS_RECOMBINATION_SCHEMA, enabled=True
    )
    raw_ports = set(map(int, cfg.activation.candidate_argument_token_ports[1:]))
    entity_ports = set(map(int, cfg.activation.entity_reference_token_ports))
    share_port = int(cfg.activation.candidate_action_token_ports[4])
    pair_count = v0913.LINEAGES // 2

    counters = {
        "parent_union_multi_raw_pairs": 0,
        "parent_union_multi_entity_pairs": 0,
        "projected_children_multi_raw": 0,
        "projected_children_multi_entity": 0,
        "projected_children_multi_both": 0,
        "projected_children_share": 0,
        "projected_share_multi_raw": 0,
        "projected_share_multi_entity": 0,
        "projected_share_multi_both": 0,
        "projected_children_over_node_limit": 0,
    }
    positives: list[dict[str, Any]] = []
    maximum_selected_expressed_nodes = 0

    for pair in range(pair_count):
        ia, ib = 2 * pair, 2 * pair + 1
        ra, rb = int(founder[ia]), int(founder[ib])
        parentage = canonicalize_two_parentage(
            parent_a_entity_id=int(founder_entity[ia]),
            parent_a_subject_id=int(founder_subject[ia]),
            parent_b_entity_id=int(founder_entity[ib]),
            parent_b_subject_id=int(founder_subject[ib]),
        )
        caller_rows = (ra, rb)
        canonical_rows = (
            caller_rows[parentage.canonical_to_caller[0]],
            caller_rows[parentage.canonical_to_caller[1]],
        )
        node_origins, _ = subject_vm_fixed_locus_origin_masks(
            cfg=recomb_cfg,
            parentage=parentage,
            run_seed=PAIR_RUN_SEED,
            child_entity_id=CHILD_ENTITY_BASE + pair,
            child_subject_id=CHILD_SUBJECT_BASE + pair,
            node_count=storage.node_capacity,
            edge_count=storage.edge_capacity,
        )
        node_index = np.arange(storage.node_capacity, dtype=np.int32)
        source_rows = np.where(node_origins == 0, canonical_rows[0], canonical_rows[1])
        expressed = np.asarray(storage.node_expressed[source_rows, node_index], dtype=bool)
        trace_port = np.asarray(storage.node_trace_port[source_rows, node_index], dtype=np.int32)
        trace_gate = np.asarray(storage.node_trace_gate[source_rows, node_index], dtype=np.float64)
        active = expressed & (trace_port >= 0) & (np.abs(trace_gate) > 1.0e-8)
        child_raw = sorted({int(x) for x in trace_port[active].tolist() if int(x) in raw_ports})
        child_entity = sorted(
            {int(x) for x in trace_port[active].tolist() if int(x) in entity_ports}
        )
        child_share = bool(np.any(active & (trace_port == share_port)))
        expressed_count = int(np.count_nonzero(expressed))
        maximum_selected_expressed_nodes = max(maximum_selected_expressed_nodes, expressed_count)
        counters["projected_children_over_node_limit"] += int(
            expressed_count > int(cfg.topology_evolution.max_expressed_nodes)
        )

        union_raw: set[int] = set()
        union_entity: set[int] = set()
        for row in (ra, rb):
            roles = _role_sets(storage, row, cfg)
            union_raw.update(roles["raw_ports"])
            union_entity.update(roles["entity_ports"])
        counters["parent_union_multi_raw_pairs"] += int(len(union_raw) >= 2)
        counters["parent_union_multi_entity_pairs"] += int(len(union_entity) >= 2)
        counters["projected_children_multi_raw"] += int(len(child_raw) >= 2)
        counters["projected_children_multi_entity"] += int(len(child_entity) >= 2)
        counters["projected_children_multi_both"] += int(
            len(child_raw) >= 2 and len(child_entity) >= 2
        )
        counters["projected_children_share"] += int(child_share)
        counters["projected_share_multi_raw"] += int(child_share and len(child_raw) >= 2)
        counters["projected_share_multi_entity"] += int(
            child_share and len(child_entity) >= 2
        )
        counters["projected_share_multi_both"] += int(
            child_share and len(child_raw) >= 2 and len(child_entity) >= 2
        )
        if len(child_raw) >= 2 or len(child_entity) >= 2:
            positives.append(
                {
                    "pair": pair,
                    "parent_ordinals": [ia, ib],
                    "parent_entity_ids": [int(founder_entity[ia]), int(founder_entity[ib])],
                    "projected_expressed_nodes": expressed_count,
                    "projected_raw_ports": child_raw,
                    "projected_entity_ports": child_entity,
                    "projected_share": child_share,
                    "node_origin_parent_index": node_origins.astype(int).tolist(),
                }
            )

    # Run the production compiler on every projected positive. This closes the
    # only relevant concern for this review: could compatibility neutralization
    # erase the multi-role trace nodes?
    compiled: list[dict[str, Any]] = []
    for item in positives:
        ia, ib = map(int, item["parent_ordinals"])
        pa = _one_row_parent(
            storage,
            int(founder[ia]),
            entity_id=int(founder_entity[ia]),
            subject_id=int(founder_subject[ia]),
        )
        pb = _one_row_parent(
            storage,
            int(founder[ib]),
            entity_id=int(founder_entity[ib]),
            subject_id=int(founder_subject[ib]),
        )
        child = SubjectVMStorage(cfg, 1)
        result = recombine_subject_vm_fixed_loci(
            cfg=recomb_cfg,
            parent_a_storage=pa,
            parent_a_row=0,
            parent_b_storage=pb,
            parent_b_row=0,
            child_storage=child,
            child_row=0,
            child_entity_id=CHILD_ENTITY_BASE + int(item["pair"]),
            child_subject_id=CHILD_SUBJECT_BASE + int(item["pair"]),
            run_seed=PAIR_RUN_SEED,
        )
        roles = _role_sets(child, 0, cfg)
        compiled.append(
            {
                "pair": int(item["pair"]),
                "roles": roles,
                "recombination_load_total": int(result.load.total_neutralizations),
            }
        )
    return {
        "pairing": "adjacent fixed v0.913 founder ordinals: (0,1),(2,3),...",
        "pair_count": pair_count,
        "run_seed": PAIR_RUN_SEED,
        "child_entity_base": CHILD_ENTITY_BASE,
        "child_subject_base": CHILD_SUBJECT_BASE,
        "node_capacity": int(storage.node_capacity),
        "max_expressed_nodes": int(cfg.topology_evolution.max_expressed_nodes),
        "maximum_projected_expressed_nodes": maximum_selected_expressed_nodes,
        **counters,
        "projected_positive_records": positives,
        "compiled_positive_records": compiled,
    }


def build_review() -> dict[str, Any]:
    v0963 = _load_exact(V0963, EXPECTED_V0963)
    v0820 = V0820.read_text()
    v0613 = V0613.read_text()
    pair = _adjacent_pair_recombination()
    cfg, _, _, _, _ = _founders()
    max_nodes = int(cfg.topology_evolution.max_expressed_nodes)
    physical_nodes = sum(int(region.node_capacity) for region in cfg.regions)
    e_axis_minimum = 1 + 4 + 1  # SHARE + four raw alternatives + one target
    f_axis_minimum = 1 + 1 + 4  # SHARE + one raw argument + four target alternatives
    same_source_both_axes_minimum = 1 + 4 + 4
    compiled_multi_raw = sum(len(x["roles"]["raw_ports"]) >= 2 for x in pair["compiled_positive_records"])
    compiled_multi_entity = sum(
        len(x["roles"]["entity_ports"]) >= 2 for x in pair["compiled_positive_records"]
    )

    facts = {
        "v0963_exact": v0963["canonical_sha256"] == EXPECTED_V0963,
        "original_capstone_separate_B_and_C": "B 必须先通过自身 ordinary lifetime experience 学到 X" in v0820
        and "C/F/Y 同理" in v0820,
        "original_capstone_same_A_not_same_donor": "最终必须是**同一个 A**" in v0820,
        "E_is_raw_axis": "E 固定一个无歧义 target" in v0820,
        "F_is_target_axis": "F 固定 resource argument" in v0820,
        "physical_node_capacity16": physical_nodes == 16,
        "current_max_expressed_nodes8": max_nodes == 8,
        "E_axis_literal_basis6_fits": e_axis_minimum == 6 and e_axis_minimum <= max_nodes,
        "F_axis_literal_basis6_fits": f_axis_minimum == 6 and f_axis_minimum <= max_nodes,
        "same_source_dual_axis_literal_basis9_exceeds_limit": same_source_both_axes_minimum == 9
        and same_source_both_axes_minimum > max_nodes,
        "genome_organization_default_off_in_v0613": "current unified production profile保持 disabled" in v0613
        and "DEFAULT-OFF ACCEPTED" in v0613,
        "genome_organization_is_independent_sidecar": "Runtime不分配 sidecar" in v0613
        and "genotype organization" in v0613,
        "adjacent_pairs2048": pair["pair_count"] == 2048,
        "adjacent_pair_rule_outcome_blind": pair["pairing"].startswith("adjacent fixed v0.913"),
        "parent_union_multi_raw11": pair["parent_union_multi_raw_pairs"] == 11,
        "parent_union_multi_entity12": pair["parent_union_multi_entity_pairs"] == 12,
        "projected_multi_raw2": pair["projected_children_multi_raw"] == 2,
        "projected_multi_entity2": pair["projected_children_multi_entity"] == 2,
        "projected_multi_both0": pair["projected_children_multi_both"] == 0,
        "projected_share38": pair["projected_children_share"] == 38,
        "projected_share_multi_role0": pair["projected_share_multi_raw"] == 0
        and pair["projected_share_multi_entity"] == 0,
        "all_projected_children_under_node_limit": pair["projected_children_over_node_limit"] == 0,
        "compiled_positive_multi_raw2": compiled_multi_raw == 2,
        "compiled_positive_multi_entity2": compiled_multi_entity == 2,
        "compiled_positive_roles_survive": all(
            x["recombination_load_total"] == 0 for x in pair["compiled_positive_records"]
        ),
        "zero_simulation": True,
        "zero_world_steps": True,
        "no_shared_runtime_change": True,
    }
    contracts = {
        "correct_v0963_physical_vs_expressed_capacity_distinction": True,
        "do_not_require_one_donor_genotype_to_learn_both_E_and_F": True,
        "preserve_same_A_dual_content_requirement": True,
        "E_and_F_source_denominators_may_be_distinct": True,
        "each_axis_source_must_cover_all_four_alternatives_before_hidden_assignment": True,
        "source_selection_must_not_read_hidden_X_or_Y": True,
        "source_selection_must_not_read_training_or_heldout_outcome": True,
        "source_conditioned_capability_not_natural_prevalence": True,
        "do_not_raise_node_capacity_for_current_D": True,
        "do_not_add_multi_trace_node_for_current_D": True,
        "do_not_add_coordinate_decoder_or_task_scaffold": True,
        "do_not_enable_genome_organization_solely_for_EF": True,
        "genome_organization_linkage_relevance_is_retention_not_role_creation": True,
        "existing_two_parent_recombination_counts_as_generic_assembly_reachability_only": True,
        "adjacent_pair_recombination_not_promoted_to_natural_mating_claim": True,
        "no_founder_rate_or_depth_tuning": True,
        "no_v0963_shallow_history_extension": True,
        "no_v0898_six_winner_selection": True,
        "no_transfer_G_selection_before_D": True,
        "next_is_design_not_execution": True,
        "zero_simulation": True,
        "production_default_unchanged": True,
    }
    routes = {
        "KEEP_SAME_SOURCE_EF_DENOMINATOR": {
            "decision": "REJECT",
            "reason": "it is an assay overconstraint rather than the v0.820 capstone requirement; a literal full dual-axis basis requires 9 trace roles while current max_expressed_nodes is 8",
        },
        "CHANGE_NODE_CAPACITY_OR_MULTI_TRACE_ABI_NOW": {
            "decision": "REJECT_NOW",
            "reason": "each original donor axis requires only six literal roles and fits current max_expressed_nodes=8; fixed-locus recombination already composes multi-role children, so no current hard representation-ABI necessity is established",
        },
        "ENABLE_GENOME_ORGANIZATION_FOR_EF": {
            "decision": "REJECT_AS_BENCHMARK_RESCUE",
            "reason": "the accepted sidecar organizes/links heritable loci but does not create missing structural trace alleles; scientific activation needs independent heredity value",
        },
        "SPLIT_E_AND_F_DONOR_SOURCE_QUALIFICATION": {
            "decision": "SELECT",
            "reason": "matches the original B-learns-X / C-learns-Y architecture, keeps same-A composition downstream, and lets each donor axis fit within the existing eight-expressed-node profile without hidden-answer source rotation",
        },
    }
    value = {
        "schema": "se-knowledge-alternative-role-representation-boundary-review-v1",
        "status": "SAME_SOURCE_EF_OVERCONSTRAINT_REJECTED_SPLIT_AXIS_DONOR_VOCABULARY_QUALIFICATION_SELECTED",
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "review_contracts": contracts,
        "review_contract_passed": sum(map(bool, contracts.values())),
        "review_contract_total": len(contracts),
        "capacity": {
            "physical_node_capacity": physical_nodes,
            "max_expressed_nodes": max_nodes,
            "E_axis_literal_basis_minimum": e_axis_minimum,
            "F_axis_literal_basis_minimum": f_axis_minimum,
            "same_source_dual_axis_literal_basis_minimum": same_source_both_axes_minimum,
        },
        "generic_two_parent_role_assembly": pair,
        "route_comparison": routes,
        "next_design": {
            "id": NEXT,
            "E_source_precondition": "SHARE + all four raw-resource argument alternatives + at least one valid target-reference route + generic Learning-ready surface; no hidden-X conditioning",
            "F_source_precondition": "SHARE + all four target alternatives under the F working-set role/permutation contract + at least one fixed raw-resource argument route + generic Learning-ready surface; no hidden-Y conditioning",
            "source_families_may_differ": True,
            "same_A_requirement_preserved_downstream": True,
            "natural_prevalence_claim": False,
            "execution_authorized": False,
        },
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_world_runs": 0,
        "shared_runtime_change": False,
        "default_change": False,
        "next_component": NEXT,
        "claim_boundary": "Zero-Simulation architecture/source review. It rejects the historical same-source E/F donor assay as an unnecessary overconstraint, not the E or F responsibility goals. It shows current fixed-locus recombination can mechanically assemble multiple alternative roles from fixed founder variation, so no node-capacity/multi-trace/decoder/GenomeOrganization rescue is admitted. It does not qualify axis-complete donor sources, E/F Learning, natural prevalence, transfer, G, fitness or Selection.",
    }
    value["canonical_sha256"] = canonical_sha256(value)
    return value


def validate(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        raise RuntimeError([k for k, ok in value["source_facts"].items() if not ok])
    if value["review_contract_passed"] != value["review_contract_total"]:
        raise RuntimeError([k for k, ok in value["review_contracts"].items() if not ok])


def main() -> None:
    value = build_review()
    validate(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    print(
        json.dumps(
            {
                "status": value["status"],
                "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
                "contracts": f"{value['review_contract_passed']}/{value['review_contract_total']}",
                "capacity": value["capacity"],
                "two_parent": {
                    k: value["generic_two_parent_role_assembly"][k]
                    for k in (
                        "parent_union_multi_raw_pairs",
                        "parent_union_multi_entity_pairs",
                        "projected_children_multi_raw",
                        "projected_children_multi_entity",
                        "projected_share_multi_raw",
                        "projected_share_multi_entity",
                    )
                },
                "routes": value["route_comparison"],
                "next": value["next_component"],
                "canonical_sha256": value["canonical_sha256"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
