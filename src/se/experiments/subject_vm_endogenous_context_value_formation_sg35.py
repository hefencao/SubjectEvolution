"""SG-35: neutral-founder endogenous context-value formation development.

This is the first integrated value-formation gate after SG-31/34.  Every
founder starts with exactly neutral reproduction interpretation.  The only
heritable source of non-zero interpretation is the already-qualified SG-06A
ordinary topology birth mutation restricted by configuration to generic edge
parameters and node modulation gates.  Selection is ordinary world/lifecycle
selection; no candidate label, phenotype score, Action identity, or observer
output is read by mutation or the world.

The action substrate is deliberately symmetric: eight zero-state Subject Graph
output nodes map one-to-one to the eight ordinary Actions and all participate in
the existing sampled-policy eligibility mechanism.  The only expressed edges
are the two SG-31 value-carrier edges, so edge-parameter mutation cannot directly
mutate a policy edge.  A reproduction Objective-Fact can affect future action
biases only through graph-owned value modulation and existing lifetime
plasticity.

Development compares mutation+learning against mutation+write-cut,
mutation+fact-path-cut, and zero-mutation controls.  Phenotype labels are
observer-only descriptions on the preregisterable SG-31 continuous context
probe and never feed back into the subject path.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import asdict, dataclass, replace
import json
import multiprocessing as mp
from pathlib import Path
from typing import Any

import numpy as np

from ..cfg import validate_config
from ..policy import Action
from ..runtime.sim import Simulation
from ..subject_vm import OP_LINEAR
from ..subject_vm.config import SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA, SubjectVMTopologyEvolutionConfig
from ..subject_vm.storage import ACTIVATION_PHASE_MASK, LOCAL_ELIGIBILITY_FLAG
from .subject_vm_de_novo_static_value_selection_g3 import _alive_rows, _row_by_entity_id
from .subject_vm_denovo_context_joint_value_formation_sg19 import Parameters as EcologyParameters, _apply_opportunities, _configured
from .subject_vm_multiopportunity_value_system_sg15 import REPRODUCTION_PORT
from .subject_vm_context_value_candidate_space_sg31 import (
    CONTEXT_EDGE,
    CONTEXT_NODE,
    FACT_EDGE,
    FACT_NODE,
    READOUT_NODE,
)

STUDY_SCHEMA = "se-subject-vm-endogenous-context-value-formation-sg35-study-v1"
ARM_SCHEMA = "se-subject-vm-endogenous-context-value-formation-sg35-arm-v1"
DEVELOPMENT_SCHEMA = "se-subject-vm-endogenous-context-value-formation-sg35-development-v1"
DEVELOPMENT_SEEDS = (35011, 35012)
LONG_HORIZON_DEVELOPMENT_SEEDS = (35111, 35112)
LONG_HORIZON_TICKS = 500
LONG_HORIZON_DEVELOPMENT_SCHEMA = "se-subject-vm-endogenous-context-value-formation-sg35-long-development-v1"
ARMS = ("mutation-intact", "mutation-write-cut", "mutation-fact-cut", "zero-mutation-intact")
CONTEXT_GRID = (0.1, 0.3, 0.5, 0.7, 0.9)
BODY_ENERGY_RATIO_PORT = 1
EPS = 1.0e-8
ACTION_NODES = tuple(range(len(Action)))
PHENOTYPE_NAMES = (
    "neutral",
    "static-positive",
    "static-negative",
    "crossing-increasing",
    "crossing-decreasing",
    "other",
)


@dataclass(frozen=True)
class DevelopmentParameters:
    seeds: tuple[int, ...] = DEVELOPMENT_SEEDS
    founders: int = 48
    max_entities: int = 384
    horizon_ticks: int = 300
    mutation_probability: float = 0.75
    field_mutation_probability: float = 0.65
    gate_mutation_std: float = 0.25
    gate_min: float = -1.5
    gate_max: float = 1.5
    bandwidth_mutation_std: float = 0.25
    bandwidth_min: float = 0.25
    bandwidth_max: float = 2.0
    action_output_gate: float = 4.0
    context_grid: tuple[float, ...] = CONTEXT_GRID

    def validate(self) -> None:
        _validate_parameters(self, expected_horizon_ticks=300)


def _validate_parameters(p: DevelopmentParameters, *, expected_horizon_ticks: int) -> None:
    if not p.seeds or len(set(p.seeds)) != len(p.seeds):
        raise ValueError("SG-35 development seeds must be nonempty and unique")
    if (p.founders, p.max_entities, p.horizon_ticks) != (48, 384, int(expected_horizon_ticks)):
        raise ValueError("SG-35 ecology scale/horizon changed")
    if (p.mutation_probability, p.field_mutation_probability) != (0.75, 0.65):
        raise ValueError("SG-35 must reuse SG-31 ordinary mutation exposure")
    if (p.gate_mutation_std, p.gate_min, p.gate_max) != (0.25, -1.5, 1.5):
        raise ValueError("SG-35 must reuse SG-31 gate mutation scale")
    if (p.bandwidth_mutation_std, p.bandwidth_min, p.bandwidth_max) != (0.25, 0.25, 2.0):
        raise ValueError("SG-35 must reuse SG-31 bandwidth mutation scale")
    if p.action_output_gate != 4.0 or p.context_grid != CONTEXT_GRID:
        raise ValueError("SG-35 action/context observer contract changed")


def _long_horizon_parameters(*, seeds: tuple[int, ...] = LONG_HORIZON_DEVELOPMENT_SEEDS) -> DevelopmentParameters:
    p=replace(DevelopmentParameters(), seeds=tuple(int(v) for v in seeds), horizon_ticks=LONG_HORIZON_TICKS)
    _validate_parameters(p, expected_horizon_ticks=LONG_HORIZON_TICKS)
    return p


def _topology_evolution(p: DevelopmentParameters, *, enabled: bool) -> SubjectVMTopologyEvolutionConfig:
    if not enabled:
        return SubjectVMTopologyEvolutionConfig()
    return SubjectVMTopologyEvolutionConfig(
        schema=SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
        enabled=True,
        mutation_probability=p.mutation_probability,
        node_modulation_probability=p.field_mutation_probability,
        edge_parameter_probability=p.field_mutation_probability,
        gate_mutation_std=p.gate_mutation_std,
        gate_min=p.gate_min,
        gate_max=p.gate_max,
        bandwidth_mutation_std=p.bandwidth_mutation_std,
        bandwidth_min=p.bandwidth_min,
        bandwidth_max=p.bandwidth_max,
        max_activation_phase=1,
        max_expressed_nodes=len(ACTION_NODES) + 3,
        max_expressed_edges=2,
        birth_mutation_base_cost_units=0,
        birth_mutation_per_field_cost_units=0,
    )


def _configured_integrated(seed: int, p: DevelopmentParameters, *, mutate: bool) -> tuple[Any, EcologyParameters]:
    ecology = EcologyParameters(seeds=(int(seed),))
    ecology.validate()
    cfg = _configured(int(seed), ecology, evolve_readout=False)
    cfg = replace(
        cfg,
        subject_vm=replace(cfg.subject_vm, topology_evolution=_topology_evolution(p, enabled=mutate)),
    )
    validate_config(cfg)
    return cfg, ecology


def _configure_neutral_graph(sim: Simulation, rows: np.ndarray, p: DevelopmentParameters, *, fact_cut: bool) -> None:
    storage = sim.subject_vm.storage
    if storage is None or storage.node_capacity <= READOUT_NODE or storage.edge_capacity <= FACT_EDGE:
        raise ValueError("SG-35 requires existing G0 graph capacity")
    rows = np.asarray(rows, dtype=np.int32)
    # Clear all inherited/bootstrap graph semantics.  The output substrate is
    # Action-symmetric and does not privilege a correct response.
    from .subject_vm_unified_graph_delayed_learning_g0 import _clear_graph
    _clear_graph(storage, rows)

    for node, action in zip(ACTION_NODES, tuple(Action), strict=True):
        storage.node_expressed[rows, node] = True
        storage.node_operator_id[rows, node] = np.uint16(OP_LINEAR)
        storage.node_activation_phase[rows, node] = np.uint16(1)
        storage.node_bias[rows, node] = np.float32(0.0)
        storage.node_output_port[rows, node] = np.int16(int(action))
        storage.node_output_gate[rows, node] = np.float32(p.action_output_gate)
        storage.node_eligibility_gate[rows, node] = np.float32(1.0)
        storage.node_plasticity_flags[rows, node] = np.uint8(LOCAL_ELIGIBILITY_FLAG)

    storage.node_expressed[rows, CONTEXT_NODE] = True
    storage.node_operator_id[rows, CONTEXT_NODE] = np.uint16(OP_LINEAR)
    storage.node_activation_phase[rows, CONTEXT_NODE] = np.uint16(0)
    storage.node_input_port[rows, CONTEXT_NODE] = np.int16(BODY_ENERGY_RATIO_PORT)
    storage.node_input_gate[rows, CONTEXT_NODE] = np.float32(1.0)

    storage.node_expressed[rows, FACT_NODE] = True
    storage.node_operator_id[rows, FACT_NODE] = np.uint16(OP_LINEAR)
    storage.node_activation_phase[rows, FACT_NODE] = np.uint16(0)
    storage.node_feedback_port[rows, FACT_NODE] = np.int16(REPRODUCTION_PORT)
    storage.node_feedback_gate[rows, FACT_NODE] = np.float32(0.0 if fact_cut else 1.0)

    storage.node_expressed[rows, READOUT_NODE] = True
    storage.node_operator_id[rows, READOUT_NODE] = np.uint16(OP_LINEAR)
    storage.node_activation_phase[rows, READOUT_NODE] = np.uint16(1)

    for edge, source in ((CONTEXT_EDGE, CONTEXT_NODE), (FACT_EDGE, FACT_NODE)):
        storage.edge_expressed[rows, edge] = True
        storage.edge_source[rows, edge] = np.int32(source)
        storage.edge_target[rows, edge] = np.int32(READOUT_NODE)
        storage.edge_forward_gate[rows, edge] = np.float32(0.0)
        storage.edge_learned_forward_gate_delta[rows, edge] = np.float32(0.0)
        storage.edge_delay[rows, edge] = np.uint16(0)
        storage.edge_bandwidth[rows, edge] = np.float32(1.0)
        storage.edge_phase_mask[rows, edge] = np.uint8(ACTIVATION_PHASE_MASK)
        storage.edge_eligibility_gate[rows, edge] = np.float32(0.0)
        storage.plasticity_flags[rows, edge] = np.uint8(0)

    # Founder value ownership is exact neutral.  Only ordinary birth mutation
    # may make FACT_NODE / READOUT_NODE graph-owned modulation non-zero.
    storage.node_modulation_gate[rows, :] = np.float32(0.0)
    storage.validate_internal()


def _value_signature(storage: Any, row: int) -> tuple[float, ...]:
    return (
        float(storage.edge_forward_gate[row, CONTEXT_EDGE]),
        float(storage.edge_bandwidth[row, CONTEXT_EDGE]),
        float(storage.edge_forward_gate[row, FACT_EDGE]),
        float(storage.edge_bandwidth[row, FACT_EDGE]),
        float(storage.node_modulation_gate[row, FACT_NODE]),
        float(storage.node_modulation_gate[row, READOUT_NODE]),
    )


def _modulation_curve(storage: Any, row: int, ecology: EcologyParameters, *, fact_cut: bool = False) -> np.ndarray:
    activation_clip = float(storage.cfg.activation.activation_clip)
    modulation_clip = float(storage.cfg.feedback_plasticity.modulation_clip)
    fact_value = float(ecology.reproduction_cost)
    fact_state = np.float32(0.0 if fact_cut else np.clip(fact_value, -activation_clip, activation_clip))
    context_gate = float(storage.edge_forward_gate[row, CONTEXT_EDGE])
    fact_gate = float(storage.edge_forward_gate[row, FACT_EDGE])
    context_bandwidth = float(storage.edge_bandwidth[row, CONTEXT_EDGE])
    fact_bandwidth = float(storage.edge_bandwidth[row, FACT_EDGE])
    fact_mod = float(storage.node_modulation_gate[row, FACT_NODE])
    readout_mod = float(storage.node_modulation_gate[row, READOUT_NODE])
    include_readout = (not fact_cut) and fact_gate != 0.0
    out=[]
    for ratio in CONTEXT_GRID:
        context_state=np.float32(np.clip(float(ratio),-activation_clip,activation_clip))
        acc=0.0
        acc += float(np.clip(float(context_state)*context_gate,-context_bandwidth,context_bandwidth))
        acc += float(np.clip(float(fact_state)*fact_gate,-fact_bandwidth,fact_bandwidth))
        readout_state=np.float32(np.clip(acc,-activation_clip,activation_clip))
        numerator=0.0; denominator=0.0
        if fact_mod != 0.0:
            numerator += fact_mod*float(fact_state); denominator += abs(fact_mod)
        if include_readout and readout_mod != 0.0:
            numerator += readout_mod*float(readout_state); denominator += abs(readout_mod)
        out.append(0.0 if denominator <= 0.0 else float(np.clip(numerator/denominator,-modulation_clip,modulation_clip)))
    return np.asarray(out,dtype=np.float32)


def _phenotype_name(curve: np.ndarray) -> str:
    curve=np.asarray(curve,dtype=np.float64)
    if np.all(np.abs(curve) <= EPS): return "neutral"
    if np.all(curve > EPS): return "static-positive"
    if np.all(curve < -EPS): return "static-negative"
    if float(np.min(curve)) < -EPS and float(np.max(curve)) > EPS:
        if float(curve[-1]) > float(curve[0]): return "crossing-increasing"
        if float(curve[-1]) < float(curve[0]): return "crossing-decreasing"
    return "other"


def _phenotype_counts(storage: Any, rows: np.ndarray, ecology: EcologyParameters) -> dict[str,int]:
    counts={name:0 for name in PHENOTYPE_NAMES}
    for row in np.asarray(rows,dtype=np.int32).tolist():
        counts[_phenotype_name(_modulation_curve(storage,int(row),ecology))]+=1
    return counts


def _mean_action_bias_by_phenotype(storage: Any, rows: np.ndarray, ecology: EcologyParameters) -> dict[str,dict[str,float]]:
    values={name:{"reproduce":[],"harvest":[]} for name in PHENOTYPE_NAMES}
    reproduce_node=int(Action.REPRODUCE); harvest_node=int(Action.HARVEST)
    for row in np.asarray(rows,dtype=np.int32).tolist():
        name=_phenotype_name(_modulation_curve(storage,int(row),ecology))
        values[name]["reproduce"].append(float(storage.node_learned_bias_delta[row,reproduce_node]))
        values[name]["harvest"].append(float(storage.node_learned_bias_delta[row,harvest_node]))
    out={}
    for name,pairs in values.items():
        out[name]={k:(float(np.mean(v)) if v else 0.0) for k,v in pairs.items()}
    return out


def _run_arm_with_parameters(*, seed: int, arm: str, p: DevelopmentParameters, expected_horizon_ticks: int) -> dict[str,Any]:
    if arm not in ARMS: raise ValueError(f"unknown SG-35 arm {arm!r}")
    mutate=not arm.startswith("zero-mutation")
    write_cut=arm=="mutation-write-cut"
    fact_cut=arm=="mutation-fact-cut"
    _validate_parameters(p, expected_horizon_ticks=expected_horizon_ticks)
    cfg,ecology=_configured_integrated(int(seed),p,mutate=mutate)
    sim=Simulation(cfg,Path('/tmp')/f'sg35-{seed}-{arm}',backend='cpu'); sim.freeze_genotype=True
    initial=_alive_rows(sim)
    sim.entities.genotype[initial]=np.float32(0.0)
    sim.entities.energy[initial]=np.float32(ecology.initial_energy)
    sim.entities.integrity[initial]=np.float32(1.0)
    sim.entities.fertility[initial]=np.float32(0.0)
    sim.entities.x[initial]=np.float32(0.5); sim.entities.y[initial]=np.float32(0.5)
    _configure_neutral_graph(sim,initial,p,fact_cut=fact_cut)
    storage=sim.subject_vm.storage; assert storage is not None
    founder_counts=_phenotype_counts(storage,initial,ecology)
    if founder_counts["neutral"] != int(initial.size): raise AssertionError("SG-35 founders must be value-neutral")

    snapshots=[]; birth_counts={name:0 for name in PHENOTYPE_NAMES}; value_mutation_births=0
    schedule_exact=True; action_counts={a.name:0 for a in Action}; successful_reproductions=0
    feedback_events={name:0 for name in PHENOTYPE_NAMES}
    modulation_events={name:0 for name in PHENOTYPE_NAMES}
    update_events={name:0 for name in PHENOTYPE_NAMES}
    applied_l1={name:0.0 for name in PHENOTYPE_NAMES}
    feedback_entities={name:set() for name in PHENOTYPE_NAMES}
    update_entities={name:set() for name in PHENOTYPE_NAMES}
    first_nonneutral_birth_tick=None
    neutral_parent_child_phenotypes={name:0 for name in PHENOTYPE_NAMES}
    phenotype_transitions={parent:{child:0 for child in PHENOTYPE_NAMES} for parent in PHENOTYPE_NAMES}
    nonneutral_parent_births=0; nonneutral_parent_same_phenotype_births=0
    action_exposure={name:{
        "action_counts":{action.name:0 for action in Action},
        "reproduce_attempts":0,"reproduce_successes":0,
        "reproduce_attempts_opportunity_open":0,"reproduce_attempts_opportunity_closed":0,
        "harvest_attempts":0,"harvest_successes":0,
        "reproduce_pre_energy":[],
        "reproduce_policy_eligible_decisions":0,
        "reproduce_policy_eligible_entities":set(),
        "reproduce_attempt_entities":set(),"reproduce_success_entities":set(),
    } for name in PHENOTYPE_NAMES}
    for tick in range(ecology.horizon_ticks):
        sim.tick=int(tick); _,reproduction_open,ok=_apply_opportunities(sim,ecology,tick); schedule_exact &= bool(ok)
        pre_rows=_alive_rows(sim)
        before={int(sim.entities.entity_id[row]):_value_signature(storage,int(row)) for row in pre_rows.tolist()}
        pre_entity_by_row={int(row):int(sim.entities.entity_id[row]) for row in pre_rows.tolist()}
        pre_energy_by_row={int(row):float(sim.entities.energy[row]) for row in pre_rows.tolist()}
        pre_phenotype_by_row={int(row):_phenotype_name(_modulation_curve(storage,int(row),ecology)) for row in pre_rows.tolist()}
        pre_phenotype_by_entity={pre_entity_by_row[int(row)]:pre_phenotype_by_row[int(row)] for row in pre_rows.tolist()}
        sim.step()
        plasticity_batch=sim.subject_vm.last_feedback_plasticity_batch
        if plasticity_batch is not None:
            for batch_index,row in enumerate(np.asarray(plasticity_batch.rows,dtype=np.int32).tolist()):
                phenotype=pre_phenotype_by_row.get(int(row))
                entity_id=pre_entity_by_row.get(int(row))
                if phenotype is None or entity_id is None:
                    continue
                if bool(plasticity_batch.feedback_routed[batch_index]):
                    feedback_events[phenotype]+=1; feedback_entities[phenotype].add(entity_id)
                if abs(float(plasticity_batch.modulation[batch_index]))>EPS:
                    modulation_events[phenotype]+=1
                updated=int(plasticity_batch.updated_nodes[batch_index])+int(plasticity_batch.updated_edges[batch_index])
                if updated>0 or float(plasticity_batch.applied_l1_delta[batch_index])>EPS:
                    update_events[phenotype]+=1; update_entities[phenotype].add(entity_id)
                    applied_l1[phenotype]+=float(plasticity_batch.applied_l1_delta[batch_index])
        decision=sim.last_policy_decision
        if decision is not None and decision.action_mask is not None:
            policy_rows=np.asarray(sim.last_active,dtype=np.int32)
            policy_mask=np.asarray(decision.action_mask,dtype=bool)
            if policy_mask.shape != (policy_rows.size,len(Action)):
                raise AssertionError("SG-35 policy mask must align with ordinary active rows")
            reproduce_eligible=policy_mask[:,int(Action.REPRODUCE)]
            for batch_index,row in enumerate(policy_rows.tolist()):
                if not bool(reproduce_eligible[batch_index]): continue
                phenotype=pre_phenotype_by_row.get(int(row))
                entity_id=pre_entity_by_row.get(int(row))
                if phenotype is None or entity_id is None: continue
                action_exposure[phenotype]["reproduce_policy_eligible_decisions"]+=1
                action_exposure[phenotype]["reproduce_policy_eligible_entities"].add(entity_id)
        intents,resolutions=sim.last_intents,sim.last_resolutions
        if intents is not None:
            for action in np.asarray(intents.action,dtype=np.int16).tolist(): action_counts[Action(int(action)).name]+=1
        if intents is not None and resolutions is not None:
            carrier_rows=np.asarray(intents.carrier_index,dtype=np.int32)
            actions=np.asarray(intents.action,dtype=np.int16); success=np.asarray(resolutions.success,dtype=bool)
            successful_reproductions += int(np.count_nonzero((actions==int(Action.REPRODUCE)) & success))
            for batch_index,row in enumerate(carrier_rows.tolist()):
                phenotype=pre_phenotype_by_row.get(int(row))
                entity_id=pre_entity_by_row.get(int(row))
                if phenotype is None or entity_id is None: continue
                action=Action(int(actions[batch_index])); audit=action_exposure[phenotype]
                audit["action_counts"][action.name]+=1
                if action==Action.REPRODUCE:
                    audit["reproduce_attempts"]+=1
                    audit["reproduce_attempts_opportunity_open" if reproduction_open else "reproduce_attempts_opportunity_closed"]+=1
                    audit["reproduce_attempt_entities"].add(entity_id)
                    energy=pre_energy_by_row.get(int(row))
                    if energy is not None: audit["reproduce_pre_energy"].append(float(energy))
                    if bool(success[batch_index]):
                        audit["reproduce_successes"]+=1; audit["reproduce_success_entities"].add(entity_id)
                elif action==Action.HARVEST:
                    audit["harvest_attempts"]+=1
                    if bool(success[batch_index]): audit["harvest_successes"]+=1
        after=_row_by_entity_id(sim); plan=sim.last_birth_allocation
        for parent_id,child_id in zip(np.asarray(plan.requests.parent_entity_ids,dtype=np.uint64).tolist(),np.asarray(plan.offspring_entity_ids,dtype=np.uint64).tolist(),strict=True):
            row=after.get(int(child_id)); parent_sig=before.get(int(parent_id))
            if row is None or parent_sig is None: continue
            child_sig=_value_signature(storage,int(row))
            if any(abs(a-b)>EPS for a,b in zip(parent_sig,child_sig,strict=True)): value_mutation_births+=1
            phenotype=_phenotype_name(_modulation_curve(storage,int(row),ecology)); birth_counts[phenotype]+=1
            parent_phenotype=pre_phenotype_by_entity.get(int(parent_id))
            if parent_phenotype is not None:
                phenotype_transitions[parent_phenotype][phenotype]+=1
                if parent_phenotype=='neutral': neutral_parent_child_phenotypes[phenotype]+=1
                else:
                    nonneutral_parent_births+=1
                    if phenotype==parent_phenotype: nonneutral_parent_same_phenotype_births+=1
            if phenotype!='neutral' and first_nonneutral_birth_tick is None:
                first_nonneutral_birth_tick=int(tick)
        if write_cut:
            alive=_alive_rows(sim)
            storage.node_learned_bias_delta[alive]=np.float32(0.0)
            storage.edge_learned_forward_gate_delta[alive]=np.float32(0.0)
        if (tick+1)%50==0:
            alive=_alive_rows(sim)
            snapshots.append({"tick":tick+1,"alive":int(alive.size),"phenotypes":_phenotype_counts(storage,alive,ecology)})

    alive=_alive_rows(sim); final_counts=_phenotype_counts(storage,alive,ecology)
    all_node_learned=storage.node_learned_bias_delta[alive].astype(np.float64)
    max_abs_learned=float(np.max(np.abs(all_node_learned),initial=0.0))
    fact_cut_curves_zero=True
    if fact_cut:
        for row in alive.tolist():
            fact_cut_curves_zero &= bool(np.all(np.abs(_modulation_curve(storage,int(row),ecology,fact_cut=True))<=EPS))
    accounting=asdict(sim.subject_vm.topology_evolution_accounting)
    forbidden=("node_expression_mutations","node_operator_mutations","node_phase_mutations","node_input_mutations","node_output_mutations","node_retention_mutations","edge_expression_mutations","edge_routing_mutations")
    return {
        "schema":ARM_SCHEMA,"seed":int(seed),"arm":arm,"parameters":asdict(p),
        "mutation_enabled":bool(mutate),"write_cut":bool(write_cut),"fact_path_cut":bool(fact_cut),
        "founder_value_ownership_zero":founder_counts["neutral"]==int(initial.size),
        "correct_sign_used":False,"correct_action_used":False,"observer_output_enters_subject_path":False,
        "action_substrate_symmetric":True,"only_value_edges_expressed":True,
        "schedule_exact":bool(schedule_exact),"final_alive":int(alive.size),"total_births":int(sim.total_births),"total_deaths":int(sim.total_deaths),
        "successful_reproductions":int(successful_reproductions),"action_counts":action_counts,
        "founder_phenotypes":founder_counts,"birth_phenotypes":birth_counts,"final_phenotypes":final_counts,"snapshots":snapshots,
        "first_nonneutral_birth_tick":first_nonneutral_birth_tick,
        "phenotype_feedback_audit":{name:{"births":int(birth_counts[name]),"feedback_routed_events":int(feedback_events[name]),"nonzero_modulation_events":int(modulation_events[name]),"plasticity_update_events":int(update_events[name]),"applied_l1_delta":float(applied_l1[name]),"unique_feedback_entities":int(len(feedback_entities[name])),"unique_update_entities":int(len(update_entities[name]))} for name in PHENOTYPE_NAMES},
        "nonneutral_feedback_exposure":{"births":int(sum(birth_counts[name] for name in PHENOTYPE_NAMES if name!='neutral')),"feedback_routed_events":int(sum(feedback_events[name] for name in PHENOTYPE_NAMES if name!='neutral')),"nonzero_modulation_events":int(sum(modulation_events[name] for name in PHENOTYPE_NAMES if name!='neutral')),"plasticity_update_events":int(sum(update_events[name] for name in PHENOTYPE_NAMES if name!='neutral')),"unique_feedback_entities":int(len(set().union(*(feedback_entities[name] for name in PHENOTYPE_NAMES if name!='neutral')))),"unique_update_entities":int(len(set().union(*(update_entities[name] for name in PHENOTYPE_NAMES if name!='neutral'))))},
        "neutral_parent_child_phenotypes":neutral_parent_child_phenotypes,
        "phenotype_transitions":phenotype_transitions,
        "nonneutral_parent_inheritance":{"births":int(nonneutral_parent_births),"same_phenotype_births":int(nonneutral_parent_same_phenotype_births),"same_phenotype_fraction":float(nonneutral_parent_same_phenotype_births/nonneutral_parent_births) if nonneutral_parent_births else 0.0},
        "phenotype_action_resolution_audit":{name:{
            "action_counts":dict(action_exposure[name]["action_counts"]),
            "reproduce_attempts":int(action_exposure[name]["reproduce_attempts"]),
            "reproduce_successes":int(action_exposure[name]["reproduce_successes"]),
            "reproduce_attempts_opportunity_open":int(action_exposure[name]["reproduce_attempts_opportunity_open"]),
            "reproduce_attempts_opportunity_closed":int(action_exposure[name]["reproduce_attempts_opportunity_closed"]),
            "reproduce_policy_eligible_decisions":int(action_exposure[name]["reproduce_policy_eligible_decisions"]),
            "unique_reproduce_policy_eligible_entities":int(len(action_exposure[name]["reproduce_policy_eligible_entities"])),
            "unique_reproduce_attempt_entities":int(len(action_exposure[name]["reproduce_attempt_entities"])),
            "unique_reproduce_success_entities":int(len(action_exposure[name]["reproduce_success_entities"])),
            "harvest_attempts":int(action_exposure[name]["harvest_attempts"]),
            "harvest_successes":int(action_exposure[name]["harvest_successes"]),
            "reproduce_pre_energy":{
                "count":int(len(action_exposure[name]["reproduce_pre_energy"])),
                "min":float(min(action_exposure[name]["reproduce_pre_energy"])) if action_exposure[name]["reproduce_pre_energy"] else None,
                "mean":float(np.mean(action_exposure[name]["reproduce_pre_energy"])) if action_exposure[name]["reproduce_pre_energy"] else None,
                "max":float(max(action_exposure[name]["reproduce_pre_energy"])) if action_exposure[name]["reproduce_pre_energy"] else None,
                "below_reproduction_threshold":int(sum(float(v)<float(ecology.reproduction_threshold) for v in action_exposure[name]["reproduce_pre_energy"])),
            },
        } for name in PHENOTYPE_NAMES},
        "value_structure_mutation_births":int(value_mutation_births),"topology_accounting":accounting,
        "forbidden_mutation_fields_zero":bool(all(int(accounting[name])==0 for name in forbidden)),
        "final_action_learned_bias_abs_max":max_abs_learned,
        "final_action_bias_by_phenotype":_mean_action_bias_by_phenotype(storage,alive,ecology),
        "write_cut_retained_learning_zero":bool((not write_cut) or max_abs_learned<=1.0e-12),
        "fact_cut_modulation_curve_zero":bool((not fact_cut) or fact_cut_curves_zero),
        "shared_runtime_changed":False,
    }


def _run_arm(*, seed: int, arm: str) -> dict[str,Any]:
    p=DevelopmentParameters(seeds=(int(seed),)); p.validate()
    return _run_arm_with_parameters(seed=int(seed),arm=str(arm),p=p,expected_horizon_ticks=300)


def _run_long_arm(*, seed: int, arm: str) -> dict[str,Any]:
    p=_long_horizon_parameters(seeds=(int(seed),))
    return _run_arm_with_parameters(seed=int(seed),arm=str(arm),p=p,expected_horizon_ticks=LONG_HORIZON_TICKS)


def _worker(job:tuple[int,str])->tuple[int,str,dict[str,Any]]:
    seed,arm=job; return int(seed),str(arm),_run_arm(seed=int(seed),arm=str(arm))


def run_development(*, output_root:str|Path, max_workers:int, overwrite:bool=False)->dict[str,Any]:
    p=DevelopmentParameters(); p.validate(); root=Path(output_root); arms_dir=root/'arms'; arms_dir.mkdir(parents=True,exist_ok=True)
    jobs=[]; completed=[]
    for seed in p.seeds:
        for arm in ARMS:
            path=arms_dir/f'seed_{seed}__{arm}.json'
            if path.is_file() and not overwrite:
                try:
                    d=json.loads(path.read_text(encoding='utf-8'))
                    if d.get('schema')==ARM_SCHEMA and int(d.get('seed',-1))==seed and d.get('arm')==arm:
                        completed.append(path.name); continue
                except Exception: pass
            jobs.append((seed,arm))
    if jobs:
        workers=max(1,min(int(max_workers),len(jobs)))
        with ProcessPoolExecutor(max_workers=workers,mp_context=mp.get_context('spawn')) as pool:
            futs={pool.submit(_worker,j):j for j in jobs}
            for fut in as_completed(futs):
                seed,arm,payload=fut.result(); path=arms_dir/f'seed_{seed}__{arm}.json'; tmp=path.with_suffix('.json.tmp'); tmp.write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8'); tmp.replace(path); completed.append(path.name)
                print(json.dumps({"seed":seed,"arm":arm,"completed":len(completed),"total":len(p.seeds)*len(ARMS)},ensure_ascii=False),flush=True)
    return assemble_development(arm_dir=arms_dir,output=root/'sg35_development_report.json')


def assemble_development(*, arm_dir:str|Path, output:str|Path)->dict[str,Any]:
    p=DevelopmentParameters(); root=Path(arm_dir); sources=[]
    for seed in p.seeds:
        arms={}
        for arm in ARMS:
            d=json.loads((root/f'seed_{seed}__{arm}.json').read_text(encoding='utf-8'))
            if d.get('schema')!=ARM_SCHEMA or int(d.get('seed',-1))!=seed or d.get('arm')!=arm: raise ValueError('SG-35 arm identity mismatch')
            arms[arm]=d
        sources.append({"seed":int(seed),"arms":arms})
    report={
        "schema":DEVELOPMENT_SCHEMA,"formal":False,"parameters":asdict(p),"sources":sources,
        "claim_boundary":"development only; neutral founder + ordinary generic value-structure birth mutation + existing lifetime learning + ordinary lifecycle selection; no phenotype is designated correct",
    }
    Path(output).parent.mkdir(parents=True,exist_ok=True); Path(output).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8'); return report


def _long_worker(job:tuple[int,str])->tuple[int,str,dict[str,Any]]:
    seed,arm=job; return int(seed),str(arm),_run_long_arm(seed=int(seed),arm=str(arm))


def run_long_development(*, output_root:str|Path, max_workers:int, overwrite:bool=False)->dict[str,Any]:
    p=_long_horizon_parameters(); root=Path(output_root); arms_dir=root/'arms'; arms_dir.mkdir(parents=True,exist_ok=True)
    jobs=[]; completed=[]
    for seed in p.seeds:
        for arm in ARMS:
            path=arms_dir/f'seed_{seed}__{arm}.json'
            if path.is_file() and not overwrite:
                try:
                    d=json.loads(path.read_text(encoding='utf-8'))
                    if d.get('schema')==ARM_SCHEMA and int(d.get('seed',-1))==seed and d.get('arm')==arm and int(d.get('parameters',{}).get('horizon_ticks',-1))==LONG_HORIZON_TICKS:
                        completed.append(path.name); continue
                except Exception: pass
            jobs.append((seed,arm))
    if jobs:
        workers=max(1,min(int(max_workers),len(jobs)))
        if workers==1:
            iterator=(_long_worker(j) for j in jobs)
            for seed,arm,payload in iterator:
                path=arms_dir/f'seed_{seed}__{arm}.json'; tmp=path.with_suffix('.json.tmp'); tmp.write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8'); tmp.replace(path); completed.append(path.name)
                print(json.dumps({'seed':seed,'arm':arm,'completed':len(completed),'total':len(p.seeds)*len(ARMS)},ensure_ascii=False),flush=True)
        else:
            with ProcessPoolExecutor(max_workers=workers,mp_context=mp.get_context('spawn')) as pool:
                futs={pool.submit(_long_worker,j):j for j in jobs}
                for fut in as_completed(futs):
                    seed,arm,payload=fut.result(); path=arms_dir/f'seed_{seed}__{arm}.json'; tmp=path.with_suffix('.json.tmp'); tmp.write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8'); tmp.replace(path); completed.append(path.name)
                    print(json.dumps({'seed':seed,'arm':arm,'completed':len(completed),'total':len(p.seeds)*len(ARMS)},ensure_ascii=False),flush=True)
    return assemble_long_development(arm_dir=arms_dir,output=root/'sg35_long_development_report.json')


def assemble_long_development(*, arm_dir:str|Path, output:str|Path)->dict[str,Any]:
    p=_long_horizon_parameters(); root=Path(arm_dir); sources=[]
    for seed in p.seeds:
        arms={}
        for arm in ARMS:
            d=json.loads((root/f'seed_{seed}__{arm}.json').read_text(encoding='utf-8'))
            if d.get('schema')!=ARM_SCHEMA or int(d.get('seed',-1))!=seed or d.get('arm')!=arm or int(d.get('parameters',{}).get('horizon_ticks',-1))!=LONG_HORIZON_TICKS:
                raise ValueError('SG-35 long-horizon arm identity mismatch')
            arms[arm]=d
        sources.append({'seed':int(seed),'arms':arms})
    report={'schema':LONG_HORIZON_DEVELOPMENT_SCHEMA,'formal':False,'parameters':asdict(p),'sources':sources,'claim_boundary':'long-horizon development only; same neutral founder / mutation / world / learning owners as frozen 300-tick SG-35, horizon increased only to improve ordinary mutant lifetime feedback exposure; no phenotype is designated correct'}
    Path(output).parent.mkdir(parents=True,exist_ok=True); Path(output).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8'); return report


def main()->None:
    ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest='cmd',required=True)
    run=sub.add_parser('run-development'); run.add_argument('--output-root',required=True); run.add_argument('--max-workers',type=int,required=True); run.add_argument('--overwrite',action='store_true')
    ass=sub.add_parser('assemble-development'); ass.add_argument('--arm-dir',required=True); ass.add_argument('--output',required=True)
    lrun=sub.add_parser('run-long-development'); lrun.add_argument('--output-root',required=True); lrun.add_argument('--max-workers',type=int,required=True); lrun.add_argument('--overwrite',action='store_true')
    lass=sub.add_parser('assemble-long-development'); lass.add_argument('--arm-dir',required=True); lass.add_argument('--output',required=True)
    args=ap.parse_args()
    if args.cmd=='run-development': print(json.dumps(run_development(output_root=args.output_root,max_workers=args.max_workers,overwrite=args.overwrite),ensure_ascii=False,indent=2))
    elif args.cmd=='assemble-development': print(json.dumps(assemble_development(arm_dir=args.arm_dir,output=args.output),ensure_ascii=False,indent=2))
    elif args.cmd=='run-long-development': print(json.dumps(run_long_development(output_root=args.output_root,max_workers=args.max_workers,overwrite=args.overwrite),ensure_ascii=False,indent=2))
    else: print(json.dumps(assemble_long_development(arm_dir=args.arm_dir,output=args.output),ensure_ascii=False,indent=2))

if __name__=='__main__': main()
