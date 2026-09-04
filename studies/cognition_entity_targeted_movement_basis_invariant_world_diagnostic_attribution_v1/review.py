from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
WORLD_STUDY = PROJECT / "studies/cognition_entity_targeted_movement_basis_invariant_world_diagnostic_v1"
sys.path[:0] = [str(PROJECT / "src"), str(WORLD_STUDY)]

from pipeline import HORIZON, causal_carrier, load_npz
from se.policy import Action
from se.subject_vm.profiles import unified_subject_vm_capability_config

ROOT = Path(
    "/home/unkloser/projects/SubjectEvolution-results/"
    "cognition_entity_targeted_movement_basis_invariant_world_diagnostic_v1"
)
SCHEMA = "se-cognition-entity-targeted-movement-basis-invariant-world-diagnostic-attribution-v1"
NEXT_P0 = "REVIEW_GENERIC_SUBJECT_VM_OPERATION_TOKEN_TRACE_PROJECTION_SEARCH_GEOMETRY_SOURCE_FIRST"


def file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _canonical_exact(payload: dict[str, Any], key: str = "canonical_sha256") -> bool:
    expected = payload.get(key)
    unsigned = {k: v for k, v in payload.items() if k != key}
    return isinstance(expected, str) and canonical_sha(unsigned) == expected


def build() -> dict[str, Any]:
    assessment_path = ROOT / "assessment.json"
    raw_path = ROOT / "raw.json"
    assessment = json.loads(assessment_path.read_text())
    raw = json.loads(raw_path.read_text())
    if not _canonical_exact(assessment) or not _canonical_exact(raw):
        raise RuntimeError("frozen fresh426 assessment/raw canonical drift")
    if assessment["raw_identity"] != raw["canonical_sha256"]:
        raise RuntimeError("assessment/raw identity drift")

    activation = unified_subject_vm_capability_config().activation
    entity_ports_all = tuple(int(v) for v in activation.entity_reference_token_ports)
    external_entity_ports = tuple(entity_ports_all[1:])
    action_ports = tuple(int(v) for v in activation.candidate_action_token_ports)
    move_port = int(action_ports[int(Action.MOVE_SOCIAL)])
    trace_width = 24

    standing_keys = ("inherited_births", "mutated_births", "node_input_mutations", "node_trace_mutations")
    standing = {key: 0 for key in standing_keys}
    ecological = {key: 0 for key in standing_keys}
    trace_hist: dict[str, int] = {}
    structural = {
        key: 0
        for key in (
            "trace_any",
            "trace_ge2",
            "has_any_action",
            "has_move_action",
            "has_external_entity",
            "has_move_and_external",
        )
    }
    functional = {
        key: 0
        for key in (
            "rank_support",
            "any_action",
            "move_action",
            "external_entity",
            "any_action_and_external",
        )
    }
    move_sources: list[dict[str, Any]] = []
    final_by_seed: dict[int, dict[str, int]] = {}
    rows_seen_sources = 0
    emitted_candidate_sources = 0

    for record_path in sorted(ROOT.glob("seed_*/seed_result.json")):
        record = json.loads(record_path.read_text())
        seed = int(record["seed"])
        counts = record["diagnostic"]["counts"]
        accounting = record["diagnostic"]["candidate_route_accounting_totals"]
        rows_seen_sources += int(int(accounting["rows_seen"]) > 0)
        emitted_candidate_sources += int(int(accounting["emitted_candidates"]) > 0)
        if int(counts["move_social_candidate"]) > 0:
            move_sources.append(
                {
                    "seed": seed,
                    "move_social_candidate_rows": int(counts["move_social_candidate"]),
                    "external_reference_supply_rows": int(counts["move_social_external_reference_any"]),
                    "entity_token_zero_rows": int(counts["move_social_entity_token_zero"]),
                    "entity_token_single_rows": int(counts["move_social_entity_token_single"]),
                    "entity_token_multi_rows": int(counts["move_social_entity_token_multi"]),
                }
            )
        for key in standing_keys:
            standing[key] += int(record["standing"]["topology_accounting"][key])
            ecological[key] += int(record["world_topology_accounting"][key])

        snapshot = record_path.parent / record["snapshot_file"]
        if file_sha(snapshot) != record["snapshot_sha256"]:
            raise RuntimeError(f"snapshot SHA drift for {seed}")
        arrays = load_npz(snapshot.read_bytes())
        expressed = np.asarray(arrays["node_expressed"], dtype=bool)
        trace_port = np.asarray(arrays["node_trace_port"], dtype=np.int16)
        trace_gate = np.asarray(arrays["node_trace_gate"], dtype=np.float32)
        active = expressed & (trace_port >= 0) & (trace_gate != 0.0)
        active_count = active.sum(axis=1)
        for count in active_count.tolist():
            trace_hist[str(int(count))] = trace_hist.get(str(int(count)), 0) + 1

        has_action = np.any(active & np.isin(trace_port, action_ports), axis=1)
        has_move = np.any(active & (trace_port == move_port), axis=1)
        has_external = np.any(active & np.isin(trace_port, external_entity_ports), axis=1)
        has_both = has_move & has_external
        structural["trace_any"] += int(np.count_nonzero(active_count > 0))
        structural["trace_ge2"] += int(np.count_nonzero(active_count >= 2))
        structural["has_any_action"] += int(np.count_nonzero(has_action))
        structural["has_move_action"] += int(np.count_nonzero(has_move))
        structural["has_external_entity"] += int(np.count_nonzero(has_external))
        structural["has_move_and_external"] += int(np.count_nonzero(has_both))

        per_source = {
            "endpoint_count": int(record["sampled_endpoint_count"]),
            "has_move_action": int(np.count_nonzero(has_move)),
            "has_external_entity": int(np.count_nonzero(has_external)),
            "has_move_and_external": int(np.count_nonzero(has_both)),
            "rank_support": 0,
            "move_action_causal": 0,
            "external_entity_causal": 0,
            "action_and_external_causal": 0,
        }
        for index in range(int(record["sampled_endpoint_count"])):
            carrier = np.asarray(causal_carrier(arrays, index), dtype=np.float64)
            rank = int(np.linalg.matrix_rank(carrier, tol=1e-10))
            reshaped = carrier.reshape(4, HORIZON, trace_width)
            nonzero = np.abs(reshaped) > 1e-10
            any_action = bool(nonzero[:, :, action_ports].any())
            move_action = bool(nonzero[:, :, move_port].any())
            external_entity = bool(nonzero[:, :, external_entity_ports].any())
            both_causal = bool(any_action and external_entity)
            functional["rank_support"] += int(rank > 0)
            functional["any_action"] += int(any_action)
            functional["move_action"] += int(move_action)
            functional["external_entity"] += int(external_entity)
            functional["any_action_and_external"] += int(both_causal)
            per_source["rank_support"] += int(rank > 0)
            per_source["move_action_causal"] += int(move_action)
            per_source["external_entity_causal"] += int(external_entity)
            per_source["action_and_external_causal"] += int(both_causal)
        final_by_seed[seed] = per_source

    transfer_sources = [
        int(row["seed"])
        for row in assessment["basis_invariant_sidecar"]["sources"]
        if int(row["rank_support_count"]) > 0
    ]
    move_ids = [int(row["seed"]) for row in move_sources]
    candidate_final_sidecar = [
        {"seed": seed, **final_by_seed[seed]} for seed in move_ids
    ]

    endpoints = int(assessment["basis_invariant_sidecar"]["endpoint_count"])
    expected_structural_both = (
        float(structural["has_move_action"] * structural["has_external_entity"] / endpoints)
        if endpoints
        else 0.0
    )
    observed_expected_ratio = (
        float(structural["has_move_and_external"] / expected_structural_both)
        if expected_structural_both
        else None
    )

    bootstrap = PROJECT / "src/se/experiments/subject_vm_feedback_mixing_standing_variation.py"
    lifecycle = PROJECT / "src/se/subject_vm/lifecycle.py"
    binder = PROJECT / "src/se/subject_vm/entity_relation_working_set.py"
    profile = PROJECT / "src/se/subject_vm/profiles.py"
    recorder = PROJECT / "studies/cognition_entity_targeted_movement_target_reference_binding_currentness_diagnostic_v1/recorder.py"
    bootstrap_text = bootstrap.read_text()
    lifecycle_text = lifecycle.read_text()

    body = {
        "schema": SCHEMA,
        "evidence_class": "FROZEN_RAW_SOURCE_ARCHITECTURE_ATTRIBUTION",
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "formal_result_preserved": assessment["classification"],
        "formal_identity": {
            "raw_canonical_sha256": raw["canonical_sha256"],
            "assessment_canonical_sha256": assessment["canonical_sha256"],
            "assessment_file_sha256": file_sha(assessment_path),
        },
        "fixed_consumer_abi": {
            "trace_width": trace_width,
            "entity_reference_token_ports": list(entity_ports_all),
            "external_entity_reference_token_ports": list(external_entity_ports),
            "candidate_action_token_ports": list(action_ports),
            "move_social_action_id": int(Action.MOVE_SOCIAL),
            "move_social_operation_token_port": move_port,
            "binder_positive_rule": "operation token > 0; exact-one entity-reference token required",
        },
        "candidate_funnel": {
            "rows_seen_source_support": rows_seen_sources,
            "emitted_candidate_source_support": emitted_candidate_sources,
            "move_social_candidate_source_support": len(move_sources),
            "external_reference_supply_source_support": int(
                assessment["breadth_factor_source_support"]["external_reference_supply"]
            ),
            "graph_external_selection_source_support": int(
                assessment["breadth_factor_source_support"]["graph_external_selection"]
            ),
            "move_social_rows_total": int(assessment["row_totals"]["move_social_candidate"]),
            "move_social_entity_token_zero_rows_total": sum(
                int(row["entity_token_zero_rows"]) for row in move_sources
            ),
            "move_social_entity_token_single_rows_total": sum(
                int(row["entity_token_single_rows"]) for row in move_sources
            ),
            "move_social_entity_token_multi_rows_total": sum(
                int(row["entity_token_multi_rows"]) for row in move_sources
            ),
            "move_sources": move_sources,
        },
        "basis_overlap": {
            "transfer_source_support": int(assessment["basis_invariant_sidecar"]["source_support_count"]),
            "transfer_sources": transfer_sources,
            "move_sources": move_ids,
            "overlap_sources": sorted(set(transfer_sources) & set(move_ids)),
        },
        "standing_vs_ecological_topology": {"standing": standing, "ecological_world": ecological},
        "final_snapshot_trace_geometry": {
            "endpoint_count": endpoints,
            "active_trace_node_count": sum(int(k) * v for k, v in trace_hist.items()),
            "trace_node_count_histogram": dict(sorted(trace_hist.items(), key=lambda item: int(item[0]))),
            "mean_active_trace_nodes": sum(int(k) * v for k, v in trace_hist.items()) / float(endpoints),
            **structural,
            "independent_marginal_expected_move_and_external": expected_structural_both,
            "observed_to_independent_expected_ratio": observed_expected_ratio,
        },
        "external_input_causal_fixed_abi_sidecar": functional,
        "candidate_source_final_snapshot_sidecar": candidate_final_sidecar,
        "identifiability_boundary": {
            "candidate_time_operation_token_magnitudes_persisted": False,
            "candidate_time_structural_snapshots_persisted": False,
            "final_snapshots_are_result_blind_endpoints_not_candidate_producers": True,
            "final_snapshot_sidecars_can_identify_candidate_time_genotype_cause": False,
            "currentness_zero_is_downstream_vacuous": True,
        },
        "source_facts": {
            "standing_bootstrap_is_role_free": "Role-free behavior-neutral mixing standing variation" in bootstrap_text,
            "standing_bootstrap_initializes_trace_surface_without_semantic_roles": "node_trace_port" in bootstrap_text,
            "trace_mutation_chooses_one_of_trace_width_plus_disabled": "trace_width + 1" in lifecycle_text,
            "trace_mutation_is_consumer_semantic_blind": "does not inspect consumer/query semantics" in lifecycle_text,
            "standing_scaffold_cause_is_identified_by_fresh426": False,
        },
        "classification": (
            "ENTITY_ADDRESS_TOKEN_EXPRESSION_ZERO_WITH_FIXED_ABI_STRUCTURAL_SUPPLY_PRESENT_"
            "FINAL_CAUSAL_COAFFORDANCE_SPARSE_OPERATION_TOKEN_SEARCH_GEOMETRY_REVIEW_NEXT"
        ),
        "claim_boundary": (
            "Frozen fresh426 raw/assessment/final-snapshot and current-source attribution only. "
            "The formal breadth result is preserved. Final snapshots show fixed-ABI structural supply and sparse "
            "fixed-ABI causal affordance, but they are not candidate-time genotype snapshots, so this review does "
            "not identify a specific historical mutation/scaffold as the cause. It does not use fresh422 as a causal "
            "control and does not authorize a factorized sampler, MOVE_SOCIAL-specific selector, rate tuning, fresh "
            "rerun, Selection or V7."
        ),
        "next_p0": NEXT_P0,
        "source_identity": {
            str(path.relative_to(PROJECT)): file_sha(path)
            for path in (
                bootstrap,
                lifecycle,
                binder,
                profile,
                recorder,
                PROJECT / "src/se/subject_vm/activation.py",
                PROJECT / "docs/迭代/v0.590_current-observed_entity_targeted_move_social_basis_invariant_world_diagnostic正式评估.md",
            )
        },
    }
    body["canonical_sha256"] = canonical_sha(body)
    return body


if __name__ == "__main__":
    value = build()
    (STUDY / "review.json").write_text(
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    print(
        json.dumps(
            {
                "canonical_sha256": value["canonical_sha256"],
                "classification": value["classification"],
                "candidate_funnel": value["candidate_funnel"],
                "trace_geometry": value["final_snapshot_trace_geometry"],
                "functional": value["external_input_causal_fixed_abi_sidecar"],
            },
            ensure_ascii=False,
        )
    )
