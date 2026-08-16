"""SG-52H long-run endogenous graph-owned value selection development.

SG-52G closed the remaining same-owner candidate-space question: result-blind
ordinary node-modulation proposals can yield retained-learning lifecycle
advantages in the SG-52A hidden-aperiodic world.  SG-52H therefore stops fixed
candidate assays and restores the original catalytic experiment:

    neutral hereditary value interpretation
      -> ordinary ongoing birth mutation
      -> ordinary lifetime feedback plasticity
      -> hidden-aperiodic lifecycle selection.

Every founder begins with the SG-52F all-zero graph-owned value locus.  All 21
ordinary non-Action Objective-Fact coordinates remain available; no coordinate,
SG-52G candidate, sign, or observer outcome is selected into initialization or
fitness.  Ordinary births may mutate only ``node_modulation_gate`` using the
already-frozen SG-52F incidence/scale.  The paired intact/write-cut cohorts
share the same initial hereditary state, world, ordinary learning computation
and learning costs; write-cut only removes acquired lifetime deltas after each
ordinary world step.

This is development, not formal evidence.  A completed four-record panel may
identify whether endogenous value interpretation receives a coherent long-run
selection advantage, but cannot close the original ThoughtEvent attribution
experiment until evolved hereditary interpretation is reconnected to the
SG-38/44 physical robbery chain with controlled value removed.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, replace
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..cfg import validate_config
from ..subject_vm.config import SubjectVMFeedbackPlasticityEvolutionConfig
from ..subject_vm.trace import OBJECTIVE_EVENT_DELTA_NAMES, RESOURCE_DELTA_WIDTH
from . import catalytic_feedback_network_incubation_f1_within_world_selection as shared
from . import catalytic_hidden_aperiodic_graph_owned_value_locus_sg52 as sg52f
from .catalytic_endogenous_value_hidden_aperiodic_sg52 import (
    _attached_action_contrast,
    _contest_slot,
    _regime_high,
    _context_schedule as _sg52_context_schedule,
)
from .catalytic_feedback_network_incubation_f1_context_reversal import _parameters as _f1_parameters
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "SG-52H"
RECORD_SCHEMA = "se-sg52h-hidden-aperiodic-graph-owned-value-longrun-record-v1"
DEVELOPMENT_SCHEMA = "se-sg52h-hidden-aperiodic-graph-owned-value-longrun-development-v1"
TARGET_SCHEMA = "se-sg52h-hidden-aperiodic-graph-owned-value-longrun-target-v1"
ROUTE_AUDIT_SCHEMA = "se-sg52h-hidden-aperiodic-graph-owned-value-longrun-route-audit-v1"
PARENT_AUTHORITY = "8f0886a609d34a0ad89ad4c977f46f7e6313a805"
DEVELOPMENT_SEEDS = (52721, 52722)
RECODINGS = sg52f.RECODINGS
CYCLES = 1024
POPULATION_SCALE = 8
EXPERIENCE_DENSITY = 2
CHECKPOINT_INTERVAL_CYCLES = 128

FACT_COORDINATES = (
    tuple(f"objective_delta.{name}" for name in OBJECTIVE_EVENT_DELTA_NAMES)
    + tuple(f"resolution_resource_delta.{index}" for index in range(RESOURCE_DELTA_WIDTH))
    + tuple(f"resolution_internal_resource_delta.{index}" for index in range(RESOURCE_DELTA_WIDTH))
    + ("resolution_energy_cost",)
)
if len(FACT_COORDINATES) != len(sg52f.FACT_NODES):
    raise RuntimeError("SG-52H Objective-Fact coordinate width drifted")


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = DEVELOPMENT_SEEDS
    recodings: tuple[str, ...] = RECODINGS
    cycles: int = CYCLES
    population_scale: int = POPULATION_SCALE
    experience_density: int = EXPERIENCE_DENSITY
    mutation_probability: float = 0.75
    node_modulation_probability: float = 0.65
    gate_mutation_std: float = 0.25
    gate_min: float = -1.5
    gate_max: float = 1.5

    def validate(self) -> None:
        if self.seeds != DEVELOPMENT_SEEDS or self.recodings != RECODINGS:
            raise ValueError("SG-52H development seed/recoding panel changed")
        if (self.cycles, self.population_scale, self.experience_density) != (
            CYCLES,
            POPULATION_SCALE,
            EXPERIENCE_DENSITY,
        ):
            raise ValueError("SG-52H long-run scale/horizon changed")
        if (self.mutation_probability, self.node_modulation_probability) != (0.75, 0.65):
            raise ValueError("SG-52H value-locus mutation incidence changed")
        if (self.gate_mutation_std, self.gate_min, self.gate_max) != (0.25, -1.5, 1.5):
            raise ValueError("SG-52H value-locus mutation scale changed")
        if len(FACT_COORDINATES) != 21 or len(sg52f.FACT_NODES) != 21:
            raise RuntimeError("SG-52H must retain all 21 Objective-Fact coordinates")
        if set(self.seeds) & set(sg52f.DEVELOPMENT_SEEDS):
            raise ValueError("SG-52H development seeds overlap SG-52F")


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def route_audit() -> dict[str, Any]:
    return {
        "schema": ROUTE_AUDIT_SCHEMA,
        "status": "ROUTE-RESTORED-LONGRUN-ENDOGENOUS-VALUE-SELECTION",
        "main_experiment_gap": "evolved-value-integration-before-uncontrolled-physical-thought-attribution-rerun",
        "sg52g_candidate_space_absence_rejected": True,
        "fixed_candidate_assay_continues": False,
        "sg52g_candidate_identity_enters_founder": False,
        "sg52g_candidate_identity_enters_mutation": False,
        "sg52g_candidate_identity_enters_fitness": False,
        "founder_value_locus": "all-zero-node-modulation-gates",
        "objective_fact_coordinates": list(FACT_COORDINATES),
        "objective_fact_coordinate_count": len(FACT_COORDINATES),
        "task_exposure_filter_applied": False,
        "designer_good_bad_fact_signs": False,
        "correct_action_enters_subject_path": False,
        "hidden_regime_enters_subject_path": False,
        "observer_value_locus_distribution_enters_fitness": False,
        "observer_context_adaptation_enters_fitness": False,
        "ordinary_birth_inheritance": True,
        "ordinary_ongoing_birth_mutation": True,
        "ordinary_lifetime_feedback_plasticity": True,
        "ordinary_lifecycle_selection": True,
        "generic_topology_mutation_families": ["node_modulation_gate"],
        "policy_genotype_mutation": False,
        "feedback_ingress_structure_mutation": False,
        "feedback_plasticity_structure_mutation": False,
        "write_cut_control": "post-world-step acquired node/edge delta clear only",
        "hidden_world_owner": "SG-52A qualified balanced aperiodic persistent regime",
        "claim_boundary": (
            "Development long-run selection only. A completed panel can diagnose whether an all-zero graph-owned Objective-Fact value locus, "
            "supplied only by ordinary ongoing birth mutation and ordinary lifetime feedback plasticity, obtains coherent lifecycle selection under the qualified hidden-aperiodic world. "
            "It does not by itself qualify evolved value, and it cannot close the original ThoughtEvent layered-attribution experiment until the evolved hereditary interpretation is reconnected to the SG-38/44 physical robbery chain with controlled value removed."
        ),
    }


def _f1p(p: Parameters):
    return _f1_parameters(
        cycles=int(p.cycles),
        population_scale=int(p.population_scale),
        experience_density=int(p.experience_density),
    )


def _configured(original_cfg: Any, *, seed: int, p: Parameters, recoding: str):
    # Same value owner as SG-52F, but at the intended 512-founder / 1024-cycle
    # long-run scale.  Mutation incidence/scale and all ordinary physics remain
    # unchanged; only this study's horizon/population are larger.
    f1p = _f1p(p)
    base = original_cfg(seed=int(seed), p=f1p)
    regions = tuple(
        replace(region, node_capacity=sg52f.REGION_NODE_CAPACITY, edge_capacity=2)
        for region in base.subject_vm.regions
    )
    vm = replace(
        base.subject_vm,
        regions=regions,
        topology_evolution=sg52f._value_topology_evolution(base, p),
        feedback_ingress=replace(
            base.subject_vm.feedback_ingress,
            max_ingress_paths=len(sg52f.FACT_NODES),
            evolution=type(base.subject_vm.feedback_ingress.evolution)(),
        ),
        feedback_plasticity=replace(
            base.subject_vm.feedback_plasticity,
            modulation_readout_schema=(
                sg52f.SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA
            ),
            evolution=SubjectVMFeedbackPlasticityEvolutionConfig(),
        ),
    )
    cfg = replace(
        base,
        policy=replace(
            base.policy,
            subject_object_custody_action_map=sg52f._action_map(recoding),
            mutation_probability=0.0,
            mutation_std=0.0,
        ),
        subject_vm=vm,
    )
    validate_config(cfg)
    return cfg


def _context_schedule(seed: int, p: Parameters) -> dict[str, Any]:
    context = dict(_sg52_context_schedule(int(seed), _f1p(p)))
    context["sg52h_longrun_consumer"] = True
    return context


def _value_locus_snapshot(sim: Any, rows: np.ndarray) -> dict[str, Any]:
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("SG-52H requires SubjectVM storage")
    rows = np.asarray(rows, dtype=np.int32)
    gates = storage.node_modulation_gate[rows][:, sg52f.FACT_NODES].astype(np.float64, copy=False)
    if rows.size:
        nonzero = np.abs(gates) > 1.0e-12
        row_nonzero = np.any(nonzero, axis=1)
        lineages = np.asarray(sim.entities.lineage_subject_id[rows], dtype=np.uint64)
        signatures = np.unique(gates.astype(np.float32, copy=False), axis=0)
    else:
        nonzero = np.zeros((0, len(FACT_COORDINATES)), dtype=bool)
        row_nonzero = np.zeros(0, dtype=bool)
        lineages = np.zeros(0, dtype=np.uint64)
        signatures = np.zeros((0, len(FACT_COORDINATES)), dtype=np.float32)

    per_coordinate = []
    for offset, name in enumerate(FACT_COORDINATES):
        values = gates[:, offset] if rows.size else np.zeros(0, dtype=np.float64)
        per_coordinate.append(
            {
                "coordinate_index": int(offset),
                "node_index": int(sg52f.FACT_NODES[offset]),
                "coordinate": name,
                "nonzero_subjects": int(np.count_nonzero(np.abs(values) > 1.0e-12)),
                "positive_subjects": int(np.count_nonzero(values > 1.0e-12)),
                "negative_subjects": int(np.count_nonzero(values < -1.0e-12)),
                "mean_gate": float(np.mean(values, dtype=np.float64)) if values.size else 0.0,
                "mean_abs_gate": float(np.mean(np.abs(values), dtype=np.float64)) if values.size else 0.0,
                "max_abs_gate": float(np.max(np.abs(values), initial=0.0)),
            }
        )
    return {
        "rows": int(rows.size),
        "subjects_with_nonzero_fact_gate": int(np.count_nonzero(row_nonzero)),
        "lineages_with_nonzero_fact_gate": int(np.unique(lineages[row_nonzero]).size) if rows.size else 0,
        "unique_value_signatures": int(signatures.shape[0]),
        "nonzero_fact_gate_count": int(np.count_nonzero(nonzero)),
        "positive_fact_gate_count": int(np.count_nonzero(gates > 1.0e-12)) if rows.size else 0,
        "negative_fact_gate_count": int(np.count_nonzero(gates < -1.0e-12)) if rows.size else 0,
        "fact_gate_l1": float(np.sum(np.abs(gates), dtype=np.float64)),
        "fact_gate_max_abs": float(np.max(np.abs(gates), initial=0.0)),
        "per_coordinate": per_coordinate,
    }


def _snapshot_wrapper(original_snapshot: Any):
    def wrapped(sim: Any, lineage_to_cohort: dict[int, str]) -> dict[str, Any]:
        payload = original_snapshot(sim, lineage_to_cohort)
        accounting = asdict(sim.subject_vm.topology_evolution_accounting)
        for cohort in shared.COHORTS:
            rows = shared._rows_for_cohort(sim, lineage_to_cohort, cohort)
            payload[cohort]["graph_owned_value_locus"] = _value_locus_snapshot(sim, rows)
            payload[cohort]["global_topology_evolution_accounting"] = accounting
        return payload
    return wrapped


def target_payload(p: Parameters = Parameters()) -> dict[str, Any]:
    p.validate()
    contexts = {
        str(seed): {
            "fingerprint": _context_schedule(int(seed), p)["fingerprint"],
            "balanced_high_low": _context_schedule(int(seed), p)["balanced_high_low"],
            "dwell_palette": _context_schedule(int(seed), p)["dwell_palette"],
            "best_tick_periodic_accuracy_max_p96": _context_schedule(int(seed), p)[
                "best_tick_periodic_accuracy_max_p96"
            ],
        }
        for seed in p.seeds
    }
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "parent_authority": PARENT_AUTHORITY,
        "parameters": json.loads(json.dumps(asdict(p))),
        "expected_records": [
            {"seed": int(seed), "recoding": recoding}
            for seed in p.seeds
            for recoding in p.recodings
        ],
        "checkpoint_interval_cycles": CHECKPOINT_INTERVAL_CYCLES,
        "contexts": contexts,
        "route_audit": route_audit(),
        "result_baked_candidates": [],
        "result_baked_coordinate_filter": [],
        "result_baked_sign_or_effect_threshold": None,
        "formal_evidence": False,
    }


def load_and_verify_target(*, project: Path, target: Path, p: Parameters = Parameters()) -> dict[str, Any]:
    payload = json.loads(target.read_text(encoding="utf-8"))
    canonical = payload.get("canonical_sha256")
    source_identity = payload.get("source_identity")
    core = {key: value for key, value in payload.items() if key not in {"canonical_sha256", "source_identity"}}
    expected = target_payload(p)
    if core != expected:
        raise ValueError("SG-52H target scientific payload mismatch")
    hash_payload = {**core, "source_identity": source_identity}
    if canonical != _canonical_sha256(hash_payload):
        raise ValueError("SG-52H target canonical hash mismatch")
    if not isinstance(source_identity, list) or not source_identity:
        raise ValueError("SG-52H target source identity missing")
    for item in source_identity:
        path = project / str(item["path"])
        if not path.is_file() or _sha256_file(path) != str(item["sha256"]):
            raise ValueError(f"SG-52H frozen source identity mismatch: {item['path']}")
    return payload


def _progress_identity(target: dict[str, Any], *, seed: int, recoding: str) -> dict[str, Any]:
    return {
        "stage": STAGE,
        "target_sha256": str(target["canonical_sha256"]),
        "seed": int(seed),
        "recoding": recoding,
        "source_identity": target["source_identity"],
    }


def _coordinate_contrast(intact: dict[str, Any], cut: dict[str, Any]) -> list[dict[str, Any]]:
    result = []
    for lhs, rhs in zip(intact["per_coordinate"], cut["per_coordinate"], strict=True):
        if lhs["coordinate"] != rhs["coordinate"]:
            raise RuntimeError("SG-52H coordinate observer alignment drifted")
        result.append(
            {
                "coordinate_index": int(lhs["coordinate_index"]),
                "node_index": int(lhs["node_index"]),
                "coordinate": lhs["coordinate"],
                "intact_nonzero_subjects": int(lhs["nonzero_subjects"]),
                "write_cut_nonzero_subjects": int(rhs["nonzero_subjects"]),
                "intact_minus_write_cut_nonzero_subjects": int(lhs["nonzero_subjects"] - rhs["nonzero_subjects"]),
                "intact_mean_gate": float(lhs["mean_gate"]),
                "write_cut_mean_gate": float(rhs["mean_gate"]),
                "intact_minus_write_cut_mean_gate": float(lhs["mean_gate"] - rhs["mean_gate"]),
                "intact_mean_abs_gate": float(lhs["mean_abs_gate"]),
                "write_cut_mean_abs_gate": float(rhs["mean_abs_gate"]),
                "intact_minus_write_cut_mean_abs_gate": float(lhs["mean_abs_gate"] - rhs["mean_abs_gate"]),
            }
        )
    return result


def run_record(
    *,
    seed: int,
    recoding: str,
    output_root: Path,
    target: dict[str, Any],
    progress_path: Path | None,
    p: Parameters = Parameters(),
) -> dict[str, Any]:
    p.validate()
    if int(seed) not in p.seeds or recoding not in p.recodings:
        raise ValueError("SG-52H record outside frozen development panel")
    if target.get("canonical_sha256") is None:
        raise ValueError("SG-52H record requires verified target identity")

    f1p = _f1p(p)
    original_cfg = shared._formal_cfg
    original_prime = shared._prime_learning_standing_variation
    original_regime = shared._regime_high
    original_contest = shared._contest_slot
    original_snapshot = shared._cohort_snapshot

    def cfg_wrapper(*, seed: int, p: Any):
        return _configured(original_cfg, seed=int(seed), p=Parameters(), recoding=recoding)

    def prime_wrapper(sim: Any, rows: np.ndarray, *, seed: int, p: Any):
        return sg52f._install_neutral_value_graph(sim, np.asarray(rows, dtype=np.int32))

    shared._formal_cfg = cfg_wrapper
    shared._prime_learning_standing_variation = prime_wrapper
    shared._regime_high = _regime_high
    shared._contest_slot = _contest_slot
    shared._cohort_snapshot = _snapshot_wrapper(original_snapshot)
    try:
        world = shared._run_world(
            seed=int(seed),
            output_root=output_root,
            p=f1p,
            progress_path=progress_path,
            progress_identity=_progress_identity(target, seed=int(seed), recoding=recoding),
            checkpoint_interval_cycles=CHECKPOINT_INTERVAL_CYCLES if progress_path is not None else None,
        )
    finally:
        shared._formal_cfg = original_cfg
        shared._prime_learning_standing_variation = original_prime
        shared._regime_high = original_regime
        shared._contest_slot = original_contest
        shared._cohort_snapshot = original_snapshot

    install_audit = world["pairing_audit"]["standing_variation"]
    initial_intact = world["initial_cohorts"][shared.COHORTS[0]]["graph_owned_value_locus"]
    initial_cut = world["initial_cohorts"][shared.COHORTS[1]]["graph_owned_value_locus"]
    final_intact = world["final_cohorts"][shared.COHORTS[0]]["graph_owned_value_locus"]
    final_cut = world["final_cohorts"][shared.COHORTS[1]]["graph_owned_value_locus"]
    topology = world["final_cohorts"][shared.COHORTS[0]]["global_topology_evolution_accounting"]
    shared_hard = dict(world["hard_mechanism_gate"])
    context = _context_schedule(int(seed), p)
    hard = {
        "pairing_exact": bool(shared_hard["pairing_exact"]),
        "initial_cohort_balance_exact": bool(shared_hard["initial_cohort_balance_exact"]),
        "cut_acquired_state_zero_after_clear": bool(shared_hard["cut_acquired_state_zero_after_clear"]),
        "both_cohorts_pay_plasticity_cost": bool(shared_hard["both_cohorts_pay_plasticity_cost"]),
        "both_cohorts_receive_plasticity_updates": bool(shared_hard["both_cohorts_receive_plasticity_updates"]),
        "both_cohorts_have_causal_node_marks": bool(
            int(world["cohort_accounting"][shared.COHORTS[0]]["policy_marked_causal_nodes"]) > 0
            and int(world["cohort_accounting"][shared.COHORTS[1]]["policy_marked_causal_nodes"]) > 0
        ),
        "all_eight_actions_observed": bool(shared_hard["all_eight_actions_observed"]),
        "staging_contact_clear": bool(shared_hard["staging_contact_clear"]),
        "material_budget_identity": bool(shared_hard["material_budget_identity"]),
        "static_policy_shortcut_absent": bool(shared_hard["static_policy_shortcut_absent"]),
        "founder_value_exact_neutral": bool(install_audit["founder_value_exact_neutral"]),
        "all_objective_fact_ports_present": bool(install_audit["fact_ports_positional_complete"]),
        "both_initial_cohorts_value_exact_neutral": bool(
            int(initial_intact["nonzero_fact_gate_count"]) == 0
            and int(initial_cut["nonzero_fact_gate_count"]) == 0
        ),
        "ordinary_birth_mutation_exercised": int(topology["mutated_births"]) > 0,
        "node_modulation_mutation_exercised": int(topology["node_modulation_mutations"]) > 0,
        "only_node_modulation_topology_fields_mutated": bool(
            all(
                int(topology[name]) == 0
                for name in (
                    "node_expression_mutations", "node_operator_mutations", "node_phase_mutations",
                    "node_input_mutations", "node_output_mutations", "node_retention_mutations",
                    "edge_expression_mutations", "edge_routing_mutations", "edge_parameter_mutations",
                )
            )
        ),
        "hidden_schedule_balanced": bool(context["balanced_high_low"]),
        "hidden_schedule_aperiodic_nonconstant_dwell": bool(context["dwell_lengths_nonconstant"]),
        "hidden_schedule_subject_hidden": bool(
            not context["subject_visible"]
            and not context["policy_consumer"]
            and not context["subject_graph_consumer"]
            and not context["feedback_consumer"]
        ),
    }
    return {
        "schema": RECORD_SCHEMA,
        "stage": STAGE,
        "status": "DEVELOPMENT-NOT-FORMAL",
        "seed": int(seed),
        "recoding": recoding,
        "target_sha256": str(target["canonical_sha256"]),
        "parameters": asdict(p),
        "route_audit": route_audit(),
        "context_schedule": context,
        "neutral_graph_install_audit": install_audit,
        "hard_mechanism_gate": hard,
        "shared_world_hard_gate_raw": shared_hard,
        "context_adaptation_audit": _attached_action_contrast(world),
        "selection_contrast": world["selection_contrast"],
        "pair_outcomes": world["pair_outcomes"],
        "initial_intact_value_locus": initial_intact,
        "initial_write_cut_value_locus": initial_cut,
        "final_intact_value_locus": final_intact,
        "final_write_cut_value_locus": final_cut,
        "final_coordinate_contrasts": _coordinate_contrast(final_intact, final_cut),
        "topology_evolution_accounting": topology,
        "trajectory": world["trajectory"],
        "treatment_audit": world["treatment_audit"],
        "final_cohorts": world["final_cohorts"],
        "cohort_accounting": world["cohort_accounting"],
        "role_schedule_fingerprint": world["role_schedule_fingerprint"],
        "requested_backend": world["requested_backend"],
        "execution_backend": world["execution_backend"],
        "formal_evidence": False,
        "claim_boundary": route_audit()["claim_boundary"],
    }


def _record_path(record_dir: Path, seed: int, recoding: str) -> Path:
    return record_dir / f"{int(seed)}__{recoding}.json"


def assemble_development(
    *, record_dir: Path, output: Path, target: dict[str, Any], p: Parameters = Parameters()
) -> dict[str, Any]:
    p.validate()
    records = []
    for seed in p.seeds:
        for recoding in p.recodings:
            path = _record_path(record_dir, int(seed), recoding)
            if not path.is_file():
                raise FileNotFoundError(f"missing SG-52H development record: {path}")
            row = json.loads(path.read_text(encoding="utf-8"))
            if (
                row.get("schema") != RECORD_SCHEMA
                or int(row.get("seed", -1)) != int(seed)
                or row.get("recoding") != recoding
                or row.get("target_sha256") != target.get("canonical_sha256")
            ):
                raise ValueError("SG-52H development record identity mismatch")
            records.append(row)

    mechanism_healthy = [bool(all(record["hard_mechanism_gate"].values())) for record in records]
    lifecycle_fields = (
        "intact_minus_cut_final_alive",
        "intact_minus_cut_living_lineages",
        "intact_minus_cut_cumulative_births",
        "intact_minus_cut_final_alive_pair_wins",
        "intact_minus_cut_birth_pair_wins",
    )
    lifecycle_direction_counts = {
        field: {
            "positive": int(sum(float(record["selection_contrast"][field]) > 0.0 for record in records)),
            "zero": int(sum(float(record["selection_contrast"][field]) == 0.0 for record in records)),
            "negative": int(sum(float(record["selection_contrast"][field]) < 0.0 for record in records)),
        }
        for field in lifecycle_fields
    }
    adaptation_values = [
        record["context_adaptation_audit"]["intact_minus_cut_context_adaptation_contrast"]
        for record in records
    ]
    coordinate_summaries = []
    for offset, coordinate in enumerate(FACT_COORDINATES):
        values = [record["final_coordinate_contrasts"][offset] for record in records]
        coordinate_summaries.append(
            {
                "coordinate_index": int(offset),
                "node_index": int(sg52f.FACT_NODES[offset]),
                "coordinate": coordinate,
                "records": [
                    {
                        "seed": int(record["seed"]),
                        "recoding": record["recoding"],
                        "intact_minus_write_cut_nonzero_subjects": int(value["intact_minus_write_cut_nonzero_subjects"]),
                        "intact_minus_write_cut_mean_gate": float(value["intact_minus_write_cut_mean_gate"]),
                        "intact_minus_write_cut_mean_abs_gate": float(value["intact_minus_write_cut_mean_abs_gate"]),
                    }
                    for record, value in zip(records, values, strict=True)
                ],
            }
        )

    report = {
        "schema": DEVELOPMENT_SCHEMA,
        "stage": STAGE,
        "status": (
            "DEVELOPMENT-LONGRUN-VALUE-SELECTION-PANEL-COMPLETE"
            if all(mechanism_healthy)
            else "DEVELOPMENT-LONGRUN-VALUE-SELECTION-MECHANISM-NOT-READY"
        ),
        "formal_evidence": False,
        "target_sha256": str(target["canonical_sha256"]),
        "parameters": asdict(p),
        "route_audit": route_audit(),
        "record_count": len(records),
        "expected_record_count": len(p.seeds) * len(p.recodings),
        "mechanism_healthy_records": int(sum(mechanism_healthy)),
        "lifecycle_direction_counts": lifecycle_direction_counts,
        "context_adaptation_direction_counts": {
            "positive": int(sum(value is not None and float(value) > 0.0 for value in adaptation_values)),
            "zero": int(sum(value is not None and float(value) == 0.0 for value in adaptation_values)),
            "negative": int(sum(value is not None and float(value) < 0.0 for value in adaptation_values)),
            "not_evaluable": int(sum(value is None for value in adaptation_values)),
        },
        "coordinate_summaries_all_21_no_ranking": coordinate_summaries,
        "winner_or_topk_selector": None,
        "formal_authorized_by_this_report": False,
        "records": records,
        "next_decision_boundary": (
            "Freeze all four long-run records before interpretation. Do not rank or select a coordinate/candidate from the observer report and do not tune hidden schedule, Action surface, fact coverage, mutation incidence/scale, learning rates, seed or horizon after seeing outcomes. "
            "First distinguish mechanism failure from coherent/absent lifecycle selection. If independent development supports long-run endogenous value selection, preregister an independent formal replication. Only after replicated endogenous value selection is qualified may an evolved hereditary interpretation replace SG-44 controlled value in the original physical robbery/ThoughtEvent attribution chain."
        ),
    }
    report["canonical_sha256"] = _canonical_sha256(report)
    _write_json(output, report)
    return report


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    target = sub.add_parser("target-payload")
    target.add_argument("--output", type=Path)

    verify = sub.add_parser("verify-target")
    verify.add_argument("--project", type=Path, default=Path("."))
    verify.add_argument("--target", type=Path, required=True)

    one = sub.add_parser("record")
    one.add_argument("--project", type=Path, default=Path("."))
    one.add_argument("--target", type=Path, required=True)
    one.add_argument("--seed", type=int, required=True)
    one.add_argument("--recoding", choices=RECODINGS, required=True)
    one.add_argument("--output-root", type=Path, required=True)
    one.add_argument("--progress", type=Path)
    one.add_argument("--output", type=Path, required=True)

    ass = sub.add_parser("assemble-development")
    ass.add_argument("--project", type=Path, default=Path("."))
    ass.add_argument("--target", type=Path, required=True)
    ass.add_argument("--record-dir", type=Path, required=True)
    ass.add_argument("--output", type=Path, required=True)

    sub.add_parser("route-audit")
    args = parser.parse_args(argv)

    if args.cmd == "target-payload":
        payload = target_payload()
        if args.output:
            _write_json(args.output.resolve(), payload)
        print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
    elif args.cmd == "verify-target":
        payload = load_and_verify_target(project=args.project.resolve(), target=args.target.resolve())
        print(json.dumps({"target_sha256": payload["canonical_sha256"], "records": len(payload["expected_records"])}, sort_keys=True))
    elif args.cmd == "record":
        verified = load_and_verify_target(project=args.project.resolve(), target=args.target.resolve())
        payload = run_record(
            seed=int(args.seed),
            recoding=str(args.recoding),
            output_root=args.output_root.resolve(),
            target=verified,
            progress_path=args.progress.resolve() if args.progress else None,
        )
        _write_json(args.output.resolve(), payload)
        print(json.dumps({"seed": payload["seed"], "recoding": payload["recoding"], "hard": all(payload["hard_mechanism_gate"].values())}, sort_keys=True))
    elif args.cmd == "assemble-development":
        verified = load_and_verify_target(project=args.project.resolve(), target=args.target.resolve())
        report = assemble_development(
            record_dir=args.record_dir.resolve(), output=args.output.resolve(), target=verified
        )
        print(json.dumps({"status": report["status"], "records": report["record_count"]}, sort_keys=True))
    else:
        print(json.dumps(route_audit(), ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
