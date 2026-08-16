"""SG-52F graph-owned Objective-Fact value-locus catalytic bridge.

SG-52E rejected a garden-independent beneficial trait over the broad F1
feedback/topology/plasticity structures.  More importantly, that broad F1
`mean-expressed-v1` structure is not the value owner used by SG-30/38/44.

SG-52F therefore returns to the already-qualified graph-owned value locus.
Every founder starts exactly value-neutral.  Eight symmetric output nodes map
to the eight ordinary Actions.  Every ordinary non-Action Objective-Fact
coordinate has one positional feedback node, and every graph-owned modulation
gate starts at zero.  Ordinary birth inheritance may mutate *only* generic node
modulation gates; policy genotype, feedback routing, plasticity participation,
node operators/phases/routing and edges do not evolve in this study.

The hidden aperiodic world is the already-qualified SG-52A task owner.  Its
hidden regime/hash never enters the subject path.  The existing F1-v16 shared
world provides result-blind matched intact/write-cut lineages.  Both cohorts
pay the same ordinary feedback/plasticity computation cost; write-cut only
clears acquired lifetime deltas after each world step.  Observer value-locus
snapshots are descriptive and never enter mutation, policy, birth, death or
fitness.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, replace
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..cfg import validate_config
from ..env.object_custody import ObjectCustodyTransition
from ..policy import Action
from ..subject_vm import OP_LINEAR
from ..subject_vm.config import (
    SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
    SUBJECT_VM_FEEDBACK_EVENT_WIDTH,
    SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
    SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
    SubjectVMFeedbackPlasticityEvolutionConfig,
    SubjectVMTopologyEvolutionConfig,
)
from ..subject_vm.storage import LOCAL_ELIGIBILITY_FLAG
from . import catalytic_feedback_network_incubation_f1_within_world_selection as shared
from .catalytic_endogenous_value_hidden_aperiodic_sg52 import (
    _attached_action_contrast,
    _contest_slot,
    _regime_high,
)
from .catalytic_feedback_network_incubation_f1_context_reversal import _parameters as _f1_parameters
from .subject_vm_short_paired_study import _canonical_sha256, _write_json
from .subject_vm_unified_graph_delayed_learning_g0 import _clear_graph

STAGE = "SG-52F"
RECORD_SCHEMA = "se-sg52f-hidden-aperiodic-graph-owned-value-locus-record-v1"
DEVELOPMENT_SCHEMA = "se-sg52f-hidden-aperiodic-graph-owned-value-locus-development-v1"
ROUTE_AUDIT_SCHEMA = "se-sg52f-hidden-aperiodic-graph-owned-value-locus-route-audit-v1"
DEVELOPMENT_SEEDS = (52401, 52402)
RECODINGS = ("rest-contained", "signal-contained")
CYCLES = 512
ACTION_NODES = tuple(range(len(Action)))
FACT_NODES = tuple(range(SUBJECT_VM_FEEDBACK_ACTION_WIDTH, SUBJECT_VM_FEEDBACK_EVENT_WIDTH))
EXPRESSED_NODE_COUNT = len(ACTION_NODES) + len(FACT_NODES)
REGION_NODE_CAPACITY = 8


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = DEVELOPMENT_SEEDS
    recodings: tuple[str, ...] = RECODINGS
    cycles: int = CYCLES
    population_scale: int = 1
    experience_density: int = 2
    mutation_probability: float = 0.75
    node_modulation_probability: float = 0.65
    gate_mutation_std: float = 0.25
    gate_min: float = -1.5
    gate_max: float = 1.5

    def validate(self) -> None:
        if self.seeds != DEVELOPMENT_SEEDS or self.recodings != RECODINGS:
            raise ValueError("SG-52F development seed/recoding panel changed")
        if (self.cycles, self.population_scale, self.experience_density) != (512, 1, 2):
            raise ValueError("SG-52F hidden-world scale changed")
        # Reuse the integrated SG-35 neutral-founder value-mutation exposure;
        # only the mutating field family is narrowed to node modulation.
        if (self.mutation_probability, self.node_modulation_probability) != (0.75, 0.65):
            raise ValueError("SG-52F value-locus mutation incidence changed")
        if (self.gate_mutation_std, self.gate_min, self.gate_max) != (0.25, -1.5, 1.5):
            raise ValueError("SG-52F value-locus mutation scale changed")
        if len(FACT_NODES) != SUBJECT_VM_FEEDBACK_EVENT_WIDTH - SUBJECT_VM_FEEDBACK_ACTION_WIDTH:
            raise RuntimeError("SG-52F Objective-Fact width drifted")
        if EXPRESSED_NODE_COUNT != SUBJECT_VM_FEEDBACK_EVENT_WIDTH:
            raise RuntimeError("SG-52F positional node/fact identity drifted")


def route_audit() -> dict[str, Any]:
    return {
        "schema": ROUTE_AUDIT_SCHEMA,
        "status": "ROUTE-REALIGNED-GRAPH-OWNED-VALUE-LOCUS",
        "sg52e_stable_broad_structure_trait_identified": False,
        "broad_f1_structure_used_as_value_genotype": False,
        "modulation_readout_schema": SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
        "founder_value_locus": "all-zero-node-modulation-gates",
        "action_nodes": list(ACTION_NODES),
        "objective_fact_nodes": list(FACT_NODES),
        "objective_fact_projection": "all-non-Action-feedback-coordinates-positional-one-node-each",
        "designer_good_bad_fact_signs": False,
        "correct_action_enters_subject_path": False,
        "hidden_regime_enters_subject_path": False,
        "observer_trait_is_fitness": False,
        "policy_genotype_mutation": False,
        "feedback_ingress_structure_mutation": False,
        "feedback_plasticity_structure_mutation": False,
        "generic_topology_mutation_families": ["node_modulation_gate"],
        "ordinary_birth_inheritance": True,
        "ordinary_lifetime_plasticity": True,
        "ordinary_lifecycle_selection": True,
        "write_cut_control": "post-world-step acquired node/edge delta clear only",
        "claim_boundary": (
            "Development bridge only. A completed run can show whether neutral graph-owned Objective-Fact interpretation "
            "receives ordinary mutation supply and participates in feedback-dependent hidden-regime adaptation/lifecycle sorting. "
            "It does not by itself qualify evolved value or close the original ThoughtEvent attribution experiment."
        ),
    }


def _action_map(recoding: str) -> tuple[int, ...]:
    values = [int(ObjectCustodyTransition.NONE)] * len(Action)
    if recoding == "rest-contained":
        values[int(Action.REST)] = int(ObjectCustodyTransition.ATTACHED_CONTAINED)
        values[int(Action.SIGNAL)] = int(ObjectCustodyTransition.ATTACHED_EXPOSED)
    elif recoding == "signal-contained":
        values[int(Action.REST)] = int(ObjectCustodyTransition.ATTACHED_EXPOSED)
        values[int(Action.SIGNAL)] = int(ObjectCustodyTransition.ATTACHED_CONTAINED)
    else:
        raise ValueError(f"unknown SG-52F recoding {recoding!r}")
    return tuple(values)


def _f1p(p: Parameters):
    return _f1_parameters(
        cycles=int(p.cycles),
        population_scale=int(p.population_scale),
        experience_density=int(p.experience_density),
    )


def _value_topology_evolution(base: Any, p: Parameters) -> SubjectVMTopologyEvolutionConfig:
    old = base.subject_vm.topology_evolution
    return SubjectVMTopologyEvolutionConfig(
        schema=SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
        enabled=True,
        mutation_probability=float(p.mutation_probability),
        node_modulation_probability=float(p.node_modulation_probability),
        gate_mutation_std=float(p.gate_mutation_std),
        gate_min=float(p.gate_min),
        gate_max=float(p.gate_max),
        bandwidth_mutation_std=0.25,
        bandwidth_min=0.25,
        bandwidth_max=2.0,
        max_activation_phase=3,
        max_expressed_nodes=EXPRESSED_NODE_COUNT,
        max_expressed_edges=0,
        birth_mutation_base_cost_units=int(old.birth_mutation_base_cost_units),
        birth_mutation_per_field_cost_units=int(old.birth_mutation_per_field_cost_units),
        physical_cost=old.physical_cost,
    )


def _configured(original_cfg: Any, *, seed: int, p: Parameters, recoding: str):
    f1p = _f1p(p)
    base = original_cfg(seed=int(seed), p=f1p)
    regions = tuple(
        replace(region, node_capacity=REGION_NODE_CAPACITY, edge_capacity=2)
        for region in base.subject_vm.regions
    )
    vm = replace(
        base.subject_vm,
        regions=regions,
        topology_evolution=_value_topology_evolution(base, p),
        feedback_ingress=replace(
            base.subject_vm.feedback_ingress,
            max_ingress_paths=len(FACT_NODES),
            evolution=type(base.subject_vm.feedback_ingress.evolution)(),
        ),
        feedback_plasticity=replace(
            base.subject_vm.feedback_plasticity,
            modulation_readout_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
            evolution=SubjectVMFeedbackPlasticityEvolutionConfig(),
        ),
    )
    cfg = replace(
        base,
        policy=replace(
            base.policy,
            subject_object_custody_action_map=_action_map(recoding),
            mutation_probability=0.0,
            mutation_std=0.0,
        ),
        subject_vm=vm,
    )
    validate_config(cfg)
    return cfg


def _install_neutral_value_graph(sim: Any, rows: np.ndarray) -> dict[str, Any]:
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("SG-52F requires SubjectVM storage")
    rows = np.asarray(rows, dtype=np.int32)
    if storage.node_capacity < EXPRESSED_NODE_COUNT:
        raise RuntimeError("SG-52F graph capacity is smaller than positional Action+Objective-Fact substrate")
    _clear_graph(storage, rows)

    for node, action in zip(ACTION_NODES, tuple(Action), strict=True):
        storage.node_expressed[rows, node] = True
        storage.node_operator_id[rows, node] = np.uint16(OP_LINEAR)
        storage.node_activation_phase[rows, node] = np.uint16(1)
        storage.node_bias[rows, node] = np.float32(0.0)
        storage.node_output_port[rows, node] = np.int16(int(action))
        storage.node_output_gate[rows, node] = np.float32(4.0)
        storage.node_eligibility_gate[rows, node] = np.float32(1.0)
        storage.node_plasticity_flags[rows, node] = np.uint8(LOCAL_ELIGIBILITY_FLAG)

    for node in FACT_NODES:
        storage.node_expressed[rows, node] = True
        storage.node_operator_id[rows, node] = np.uint16(OP_LINEAR)
        storage.node_activation_phase[rows, node] = np.uint16(0)
        storage.node_feedback_port[rows, node] = np.int16(node)
        storage.node_feedback_gate[rows, node] = np.float32(1.0)
        storage.node_modulation_gate[rows, node] = np.float32(0.0)

    storage.node_modulation_gate[rows, :] = np.float32(0.0)
    storage.validate_internal()
    fact_ports = storage.node_feedback_port[rows[:, None], np.asarray(FACT_NODES)[None, :]]
    return {
        "schema": "sg52f-neutral-all-objective-fact-value-graph-v1",
        "rows": int(rows.size),
        "node_capacity": int(storage.node_capacity),
        "edge_capacity": int(storage.edge_capacity),
        "expressed_nodes_per_subject": int(EXPRESSED_NODE_COUNT),
        "expressed_edges_per_subject": 0,
        "all_actions_symmetric": True,
        "fact_ports_positional_complete": bool(
            np.all(fact_ports == np.asarray(FACT_NODES, dtype=np.int16)[None, :])
        ),
        "founder_fact_modulation_l1": float(
            np.sum(np.abs(storage.node_modulation_gate[rows][:, FACT_NODES]), dtype=np.float64)
        ),
        "founder_value_exact_neutral": bool(
            np.all(storage.node_modulation_gate[rows][:, FACT_NODES] == 0.0)
        ),
        "uses_outcome": False,
        "uses_hidden_regime": False,
        "uses_reward_or_designer_value": False,
    }


def _value_locus_snapshot(sim: Any, rows: np.ndarray) -> dict[str, Any]:
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("SG-52F requires SubjectVM storage")
    rows = np.asarray(rows, dtype=np.int32)
    gates = storage.node_modulation_gate[rows][:, FACT_NODES].astype(np.float64, copy=False)
    nonzero = np.abs(gates) > 1.0e-12
    return {
        "rows": int(rows.size),
        "subjects_with_nonzero_fact_gate": int(np.count_nonzero(np.any(nonzero, axis=1))) if rows.size else 0,
        "nonzero_fact_gate_count": int(np.count_nonzero(nonzero)),
        "positive_fact_gate_count": int(np.count_nonzero(gates > 1.0e-12)),
        "negative_fact_gate_count": int(np.count_nonzero(gates < -1.0e-12)),
        "fact_gate_l1": float(np.sum(np.abs(gates), dtype=np.float64)),
        "fact_gate_max_abs": float(np.max(np.abs(gates), initial=0.0)),
    }


def _snapshot_wrapper(original_snapshot: Any):
    def wrapped(sim: Any, lineage_to_cohort: dict[int, str]) -> dict[str, Any]:
        payload = original_snapshot(sim, lineage_to_cohort)
        for cohort in shared.COHORTS:
            rows = shared._rows_for_cohort(sim, lineage_to_cohort, cohort)
            payload[cohort]["graph_owned_value_locus"] = _value_locus_snapshot(sim, rows)
        accounting = asdict(sim.subject_vm.topology_evolution_accounting)
        for cohort in shared.COHORTS:
            payload[cohort]["global_topology_evolution_accounting"] = accounting
        return payload
    return wrapped


def run_record(
    *, seed: int, recoding: str, output_root: Path, p: Parameters = Parameters()
) -> dict[str, Any]:
    p.validate()
    if int(seed) not in p.seeds or recoding not in p.recodings:
        raise ValueError("SG-52F record outside frozen development panel")
    f1p = _f1p(p)
    original_cfg = shared._formal_cfg
    original_prime = shared._prime_learning_standing_variation
    original_regime = shared._regime_high
    original_contest = shared._contest_slot
    original_snapshot = shared._cohort_snapshot
    install_audit: dict[str, Any] = {}

    def cfg_wrapper(*, seed: int, p: Any):
        return _configured(original_cfg, seed=int(seed), p=Parameters(), recoding=recoding)

    def prime_wrapper(sim: Any, rows: np.ndarray, *, seed: int, p: Any):
        install_audit.update(_install_neutral_value_graph(sim, np.asarray(rows, dtype=np.int32)))
        return dict(install_audit)

    shared._formal_cfg = cfg_wrapper
    shared._prime_learning_standing_variation = prime_wrapper
    shared._regime_high = _regime_high
    shared._contest_slot = _contest_slot
    shared._cohort_snapshot = _snapshot_wrapper(original_snapshot)
    try:
        world = shared._run_world(seed=int(seed), output_root=output_root, p=f1p)
    finally:
        shared._formal_cfg = original_cfg
        shared._prime_learning_standing_variation = original_prime
        shared._regime_high = original_regime
        shared._contest_slot = original_contest
        shared._cohort_snapshot = original_snapshot

    initial_value = world["initial_cohorts"][shared.COHORTS[0]]["graph_owned_value_locus"]
    final_intact_value = world["final_cohorts"][shared.COHORTS[0]]["graph_owned_value_locus"]
    final_cut_value = world["final_cohorts"][shared.COHORTS[1]]["graph_owned_value_locus"]
    topology = world["final_cohorts"][shared.COHORTS[0]]["global_topology_evolution_accounting"]
    shared_hard = dict(world["hard_mechanism_gate"])
    hard = {
        "pairing_exact": bool(shared_hard["pairing_exact"]),
        "initial_cohort_balance_exact": bool(shared_hard["initial_cohort_balance_exact"]),
        "cut_acquired_state_zero_after_clear": bool(shared_hard["cut_acquired_state_zero_after_clear"]),
        "both_cohorts_pay_plasticity_cost": bool(shared_hard["both_cohorts_pay_plasticity_cost"]),
        "both_cohorts_receive_plasticity_updates": bool(shared_hard["both_cohorts_receive_plasticity_updates"]),
        # SG-52F intentionally uses the already-qualified node-local policy
        # eligibility substrate (as SG-14/35), with zero expressed edges.
        # The inherited F1 edge-mark gate is therefore inapplicable; require
        # sampled-policy causal *node* marks in both cohorts instead.
        "both_cohorts_have_causal_node_marks": bool(
            int(world["cohort_accounting"][shared.COHORTS[0]]["policy_marked_causal_nodes"]) > 0
            and int(world["cohort_accounting"][shared.COHORTS[1]]["policy_marked_causal_nodes"]) > 0
        ),
        "all_eight_actions_observed": bool(shared_hard["all_eight_actions_observed"]),
        "staging_contact_clear": bool(shared_hard["staging_contact_clear"]),
        "material_budget_identity": bool(shared_hard["material_budget_identity"]),
        "static_policy_shortcut_absent": bool(shared_hard["static_policy_shortcut_absent"]),
        "founder_value_exact_neutral": bool(install_audit.get("founder_value_exact_neutral")),
        "all_objective_fact_ports_present": bool(install_audit.get("fact_ports_positional_complete")),
        "birth_mutation_exercised": int(topology["mutated_births"]) > 0,
        "only_node_modulation_topology_fields_mutated": bool(
            int(topology["node_modulation_mutations"]) > 0
            and all(
                int(topology[name]) == 0
                for name in (
                    "node_expression_mutations", "node_operator_mutations", "node_phase_mutations",
                    "node_input_mutations", "node_output_mutations", "node_retention_mutations",
                    "edge_expression_mutations", "edge_routing_mutations", "edge_parameter_mutations",
                )
            )
        ),
    }
    adaptation = _attached_action_contrast(world)
    return {
        "schema": RECORD_SCHEMA,
        "stage": STAGE,
        "status": "DEVELOPMENT-NOT-FORMAL",
        "seed": int(seed),
        "recoding": recoding,
        "parameters": asdict(p),
        "route_audit": route_audit(),
        "neutral_graph_install_audit": install_audit,
        "hard_mechanism_gate": hard,
        "shared_world_hard_gate_raw": shared_hard,
        "context_adaptation_audit": adaptation,
        "selection_contrast": world["selection_contrast"],
        "initial_value_locus": initial_value,
        "final_intact_value_locus": final_intact_value,
        "final_write_cut_value_locus": final_cut_value,
        "topology_evolution_accounting": topology,
        "treatment_audit": world["treatment_audit"],
        "final_cohorts": world["final_cohorts"],
        "cohort_accounting": world["cohort_accounting"],
        "role_schedule_fingerprint": world["role_schedule_fingerprint"],
        "requested_backend": world["requested_backend"],
        "execution_backend": world["execution_backend"],
        "claim_boundary": route_audit()["claim_boundary"],
    }


def _record_path(record_dir: Path, seed: int, recoding: str) -> Path:
    return record_dir / f"{int(seed)}__{recoding}.json"


def assemble_development(*, record_dir: Path, output: Path, p: Parameters = Parameters()) -> dict[str, Any]:
    p.validate()
    records = []
    for seed in p.seeds:
        for recoding in p.recodings:
            path = _record_path(record_dir, int(seed), recoding)
            if not path.is_file():
                raise FileNotFoundError(f"missing SG-52F development record: {path}")
            row = json.loads(path.read_text(encoding="utf-8"))
            if row.get("schema") != RECORD_SCHEMA or int(row.get("seed", -1)) != int(seed) or row.get("recoding") != recoding:
                raise ValueError("SG-52F development record identity mismatch")
            records.append(row)
    mechanism_healthy = [bool(all(row["hard_mechanism_gate"].values())) for row in records]
    mutation_supply = [int(row["topology_evolution_accounting"]["node_modulation_mutations"]) > 0 for row in records]
    nonzero_living = [
        int(row["final_intact_value_locus"]["subjects_with_nonzero_fact_gate"])
        + int(row["final_write_cut_value_locus"]["subjects_with_nonzero_fact_gate"]) > 0
        for row in records
    ]
    report = {
        "schema": DEVELOPMENT_SCHEMA,
        "stage": STAGE,
        "status": (
            "DEVELOPMENT-GRAPH-OWNED-VALUE-LOCUS-BRIDGE-COMPLETE"
            if all(mechanism_healthy) and all(mutation_supply)
            else "DEVELOPMENT-GRAPH-OWNED-VALUE-LOCUS-MECHANISM-NOT-READY"
        ),
        "formal_evidence": False,
        "parameters": asdict(p),
        "route_audit": route_audit(),
        "record_count": len(records),
        "mechanism_healthy_records": int(sum(mechanism_healthy)),
        "mutation_supply_records": int(sum(mutation_supply)),
        "records_with_nonzero_living_value_locus": int(sum(nonzero_living)),
        "selection_authorized_by_this_report": False,
        "records": records,
        "next_decision_boundary": (
            "Freeze the result before choosing any formal/longer selection gate. Inspect whether ordinary modulation mutation survives in living lineages, "
            "whether intact-vs-write-cut hidden-context adaptation and lifecycle contrasts are coherent across source/recoding, and whether failure is mutation/exposure, learning efficacy, or selection leverage. "
            "Do not tune hidden schedule, fact coordinates, Action surface, mutation field family, or learning rates after observing this panel."
        ),
    }
    report["canonical_sha256"] = _canonical_sha256(report)
    _write_json(output, report)
    return report


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    one = sub.add_parser("record")
    one.add_argument("--seed", type=int, required=True)
    one.add_argument("--recoding", choices=RECODINGS, required=True)
    one.add_argument("--output-root", type=Path, required=True)
    one.add_argument("--output", type=Path, required=True)
    ass = sub.add_parser("assemble-development")
    ass.add_argument("--record-dir", type=Path, required=True)
    ass.add_argument("--output", type=Path, required=True)
    audit = sub.add_parser("route-audit")
    args = parser.parse_args(argv)
    if args.cmd == "record":
        payload = run_record(seed=int(args.seed), recoding=str(args.recoding), output_root=args.output_root.resolve())
        _write_json(args.output.resolve(), payload)
        print(json.dumps({"seed": payload["seed"], "recoding": payload["recoding"], "hard": all(payload["hard_mechanism_gate"].values())}, sort_keys=True))
    elif args.cmd == "assemble-development":
        report = assemble_development(record_dir=args.record_dir.resolve(), output=args.output.resolve())
        print(json.dumps({"status": report["status"], "records": report["record_count"]}, sort_keys=True))
    else:
        print(json.dumps(route_audit(), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
