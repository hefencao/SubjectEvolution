from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm import SubjectVMRuntime
from studies.cognition_hereditary_protocol_learning_joint_depth_accumulation_preflight_v1.instrument import (
    advance_generation,
    generation_entity_ids,
)
from studies.knowledge_compositional_donor_full_share_learning_colocation_envelope_v1.preflight import (
    _learning_surface,
)
from studies.knowledge_founder_activated_integrated_sender_content_paired_panel_preflight_v1 import (
    panel as integrated,
)
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import (
    canonical_sha256,
)

HERE = Path(__file__).resolve().parent
OUT = HERE / "design.json"
SOURCES = {
    "v0897": (
        Path("studies/knowledge_compositional_donor_autonomous_dual_parameter_role_native_writer_v1/preflight.json"),
        "0f34ebdcb4bc5fd5038122b5d631bfcc44e7292dd6a88002e7f39670054c72c5",
    ),
    "v0898": (
        Path("studies/knowledge_compositional_donor_autonomous_dual_parameter_learned_heldout_identity_readback_v1/preflight.json"),
        "c35713371dbb9e768cd2e55a83bbf988c7c6015d4e65777b8fd5576736827fd1",
    ),
    "v0913": (
        Path("studies/cognition_subjectvm_single_pass_founder_initialization_preflight_v1/preflight.json"),
        "ae09e3d992aa6fc14d2e0929d680eb3b14450ec402e8d95e3e052282091325c1",
    ),
    "v0951": (
        Path("studies/cognition_hereditary_protocol_learning_joint_depth_accumulation_v1/result.json"),
        "a46b7460fea5c5ec9693d78dc160e8a15a3d95a7faee3f7ddac06cb1daf5e8c6",
    ),
}
RUN_SEED = 946001
N = 4096
ENTITY_BASE = 946_100_000
SUBJECT_BASE = 946_200_000
MAX_GENERATION = 8
NEXT = "REVIEW_GENERIC_SUBJECT_VM_ALTERNATIVE_ROLE_VOCABULARY_REPRESENTATION_BOUNDARY_SOURCE_FIRST"


def _load_exact(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text())
    body = dict(value)
    got = body.pop("canonical_sha256")
    if got != expected or canonical_sha256(body) != expected:
        raise RuntimeError(f"artifact drift: {path}")
    return value


def _role_snapshot(storage: Any, rows: np.ndarray, generation: int, cfg: Any) -> dict[str, Any]:
    normalized = np.asarray(rows, dtype=np.int32)
    expressed = np.asarray(storage.node_expressed[normalized], dtype=bool)
    trace_port = np.asarray(storage.node_trace_port[normalized], dtype=np.int32)
    trace_gate = np.asarray(storage.node_trace_gate[normalized], dtype=np.float64)
    active = expressed & (trace_port >= 0) & (np.abs(trace_gate) > 1.0e-8)

    argument_ports = tuple(int(x) for x in cfg.activation.candidate_argument_token_ports)
    # Candidate coordinate 0 is energy. E uses the four raw-resource coordinates 1..4.
    raw_argument_ports = tuple(argument_ports[1:])
    entity_ports = tuple(int(x) for x in cfg.activation.entity_reference_token_ports)
    share_port = int(cfg.activation.candidate_action_token_ports[4])

    raw_mask = np.stack(
        [np.any(active & (trace_port == port), axis=1) for port in raw_argument_ports], axis=1
    )
    entity_mask = np.stack(
        [np.any(active & (trace_port == port), axis=1) for port in entity_ports], axis=1
    )
    argument_mask = np.stack(
        [np.any(active & (trace_port == port), axis=1) for port in argument_ports], axis=1
    )
    raw_count = raw_mask.sum(axis=1)
    entity_count = entity_mask.sum(axis=1)
    argument_count = argument_mask.sum(axis=1)
    share = np.any(active & (trace_port == share_port), axis=1)
    learning_ready = np.asarray(
        [bool(_learning_surface(storage, int(row))["fact_feedback_and_eligibility"]) for row in normalized],
        dtype=bool,
    )
    share_ready = share & learning_ready

    def histogram(values: np.ndarray) -> dict[str, int]:
        maximum = int(values.max()) if values.size else 0
        return {str(i): int(np.count_nonzero(values == i)) for i in range(maximum + 1)}

    return {
        "generation": int(generation),
        "rows": int(normalized.size),
        "raw_role_histogram": histogram(raw_count),
        "entity_role_histogram": histogram(entity_count),
        "all_argument_role_histogram": histogram(argument_count),
        "share": int(np.count_nonzero(share)),
        "learning_ready": int(np.count_nonzero(learning_ready)),
        "share_learning_ready": int(np.count_nonzero(share_ready)),
        "multi_raw_role": int(np.count_nonzero(raw_count >= 2)),
        "multi_entity_role": int(np.count_nonzero(entity_count >= 2)),
        "multi_raw_and_entity_role": int(np.count_nonzero((raw_count >= 2) & (entity_count >= 2))),
        "share_ready_multi_raw": int(np.count_nonzero(share_ready & (raw_count >= 2))),
        "share_ready_multi_entity": int(np.count_nonzero(share_ready & (entity_count >= 2))),
        "share_ready_multi_raw_and_entity": int(
            np.count_nonzero(share_ready & (raw_count >= 2) & (entity_count >= 2))
        ),
        "share_ready_all4_raw": int(np.count_nonzero(share_ready & (raw_count == 4))),
        "share_ready_atleast4_entity": int(np.count_nonzero(share_ready & (entity_count >= 4))),
        "share_ready_all4_raw_atleast4_entity": int(
            np.count_nonzero(share_ready & (raw_count == 4) & (entity_count >= 4))
        ),
    }


def _replay_v0951_role_supply(v0951: dict[str, Any]) -> list[dict[str, Any]]:
    cfg = integrated.build_config(RUN_SEED, founder_on=True).subject_vm
    entities = np.zeros(2 * N, dtype=np.uint64)
    subjects = np.zeros(2 * N, dtype=np.uint64)
    g0e, g0s = generation_entity_ids(
        0, N, entity_base=ENTITY_BASE, subject_base=SUBJECT_BASE
    )
    entities[:N] = g0e
    subjects[:N] = g0s
    a = np.arange(N, dtype=np.int32)
    b = np.arange(N, 2 * N, dtype=np.int32)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=2 * N,
        active_rows=a,
        entity_ids=entities,
        subject_ids=subjects,
        run_seed=RUN_SEED,
    )
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("storage required")

    records = [_role_snapshot(storage, a, 0, cfg)]
    parent, child = a, b
    for generation in range(1, MAX_GENERATION + 1):
        child_entities, child_subjects = generation_entity_ids(
            generation, N, entity_base=ENTITY_BASE, subject_base=SUBJECT_BASE
        )
        _, _ = advance_generation(
            runtime,
            parent_rows=parent,
            child_rows=child,
            entity_ids=entities,
            subject_ids=subjects,
            child_entities=child_entities,
            child_subjects=child_subjects,
            generation=generation,
        )
        records.append(_role_snapshot(storage, child, generation, cfg))
        parent, child = child, parent

    checkpoints = {int(k): v for k, v in v0951["checkpoints"].items()}
    by_generation = {int(x["generation"]): x for x in records}
    for generation in (0, 2, 4, 8):
        if by_generation[generation]["learning_ready"] != int(
            checkpoints[generation]["fact_learning_ready"]
        ):
            raise RuntimeError(f"v0.951 learning-ready replay drift at g{generation}")
    return records


def build_design() -> dict[str, Any]:
    source = {name: _load_exact(path, sha) for name, (path, sha) in SOURCES.items()}
    v0897 = source["v0897"]
    v0898 = source["v0898"]
    v0951 = source["v0951"]
    cfg = integrated.build_config(RUN_SEED, founder_on=True).subject_vm

    v0897_write_port_sets = [
        sorted({int(x["trace_port"]) for x in row["native"]["node_learned_records"]})
        for row in v0897["records"]
    ]
    role_history = _replay_v0951_role_supply(v0951)
    max_multi_raw = max(int(x["multi_raw_role"]) for x in role_history)
    max_multi_entity = max(int(x["multi_entity_role"]) for x in role_history)
    max_share_ready_both = max(int(x["share_ready_multi_raw_and_entity"]) for x in role_history)
    g8 = role_history[-1]

    node_capacity = sum(int(region.node_capacity) for region in cfg.regions)
    raw_ports = list(map(int, cfg.activation.candidate_argument_token_ports[1:]))
    entity_ports = list(map(int, cfg.activation.entity_reference_token_ports))
    share_port = int(cfg.activation.candidate_action_token_ports[4])
    minimum_full_ef_trace_ports = 1 + 4 + 4

    facts = {
        "all_frozen_sources_exact": len(source) == len(SOURCES),
        "v0897_all19": v0897["aggregate"]["sources"] == 19,
        "v0897_all_coord4": v0897["source_facts"]["all_native_coord4"],
        "v0897_all_literal_write_ports_2_12_23": all(
            ports == [2, 12, 23] for ports in v0897_write_port_sets
        ),
        "v0898_only_same_slot_boundary": "slot permutation" in v0898["claim_boundary"],
        "current_raw_argument_ports_exact": raw_ports == [17, 18, 22, 23],
        "current_entity_reference_ports_exact": entity_ports == [0, 1, 2, 3, 4],
        "current_share_port_exact12": share_port == 12,
        "current_node_capacity16": node_capacity == 16,
        "signal_target_projection_disabled": not cfg.signal_target_projection.enabled,
        "v0951_fixed4096x8": v0951["panel"]["lineages"] == N
        and v0951["panel"]["maximum_generation"] == MAX_GENERATION
        and v0951["panel"]["total_births"] == 32768,
        "v0951_replay_generations0_to8": [x["generation"] for x in role_history]
        == list(range(9)),
        "v0951_multi_raw_zero_all_generations": max_multi_raw == 0,
        "v0951_multi_entity_zero_all_generations": max_multi_entity == 0,
        "v0951_share_ready_multi_both_zero_all_generations": max_share_ready_both == 0,
        "v0951_g8_share81": g8["share"] == 81,
        "v0951_g8_learning_ready791": g8["learning_ready"] == 791,
        "v0951_g8_share_learning_ready22": g8["share_learning_ready"] == 22,
        "v0951_g8_multi_raw_zero": g8["multi_raw_role"] == 0,
        "v0951_g8_multi_entity_zero": g8["multi_entity_role"] == 0,
        "full_EF_literal_basis_minimum9_of16": minimum_full_ef_trace_ports == 9
        and minimum_full_ef_trace_ports <= node_capacity,
        "zero_new_simulation": True,
        "zero_fresh_identity": True,
        "no_shared_runtime_change": True,
    }
    contracts = {
        "supersede_all19_direct_EF_execution": True,
        "do_not_treat_fixed_literal_source_as_learning_negative": True,
        "do_not_rotate_or_retarget_source_ports_by_hidden_answer": True,
        "do_not_select_source_by_hidden_X_or_Y": True,
        "do_not_select_only_v0898_positive_six": True,
        "do_not_expand_v0951_beyond_generation8": True,
        "reuse_only_v0951_frozen_identity_history": True,
        "alternative_role_metrics_task_outcome_blind": True,
        "multi_role_ge2_is_minimal_nontrivial_precondition_not_success_gate": True,
        "full_four_way_basis_is_representation_cost_not_required_mechanism": True,
        "do_not_enable_signal_target_projection_as_candidate_shortcut": True,
        "do_not_add_scalar_coordinate_decoder": True,
        "do_not_add_teacher_correct_target_or_correct_resource": True,
        "do_not_enable_lifetime_structural_retargeting_without_admission": True,
        "do_not_enable_nglk_genome_organization_two_parent_as_rescue": True,
        "do_not_tune_founder_or_mutation_rate_for_EF": True,
        "do_not_run_transfer_G_selection": True,
        "representation_boundary_review_before_new_mechanism": True,
        "source_supply_and_schema_capacity_kept_separate": True,
        "v0897_writer_positive_retained": True,
        "v0898_same_slot_positive_retained": True,
        "zero_simulation": True,
        "zero_simulation_steps": True,
        "production_default_unchanged": True,
    }

    routes = {
        "RUN_ALL19_EF_H128": {
            "decision": "REJECT",
            "reason": "all19 task-entry graphs share one entity-reference role and one raw-argument role; E/F nontrivial alternatives are structurally unavailable before Learning",
        },
        "ROTATE_PORTS_TO_MATCH_HIDDEN_XY": {
            "decision": "REJECT",
            "reason": "would inject the hidden answer through source structure rather than test learned structured responsibility",
        },
        "WAIT_FOR_MORE_RANDOM_FIXED32_OR_SHALLOW_DEPTH": {
            "decision": "REJECT_NOW",
            "reason": "the exact frozen 4096x8 hereditary history has zero multi-raw and zero multi-entity sources at every generation; another nearby sparse-supply panel has low information value",
        },
        "ENABLE_EXISTING_OPTIONAL_ORGANIZATION_OR_NEW_LIFETIME_RETARGETING": {
            "decision": "NOT_AUTHORIZED",
            "reason": "the observation identifies representation/development debt but does not choose a mechanism; generic alternatives must be compared source-first",
        },
        "REPRESENTATION_DEVELOPMENT_BOUNDARY_REVIEW": {
            "decision": "SELECT",
            "reason": "separate a broad operation-vocabulary width/development issue from E/F benchmark semantics before deciding whether to defer, reuse an existing generic substrate, or admit a more general representation change",
        },
    }

    out = {
        "schema": "se-knowledge-alternative-role-donor-vocabulary-reentry-design-v1",
        "status": "POST_AUTONOMOUS_EF_REENTRY_SUPERSEDED_FIXED_LITERAL_VOCABULARY_SHALLOW_HEREDITARY_MULTI_ROLE_ZERO_REPRESENTATION_REVIEW_NEXT",
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "design_contracts": contracts,
        "design_contract_passed": sum(map(bool, contracts.values())),
        "design_contract_total": len(contracts),
        "literal_vocabulary": {
            "v0897_sources": 19,
            "v0897_native_write_trace_port_sets": v0897_write_port_sets,
            "entity_reference_port": 2,
            "share_action_port": 12,
            "raw_argument_port": 23,
            "candidate_coordinate": 4,
            "interpretation": "the source family can learn continuous target/argument parameters on one fixed literal operation vocabulary but cannot learn discrete port retargeting during lifetime",
        },
        "current_abi": {
            "node_capacity": node_capacity,
            "entity_reference_token_ports": entity_ports,
            "candidate_argument_token_ports": list(map(int, cfg.activation.candidate_argument_token_ports)),
            "E_raw_argument_token_ports": raw_ports,
            "share_action_token_port": share_port,
            "signal_target_projection_enabled": bool(cfg.signal_target_projection.enabled),
            "full_EF_literal_basis_minimum_distinct_trace_ports": minimum_full_ef_trace_ports,
            "full_EF_literal_basis_fraction_of_node_capacity": minimum_full_ef_trace_ports / node_capacity,
        },
        "frozen_shallow_hereditary_role_supply": role_history,
        "route_comparison": routes,
        "next_review": {
            "id": NEXT,
            "questions": [
                "Is the observed lack of alternative operation roles primarily a shallow developmental-supply issue, a one-port-per-node representation-width cost, or both?",
                "Can an already accepted generic substrate address this without task-conditioned structure or rate tuning?",
                "Should E/F remain blocked pending generic graph organization, or is a more general candidate representation change justified independently of E/F?",
            ],
            "forbidden_shortcuts": [
                "hidden-X/Y source rotation",
                "task-specific port scaffold",
                "scalar correct-coordinate decoder",
                "Selection rescue",
                "result-conditioned founder/rate/depth expansion",
            ],
        },
        "historical_birth_replay": 32768,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "default_change": False,
        "next_component": NEXT,
        "claim_boundary": "Zero-Simulation source/representation design using only frozen pre-existing evidence and exact v0.951 identities. It supersedes the all19 direct E/F execution because those sources lack nontrivial alternative discrete roles. It does not establish a hard schema impossibility, choose a new mechanism, qualify E/F, transfer, G, fitness or Selection, or authorize NGLK/GenomeOrganization/two-parent/rate/default changes.",
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def validate(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        raise RuntimeError([k for k, ok in value["source_facts"].items() if not ok])
    if value["design_contract_passed"] != value["design_contract_total"]:
        raise RuntimeError([k for k, ok in value["design_contracts"].items() if not ok])


def main() -> None:
    value = build_design()
    validate(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    print(
        json.dumps(
            {
                "status": value["status"],
                "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
                "contracts": f"{value['design_contract_passed']}/{value['design_contract_total']}",
                "g8": value["frozen_shallow_hereditary_role_supply"][-1],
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
