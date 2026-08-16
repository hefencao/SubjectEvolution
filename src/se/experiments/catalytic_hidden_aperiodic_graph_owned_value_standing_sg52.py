"""SG-52G standing graph-owned value-locus efficacy diagnostic.

SG-52F established that neutral graph-owned value loci receive ordinary birth
mutation supply and can survive in the SG-52A hidden-aperiodic world, but its
cohort-level intact/write-cut direction was mixed.  Because mutation continued
throughout ecological evaluation, fixed hereditary value interpretation,
ongoing mutation/drift, and retained-learning treatment were not separable.

SG-52G freezes that seam without changing the world or learning owner.  Before
any world outcome, one result-blind panel of 32 standing genotypes is generated
from the exact generic node-modulation birth-mutation operator applied to the
neutral SG-52F graph.  Each standing genotype is copied to an exact matched
intact/write-cut founder pair.  Evaluation keeps topology maintenance active but
sets every structural mutation probability to zero, so descendants inherit the
standing value genotype unchanged.  The same panel is evaluated under two new
hidden schedules and both REST/SIGNAL custody recodings.

Candidate identity and all pair-local observers are read-only.  They never enter
policy, feedback, mutation, birth, death, fitness, hidden schedule, or random
streams.  This development has no post-hoc selection authorization gate.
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
from ..policy import Action
from ..env.object_custody import ObjectCustodyMode
from ..subject_vm.config import (
    SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
    SubjectVMTopologyEvolutionConfig,
)
from ..subject_vm.lifecycle import _mutate_topology_row
from ..subject_vm.topology_evolution import SubjectVMTopologyEvolutionAccounting
from . import catalytic_feedback_network_incubation_f1_within_world_selection as shared
from . import catalytic_hidden_aperiodic_graph_owned_value_locus_sg52 as sg52f
from .catalytic_endogenous_value_hidden_aperiodic_sg52 import _contest_slot, _regime_high
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "SG-52G"
RECORD_SCHEMA = "se-sg52g-hidden-aperiodic-standing-value-locus-record-v1"
DEVELOPMENT_SCHEMA = "se-sg52g-hidden-aperiodic-standing-value-locus-development-v1"
ROUTE_AUDIT_SCHEMA = "se-sg52g-standing-value-locus-route-audit-v1"
EVALUATION_SEEDS = (52501, 52502)
RECODINGS = sg52f.RECODINGS
CANDIDATE_SEED = 52601
CANDIDATE_COUNT = 32
CANDIDATE_PANEL_SHA256 = "2aeb8b8b3d88af66d222d4b9cf40d680abc633907a91f2c6d9f9f06c084ceff9"
ACTIVE_CANDIDATE_INDICES = (3, 4, 7, 8, 9, 21, 31)
CYCLES = 512


@dataclass(frozen=True)
class Parameters:
    evaluation_seeds: tuple[int, ...] = EVALUATION_SEEDS
    recodings: tuple[str, ...] = RECODINGS
    candidate_seed: int = CANDIDATE_SEED
    candidate_count: int = CANDIDATE_COUNT
    cycles: int = CYCLES
    population_scale: int = 1
    experience_density: int = 2
    candidate_mutation_probability: float = 0.75
    candidate_node_modulation_probability: float = 0.65
    gate_mutation_std: float = 0.25
    gate_min: float = -1.5
    gate_max: float = 1.5

    def validate(self) -> None:
        if self.evaluation_seeds != EVALUATION_SEEDS or self.recodings != RECODINGS:
            raise ValueError("SG-52G development evaluation panel changed")
        if self.candidate_seed != CANDIDATE_SEED or self.candidate_count != CANDIDATE_COUNT:
            raise ValueError("SG-52G standing candidate panel identity changed")
        if (self.cycles, self.population_scale, self.experience_density) != (512, 1, 2):
            raise ValueError("SG-52G hidden-world scale changed")
        if (self.candidate_mutation_probability, self.candidate_node_modulation_probability) != (0.75, 0.65):
            raise ValueError("SG-52G candidate mutation incidence changed")
        if (self.gate_mutation_std, self.gate_min, self.gate_max) != (0.25, -1.5, 1.5):
            raise ValueError("SG-52G candidate mutation scale changed")


def route_audit() -> dict[str, Any]:
    return {
        "schema": ROUTE_AUDIT_SCHEMA,
        "status": "OWNER-ALIGNED-STANDING-VALUE-EFFICACY-DIAGNOSTIC",
        "source_owner": "SG-52F graph-owned Objective-Fact node_modulation_gate",
        "modulation_readout_schema": sg52f.SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
        "candidate_panel_generation": "result-blind exact generic topology birth-mutation kernel on neutral graph before world exposure",
        "candidate_panel_sha256": CANDIDATE_PANEL_SHA256,
        "candidate_generation_is_experiment_initializer": True,
        "candidate_generation_is_lifecycle_birth_event": False,
        "candidate_generation_mutation_cost_applied": False,
        "candidate_seed_subject_visible": False,
        "candidate_identity_subject_visible": False,
        "candidate_outcome_filtering": False,
        "candidate_mechanism_eligibility_rule": "nonzero node_modulation_gate on a fact-causal Objective-Fact node; determined before world exposure",
        "candidate_mechanism_eligible_indices": list(ACTIVE_CANDIDATE_INDICES),
        "mechanism_ineligible_candidates_retained_in_supply_audit": True,
        "candidate_panel_reused_across_all_evaluation_conditions": True,
        "standing_pair_genotype_exact": True,
        "one_candidate_per_world_replicated_across_all_32_pairs": True,
        "evaluation_topology_maintenance_preserved": True,
        "evaluation_structural_mutation": False,
        "policy_genotype_mutation": False,
        "feedback_ingress_structure_mutation": False,
        "feedback_plasticity_structure_mutation": False,
        "hidden_regime_enters_subject_path": False,
        "observer_pair_metrics_enter_fitness": False,
        "ordinary_lifetime_plasticity": True,
        "ordinary_lifecycle_selection": True,
        "write_cut_control": "post-world-step acquired node/edge delta clear only",
        "selection_authorized_by_development": False,
        "claim_boundary": (
            "Standing-value development diagnostic only. It can identify whether fixed hereditary graph-owned value "
            "interpretations from the frozen mutation operator show retained-learning efficacy under matched shared-world "
            "evaluation. It does not qualify evolved value, authorize a selected genotype, or close ThoughtEvent attribution."
        ),
    }


def _f1p(p: Parameters):
    return sg52f._f1_parameters(
        cycles=int(p.cycles),
        population_scale=int(p.population_scale),
        experience_density=int(p.experience_density),
    )


def _evaluation_topology(base: Any, p: Parameters) -> SubjectVMTopologyEvolutionConfig:
    old = base.subject_vm.topology_evolution
    return SubjectVMTopologyEvolutionConfig(
        schema=SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
        enabled=True,
        mutation_probability=0.0,
        node_modulation_probability=0.0,
        gate_mutation_std=float(p.gate_mutation_std),
        gate_min=float(p.gate_min),
        gate_max=float(p.gate_max),
        bandwidth_mutation_std=0.25,
        bandwidth_min=0.25,
        bandwidth_max=2.0,
        max_activation_phase=3,
        max_expressed_nodes=sg52f.EXPRESSED_NODE_COUNT,
        max_expressed_edges=0,
        birth_mutation_base_cost_units=int(old.birth_mutation_base_cost_units),
        birth_mutation_per_field_cost_units=int(old.birth_mutation_per_field_cost_units),
        physical_cost=old.physical_cost,
    )


def _candidate_topology(current: SubjectVMTopologyEvolutionConfig, p: Parameters) -> SubjectVMTopologyEvolutionConfig:
    return replace(
        current,
        enabled=True,
        mutation_probability=float(p.candidate_mutation_probability),
        node_modulation_probability=float(p.candidate_node_modulation_probability),
    )


def _configured(original_cfg: Any, *, seed: int, p: Parameters, recoding: str):
    # Reuse SG-52F owner wiring, then freeze structural mutation during the
    # actual common-garden evaluation while retaining topology maintenance cost.
    f = sg52f.Parameters()
    base = sg52f._configured(original_cfg, seed=int(seed), p=f, recoding=recoding)
    vm = replace(base.subject_vm, topology_evolution=_evaluation_topology(base, p))
    cfg = replace(base, subject_vm=vm)
    validate_config(cfg)
    return cfg


def _synthetic_identity(candidate_seed: int, index: int) -> tuple[int, int, int]:
    # Observer/helper-only identities used solely to drive the existing stable
    # birth-mutation hash.  They are restored/absent before world execution.
    base = int(candidate_seed) * 1_000_000 + int(index) * 4 + 1
    return base, base + 1, base + 2


def _standing_panel(
    sim: Any,
    donor_rows: np.ndarray,
    *,
    candidate_index: int,
    p: Parameters,
) -> dict[str, Any]:
    """Build the frozen result-blind proposal panel, then install one active candidate.

    Candidate generation is an experiment initializer, not a lifecycle birth.
    It calls the ordinary topology birth-mutation kernel with fixed synthetic
    identities solely to obtain a frozen proposal distribution before any world
    outcome.  No mutation cost is charged at this stage.  During evaluation the
    selected standing genotype is replicated across all 32 donor founders and
    structural mutation is disabled, so each intact/write-cut pair starts from
    the exact same hereditary value locus.
    """
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("SG-52G requires SubjectVM storage")
    donors = np.asarray(donor_rows, dtype=np.int32)
    if donors.size != int(p.candidate_count):
        raise RuntimeError("SG-52G requires 32 matched donor founders")
    if int(candidate_index) not in ACTIVE_CANDIDATE_INDICES:
        raise ValueError("SG-52G record candidate is not in frozen mechanism-eligible panel")

    neutral = sg52f._install_neutral_value_graph(sim, donors)
    scratch = int(donors[0])
    original_cfg = storage.cfg
    actual_entity = int(storage.owner_entity_id[scratch])
    actual_subject = int(storage.owner_subject_id[scratch])
    storage.cfg = replace(
        original_cfg,
        topology_evolution=_candidate_topology(original_cfg.topology_evolution, p),
    )
    accounting = SubjectVMTopologyEvolutionAccounting()
    candidates: list[dict[str, Any]] = []
    try:
        for index in range(int(p.candidate_count)):
            # Reset the scratch row before every proposal so panel members are
            # independent draws from the same neutral graph, not a mutation chain.
            sg52f._install_neutral_value_graph(sim, np.asarray([scratch], dtype=np.int32))
            synthetic_parent, synthetic_child, synthetic_subject = _synthetic_identity(
                p.candidate_seed, index
            )
            storage.owner_entity_id[scratch] = np.uint64(synthetic_parent)
            storage.owner_subject_id[scratch] = np.uint64(actual_subject)
            before = storage.node_modulation_gate[scratch].astype(np.float64, copy=True)
            _mutate_topology_row(
                storage,
                parent_row=scratch,
                child_row=scratch,
                child_entity_id=int(synthetic_child),
                child_subject_id=int(synthetic_subject),
                accounting=accounting,
            )
            after = storage.node_modulation_gate[scratch].astype(np.float64, copy=True)
            storage.owner_entity_id[scratch] = np.uint64(actual_entity)
            storage.owner_subject_id[scratch] = np.uint64(actual_subject)
            changed = np.flatnonzero(np.abs(after - before) > 1.0e-12)
            if changed.size > 1:
                raise RuntimeError("SG-52G candidate mutation changed more than one modulation locus")
            mutated_node = int(changed[0]) if changed.size else None
            fact = after[np.asarray(sg52f.FACT_NODES, dtype=np.int32)]
            candidates.append(
                {
                    "candidate_index": int(index),
                    "mutation_changed": bool(changed.size),
                    "mutated_node": mutated_node,
                    "mutated_node_is_objective_fact": bool(
                        mutated_node in sg52f.FACT_NODES
                    ) if mutated_node is not None else False,
                    "fact_gate_nonzero": bool(np.any(np.abs(fact) > 1.0e-12)),
                    "fact_gate_l1": float(np.sum(np.abs(fact), dtype=np.float64)),
                    "fact_gate_vector": [float(v) for v in fact.tolist()],
                    "full_modulation_vector": [
                        float(v) for v in after[: sg52f.EXPRESSED_NODE_COUNT].tolist()
                    ],
                }
            )
    finally:
        storage.owner_entity_id[scratch] = np.uint64(actual_entity)
        storage.owner_subject_id[scratch] = np.uint64(actual_subject)
        storage.cfg = original_cfg

    panel_payload = {
        "candidate_seed": int(p.candidate_seed),
        "candidate_count": int(len(candidates)),
        "candidates": candidates,
    }
    panel_sha256 = _canonical_sha256(panel_payload)
    if panel_sha256 != CANDIDATE_PANEL_SHA256:
        raise RuntimeError("SG-52G frozen standing candidate panel drifted")
    active = tuple(int(c["candidate_index"]) for c in candidates if bool(c["fact_gate_nonzero"]))
    if active != ACTIVE_CANDIDATE_INDICES:
        raise RuntimeError("SG-52G mechanism-eligible candidate projection drifted")

    # Install exactly one mechanism-eligible genotype on every donor.  The
    # shared F1-v16 pairing owner subsequently copies each donor to its mate.
    sg52f._install_neutral_value_graph(sim, donors)
    selected = candidates[int(candidate_index)]
    selected_vector = np.asarray(selected["full_modulation_vector"], dtype=np.float32)
    storage.node_modulation_gate[donors, : sg52f.EXPRESSED_NODE_COUNT] = selected_vector[None, :]
    storage.validate_internal()

    forbidden = (
        "node_expression_mutations", "node_operator_mutations", "node_phase_mutations",
        "node_input_mutations", "node_output_mutations", "node_retention_mutations",
        "edge_expression_mutations", "edge_routing_mutations", "edge_parameter_mutations",
    )
    return {
        "schema": "se-sg52g-standing-value-panel-v2",
        "neutral_graph_install": neutral,
        "candidate_seed": int(p.candidate_seed),
        "candidate_count": int(len(candidates)),
        "mutation_accounting": asdict(accounting),
        "only_node_modulation_fields_mutated": bool(
            all(int(getattr(accounting, name)) == 0 for name in forbidden)
        ),
        "candidate_generation_is_experiment_initializer": True,
        "candidate_generation_is_lifecycle_birth_event": False,
        "candidate_generation_mutation_cost_applied": False,
        "synthetic_identity_persisted": False,
        "candidates": candidates,
        "candidate_panel_sha256": panel_sha256,
        "mechanism_eligible_candidate_indices": list(active),
        "selected_candidate_index": int(candidate_index),
        "selected_candidate": selected,
        "selected_candidate_replicated_donor_count": int(donors.size),
        "uses_outcome": False,
        "uses_hidden_regime": False,
        "uses_reward_or_designer_value": False,
    }


def _lineage_bucket() -> dict[str, Any]:
    return {
        "plasticity_rows": 0,
        "plasticity_updated_nodes": 0,
        "plasticity_updated_edges": 0,
        "plasticity_applied_l1": 0.0,
        "policy_rows": 0,
        "policy_causal_nodes": 0,
        "policy_causal_edges": 0,
        "response_modes_high": [0, 0, 0],
        "response_modes_low": [0, 0, 0],
    }


def _context_from_bucket(bucket: dict[str, Any]) -> dict[str, Any]:
    def one(key: str) -> tuple[int, float | None]:
        modes = bucket[key]
        attached = int(modes[1]) + int(modes[2])
        share = float(modes[1] / attached) if attached else None
        return attached, share
    high_n, high_share = one("response_modes_high")
    low_n, low_share = one("response_modes_low")
    contrast = None if high_share is None or low_share is None else float(high_share - low_share)
    return {
        "high_attached_actions": high_n,
        "high_contained_share_given_attached": high_share,
        "low_attached_actions": low_n,
        "low_contained_share_given_attached": low_share,
        "high_minus_low_contained_share": contrast,
    }


def run_record(
    *, candidate_index: int, evaluation_seed: int, recoding: str, output_root: Path, p: Parameters = Parameters()
) -> dict[str, Any]:
    p.validate()
    if int(evaluation_seed) not in p.evaluation_seeds or recoding not in p.recodings:
        raise ValueError("SG-52G record outside frozen development panel")
    if int(candidate_index) not in ACTIVE_CANDIDATE_INDICES:
        raise ValueError("SG-52G record candidate outside frozen mechanism-eligible panel")
    f1p = _f1p(p)
    originals = {
        "cfg": shared._formal_cfg,
        "prime": shared._prime_learning_standing_variation,
        "regime": shared._regime_high,
        "contest": shared._contest_slot,
        "snapshot": shared._cohort_snapshot,
        "run_one_step": shared._run_one_step,
        "record_policy": shared._record_response_policy,
        "record_custody": shared._record_response_custody,
        "pair_outcomes": shared._pair_outcomes,
    }
    standing: dict[str, Any] = {}
    lineage: dict[int, dict[str, Any]] = {}
    last_pre_entity_lineage: dict[int, int] = {}

    def cfg_wrapper(*, seed: int, p: Any):
        return _configured(originals["cfg"], seed=int(seed), p=Parameters(), recoding=recoding)

    def prime_wrapper(sim: Any, rows: np.ndarray, *, seed: int, p: Any):
        standing.update(
            _standing_panel(
                sim, np.asarray(rows, dtype=np.int32), candidate_index=int(candidate_index), p=Parameters()
            )
        )
        return dict(standing)

    def step_wrapper(sim: Any, *, lineage_to_cohort: dict[int, str], accounting: dict[str, Any], births_by_lineage: dict[int, int]):
        alive = np.flatnonzero(sim.entities.alive).astype(np.int32)
        pre_row_lineage = np.zeros(sim.entities.alive.shape, dtype=np.uint64)
        pre_row_lineage[alive] = sim.entities.lineage_subject_id[alive]
        last_pre_entity_lineage.clear()
        for row in alive.tolist():
            last_pre_entity_lineage[int(sim.entities.entity_id[row])] = int(sim.entities.lineage_subject_id[row])
        result = originals["run_one_step"](
            sim,
            lineage_to_cohort=lineage_to_cohort,
            accounting=accounting,
            births_by_lineage=births_by_lineage,
        )
        batch = sim.subject_vm.last_feedback_plasticity_batch
        if batch is not None:
            for j, row in enumerate(np.asarray(batch.rows, dtype=np.int32).tolist()):
                owner = int(pre_row_lineage[row]) if 0 <= row < pre_row_lineage.size else 0
                if owner <= 0:
                    continue
                b = lineage.setdefault(owner, _lineage_bucket())
                b["plasticity_rows"] += 1
                b["plasticity_updated_nodes"] += int(batch.updated_nodes[j])
                b["plasticity_updated_edges"] += int(batch.updated_edges[j])
                b["plasticity_applied_l1"] += float(batch.applied_l1_delta[j])
        policy = sim.subject_vm.last_policy_decision_eligibility_batch
        if policy is not None:
            for j, row in enumerate(np.asarray(policy.rows, dtype=np.int32).tolist()):
                owner = int(pre_row_lineage[row]) if 0 <= row < pre_row_lineage.size else 0
                if owner <= 0:
                    continue
                b = lineage.setdefault(owner, _lineage_bucket())
                b["policy_rows"] += 1
                b["policy_causal_nodes"] += int(policy.marked_causal_nodes[j])
                b["policy_causal_edges"] += int(policy.marked_causal_edges[j])
        return result

    def policy_wrapper(accounting: dict[str, Any], sim: Any, *, pre_entity_ids: np.ndarray, responders: list[int], pre_entity_cohort: dict[int, str], high: bool):
        originals["record_policy"](
            accounting, sim,
            pre_entity_ids=pre_entity_ids, responders=responders,
            pre_entity_cohort=pre_entity_cohort, high=high,
        )

    def custody_wrapper(accounting: dict[str, Any], sim: Any, *, responders: list[int], pre_entity_cohort: dict[int, str], high: bool):
        originals["record_custody"](
            accounting, sim, responders=responders,
            pre_entity_cohort=pre_entity_cohort, high=high,
        )
        key = "response_modes_high" if high else "response_modes_low"
        store = sim.environment.object_store
        for index, entity_id in enumerate(responders):
            if index >= store.count:
                break
            owner = int(last_pre_entity_lineage.get(int(entity_id), 0))
            if owner <= 0:
                continue
            mode = int(store.custody_mode[index])
            bucket = 0
            if mode == int(ObjectCustodyMode.ATTACHED_CONTAINED):
                bucket = 1
            elif mode == int(ObjectCustodyMode.ATTACHED_EXPOSED):
                bucket = 2
            lineage.setdefault(owner, _lineage_bucket())[key][bucket] += 1

    def pair_outcomes_wrapper(sim: Any, *, pair_records: list[dict[str, int | str]], births_by_lineage: dict[int, int]):
        result = originals["pair_outcomes"](
            sim, pair_records=pair_records, births_by_lineage=births_by_lineage
        )
        living = np.asarray(
            sim.entities.lineage_subject_id[np.flatnonzero(sim.entities.alive)], dtype=np.uint64
        )
        ids, counts = np.unique(living, return_counts=True)
        alive_by_lineage = {
            int(k): int(v) for k, v in zip(ids.tolist(), counts.tolist(), strict=True)
        }
        storage = sim.subject_vm.storage
        if storage is None:
            raise RuntimeError("SG-52G requires SubjectVM storage")
        candidate = standing.get("selected_candidate")
        if not isinstance(candidate, dict) or int(candidate.get("candidate_index", -1)) != int(candidate_index):
            raise RuntimeError("SG-52G selected candidate identity mismatch")
        rows_alive = np.flatnonzero(sim.entities.alive).astype(np.int32)
        expected = np.asarray(candidate["fact_gate_vector"], dtype=np.float64)
        pair_rows: list[dict[str, Any]] = []
        for pair_index, pair in enumerate(pair_records):
            donor_lineage = int(pair["donor_lineage_subject_id"])
            mate_lineage = int(pair["mate_lineage_subject_id"])
            donor_cohort = str(pair["donor_cohort"])
            mate_cohort = str(pair["mate_cohort"])
            intact_lineage = donor_lineage if donor_cohort == "intact" else mate_lineage
            cut_lineage = donor_lineage if donor_cohort == "write-cut" else mate_lineage
            intact_bucket = lineage.setdefault(intact_lineage, _lineage_bucket())
            cut_bucket = lineage.setdefault(cut_lineage, _lineage_bucket())
            intact_ctx = _context_from_bucket(intact_bucket)
            cut_ctx = _context_from_bucket(cut_bucket)
            ia = int(alive_by_lineage.get(intact_lineage, 0))
            ca = int(alive_by_lineage.get(cut_lineage, 0))
            ib = int(births_by_lineage.get(intact_lineage, 0))
            cb = int(births_by_lineage.get(cut_lineage, 0))
            irows = rows_alive[
                sim.entities.lineage_subject_id[rows_alive] == np.uint64(intact_lineage)
            ]
            crows = rows_alive[
                sim.entities.lineage_subject_id[rows_alive] == np.uint64(cut_lineage)
            ]

            def preserved(rows: np.ndarray) -> bool:
                if rows.size == 0:
                    return True
                actual = storage.node_modulation_gate[rows][:, sg52f.FACT_NODES].astype(
                    np.float64, copy=False
                )
                return bool(np.allclose(actual, expected[None, :], rtol=0.0, atol=1.0e-7))

            ic = intact_ctx["high_minus_low_contained_share"]
            cc = cut_ctx["high_minus_low_contained_share"]
            learning_evaluable = bool(
                int(intact_bucket["policy_causal_nodes"]) > 0
                and int(cut_bucket["policy_causal_nodes"]) > 0
                and int(intact_bucket["plasticity_updated_nodes"]) > 0
                and int(cut_bucket["plasticity_updated_nodes"]) > 0
            )
            context_evaluable = bool(ic is not None and cc is not None)
            pair_rows.append(
                {
                    "pair_index": int(pair_index),
                    "candidate_index": int(candidate_index),
                    "intact_lineage_subject_id": intact_lineage,
                    "write_cut_lineage_subject_id": cut_lineage,
                    "intact_final_alive": ia,
                    "write_cut_final_alive": ca,
                    "intact_minus_cut_final_alive": int(ia - ca),
                    "intact_cumulative_births": ib,
                    "write_cut_cumulative_births": cb,
                    "intact_minus_cut_cumulative_births": int(ib - cb),
                    "intact_learning": dict(intact_bucket),
                    "write_cut_learning": dict(cut_bucket),
                    "intact_context": intact_ctx,
                    "write_cut_context": cut_ctx,
                    "intact_minus_cut_context_adaptation": (
                        None if not context_evaluable else float(ic - cc)
                    ),
                    "learning_mechanism_evaluable": learning_evaluable,
                    "context_evaluable": context_evaluable,
                    "mechanism_evaluable": bool(learning_evaluable and context_evaluable),
                    "standing_value_signature_preserved": bool(
                        preserved(irows) and preserved(crows)
                    ),
                }
            )
        result["pair_observations"] = pair_rows
        return result


    shared._formal_cfg = cfg_wrapper
    shared._prime_learning_standing_variation = prime_wrapper
    shared._regime_high = _regime_high
    shared._contest_slot = _contest_slot
    shared._cohort_snapshot = sg52f._snapshot_wrapper(originals["snapshot"])
    shared._run_one_step = step_wrapper
    shared._record_response_policy = policy_wrapper
    shared._record_response_custody = custody_wrapper
    shared._pair_outcomes = pair_outcomes_wrapper
    try:
        world = shared._run_world(seed=int(evaluation_seed), output_root=output_root, p=f1p)
    finally:
        shared._formal_cfg = originals["cfg"]
        shared._prime_learning_standing_variation = originals["prime"]
        shared._regime_high = originals["regime"]
        shared._contest_slot = originals["contest"]
        shared._cohort_snapshot = originals["snapshot"]
        shared._run_one_step = originals["run_one_step"]
        shared._record_response_policy = originals["record_policy"]
        shared._record_response_custody = originals["record_custody"]
        shared._pair_outcomes = originals["pair_outcomes"]

    topology = world["final_cohorts"]["intact"]["global_topology_evolution_accounting"]
    pairs = world["pair_outcomes"].get("pair_observations", [])
    hard = {
        "shared_pairing_exact": bool(world["hard_mechanism_gate"]["pairing_exact"]),
        "shared_initial_cohort_balance_exact": bool(world["hard_mechanism_gate"]["initial_cohort_balance_exact"]),
        "cut_acquired_state_zero_after_clear": bool(world["hard_mechanism_gate"]["cut_acquired_state_zero_after_clear"]),
        "both_cohorts_pay_plasticity_cost": bool(world["hard_mechanism_gate"]["both_cohorts_pay_plasticity_cost"]),
        "both_cohorts_receive_plasticity_updates": bool(world["hard_mechanism_gate"]["both_cohorts_receive_plasticity_updates"]),
        "all_eight_actions_observed": bool(world["hard_mechanism_gate"]["all_eight_actions_observed"]),
        "staging_contact_clear": bool(world["hard_mechanism_gate"]["staging_contact_clear"]),
        "material_budget_identity": bool(world["hard_mechanism_gate"]["material_budget_identity"]),
        "static_policy_shortcut_absent": bool(world["hard_mechanism_gate"]["static_policy_shortcut_absent"]),
        "candidate_count_exact": int(standing.get("candidate_count", -1)) == int(p.candidate_count),
        "candidate_panel_identity_exact": str(standing.get("candidate_panel_sha256")) == CANDIDATE_PANEL_SHA256,
        "candidate_mechanism_projection_exact": tuple(standing.get("mechanism_eligible_candidate_indices", ())) == ACTIVE_CANDIDATE_INDICES,
        "selected_candidate_identity_exact": int(standing.get("selected_candidate_index", -1)) == int(candidate_index),
        "selected_candidate_fact_causal_eligible": bool(standing.get("selected_candidate", {}).get("fact_gate_nonzero")),
        "selected_candidate_replicated_to_all_pairs": int(standing.get("selected_candidate_replicated_donor_count", -1)) == int(p.candidate_count),
        "candidate_owner_only_node_modulation": bool(standing.get("only_node_modulation_fields_mutated")),
        "candidate_generation_result_blind": bool(not standing.get("uses_outcome") and not standing.get("uses_hidden_regime")),
        "evaluation_structural_mutation_zero": bool(
            int(topology["mutated_births"]) == 0
            and int(topology["node_modulation_mutations"]) == 0
            and int(topology["node_expression_mutations"]) == 0
            and int(topology["edge_expression_mutations"]) == 0
        ),
        "pair_observation_count_exact": int(len(pairs)) == int(p.candidate_count),
        "standing_signature_preserved": bool(all(bool(row["standing_value_signature_preserved"]) for row in pairs)),
    }
    return {
        "schema": RECORD_SCHEMA,
        "stage": STAGE,
        "status": "DEVELOPMENT-NOT-FORMAL",
        "candidate_index": int(candidate_index),
        "evaluation_seed": int(evaluation_seed),
        "recoding": recoding,
        "parameters": asdict(p),
        "route_audit": route_audit(),
        "standing_panel": standing,
        "candidate_panel_sha256": standing["candidate_panel_sha256"],
        "hard_mechanism_gate": hard,
        "pair_observations": pairs,
        "pair_outcomes_summary": {k: v for k, v in world["pair_outcomes"].items() if k != "pair_observations"},
        "selection_contrast": world["selection_contrast"],
        "cohort_context_adaptation": sg52f._attached_action_contrast(world),
        "final_cohorts": world["final_cohorts"],
        "cohort_accounting": world["cohort_accounting"],
        "treatment_audit": world["treatment_audit"],
        "topology_evolution_accounting": topology,
        "role_schedule_fingerprint": world["role_schedule_fingerprint"],
        "requested_backend": world["requested_backend"],
        "execution_backend": world["execution_backend"],
        "claim_boundary": route_audit()["claim_boundary"],
    }


def _record_path(record_dir: Path, candidate_index: int, evaluation_seed: int, recoding: str) -> Path:
    return record_dir / f"candidate_{int(candidate_index):02d}__{int(evaluation_seed)}__{recoding}.json"


def _mean(values: list[float]) -> float | None:
    return None if not values else float(np.mean(np.asarray(values, dtype=np.float64), dtype=np.float64))


def assemble_development(*, record_dir: Path, output: Path, p: Parameters = Parameters()) -> dict[str, Any]:
    p.validate()
    records: list[dict[str, Any]] = []
    for candidate_index in ACTIVE_CANDIDATE_INDICES:
        for seed in p.evaluation_seeds:
            for recoding in p.recodings:
                path = _record_path(record_dir, candidate_index, int(seed), recoding)
                if not path.is_file():
                    raise FileNotFoundError(f"missing SG-52G development record: {path}")
                row = json.loads(path.read_text(encoding="utf-8"))
                if (
                    row.get("schema") != RECORD_SCHEMA
                    or int(row.get("candidate_index", -1)) != int(candidate_index)
                    or int(row.get("evaluation_seed", -1)) != int(seed)
                    or row.get("recoding") != recoding
                ):
                    raise ValueError("SG-52G development record identity mismatch")
                records.append(row)
    panel_hashes = {str(row["candidate_panel_sha256"]) for row in records}
    if panel_hashes != {CANDIDATE_PANEL_SHA256}:
        raise ValueError("SG-52G candidate panel changed across evaluation conditions")
    for record in records:
        active = tuple(int(v) for v in record["standing_panel"]["mechanism_eligible_candidate_indices"])
        if active != ACTIVE_CANDIDATE_INDICES:
            raise ValueError("SG-52G mechanism-eligible candidate projection changed")

    hard = [bool(all(row["hard_mechanism_gate"].values())) for row in records]
    candidate_summaries: list[dict[str, Any]] = []
    for candidate_index in ACTIVE_CANDIDATE_INDICES:
        candidate_records = [r for r in records if int(r["candidate_index"]) == int(candidate_index)]
        signatures = {
            tuple(r["standing_panel"]["selected_candidate"]["full_modulation_vector"])
            for r in candidate_records
        }
        if len(signatures) != 1:
            raise ValueError("SG-52G standing genotype changed across conditions")
        condition_rows: list[dict[str, Any]] = []
        for record in candidate_records:
            pairs = record["pair_observations"]
            evaluable = [pair for pair in pairs if bool(pair["mechanism_evaluable"])]
            adaptations = [
                float(pair["intact_minus_cut_context_adaptation"])
                for pair in evaluable
                if pair["intact_minus_cut_context_adaptation"] is not None
            ]
            condition_rows.append(
                {
                    "evaluation_seed": int(record["evaluation_seed"]),
                    "recoding": str(record["recoding"]),
                    "mechanism_evaluable_pairs": int(len(evaluable)),
                    "positive_context_adaptation_pairs": int(sum(v > 0.0 for v in adaptations)),
                    "negative_context_adaptation_pairs": int(sum(v < 0.0 for v in adaptations)),
                    "mean_intact_minus_cut_context_adaptation": _mean(adaptations),
                    "final_alive_pair_wins": record["pair_outcomes_summary"]["final_alive_pair_wins"],
                    "cumulative_birth_pair_wins": record["pair_outcomes_summary"]["cumulative_birth_pair_wins"],
                    "intact_minus_cut_final_alive_pair_wins": int(
                        record["pair_outcomes_summary"]["intact_minus_cut_final_alive_pair_wins"]
                    ),
                    "intact_minus_cut_birth_pair_wins": int(
                        record["pair_outcomes_summary"]["intact_minus_cut_birth_pair_wins"]
                    ),
                }
            )
        candidate0 = candidate_records[0]["standing_panel"]["selected_candidate"]
        candidate_summaries.append(
            {
                "candidate_index": int(candidate_index),
                "mutated_node": candidate0["mutated_node"],
                "fact_gate_l1": float(candidate0["fact_gate_l1"]),
                "condition_count": int(len(condition_rows)),
                "conditions": condition_rows,
            }
        )

    report = {
        "schema": DEVELOPMENT_SCHEMA,
        "stage": STAGE,
        "status": (
            "DEVELOPMENT-STANDING-VALUE-EFFICACY-PANEL-COMPLETE"
            if all(hard)
            else "DEVELOPMENT-STANDING-VALUE-EFFICACY-MECHANISM-NOT-READY"
        ),
        "formal_evidence": False,
        "parameters": asdict(p),
        "route_audit": route_audit(),
        "record_count": len(records),
        "expected_record_count": int(
            len(ACTIVE_CANDIDATE_INDICES) * len(p.evaluation_seeds) * len(p.recodings)
        ),
        "mechanism_healthy_records": int(sum(hard)),
        "candidate_panel_sha256": CANDIDATE_PANEL_SHA256,
        "candidate_count": int(p.candidate_count),
        "mechanism_eligible_candidate_indices": list(ACTIVE_CANDIDATE_INDICES),
        "mechanism_eligible_candidate_count": int(len(ACTIVE_CANDIDATE_INDICES)),
        "candidate_summaries": candidate_summaries,
        "selection_authorized_by_this_report": False,
        "records": records,
        "next_decision_boundary": (
            "Freeze all 28 records before interpreting efficacy. Mechanism eligibility is a pre-world owner property, not an outcome selector. "
            "Do not select a genotype into fitness from this report. First determine whether any fixed graph-owned value genotype has a coherent retained-learning effect across hidden schedules and Action recodings, while preserving contradictory candidates and null supply accounting. "
            "Do not change candidate seed/panel, eligibility rule, hidden schedule family, physics, Action surface, fact coordinates, mutation scale or learning rates to rescue signs."
        ),
    }
    report["canonical_sha256"] = _canonical_sha256(report)
    _write_json(output, report)
    return report



def candidate_panel_audit(*, output_root: Path, output: Path, p: Parameters = Parameters()) -> dict[str, Any]:
    """Materialize the frozen standing proposal panel without stepping the world."""
    p.validate()
    cfg = _configured(shared._formal_cfg, seed=int(p.evaluation_seeds[0]), p=p, recoding=p.recodings[0])
    from ..runtime.sim import Simulation
    sim = Simulation(cfg, output_root, backend="cpu")
    alive = np.flatnonzero(sim.entities.alive).astype(np.int32)
    ordered = alive[np.argsort(sim.entities.entity_id[alive], kind="stable")]
    panel = _standing_panel(
        sim, ordered[0::2], candidate_index=int(ACTIVE_CANDIDATE_INDICES[0]), p=p
    )
    payload = {
        "schema": "se-sg52g-standing-value-candidate-panel-audit-v1",
        "stage": STAGE,
        "world_steps_executed": 0,
        "candidate_panel_sha256": panel["candidate_panel_sha256"],
        "candidate_seed": int(p.candidate_seed),
        "candidate_count": int(panel["candidate_count"]),
        "mutation_accounting": panel["mutation_accounting"],
        "mechanism_eligibility_rule": route_audit()["candidate_mechanism_eligibility_rule"],
        "mechanism_eligible_candidate_indices": panel["mechanism_eligible_candidate_indices"],
        "mechanism_eligible_candidate_count": int(len(panel["mechanism_eligible_candidate_indices"])),
        "candidates": panel["candidates"],
        "uses_outcome": False,
        "uses_hidden_regime": False,
        "selection_authorized": False,
    }
    payload["canonical_sha256"] = _canonical_sha256(payload)
    _write_json(output, payload)
    return payload

def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    one = sub.add_parser("record")
    one.add_argument("--candidate-index", type=int, choices=ACTIVE_CANDIDATE_INDICES, required=True)
    one.add_argument("--evaluation-seed", type=int, required=True)
    one.add_argument("--recoding", choices=RECODINGS, required=True)
    one.add_argument("--output-root", type=Path, required=True)
    one.add_argument("--output", type=Path, required=True)
    audit = sub.add_parser("panel-audit")
    audit.add_argument("--output-root", type=Path, required=True)
    audit.add_argument("--output", type=Path, required=True)
    ass = sub.add_parser("assemble-development")
    ass.add_argument("--record-dir", type=Path, required=True)
    ass.add_argument("--output", type=Path, required=True)
    sub.add_parser("route-audit")
    args = parser.parse_args(argv)
    if args.cmd == "record":
        payload = run_record(
            candidate_index=int(args.candidate_index),
            evaluation_seed=int(args.evaluation_seed),
            recoding=str(args.recoding),
            output_root=args.output_root.resolve(),
        )
        _write_json(args.output.resolve(), payload)
        print(json.dumps({"candidate_index": payload["candidate_index"], "seed": payload["evaluation_seed"], "recoding": payload["recoding"], "hard": all(payload["hard_mechanism_gate"].values())}, sort_keys=True))
    elif args.cmd == "panel-audit":
        payload = candidate_panel_audit(
            output_root=args.output_root.resolve(), output=args.output.resolve()
        )
        print(json.dumps({"candidate_panel_sha256": payload["candidate_panel_sha256"], "mechanism_eligible_candidate_indices": payload["mechanism_eligible_candidate_indices"]}, sort_keys=True))
    elif args.cmd == "assemble-development":
        report = assemble_development(record_dir=args.record_dir.resolve(), output=args.output.resolve())
        print(json.dumps({"status": report["status"], "records": report["record_count"], "mechanism_eligible_candidate_count": report["mechanism_eligible_candidate_count"]}, sort_keys=True))
    else:
        print(json.dumps(route_audit(), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
