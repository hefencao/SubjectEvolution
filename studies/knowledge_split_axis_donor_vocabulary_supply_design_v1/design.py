from __future__ import annotations

from collections import Counter
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm.profiles import unified_subject_vm_capability_config
from studies.cognition_subject_vm_post86d_parameterized_operation_post_triple_owner_opportunity_grid_v1 import preflight as v0844
from studies.knowledge_alternative_role_representation_boundary_review_v1 import review as v0964
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "design.json"
NEXT = "REVIEW_GENERIC_SUBJECT_VM_OPERATION_CODEBOOK_AND_DYNAMIC_PARAMETER_CHOICE_REPRESENTATION_SOURCE_FIRST"

SOURCES = {
    "v0604": (
        ROOT / "studies/cognition_subject_vm_internal_compositional_representation_boundary_review_v1/review.json",
        "a3b0d5fda68a8d6f121611e9ce4908092252dc9d3720d3d290a4a4d99c135328",
    ),
    "v0605": (
        ROOT / "studies/cognition_unified_information_boundary_migration_review_v1/review.json",
        "28fdf13b983ea55be18e37b9a332b317b34c978353e5b25c6ac78d8d4f307104",
    ),
    "v0606": (
        ROOT / "studies/cognition_fact_only_item_source_addressed_recall_preflight_v1/preflight.json",
        "1bc91ddeebd73f8563dc896a8c9ef9dbfcdf5d65d98fc1874c9ec247ced0b0f0",
    ),
    "v0844": (
        ROOT / "studies/cognition_subject_vm_post86d_parameterized_operation_post_triple_owner_opportunity_grid_v1/preflight.json",
        "526dfa0a04069c4555c0a065e1ec2085a6cc01f67beb51bacdaff3915ee5cd34",
    ),
    "v0913": (
        ROOT / "studies/cognition_subjectvm_single_pass_founder_initialization_preflight_v1/preflight.json",
        "ae09e3d992aa6fc14d2e0929d680eb3b14450ec402e8d95e3e052282091325c1",
    ),
    "v0964": (
        ROOT / "studies/knowledge_alternative_role_representation_boundary_review_v1/review.json",
        "82534eb748c7994853286118edc395803e38b1da466d93e170c073bc6b5bd9ee",
    ),
}
ACTION_CANDIDATE_SHA = "d99a09e6537473bc9cc1a3f7219c1ba66226aca44f0650a68c51a226832227b5"


def _load_exact(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    body = dict(value)
    got = body.pop("canonical_sha256", None)
    if got != expected or canonical_sha256(body) != expected:
        raise RuntimeError(f"canonical drift: {path}")
    return value


def _file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _deep_u0_axis_audit() -> dict[str, Any]:
    """Replay the already-frozen v0.844 1024x256 identity history, zero world."""
    runtime, parent_rows, entity_ids, subject_ids = v0844._runtime(
        owner_probability=v0844.OWNER_P
    )
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("v0.844 storage required")
    child_rows = np.arange(v0844.LINEAGES, v0844.LINEAGES * 2, dtype=np.int32)
    cfg = runtime.cfg
    raw_ports = np.asarray(
        cfg.activation.candidate_argument_token_ports[1:], dtype=np.int32
    )
    # F uses the four external working-set target positions; entity port 0 is self/owner.
    external_entity_ports = np.asarray(
        cfg.activation.entity_reference_token_ports[1:], dtype=np.int32
    )
    share_port = int(cfg.activation.candidate_action_token_ports[4])

    ever_raw4 = np.zeros(v0844.LINEAGES, dtype=bool)
    ever_entity4 = np.zeros(v0844.LINEAGES, dtype=bool)
    ever_e_struct = np.zeros(v0844.LINEAGES, dtype=bool)
    ever_f_struct = np.zeros(v0844.LINEAGES, dtype=bool)
    max_raw = 0
    max_entity = 0
    max_expressed = 0
    checkpoints: list[dict[str, int]] = []

    for generation in range(1, v0844.GENERATIONS + 1):
        child_entities = np.arange(
            v0844.ENTITY_BASE + generation * v0844.LINEAGES,
            v0844.ENTITY_BASE + (generation + 1) * v0844.LINEAGES,
            dtype=np.uint64,
        )
        child_subjects = np.arange(
            v0844.SUBJECT_BASE + generation * v0844.LINEAGES,
            v0844.SUBJECT_BASE + (generation + 1) * v0844.LINEAGES,
            dtype=np.uint64,
        )
        entity_ids[child_rows] = child_entities
        subject_ids[child_rows] = child_subjects
        runtime.inherit_births(parent_rows, child_rows, entity_ids, subject_ids)

        expressed = np.asarray(storage.node_expressed[child_rows], dtype=bool)
        ports = np.asarray(storage.node_trace_port[child_rows], dtype=np.int32)
        gates = np.asarray(storage.node_trace_gate[child_rows], dtype=np.float64)
        active = expressed & (ports >= 0) & (np.abs(gates) > 1.0e-8)
        raw_count = np.stack(
            [np.any(active & (ports == p), axis=1) for p in raw_ports], axis=1
        ).sum(axis=1)
        entity_count = np.stack(
            [np.any(active & (ports == p), axis=1) for p in external_entity_ports],
            axis=1,
        ).sum(axis=1)
        share = np.any(active & (ports == share_port), axis=1)
        raw4 = raw_count == 4
        entity4 = entity_count == 4
        e_struct = raw4 & share & (entity_count >= 1)
        f_struct = entity4 & share & (raw_count >= 1)
        ever_raw4 |= raw4
        ever_entity4 |= entity4
        ever_e_struct |= e_struct
        ever_f_struct |= f_struct
        max_raw = max(max_raw, int(raw_count.max()))
        max_entity = max(max_entity, int(entity_count.max()))
        max_expressed = max(max_expressed, int(expressed.sum(axis=1).max()))
        if generation in (1, 2, 4, 8, 16, 32, 64, 128, 192, 256):
            checkpoints.append(
                {
                    "generation": generation,
                    "max_raw_roles": int(raw_count.max()),
                    "max_external_entity_roles": int(entity_count.max()),
                    "share_rows": int(np.count_nonzero(share)),
                    "E_role_complete_rows": int(np.count_nonzero(e_struct)),
                    "F_role_complete_rows": int(np.count_nonzero(f_struct)),
                }
            )

        runtime.release_deaths(parent_rows, entity_ids, subject_ids)
        entity_ids[parent_rows] = 0
        subject_ids[parent_rows] = 0
        parent_rows, child_rows = child_rows, parent_rows

    return {
        "authority": "exact replay of already-frozen v0.844 identities and generic U0 owner history",
        "lineages": v0844.LINEAGES,
        "generations": v0844.GENERATIONS,
        "births": v0844.BIRTHS,
        "owner_probability": v0844.OWNER_P,
        "raw_ports": raw_ports.tolist(),
        "external_entity_ports": external_entity_ports.tolist(),
        "share_port": share_port,
        "max_raw_roles_ever": max_raw,
        "max_external_entity_roles_ever": max_entity,
        "max_expressed_nodes_observed": max_expressed,
        "ever_all4_raw_lineages": int(np.count_nonzero(ever_raw4)),
        "ever_all4_external_entity_lineages": int(np.count_nonzero(ever_entity4)),
        "ever_E_role_complete_lineages": int(np.count_nonzero(ever_e_struct)),
        "ever_F_role_complete_lineages": int(np.count_nonzero(ever_f_struct)),
        "checkpoints": checkpoints,
    }


def _favorable_independent_locus_mixing_reference() -> dict[str, Any]:
    """Relaxed role-only reference using empirical v0.913 per-locus founder marginals.

    This is deliberately more permissive than one ordinary two-parent child: each
    fixed node locus independently samples from the entire founder allele pool,
    compatibility/max-node/edge/Learning-ready constraints are ignored. It is a
    favorable random-mixing reference, not a mathematical upper bound under
    role-conditioned selection or arbitrary future mechanisms.
    """
    cfg, storage, founders, _, _ = v0964._founders()
    raw_ports = list(map(int, cfg.activation.candidate_argument_token_ports[1:]))
    external_entity_ports = list(map(int, cfg.activation.entity_reference_token_ports[1:]))
    share_port = int(cfg.activation.candidate_action_token_ports[4])
    bit_for = {p: i for i, p in enumerate(raw_ports)}
    bit_for.update({p: 4 + i for i, p in enumerate(external_entity_ports)})
    bit_for[share_port] = 8
    count = int(founders.size)

    distribution: dict[int, float] = {0: 1.0}
    for locus in range(storage.node_capacity):
        counts: Counter[int] = Counter()
        for row in founders.tolist():
            active = (
                bool(storage.node_expressed[row, locus])
                and int(storage.node_trace_port[row, locus]) >= 0
                and abs(float(storage.node_trace_gate[row, locus])) > 1.0e-8
            )
            port = int(storage.node_trace_port[row, locus]) if active else -1
            bit = bit_for.get(port)
            counts[0 if bit is None else (1 << bit)] += 1
        probabilities = {mask: n / count for mask, n in counts.items()}
        updated: dict[int, float] = {}
        for state, ps in distribution.items():
            for mask, pm in probabilities.items():
                updated[state | mask] = updated.get(state | mask, 0.0) + ps * pm
        distribution = updated

    raw_mask = sum(1 << i for i in range(4))
    entity_mask = sum(1 << (4 + i) for i in range(4))
    share_mask = 1 << 8
    p_raw4 = sum(p for s, p in distribution.items() if (s & raw_mask) == raw_mask)
    p_entity4 = sum(
        p for s, p in distribution.items() if (s & entity_mask) == entity_mask
    )
    p_e = sum(
        p
        for s, p in distribution.items()
        if (s & raw_mask) == raw_mask and (s & share_mask) and (s & entity_mask)
    )
    p_f = sum(
        p
        for s, p in distribution.items()
        if (s & entity_mask) == entity_mask and (s & share_mask) and (s & raw_mask)
    )
    return {
        "authority": "v0.913 fixed founder per-node-locus empirical marginals",
        "model": "independent sampling of every fixed node locus from the whole founder allele pool; role-only; ignores compiler/max-node/edges/Learning-ready",
        "is_mathematical_upper_bound": False,
        "is_more_permissive_than_one_ordinary_two_parent_child": True,
        "all4_raw_probability": p_raw4,
        "all4_external_entity_probability": p_entity4,
        "E_role_complete_probability": p_e,
        "F_role_complete_probability": p_f,
        "expected_E_per_4096": p_e * 4096,
        "expected_F_per_4096": p_f * 4096,
        "expected_E_per_million": p_e * 1_000_000,
        "expected_F_per_million": p_f * 1_000_000,
        "mean_random_trials_per_E_role_complete": 1.0 / p_e,
        "mean_random_trials_per_F_role_complete": 1.0 / p_f,
    }


def build_design() -> dict[str, Any]:
    source = {name: _load_exact(path, sha) for name, (path, sha) in SOURCES.items()}
    v0604, v0605, v0606, v0964 = (
        source["v0604"], source["v0605"], source["v0606"], source["v0964"]
    )
    deep = _deep_u0_axis_audit()
    mixing = _favorable_independent_locus_mixing_reference()
    cfg = unified_subject_vm_capability_config()
    action_candidate_sha = _file_sha(ROOT / "src/se/subject_vm/action_candidate.py")

    raw_ports = list(map(int, cfg.activation.candidate_argument_token_ports[1:]))
    external_entity_ports = list(map(int, cfg.activation.entity_reference_token_ports[1:]))
    facts = {
        "all_source_artifacts_exact": len(source) == len(SOURCES),
        "v0964_split_axis_selected": v0964["status"] == "SAME_SOURCE_EF_OVERCONSTRAINT_REJECTED_SPLIT_AXIS_DONOR_VOCABULARY_QUALIFICATION_SELECTED",
        "current_86d_fact_only_input": cfg.activation.input_port_schema == "objective-entity-relation-objective-item-feedback-input-ports-v1",
        "current_raw_ports_exact": raw_ports == [17, 18, 22, 23],
        "current_external_entity_ports_exact": external_entity_ports == [1, 2, 3, 4],
        "current_share_port12": int(cfg.activation.candidate_action_token_ports[4]) == 12,
        "current_trace_width24": int(cfg.trace.token_width) == 24,
        "action_candidate_decoder_source_unchanged_since_v0604": action_candidate_sha == ACTION_CANDIDATE_SHA,
        "v0604_exact_positive_decoder_debt_recorded": v0604["trace_consumer_audit"]["reclassification"] == "CONTINUOUS_CARRIER_WITH_FIXED_OPERATION_CODEBOOK_NOT_GENERAL_SEMANTIC_FREE_LATENT",
        "v0605_phase_b_codebook_separation_left_open": "separated" in v0605["migration_architecture"]["phase_b_open_question"],
        "v0605_full_fixed_consumer_codebook_after_phase_a": v0605["actuator_capacity_completion"]["fixed_consumer_port_count_after_completion"] == 24,
        "v0606_five_argument_coordinates_mechanically_qualified": v0606["five_coordinate_share"]["argument_ports"] == [16, 17, 18, 22, 23],
        "deep_u0_exact1024x256": deep["lineages"] == 1024 and deep["generations"] == 256 and deep["births"] == 262144,
        "deep_u0_max_raw_only2": deep["max_raw_roles_ever"] == 2,
        "deep_u0_max_external_entity_only2": deep["max_external_entity_roles_ever"] == 2,
        "deep_u0_E_role_complete_zero": deep["ever_E_role_complete_lineages"] == 0,
        "deep_u0_F_role_complete_zero": deep["ever_F_role_complete_lineages"] == 0,
        "favorable_random_mixing_E_below_1e_10": 0.0 < mixing["E_role_complete_probability"] < 1.0e-10,
        "favorable_random_mixing_F_below_1e_10": 0.0 < mixing["F_role_complete_probability"] < 1.0e-10,
        "favorable_random_mixing_ignores_learning_ready": "Learning-ready" in mixing["model"],
        "zero_new_simulation": True,
        "zero_new_identity": True,
        "no_shared_runtime_change": True,
    }

    contracts = {
        "split_axis_scientific_requirement_retained": True,
        "same_A_downstream_requirement_retained": True,
        "do_not_run_H128_without_axis_source": True,
        "do_not_extend_v0844_depth_or_replace_identity": True,
        "do_not_start_random_two_parent_grid_after_favorable_reference_is_extremely_sparse": True,
        "role_conditioned_parent_pairing_is_A1_only_not_U0_authority": True,
        "do_not_enable_GenomeOrganization_for_EF": True,
        "do_not_tune_founder_rate_mutation_rate_or_depth": True,
        "do_not_expand_node_capacity": True,
        "do_not_add_hidden_XY_semantic_decoder": True,
        "do_not_treat_random_mixing_reference_as_formal_upper_bound": True,
        "restore_v0605_phase_b_as_general_architecture_question": True,
        "next_review_must_compare_final_actuator_discreteness_vs_internal_operation_codebook": True,
        "next_review_must_prefer_existing_latent_ThoughtEvent_working_set_owners_before_new_mechanism": True,
        "no_representation_mechanism_admitted_in_this_unit": True,
        "transfer_G_selection_hold": True,
        "zero_world_steps": True,
        "production_default_unchanged": True,
    }

    routes = {
        "DEEPER_SAME_SINGLE_PARENT_U0_SEARCH": {
            "decision": "REJECT_LOW_INFORMATION_VALUE",
            "reason": "the already-frozen v0.844 262,144-birth U0 history never reaches four alternatives on either axis and tops out at two; another nearby depth extension would repeat the same search geometry",
        },
        "RANDOM_TWO_PARENT_MIXING_GRID": {
            "decision": "REJECT_AS_NEXT_PRIMARY",
            "reason": "fixed-locus recombination is mechanically useful, but an intentionally favorable independent-locus random-mixing reference gives only about 3e-11 E and 2.6e-11 F role-complete probability before compiler, edge, or Learning-ready constraints",
        },
        "ROLE_CONDITIONED_PARENT_ASSEMBLY": {
            "decision": "A1_MECHANICAL_CONTROL_ONLY",
            "reason": "choosing parents because they carry required raw/entity/SHARE ports would directly supply the benchmark vocabulary and cannot establish unassisted donor capability",
        },
        "GENOME_ORGANIZATION_RATE_DEPTH_NODE_CAPACITY_RESCUE": {
            "decision": "REJECT_NOT_ADMITTED",
            "reason": "GenomeOrganization does not create missing trace alleles; each split axis already fits max_expressed_nodes=8; rate/depth/capacity tuning would be result-first rescue",
        },
        "GENERAL_OPERATION_CODEBOOK_PARAMETER_CHOICE_REPRESENTATION_REVIEW": {
            "decision": "SELECT",
            "reason": "v0.604-v0.605 already identified exact-positive fixed operation codebook saturation as an open general representation debt; v0.965 now adds U0 and random-mixing evidence that literal preformed alternatives create impractical source search geometry",
        },
    }

    value: dict[str, Any] = {
        "schema": "se-knowledge-split-axis-donor-vocabulary-supply-design-v1",
        "status": "SPLIT_AXIS_LITERAL_VOCABULARY_SUPPLY_UNQUALIFIED_DEEP_U0_AND_FAVORABLE_RANDOM_MIXING_SPARSE_OPERATION_CODEBOOK_REPRESENTATION_REVIEW_NEXT",
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "design_contracts": contracts,
        "design_contract_passed": sum(map(bool, contracts.values())),
        "design_contract_total": len(contracts),
        "deep_u0_role_supply": deep,
        "favorable_random_mixing_reference": mixing,
        "current_abi": {
            "input_schema": cfg.activation.input_port_schema,
            "trace_width": int(cfg.trace.token_width),
            "entity_reference_ports": list(map(int, cfg.activation.entity_reference_token_ports)),
            "action_ports": list(map(int, cfg.activation.candidate_action_token_ports)),
            "argument_ports": list(map(int, cfg.activation.candidate_argument_token_ports)),
            "recall_query_ports": list(map(int, cfg.thought_event.recall.request_emission.query_token_ports)),
            "action_candidate_source_sha256": action_candidate_sha,
            "decoder_semantics": "exactly-one positive Action; at-most-one positive argument; multi-positive rows fail closed",
        },
        "historical_architecture_link": {
            "v0604_trace_reclassification": v0604["trace_consumer_audit"]["reclassification"],
            "v0605_phase_b_open_question": v0605["migration_architecture"]["phase_b_open_question"],
            "v0605_fixed_consumer_ports_after_phase_a": v0605["actuator_capacity_completion"]["fixed_consumer_port_count_after_completion"],
            "new_evidence_added_by_v0965": "deep unassisted U0 axis-vocabulary formation remains <=2 roles over 262,144 frozen births; favorable random independent-locus mixing of fixed founder alleles still makes complete single-axis role sets ~1e-11",
        },
        "routes": routes,
        "decision": {
            "next_p0": NEXT,
            "axis_complete_source_qualified": False,
            "H128_authorized": False,
            "new_mechanism_admitted": False,
            "fresh_search_authorized": False,
            "representation_review_reopened": True,
        },
        "claim_boundary": "Zero-Simulation design/source audit. It establishes that the current literal operation vocabulary has not produced axis-complete E/F donor role sets in an already-frozen 262,144-birth U0 history and that task-blind random founder-locus mixing is still extremely sparse in a favorable role-only reference. It does not prove a mathematical impossibility, does not make the random-mixing reference a formal upper bound, does not qualify Learning, and does not authorize a decoder/ABI/GenomeOrganization/node/rate/depth change. It reopens the pre-existing v0.605 Phase-B operation-codebook/latent-carrier representation question for a general source-first review.",
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "next_component": NEXT,
    }
    value["canonical_sha256"] = canonical_sha256(value)
    return value


def validate_design(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        raise RuntimeError([k for k, ok in value["source_facts"].items() if not ok])
    if value["design_contract_passed"] != value["design_contract_total"]:
        raise RuntimeError([k for k, ok in value["design_contracts"].items() if not ok])
    if value["simulation_runs"] or value["simulation_step_calls"] or value["fresh_scientific_runs"]:
        raise RuntimeError("v0.965 must remain zero Simulation/fresh")
    if value["shared_runtime_change"]:
        raise RuntimeError("v0.965 must not change shared runtime")


def main() -> None:
    value = build_design()
    validate_design(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": value["status"],
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "contracts": f"{value['design_contract_passed']}/{value['design_contract_total']}",
        "deep": value["deep_u0_role_supply"],
        "mixing": value["favorable_random_mixing_reference"],
        "next": value["next_component"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
