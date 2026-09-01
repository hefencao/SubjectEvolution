"""F1 development: catalytic incubation of endogenous feedback-learning structure.

This study is the first implementation step of the integrated attribution route:

    catalytic selection -> heritable feedback network -> lifetime feedback learning
    -> later endogenous credit/attribution

It deliberately stops before ThoughtEvent attribution.  The purpose is to ask
whether a value-free, selector-free feedback/plasticity substrate can obtain
enough ordinary ecological experience and selection exposure to matter while
all eight ordinary Actions remain available.

The world never emits scalar reward or good/bad labels.  It exposes only normal
physical consequences: object material transfer, contained-custody maintenance,
requester contested-access integrity loss, metabolism, birth and death.

A role-neutral eight-node/eight-edge scaffold is reused only as study standing
variation.  Before ecological selection, each founder lineage undergoes three
outcome-free mutation-only inheritance steps in a temporary SubjectVMRuntime.
The resulting recurrent dynamics, feedback ports and local plasticity participation
are copied into founders.  During the ecological panel the existing SG-06A
identity-derived topology owner plus feedback/plasticity owners remain active at
low mutation incidence, so selection has an ongoing supply of generic network
dynamics, feedback-routing and local-plasticity structural variation. Lifetime learned
node/edge deltas are phenotype state and reset at birth; only the learning
structure is heritable. The plasticity-write-cut arm keeps the same learning
substrate, mutation owner and physical update cost, but the study intervention
clears acquired deltas after every ordinary world step before they can affect a
later Action. Therefore the pair tests lifetime write utility without freezing
the evolutionary search space or inheriting acquired content.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass, replace
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..cfg import DifferentiationConfig, KnowledgeConfig, load_config, validate_config
from ..policy import Action
from ..runtime.sim import Simulation
from ..subject_vm import (
    SUBJECT_VM_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_DUAL_SCHEMA,
    SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA,
    SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_EVOLUTION_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_PHYSICAL_COST_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_POLICY_DECISION_SCHEMA,
    SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SCHEMA,
    SUBJECT_VM_NODE_LOCAL_MUTATION_LINKAGE_SCHEMA,
    SUBJECT_VM_INTERACTION_EVENT_ROUTING_PERMUTATION_INVARIANT_SUM_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_STAGE3B_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SubjectVMEligibilityConfig,
    SubjectVMFeedbackPlasticityConfig,
    SubjectVMFeedbackPlasticityEvolutionConfig,
    SubjectVMFeedbackPlasticityPhysicalCostConfig,
    SubjectVMInteractionEventReceptionConfig,
    SubjectVMNodeLocalMutationLinkageConfig,
    SubjectVMRuntime,
    SubjectVMTraceConfig,
    execute_activation,
    read_latest_objective_feedback,
    unified_subject_vm_capability_config,
    validate_subject_vm_config,
)
from ..subject_vm.config import (
    SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
    SUBJECT_VM_FEEDBACK_EVENT_WIDTH,
    SUBJECT_VM_INTERACTION_EVENT_CARRIER_WIDTH,
    SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SIGNED_CARRIER_SCHEMA,
)
from ..subject_vm.storage import LOCAL_ELIGIBILITY_FLAG
from ..subjects.object_custody_action import SUBJECT_OBJECT_CUSTODY_ACTION_SCHEMA
from ..env.object_custody import (
    ObjectCustodyMode, ObjectCustodyTransition, ObjectCustodyTransitionFailure,
)
from .subject_vm_feedback_mixing_standing_variation import (
    Parameters as MixingParameters,
    _subject_vm_config as _mixing_subject_vm_config,
    prime_role_free_mixing_standing_variation,
)
from .subject_vm_topology_evolution_sg06a_source_health import SAFE_ENERGY_PER_COST_UNIT
from .subject_vm_short_paired_study import _write_json

STAGE = "FB-F1"
DEVELOPMENT_SCHEMA = "se-catalytic-feedback-network-incubation-f1-development-v14"
STANDING_VARIATION_SCHEMA = "selector-free-feedback-learning-standing-variation-v1"
ARMS = ("intact-lifetime-plasticity", "plasticity-write-cut")
DEVELOPMENT_SEEDS = (5201, 5202, 5203, 5204)
BASE_CONFIG = "configs/mvp_short_object_custody_contested_access_v1.json"


@dataclass(frozen=True)
class Parameters:
    founders: int = 64
    max_entities: int = 192
    cycles: int = 64
    objects_per_cycle: int = 16
    material_per_channel_per_object: float = 0.025
    experience_density_multiplier: int = 1
    response_ticks: int = 1
    contest_ticks: int = 1
    access_ticks: int = 1
    contest_regime_block_cycles: int = 8
    high_contest_probability: float = 0.90
    low_contest_probability: float = 0.10
    initial_energy: float = 2.5
    max_energy: float = 5.0
    base_maintenance_cost: float = 0.012
    exposed_access_base_probability: float = 0.95
    contained_access_base_probability: float = 0.12
    transition_energy_cost: float = 0.005
    contained_maintenance_energy_cost: float = 0.02
    contested_failure_integrity_cost: float = 0.03
    standing_variation_generations: int = 3
    reception_capacity_per_subject: int = 4
    reception_retention_ticks: int = 2
    feedback_max_paths: int = 4
    # Fast, outcome-free bootstrap used only to create broad initial standing variation.
    standing_feedback_mutation_probability: float = 0.75
    standing_feedback_field_mutation_probability: float = 0.65
    standing_plasticity_mutation_probability: float = 0.75
    # The feedback network itself must also vary.  Reuse the already-qualified
    # SG-06A role-neutral topology owner, but keep node/edge expression and
    # Action-output identity fixed so all eight ordinary Actions stay represented.
    standing_topology_mutation_probability: float = 0.75
    standing_topology_field_mutation_probability: float = 0.65
    # Ordinary ecological inheritance must preserve selected structures while
    # still supplying new variants.  Use the project's generic per-birth
    # inherited-policy mutation incidence (1%) rather than the bootstrap rate.
    ecological_feedback_mutation_probability: float = 0.01
    ecological_feedback_field_mutation_probability: float = 0.65
    ecological_plasticity_mutation_probability: float = 0.01
    ecological_topology_mutation_probability: float = 0.01
    ecological_topology_field_mutation_probability: float = 0.65
    node_eligibility_probability: float = 0.50
    edge_eligibility_probability: float = 0.50
    eligibility_disable_probability: float = 0.05
    gate_mutation_std: float = 0.25
    gate_min: float = -1.5
    gate_max: float = 1.5
    topology_bandwidth_mutation_std: float = 0.25
    topology_bandwidth_min: float = 0.25
    topology_bandwidth_max: float = 2.0
    topology_max_activation_phase: int = 3
    eligibility_decay: float = 0.75
    eligibility_clip: float = 4.0
    eligibility_max_age_ticks: int = 4
    modulation_clip: float = 4.0
    plasticity_step_scale: float = 0.10
    node_bias_delta_clip: float = 0.20
    edge_gate_delta_clip: float = 0.20
    node_bias_bound: float = 4.0
    edge_gate_bound: float = 4.0
    max_l1_delta_per_tick: float = 0.50
    plasticity_update_base_cost_units: int = 1
    plasticity_per_target_cost_units: int = 1
    energy_per_cost_unit: float = SAFE_ENERGY_PER_COST_UNIT
    diagnostic_interval_cycles: int = 8

    def validate(self) -> None:
        if self.founders not in (64, 128, 256, 512):
            raise ValueError("F1 development supports only 64-, 128-, 256- or 512-founder scale panels")
        if self.max_entities != self.founders * 3:
            raise ValueError("F1 max_entities must remain three times founder scale")
        if self.experience_density_multiplier not in (1, 2):
            raise ValueError("F1 experience_density_multiplier must be 1 or 2")
        expected_objects = (self.founders // 4) * self.experience_density_multiplier
        if self.objects_per_cycle != expected_objects:
            raise ValueError("F1 object opportunities do not match experience density")
        expected_material_per_object = 0.025 / self.experience_density_multiplier
        if not np.isclose(
            self.material_per_channel_per_object, expected_material_per_object,
            rtol=0.0, atol=1e-12,
        ):
            raise ValueError("F1 experience density must preserve total material flux")
        if self.cycles < 8:
            raise ValueError("F1 development requires at least eight cycles")
        if (self.response_ticks, self.contest_ticks, self.access_ticks) != (1, 1, 1):
            raise ValueError("F1 development three-phase cycle changed")
        if self.contest_regime_block_cycles < 2:
            raise ValueError("F1 contest regime must persist for multiple cycles")
        if not 0.0 < self.low_contest_probability < self.high_contest_probability < 1.0:
            raise ValueError("F1 contest probabilities must satisfy 0 < low < high < 1")
        if self.standing_variation_generations != 3:
            raise ValueError("F1 must reuse the three-generation neutral variation precedent")
        if self.reception_capacity_per_subject != 4 or self.reception_retention_ticks != 2:
            raise ValueError("F1 A9/A6 reception lifecycle changed")
        if self.feedback_max_paths != 4:
            raise ValueError("F1 feedback path bound changed")
        if (self.standing_topology_mutation_probability, self.standing_topology_field_mutation_probability) != (0.75, 0.65):
            raise ValueError("F1 standing topology mutation contract changed")
        if (self.ecological_topology_mutation_probability, self.ecological_topology_field_mutation_probability) != (0.01, 0.65):
            raise ValueError("F1 ecological topology mutation contract changed")
        if (self.topology_bandwidth_mutation_std, self.topology_bandwidth_min, self.topology_bandwidth_max) != (0.25, 0.25, 2.0):
            raise ValueError("F1 topology bandwidth mutation contract changed")
        if self.topology_max_activation_phase != 3:
            raise ValueError("F1 topology activation-phase bound changed")
        if self.diagnostic_interval_cycles < 1:
            raise ValueError("F1 diagnostic_interval_cycles must be positive")

    @property
    def material_budget_per_cycle(self) -> float:
        # Match CAT-R0's already-qualified material flux *per world tick*.
        # F1 adds a third ordinary phase (post-contest access); keeping only one
        # refill per cycle would silently dilute objective resource input to one
        # third of CAT-R0 while metabolism/maintenance still accrue every tick.
        return (
            (self.response_ticks + self.contest_ticks + self.access_ticks)
            * self.objects_per_cycle
            * 4
            * self.material_per_channel_per_object
        )

    @property
    def material_budget_per_world_tick(self) -> float:
        return self.objects_per_cycle * 4 * self.material_per_channel_per_object


# REST/SIGNAL remain ordinary Action identifiers.  Only the existing physical
# custody adapter assigns them containment/exposure transitions.  The study does
# not treat either transition as positive or negative inside the subject.
def _action_map() -> tuple[int, ...]:
    values = [int(ObjectCustodyTransition.NONE)] * len(Action)
    values[int(Action.REST)] = int(ObjectCustodyTransition.ATTACHED_CONTAINED)
    values[int(Action.SIGNAL)] = int(ObjectCustodyTransition.ATTACHED_EXPOSED)
    return tuple(values)


def _plasticity_config(
    p: Parameters, *, enabled: bool, evolution_mutation_probability: float
) -> SubjectVMFeedbackPlasticityConfig:
    if not enabled:
        return SubjectVMFeedbackPlasticityConfig()
    return SubjectVMFeedbackPlasticityConfig(
        schema=SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
        enabled=True,
        modulation_clip=p.modulation_clip,
        step_scale=p.plasticity_step_scale,
        node_bias_delta_clip=p.node_bias_delta_clip,
        edge_forward_gate_delta_clip=p.edge_gate_delta_clip,
        node_bias_bound=p.node_bias_bound,
        edge_forward_gate_bound=p.edge_gate_bound,
        max_l1_delta_per_tick=p.max_l1_delta_per_tick,
        eligibility_source_schema=(
            SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_POLICY_DECISION_SCHEMA
        ),
        evolution=(
            SubjectVMFeedbackPlasticityEvolutionConfig(
                schema=SUBJECT_VM_FEEDBACK_PLASTICITY_EVOLUTION_SCHEMA,
                enabled=True,
                mutation_probability=float(evolution_mutation_probability),
                node_eligibility_probability=p.node_eligibility_probability,
                edge_eligibility_probability=p.edge_eligibility_probability,
                disable_probability=p.eligibility_disable_probability,
                gate_mutation_std=p.gate_mutation_std,
                gate_min=p.gate_min,
                gate_max=p.gate_max,
            )
            if evolution_mutation_probability > 0.0
            else SubjectVMFeedbackPlasticityEvolutionConfig()
        ),
        physical_cost=SubjectVMFeedbackPlasticityPhysicalCostConfig(
            schema=SUBJECT_VM_FEEDBACK_PLASTICITY_PHYSICAL_COST_SCHEMA,
            enabled=True,
            update_base_cost_units=p.plasticity_update_base_cost_units,
            per_updated_target_cost_units=p.plasticity_per_target_cost_units,
            energy_per_cost_unit=p.energy_per_cost_unit,
        ),
    )


def _subject_vm_config(
    p: Parameters, *, plasticity_enabled: bool, mutation_profile: str
):
    """Compose production unified cognition capability with F1 ecology owners.

    The unified SubjectVM profile owns cognition ABI/ThoughtEvent/recall and
    graph-owned modulation.  F1 owns ecology reception, temporal eligibility,
    physical learning scale and standing/ecological mutation incidence.  NGLK
    is a generic default-off capability that this F1 production profile
    explicitly opts into; it changes host covariance only.
    """
    if mutation_profile == "standing":
        feedback_probability = p.standing_feedback_mutation_probability
        field_probability = p.standing_feedback_field_mutation_probability
        plasticity_probability = p.standing_plasticity_mutation_probability
        topology_probability = p.standing_topology_mutation_probability
        topology_field_probability = p.standing_topology_field_mutation_probability
    elif mutation_profile == "ecological":
        feedback_probability = p.ecological_feedback_mutation_probability
        field_probability = p.ecological_feedback_field_mutation_probability
        plasticity_probability = p.ecological_plasticity_mutation_probability
        topology_probability = p.ecological_topology_mutation_probability
        topology_field_probability = p.ecological_topology_field_mutation_probability
    elif mutation_profile == "none":
        feedback_probability = 0.0
        field_probability = 0.0
        plasticity_probability = 0.0
        topology_probability = 0.0
        topology_field_probability = 0.0
    else:
        raise ValueError(f"unsupported learning-structure mutation profile: {mutation_profile!r}")

    modern = unified_subject_vm_capability_config()
    mix = MixingParameters()
    ecology_base = _mixing_subject_vm_config(
        mix, feedback_mutate=feedback_probability > 0.0
    )
    feedback_evolution = replace(
        ecology_base.feedback_ingress.evolution,
        enabled=True,
        mutation_probability=float(feedback_probability),
        port_mutation_probability=(
            float(field_probability) if feedback_probability > 0.0 else 0.0
        ),
        gate_mutation_probability=(
            float(field_probability) if feedback_probability > 0.0 else 0.0
        ),
        gate_mutation_std=p.gate_mutation_std,
        gate_min=p.gate_min,
        gate_max=p.gate_max,
    )
    topology_evolution = replace(
        ecology_base.topology_evolution,
        enabled=True,
        mutation_probability=float(topology_probability),
        # Preserve the registered eight-node/eight-edge carrier geometry and
        # one output coordinate per Action. Evolution changes node-local
        # dynamics/ingress/cognition projection, not Action identity.
        node_expression_probability=0.0,
        node_operator_probability=(
            float(topology_field_probability) if topology_probability > 0.0 else 0.0
        ),
        node_phase_probability=(
            float(topology_field_probability) if topology_probability > 0.0 else 0.0
        ),
        node_input_probability=(
            float(topology_field_probability) if topology_probability > 0.0 else 0.0
        ),
        node_trace_probability=(
            float(topology_field_probability) if topology_probability > 0.0 else 0.0
        ),
        node_output_probability=0.0,
        node_modulation_probability=(
            float(topology_field_probability) if topology_probability > 0.0 else 0.0
        ),
        edge_expression_probability=0.0,
        edge_routing_probability=(
            float(topology_field_probability) if topology_probability > 0.0 else 0.0
        ),
        edge_parameter_probability=(
            float(topology_field_probability) if topology_probability > 0.0 else 0.0
        ),
        gate_mutation_std=p.gate_mutation_std,
        gate_min=p.gate_min,
        gate_max=p.gate_max,
        bandwidth_mutation_std=p.topology_bandwidth_mutation_std,
        bandwidth_min=p.topology_bandwidth_min,
        bandwidth_max=p.topology_bandwidth_max,
        max_activation_phase=p.topology_max_activation_phase,
        max_expressed_nodes=8,
        max_expressed_edges=8,
    )
    eligibility = SubjectVMEligibilityConfig(
        schema=SUBJECT_VM_ELIGIBILITY_SCHEMA,
        decay=p.eligibility_decay,
        clip=p.eligibility_clip,
        max_age_ticks=p.eligibility_max_age_ticks,
        temporal_basis_schema=SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_DUAL_SCHEMA,
        temporal_mix_clip=p.gate_max,
        policy_decision_schema=SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA,
    )
    feedback_ingress = replace(
        modern.feedback_ingress,
        max_ingress_paths=p.feedback_max_paths,
        interaction_event_slots=p.reception_capacity_per_subject,
        interaction_event_routing_schema=(
            SUBJECT_VM_INTERACTION_EVENT_ROUTING_PERMUTATION_INVARIANT_SUM_SCHEMA
        ),
        evolution=feedback_evolution,
        physical_cost=ecology_base.feedback_ingress.physical_cost,
    )
    f1_plasticity = _plasticity_config(
        p,
        enabled=plasticity_enabled,
        evolution_mutation_probability=plasticity_probability,
    )
    feedback_plasticity = replace(
        f1_plasticity,
        modulation_readout_schema=modern.feedback_plasticity.modulation_readout_schema,
        emission_carrier_consumption_enabled=(
            modern.feedback_plasticity.emission_carrier_consumption_enabled
        ),
        emission_credit_binding_enabled=(
            modern.feedback_plasticity.emission_credit_binding_enabled
        ),
    )
    cfg = replace(
        modern,
        topology_evolution=topology_evolution,
        node_local_mutation_linkage=SubjectVMNodeLocalMutationLinkageConfig(
            schema=SUBJECT_VM_NODE_LOCAL_MUTATION_LINKAGE_SCHEMA,
            enabled=True,
        ),
        eligibility=eligibility,
        feedback_ingress=feedback_ingress,
        feedback_plasticity=feedback_plasticity,
        interaction_event_reception=SubjectVMInteractionEventReceptionConfig(
            schema=SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SCHEMA,
            enabled=True,
            capacity_per_subject=p.reception_capacity_per_subject,
            retention_ticks=p.reception_retention_ticks,
            carrier_schema=SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SIGNED_CARRIER_SCHEMA,
        ),
    )
    validate_subject_vm_config(cfg)
    return cfg


def _formal_cfg(*, seed: int, p: Parameters):
    base = load_config(BASE_CONFIG)
    effects = [list(row) for row in base.environment.resource_effect_matrix]
    effects[0][0] = 1.0
    effects[3][4] = 1.0
    proto = base.environment.environment_objects[0]
    objects = tuple(
        replace(
            proto,
            object_id=1001 + index,
            position=_object_position(index, p.objects_per_cycle),
            material_state=(0.0, 0.0, 0.0, 0.0),
            mass=1.0,
            temperature=0.0,
            integrity=1.0,
            mobility=0.5,
        )
        for index in range(p.objects_per_cycle)
    )
    cfg = replace(
        base,
        run=replace(base.run, seed=int(seed), ticks=p.cycles * 3 + 8),
        world=replace(base.world, initial_entities=p.founders, max_entities=p.max_entities),
        environment=replace(
            base.environment,
            environment_objects=objects,
            environment_object_observation_capacity=1,
            environment_object_exposed_access_base_probability=p.exposed_access_base_probability,
            environment_object_contained_access_base_probability=p.contained_access_base_probability,
            environment_object_custody_transition_energy_cost=p.transition_energy_cost,
            environment_object_contained_maintenance_energy_cost=p.contained_maintenance_energy_cost,
            environment_object_contested_failure_integrity_cost=p.contested_failure_integrity_cost,
            resource_effect_matrix=tuple(tuple(float(v) for v in row) for row in effects),
        ),
        entities=replace(
            base.entities,
            maintenance_cost=p.base_maintenance_cost,
            initial_energy=p.initial_energy,
            max_energy=p.max_energy,
            reproduction_threshold=1.8,
            reproduction_cost=0.1,
            reproduction_schema="fixed-conservative-offspring-investment-v3",
            reproduction_parent_reserve=0.8,
            reproduction_investment_levels=(0.9,),
        ),
        # K3 and the old outcome-preference evaluator are absent from route A.
        knowledge=KnowledgeConfig(),
        differentiation=DifferentiationConfig(),
        policy=replace(
            base.policy,
            schema="inherited-linear-policy-v1",
            subject_object_custody_action_schema=SUBJECT_OBJECT_CUSTODY_ACTION_SCHEMA,
            subject_object_custody_action_map=_action_map(),
            mutation_probability=0.0,
            mutation_std=0.0,
        ),
        # Ecological births continue to mutate the generic learning structure.
        # This is the actual evolutionary incubation; only acquired lifetime
        # deltas are non-Lamarckian and reset at birth.
        subject_vm=_subject_vm_config(
            p, plasticity_enabled=True, mutation_profile="ecological"
        ),
    )
    validate_config(cfg)
    return cfg


def _h64(*parts: Any) -> int:
    return int.from_bytes(
        hashlib.blake2b("|".join(map(str, parts)).encode(), digest_size=8).digest(), "big"
    )


def _u01(*parts: Any) -> float:
    return _h64(*parts) / float(2**64)


def _role_ids(sim: Simulation, *, seed: int, cycle: int, count: int) -> tuple[list[int], list[int]]:
    ids = [int(sim.entities.entity_id[row]) for row in np.flatnonzero(sim.entities.alive)]
    take = min(count, len(ids) // 2)
    responders = [
        eid
        for _word, eid in sorted((_h64(STAGE, "responder", seed, cycle, eid), eid) for eid in ids)[:take]
    ]
    available = [eid for eid in ids if eid not in responders]
    requesters = [
        eid
        for _word, eid in sorted((_h64(STAGE, "requester", seed, cycle, eid), eid) for eid in available)[:take]
    ]
    return responders, requesters


def _regime_high(seed: int, cycle: int, p: Parameters) -> bool:
    block = cycle // p.contest_regime_block_cycles
    return _u01(STAGE, "regime", seed, block) < 0.5


def _contest_slot(seed: int, cycle: int, object_index: int, p: Parameters) -> bool:
    probability = p.high_contest_probability if _regime_high(seed, cycle, p) else p.low_contest_probability
    return _u01(STAGE, "contest", seed, cycle, object_index) < probability


def _row_for_id(sim: Simulation, entity_id: int) -> int | None:
    match = np.flatnonzero(sim.entities.alive & (sim.entities.entity_id == np.uint64(entity_id)))
    return int(match[0]) if match.size else None


def _staging_position(total_objects: int) -> tuple[float, float]:
    # Keep every already-clean <=128-object panel bit-for-bit on the historical
    # helper staging point.  The 256-object density-2 lattice includes (4, 4),
    # so using the same point there makes every otherwise-unstaged subject an
    # accidental actor on object 0.  Move only that new geometry's helper point.
    if total_objects in (16, 32, 64, 128):
        return 4.0, 4.0
    if total_objects == 256:
        return 0.0, 0.0
    raise ValueError("unsupported F1 object geometry")


def _stage_far(sim: Simulation) -> None:
    rows = np.flatnonzero(sim.entities.alive)
    x, y = _staging_position(int(sim.environment.object_store.count))
    sim.entities.x[rows] = np.float32(x)
    sim.entities.y[rows] = np.float32(y)


def _object_position(index: int, total_objects: int = 64) -> tuple[float, float]:
    # Preserve the historical <=64-object geometry exactly for comparability.
    if total_objects <= 64:
        if index < 32:
            return 16.0 + 8.0 * (index % 8), 32.0 + 24.0 * (index // 8)
        column = index % 16
        row = index // 16
        return 8.0 + 7.0 * column, 16.0 + 24.0 * row
    # Scale-8 baseline uses 128 simultaneous opportunities. A deterministic
    # 16x8 lattice preserves the historical geometry exactly.
    if total_objects == 128:
        column = index % 16
        row = index // 16
        return 4.0 + 7.5 * column, 11.5 + 15.0 * row
    # The 2x effective-experience development uses 256 opportunities while
    # halving material/object, so total material/world-tick is unchanged.
    # A 16x16 lattice keeps every helper object position distinct.
    if total_objects == 256:
        column = index % 16
        row = index // 16
        return 4.0 + 7.5 * column, 4.0 + 7.5 * row
    raise ValueError("unsupported F1 object geometry")


def _staging_geometry_audit(sim: Simulation) -> dict[str, Any]:
    """Observer-only fail-fast check for helper/object contact collisions."""
    store = sim.environment.object_store
    stage_x, stage_y = _staging_position(int(store.count))
    width = float(sim.cfg.world.width)
    height = float(sim.cfg.world.height)
    radius = float(sim.cfg.environment.environment_subject_object_contact_radius)
    minimum_distance = float("inf")
    nearest_index = -1
    for index in range(int(store.count)):
        object_x, object_y = _object_position(index, int(store.count))
        dx = abs(stage_x - object_x)
        dy = abs(stage_y - object_y)
        if sim.cfg.world.periodic:
            dx = min(dx, width - dx)
            dy = min(dy, height - dy)
        distance = float(np.hypot(dx, dy))
        if distance < minimum_distance:
            minimum_distance = distance
            nearest_index = index
    contact_clear = bool(minimum_distance > radius + 1.0e-7)
    return {
        "schema": "f1-helper-staging-geometry-audit-v1",
        "staging_position": [float(stage_x), float(stage_y)],
        "object_count": int(store.count),
        "nearest_object_index": int(nearest_index),
        "minimum_periodic_object_distance": float(minimum_distance),
        "contact_radius": float(radius),
        "contact_clear": contact_clear,
        "subject_visible": False,
        "policy_consumer": False,
        "subject_graph_consumer": False,
        "random_stream_consumer": False,
        "reward_or_value_semantics": False,
    }


def _backend_for_founders(founders: int) -> str:
    # Small/medium panels are cheaper and more reproducible on CPU.  At 512+
    # founders allow the normal auto backend to use GPU when the host has one
    # and to fall back to CPU otherwise.
    return "cpu" if int(founders) < 500 else "auto"


def _strategy_shortcut_audit(sim: Simulation, rows: np.ndarray) -> dict[str, Any]:
    """Audit the inherited linear-policy slice without reading outcomes.

    F1 is intended to incubate a feedback-using network from broad Action
    exploration.  A random inherited strategy matrix would be a direct static
    shortcut: ecological selection could sweep an always-X/action-frequency
    genotype without using delayed consequence feedback at all.  The audit is
    observer-only and therefore reports only the raw inherited strategy slice.
    """

    rows = np.asarray(rows, dtype=np.int32)
    strategy = sim.entities.genotype[
        rows, sim.policy.STRATEGY_START : sim.policy.STRATEGY_STOP
    ]
    absolute = np.abs(strategy.astype(np.float64, copy=False))
    return {
        "schema": "f1-inherited-linear-policy-shortcut-audit-v1",
        "rows": int(rows.size),
        "strategy_gene_count_per_subject": int(
            sim.policy.STRATEGY_STOP - sim.policy.STRATEGY_START
        ),
        "nonzero_gene_count": int(np.count_nonzero(strategy)),
        "mean_abs_strategy_gene": float(np.mean(absolute)) if absolute.size else 0.0,
        "max_abs_strategy_gene": float(np.max(absolute)) if absolute.size else 0.0,
        "subject_visible": False,
        "policy_consumer": False,
        "subject_graph_consumer": False,
        "reward_or_value_semantics": False,
    }


def _neutralize_inherited_strategy_shortcut(sim: Simulation, rows: np.ndarray) -> dict[str, Any]:
    """Remove the static inherited Action-preference shortcut for F1.

    Only the ParametricPolicy strategy slice is zeroed. Morphology/physiology
    genes, ordinary Action masks and all eight Action identities remain
    untouched. With policy mutation disabled by the F1 config, descendants
    inherit the same zero strategy slice; any systematic Action preference must
    therefore come from SubjectVM potentials rather than a frozen linear-policy
    genotype.
    """

    if float(sim.cfg.policy.mutation_probability) != 0.0:
        raise RuntimeError("F1 strategy-neutral route requires policy mutation_probability=0")
    rows = np.asarray(rows, dtype=np.int32)
    sim.entities.genotype[
        rows, sim.policy.STRATEGY_START : sim.policy.STRATEGY_STOP
    ] = np.float32(0.0)
    audit = _strategy_shortcut_audit(sim, rows)
    if audit["nonzero_gene_count"] != 0:
        raise RuntimeError("F1 inherited policy shortcut neutralization failed")
    return audit


def _new_policy_readout_audit() -> dict[str, Any]:
    return {
        "schema": "f1-response-policy-output-differential-audit-v1",
        "response_rows": 0,
        "diagnostic_rows": 0,
        "nonzero_total_logit_rows": 0,
        "total_logit_span_sum": 0.0,
        "total_logit_span_max": 0.0,
        "top2_logit_margin_sum": 0.0,
        "top2_logit_margin_max": 0.0,
        "genetic_logit_max_abs": 0.0,
        "selected_probability_sum": 0.0,
        "entropy_sum": 0.0,
        "action_words": [],
    }


def _observe_policy_readout(
    audit: dict[str, Any],
    sim: Simulation,
    *,
    pre_entity_ids: np.ndarray,
    responder_ids: list[int],
    cycle: int,
) -> None:
    """Observe actual response-policy output without changing policy state.

    The F1-v4 inherited strategy slice is identically zero, so the ordinary
    total policy logits are a direct readout of SubjectVM action potentials
    (knowledge residual is disabled).  This audit only reads the already-made
    PolicyDecision after the ordinary response step.
    """

    decision = sim.last_policy_decision
    if decision is None:
        return
    action = np.asarray(decision.action)
    audit["response_rows"] = int(audit["response_rows"]) + len(responder_ids)
    id_to_index = {int(eid): index for index, eid in enumerate(pre_entity_ids.tolist())}
    total_logits = None if decision.logits is None else np.asarray(decision.logits, dtype=np.float64)
    genetic_logits = (
        None
        if decision.genetic_logits is None
        else np.asarray(decision.genetic_logits, dtype=np.float64)
    )
    action_mask = None if decision.action_mask is None else np.asarray(decision.action_mask, dtype=bool)
    probability = np.asarray(decision.probability, dtype=np.float64)
    entropy = np.asarray(decision.entropy, dtype=np.float64)
    for stable_id in responder_ids:
        batch_index = id_to_index.get(int(stable_id))
        if batch_index is None or batch_index >= action.shape[0]:
            continue
        chosen = int(action[batch_index])
        audit["action_words"].append(f"{cycle}:{int(stable_id)}:{chosen}")
        if total_logits is None or action_mask is None:
            continue
        allowed = total_logits[batch_index][action_mask[batch_index]]
        if allowed.size == 0:
            continue
        audit["diagnostic_rows"] = int(audit["diagnostic_rows"]) + 1
        span = float(np.max(allowed) - np.min(allowed))
        audit["total_logit_span_sum"] = float(audit["total_logit_span_sum"]) + span
        audit["total_logit_span_max"] = max(float(audit["total_logit_span_max"]), span)
        if np.any(np.abs(allowed) > 1e-12):
            audit["nonzero_total_logit_rows"] = int(audit["nonzero_total_logit_rows"]) + 1
        ordered = np.sort(allowed)
        margin = float(ordered[-1] - ordered[-2]) if ordered.size >= 2 else 0.0
        audit["top2_logit_margin_sum"] = float(audit["top2_logit_margin_sum"]) + margin
        audit["top2_logit_margin_max"] = max(float(audit["top2_logit_margin_max"]), margin)
        audit["selected_probability_sum"] = float(audit["selected_probability_sum"]) + float(
            probability[batch_index]
        )
        audit["entropy_sum"] = float(audit["entropy_sum"]) + float(entropy[batch_index])
        if genetic_logits is not None:
            audit["genetic_logit_max_abs"] = max(
                float(audit["genetic_logit_max_abs"]),
                float(np.max(np.abs(genetic_logits[batch_index]))),
            )


def _finalize_policy_readout_audit(audit: dict[str, Any]) -> dict[str, Any]:
    result = dict(audit)
    words = result.pop("action_words")
    count = int(result["diagnostic_rows"])
    result["mean_total_logit_span"] = (
        float(result["total_logit_span_sum"]) / count if count else None
    )
    result["mean_top2_logit_margin"] = (
        float(result["top2_logit_margin_sum"]) / count if count else None
    )
    result["mean_selected_probability"] = (
        float(result["selected_probability_sum"]) / count if count else None
    )
    result["mean_entropy"] = float(result["entropy_sum"]) / count if count else None
    result["response_action_fingerprint"] = hashlib.sha256("\n".join(words).encode()).hexdigest()
    result["subject_visible"] = False
    result["policy_consumer"] = False
    result["subject_graph_consumer"] = False
    result["random_stream_consumer"] = False
    result["reward_or_value_semantics"] = False
    return result


def _new_phase_physical_delta_audit() -> dict[str, Any]:
    return {
        phase: {
            "world_steps": 0,
            "custody_transition_attempts": 0,
            "custody_transition_successes": 0,
            "custody_contested_transition_losses": 0,
            "interaction_transfer_attempts": 0,
            "interaction_contested_access_losses": 0,
            "custody_loss_actor_was_target_precarrier": 0,
            "custody_loss_actor_was_any_staged_carrier": 0,
            "custody_loss_actor_was_not_staged_carrier": 0,
        }
        for phase in ("response", "contest", "access")
    }


def _physical_audit_snapshot(sim: Simulation) -> dict[str, int]:
    custody = sim.environment.object_custody_system.audit_payload()
    interaction = sim.subject_object_interaction_system.audit_payload()
    return {
        "custody_transition_attempts": int(custody["endogenous_transition_attempts"]),
        "custody_transition_successes": int(custody["endogenous_transition_successes"]),
        "custody_contested_transition_losses": int(custody["endogenous_contested_transition_losses"]),
        "interaction_transfer_attempts": int(interaction["transfer_attempts"]),
        "interaction_contested_access_losses": int(
            interaction["rejected_by_reason"]["contested_access_lost"]
        ),
    }


def _record_phase_physical_delta(
    audit: dict[str, Any],
    *,
    phase: str,
    before: dict[str, int],
    after: dict[str, int],
) -> None:
    bucket = audit[phase]
    bucket["world_steps"] = int(bucket["world_steps"]) + 1
    for key in before:
        delta = int(after[key]) - int(before[key])
        if delta < 0:
            raise RuntimeError(f"F1 phase physical audit counter regressed: {phase}:{key}")
        bucket[key] = int(bucket[key]) + delta




def _new_response_cause_persistence_audit() -> dict[str, Any]:
    return {
        "schema": "observer-response-cause-persistence-v1",
        "contest_interaction_resolutions": 0,
        "resolutions_with_response_custody_provenance": 0,
        "resolutions_with_nonzero_conditioning_event": 0,
        "exact_response_conditioning_event": 0,
        "different_nonzero_conditioning_event": 0,
        "response_provenance_but_zero_conditioning_event": 0,
        "conditioning_event_without_response_provenance": 0,
        "conditioning_tick_mismatch_for_exact_event": 0,
        "subject_visible": False,
        "policy_consumer": False,
        "subject_graph_consumer": False,
        "random_stream_consumer": False,
        "reward_or_value_semantics": False,
    }


def _response_custody_provenance_by_object(
    sim: Simulation, responder_ids: list[int]
) -> dict[int, dict[str, int]]:
    store = sim.environment.object_store
    result: dict[int, dict[str, int]] = {}
    for index in range(min(store.count, len(responder_ids))):
        result[int(store.object_id[index])] = {
            "response_entity_id": int(responder_ids[index]),
            "carrier_entity_id": int(store.carrier_entity_id[index]),
            "event_id": int(store.custody_source_event_id[index]),
            "event_tick": int(store.custody_source_event_tick[index]),
        }
    return result


def _record_response_cause_persistence(
    audit: dict[str, Any],
    sim: Simulation,
    *,
    response_provenance: dict[int, dict[str, int]],
) -> None:
    intents = sim.last_subject_object_interaction_intents
    resolution = sim.last_subject_object_interaction_resolution
    if intents is None or resolution is None:
        return
    if int(intents.size) != int(resolution.intent_id.size):
        raise RuntimeError("F1 response-cause audit intent/resolution size mismatch")
    for i in range(int(intents.size)):
        oid = int(intents.object_id[i])
        source = response_provenance.get(oid)
        if source is None:
            continue
        response_event = int(source["event_id"])
        response_tick = int(source["event_tick"])
        response_carrier = int(source["carrier_entity_id"])
        # A carrier's own OI1 intent cannot generate a carrier-side contest
        # consequence about itself. Restrict this audit to other-actor intents,
        # which are the only resolutions relevant to delayed A9 carrier feedback.
        if response_carrier != 0 and int(intents.subject_id[i]) == response_carrier:
            continue
        audit["contest_interaction_resolutions"] = int(
            audit["contest_interaction_resolutions"]
        ) + 1
        conditioning_event = int(resolution.conditioning_custody_event_id[i])
        conditioning_tick = int(resolution.conditioning_custody_event_tick[i])
        conditioning_carrier = int(resolution.conditioning_carrier_entity_id[i])
        has_response_cause = (
            response_event != 0
            and response_carrier == int(source["response_entity_id"])
        )
        if has_response_cause:
            audit["resolutions_with_response_custody_provenance"] = int(
                audit["resolutions_with_response_custody_provenance"]
            ) + 1
        if conditioning_event != 0:
            audit["resolutions_with_nonzero_conditioning_event"] = int(
                audit["resolutions_with_nonzero_conditioning_event"]
            ) + 1
        if has_response_cause and conditioning_event == response_event:
            audit["exact_response_conditioning_event"] = int(
                audit["exact_response_conditioning_event"]
            ) + 1
            if conditioning_tick != response_tick:
                audit["conditioning_tick_mismatch_for_exact_event"] = int(
                    audit["conditioning_tick_mismatch_for_exact_event"]
                ) + 1
            if conditioning_carrier != response_carrier:
                raise RuntimeError(
                    "F1 response-cause audit found exact event with mismatched carrier"
                )
        elif has_response_cause and conditioning_event != 0:
            audit["different_nonzero_conditioning_event"] = int(
                audit["different_nonzero_conditioning_event"]
            ) + 1
        elif has_response_cause:
            audit["response_provenance_but_zero_conditioning_event"] = int(
                audit["response_provenance_but_zero_conditioning_event"]
            ) + 1
        elif conditioning_event != 0:
            audit["conditioning_event_without_response_provenance"] = int(
                audit["conditioning_event_without_response_provenance"]
            ) + 1


def _finalize_response_cause_persistence_audit(audit: dict[str, Any]) -> dict[str, Any]:
    result = dict(audit)
    supported = int(result["resolutions_with_response_custody_provenance"])
    exact = int(result["exact_response_conditioning_event"])
    result["exact_response_conditioning_fraction"] = (
        float(exact / supported) if supported else None
    )
    result["interpretation_boundary"] = (
        "Observer-only ENV-E3 provenance comparison. Conditioning event identity is "
        "not provided to SubjectVM/policy/plasticity and is used only to determine "
        "whether the contest consequence is physically conditioned by the response-phase custody event."
    )
    return result


def _new_temporal_eligibility_mixing_audit() -> dict[str, Any]:
    return {
        "schema": "observer-temporal-eligibility-mixing-v4",
        "eligibility_source_schema": SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_POLICY_DECISION_SCHEMA,
        "paired_responder_phase_observations": 0,
        "response_mark_carriers": 0,
        "contest_mark_carriers": 0,
        "response_contest_mixed_carriers": 0,
        "response_contest_opposite_sign_carriers": 0,
        "response_mark_abs_sum": 0.0,
        "contest_mark_abs_sum": 0.0,
        "mixed_response_mark_abs_sum": 0.0,
        "mixed_contest_mark_abs_sum": 0.0,
        "counterfactual_access_response_mark_abs_sum": 0.0,
        "counterfactual_access_contest_mark_abs_sum": 0.0,
        "response_phase_clip_boundary_carriers": 0,
        "contest_phase_clip_boundary_carriers": 0,
        # Access-tick raw plasticity decomposition for rows that actually receive
        # delayed low-semantic interaction feedback.  These counters are purely
        # observer-side and never modify eligibility, modulation or learned deltas.
        "access_interaction_reception_rows": 0,
        "access_feedback_routed_reception_rows": 0,
        "access_nonzero_modulation_reception_rows": 0,
        "raw_response_update_abs_sum": 0.0,
        "raw_contest_update_abs_sum": 0.0,
        "raw_older_update_abs_sum": 0.0,
        "raw_actual_update_abs_sum": 0.0,
        "raw_output_response_update_abs_sum": 0.0,
        "raw_output_contest_update_abs_sum": 0.0,
        "raw_output_older_update_abs_sum": 0.0,
        "raw_output_actual_update_abs_sum": 0.0,
        "response_active_targets": 0,
        "response_contest_coactive_targets": 0,
        "response_actual_sign_disagreement_targets": 0,
        "response_contest_opposite_sign_targets": 0,
        "per_target_clip_candidate_targets": 0,
        "global_l1_envelope_candidate_rows": 0,
        "subject_visible": False,
        "policy_consumer": False,
        "subject_graph_consumer": False,
        "random_stream_consumer": False,
        "reward_or_value_semantics": False,
        "changes_eligibility_state": False,
    }


def _eligibility_snapshot_by_entity(
    sim: Simulation, entity_ids: list[int]
) -> dict[int, dict[str, Any]]:
    storage = sim.subject_vm.storage
    if storage is None or not storage.cfg.eligibility_enabled:
        return {}
    result: dict[int, dict[str, Any]] = {}
    decision_source = (
        storage.cfg.feedback_plasticity.enabled
        and storage.cfg.feedback_plasticity.eligibility_source_schema
        == SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_POLICY_DECISION_SCHEMA
    )
    for entity_id in entity_ids:
        row = _row_for_id(sim, int(entity_id))
        if row is None:
            continue
        node_values = (
            storage.node_policy_eligibility_value[row]
            if decision_source
            else storage.node_eligibility_value[row]
        )
        node_fast_values = (
            storage.node_policy_eligibility_fast_value[row]
            if decision_source
            else storage.node_eligibility_fast_value[row]
        )
        node_ages = (
            storage.node_policy_eligibility_age[row]
            if decision_source
            else storage.node_eligibility_age[row]
        )
        edge_values = (
            storage.edge_policy_eligibility_value[row]
            if decision_source
            else storage.eligibility_value[row]
        )
        edge_fast_values = (
            storage.edge_policy_eligibility_fast_value[row]
            if decision_source
            else storage.eligibility_fast_value[row]
        )
        edge_ages = (
            storage.edge_policy_eligibility_age[row]
            if decision_source
            else storage.eligibility_age[row]
        )
        result[int(entity_id)] = {
            "tick": int(sim.tick),
            "last_tick": int(storage.eligibility_last_tick[row]),
            "eligibility_source_schema": storage.cfg.feedback_plasticity.eligibility_source_schema,
            "node_values": np.asarray(node_values, dtype=np.float64).copy(),
            "node_fast_values": np.asarray(node_fast_values, dtype=np.float64).copy(),
            "node_temporal_mix": storage.node_eligibility_temporal_mix[row].astype(np.float64).copy(),
            "node_ages": np.asarray(node_ages, dtype=np.int64).copy(),
            "edge_values": np.asarray(edge_values, dtype=np.float64).copy(),
            "edge_fast_values": np.asarray(edge_fast_values, dtype=np.float64).copy(),
            "edge_temporal_mix": storage.edge_eligibility_temporal_mix[row].astype(np.float64).copy(),
            "edge_ages": np.asarray(edge_ages, dtype=np.int64).copy(),
        }
    return result


def _advanced_eligibility_snapshot(
    snapshot: dict[str, Any], *, target_tick: int, decay: float, max_age: int
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    elapsed = 0 if int(snapshot["last_tick"]) < 0 else int(target_tick) - int(snapshot["last_tick"])
    if elapsed < 0:
        raise RuntimeError("F1 temporal eligibility audit observed a backwards tick")

    def _advance(values_key: str, ages_key: str, basis_decay: float) -> np.ndarray:
        values = np.asarray(snapshot[values_key], dtype=np.float64).copy()
        ages = np.asarray(snapshot[ages_key], dtype=np.int64).copy()
        if elapsed <= 0:
            return values
        active = values != 0.0
        values[active] *= float(basis_decay) ** int(elapsed)
        new_ages = ages[active] + int(elapsed)
        expired = (new_ages > int(max_age)) | (values[active] == 0.0)
        if np.any(expired):
            indices = np.flatnonzero(active)[expired]
            values[indices] = 0.0
        return values

    fast_decay = float(decay) ** 2
    return (
        _advance("node_values", "node_ages", decay),
        _advance("edge_values", "edge_ages", decay),
        _advance("node_fast_values", "node_ages", fast_decay),
        _advance("edge_fast_values", "edge_ages", fast_decay),
    )

def _record_temporal_eligibility_mixing(
    audit: dict[str, Any],
    sim: Simulation,
    *,
    pre_response: dict[int, dict[str, Any]],
    post_response: dict[int, dict[str, Any]],
    post_contest: dict[int, dict[str, Any]],
) -> dict[int, dict[str, Any]]:
    storage = sim.subject_vm.storage
    if storage is None or not storage.cfg.eligibility_enabled:
        return {}
    cfg = storage.cfg.eligibility
    decay = float(cfg.decay)
    max_age = int(cfg.max_age_ticks)
    clip = float(cfg.clip)
    entity_ids = sorted(set(pre_response) & set(post_response) & set(post_contest))
    decomposition: dict[int, dict[str, Any]] = {}
    for entity_id in entity_ids:
        pre = pre_response[entity_id]
        response = post_response[entity_id]
        contest = post_contest[entity_id]
        expected_pre_node, expected_pre_edge, expected_pre_node_fast, expected_pre_edge_fast = _advanced_eligibility_snapshot(
            pre, target_tick=int(response["last_tick"]), decay=decay, max_age=max_age
        )
        response_node_mark = np.asarray(response["node_values"], dtype=np.float64) - expected_pre_node
        response_edge_mark = np.asarray(response["edge_values"], dtype=np.float64) - expected_pre_edge
        response_node_fast_mark = np.asarray(response["node_fast_values"], dtype=np.float64) - expected_pre_node_fast
        response_edge_fast_mark = np.asarray(response["edge_fast_values"], dtype=np.float64) - expected_pre_edge_fast
        expected_response_node, expected_response_edge, expected_response_node_fast, expected_response_edge_fast = _advanced_eligibility_snapshot(
            response, target_tick=int(contest["last_tick"]), decay=decay, max_age=max_age
        )
        contest_node_mark = np.asarray(contest["node_values"], dtype=np.float64) - expected_response_node
        contest_edge_mark = np.asarray(contest["edge_values"], dtype=np.float64) - expected_response_edge
        contest_node_fast_mark = np.asarray(contest["node_fast_values"], dtype=np.float64) - expected_response_node_fast
        contest_edge_fast_mark = np.asarray(contest["edge_fast_values"], dtype=np.float64) - expected_response_edge_fast
        decomposition[int(entity_id)] = {
            "response_tick": int(response["last_tick"]),
            "contest_tick": int(contest["last_tick"]),
            "post_contest": contest,
            "response_node_mark": response_node_mark.copy(),
            "response_edge_mark": response_edge_mark.copy(),
            "response_node_fast_mark": response_node_fast_mark.copy(),
            "response_edge_fast_mark": response_edge_fast_mark.copy(),
            "contest_node_mark": contest_node_mark.copy(),
            "contest_edge_mark": contest_edge_mark.copy(),
            "contest_node_fast_mark": contest_node_fast_mark.copy(),
            "contest_edge_fast_mark": contest_edge_fast_mark.copy(),
        }

        response_marks = np.concatenate((response_node_mark, response_edge_mark))
        contest_marks = np.concatenate((contest_node_mark, contest_edge_mark))
        response_nonzero = response_marks != 0.0
        contest_nonzero = contest_marks != 0.0
        mixed = response_nonzero & contest_nonzero
        opposite = mixed & (np.signbit(response_marks) != np.signbit(contest_marks))
        audit["paired_responder_phase_observations"] = int(
            audit["paired_responder_phase_observations"]
        ) + 1
        audit["response_mark_carriers"] = int(audit["response_mark_carriers"]) + int(
            np.count_nonzero(response_nonzero)
        )
        audit["contest_mark_carriers"] = int(audit["contest_mark_carriers"]) + int(
            np.count_nonzero(contest_nonzero)
        )
        audit["response_contest_mixed_carriers"] = int(
            audit["response_contest_mixed_carriers"]
        ) + int(np.count_nonzero(mixed))
        audit["response_contest_opposite_sign_carriers"] = int(
            audit["response_contest_opposite_sign_carriers"]
        ) + int(np.count_nonzero(opposite))
        response_abs = np.abs(response_marks)
        contest_abs = np.abs(contest_marks)
        audit["response_mark_abs_sum"] = float(audit["response_mark_abs_sum"]) + float(
            np.sum(response_abs, dtype=np.float64)
        )
        audit["contest_mark_abs_sum"] = float(audit["contest_mark_abs_sum"]) + float(
            np.sum(contest_abs, dtype=np.float64)
        )
        audit["mixed_response_mark_abs_sum"] = float(
            audit["mixed_response_mark_abs_sum"]
        ) + float(np.sum(response_abs[mixed], dtype=np.float64))
        audit["mixed_contest_mark_abs_sum"] = float(
            audit["mixed_contest_mark_abs_sum"]
        ) + float(np.sum(contest_abs[mixed], dtype=np.float64))
        # Counterfactual independent temporal components at the access activation:
        # response marks would have decayed twice, contest marks once.  Runtime does
        # not keep them separately; this audit does not feed these values back.
        audit["counterfactual_access_response_mark_abs_sum"] = float(
            audit["counterfactual_access_response_mark_abs_sum"]
        ) + float(np.sum(response_abs, dtype=np.float64) * (decay ** 2))
        audit["counterfactual_access_contest_mark_abs_sum"] = float(
            audit["counterfactual_access_contest_mark_abs_sum"]
        ) + float(np.sum(contest_abs, dtype=np.float64) * decay)
        response_values = np.concatenate((response["node_values"], response["edge_values"]))
        contest_values = np.concatenate((contest["node_values"], contest["edge_values"]))
        audit["response_phase_clip_boundary_carriers"] = int(
            audit["response_phase_clip_boundary_carriers"]
        ) + int(np.count_nonzero(np.abs(response_values) >= clip - 1e-12))
        audit["contest_phase_clip_boundary_carriers"] = int(
            audit["contest_phase_clip_boundary_carriers"]
        ) + int(np.count_nonzero(np.abs(contest_values) >= clip - 1e-12))
    return decomposition


def _record_temporal_credit_update_decomposition(
    audit: dict[str, Any],
    sim: Simulation,
    *,
    decomposition: dict[int, dict[str, Any]],
    access_entity_by_row: dict[int, int],
) -> None:
    """Decompose the real access-tick raw update without changing runtime state.

    The observer is intentionally restricted to entity rows that actually receive
    delayed interaction reception at the access activation.  It reconstructs the
    prior eligibility seen by the real plasticity batch, then linearly separates
    the response mark, immediately following contest mark and older residual.
    No event identity, phase label or decomposition is exposed to SubjectVM.
    """
    storage = sim.subject_vm.storage
    batch = sim.subject_vm.last_feedback_plasticity_batch
    reception = sim.subject_vm.last_interaction_event_reception
    if (
        storage is None
        or batch is None
        or reception is None
        or not storage.cfg.eligibility_enabled
        or not decomposition
    ):
        return
    receiver_entities = set(
        int(value) for value in np.asarray(reception.receiver_entity_ids, dtype=np.uint64).tolist()
    )
    if not receiver_entities:
        return
    cfg = storage.cfg.eligibility
    plasticity = storage.cfg.feedback_plasticity
    decay = float(cfg.decay)
    max_age = int(cfg.max_age_ticks)
    step = float(plasticity.step_scale)
    node_clip = float(plasticity.node_bias_delta_clip)
    edge_clip = float(plasticity.edge_forward_gate_delta_clip)
    max_l1 = float(plasticity.max_l1_delta_per_tick)

    for batch_index, row in enumerate(np.asarray(batch.rows, dtype=np.int32).tolist()):
        entity_id = int(access_entity_by_row.get(int(row), 0))
        parts = decomposition.get(entity_id)
        if parts is None or entity_id not in receiver_entities:
            continue
        audit["access_interaction_reception_rows"] = int(
            audit["access_interaction_reception_rows"]
        ) + 1
        if not bool(batch.feedback_routed[batch_index]):
            continue
        audit["access_feedback_routed_reception_rows"] = int(
            audit["access_feedback_routed_reception_rows"]
        ) + 1
        mod = float(batch.modulation[batch_index])
        if mod == 0.0:
            continue
        audit["access_nonzero_modulation_reception_rows"] = int(
            audit["access_nonzero_modulation_reception_rows"]
        ) + 1

        target_tick = int(batch.tick)
        actual_node_slow, actual_edge_slow, actual_node_fast, actual_edge_fast = _advanced_eligibility_snapshot(
            parts["post_contest"],
            target_tick=target_tick,
            decay=decay,
            max_age=max_age,
        )
        node_mix = np.asarray(parts["post_contest"]["node_temporal_mix"], dtype=np.float64)
        edge_mix = np.asarray(parts["post_contest"]["edge_temporal_mix"], dtype=np.float64)
        actual_node = actual_node_slow + node_mix * actual_node_fast
        actual_edge = actual_edge_slow + edge_mix * actual_edge_fast
        response_elapsed = target_tick - int(parts["response_tick"])
        contest_elapsed = target_tick - int(parts["contest_tick"])
        if response_elapsed < 0 or contest_elapsed < 0:
            raise RuntimeError("F1 temporal credit audit observed a backwards access tick")

        def _component(values: np.ndarray, fast_values: np.ndarray, mix: np.ndarray, elapsed: int) -> np.ndarray:
            if elapsed > max_age:
                return np.zeros_like(values, dtype=np.float64)
            slow = np.asarray(values, dtype=np.float64) * (decay ** elapsed)
            fast = np.asarray(fast_values, dtype=np.float64) * ((decay ** 2) ** elapsed)
            return slow + np.asarray(mix, dtype=np.float64) * fast

        response_node = _component(parts["response_node_mark"], parts["response_node_fast_mark"], node_mix, response_elapsed)
        response_edge = _component(parts["response_edge_mark"], parts["response_edge_fast_mark"], edge_mix, response_elapsed)
        contest_node = _component(parts["contest_node_mark"], parts["contest_node_fast_mark"], node_mix, contest_elapsed)
        contest_edge = _component(parts["contest_edge_mark"], parts["contest_edge_fast_mark"], edge_mix, contest_elapsed)
        older_node = actual_node - response_node - contest_node
        older_edge = actual_edge - response_edge - contest_edge

        node_mask = (
            storage.node_expressed[row]
            & ((storage.node_plasticity_flags[row] & LOCAL_ELIGIBILITY_FLAG) != 0)
            & (actual_node != 0.0)
        )
        edge_mask = (
            storage.edge_expressed[row]
            & ((storage.plasticity_flags[row] & LOCAL_ELIGIBILITY_FLAG) != 0)
            & (actual_edge != 0.0)
        )
        output_mask = node_mask & (storage.node_output_port[row] >= 0)

        def _raw(component: np.ndarray, mask: np.ndarray) -> np.ndarray:
            result = np.zeros_like(component, dtype=np.float64)
            result[mask] = component[mask] * mod * step
            return result

        r_node = _raw(response_node, node_mask)
        c_node = _raw(contest_node, node_mask)
        o_node = _raw(older_node, node_mask)
        a_node = _raw(actual_node, node_mask)
        r_edge = _raw(response_edge, edge_mask)
        c_edge = _raw(contest_edge, edge_mask)
        o_edge = _raw(older_edge, edge_mask)
        a_edge = _raw(actual_edge, edge_mask)

        for key, node_values, edge_values in (
            ("response", r_node, r_edge),
            ("contest", c_node, c_edge),
            ("older", o_node, o_edge),
            ("actual", a_node, a_edge),
        ):
            audit[f"raw_{key}_update_abs_sum"] = float(
                audit[f"raw_{key}_update_abs_sum"]
            ) + float(
                np.sum(np.abs(node_values[node_mask]), dtype=np.float64)
                + np.sum(np.abs(edge_values[edge_mask]), dtype=np.float64)
            )
            audit[f"raw_output_{key}_update_abs_sum"] = float(
                audit[f"raw_output_{key}_update_abs_sum"]
            ) + float(np.sum(np.abs(node_values[output_mask]), dtype=np.float64))

        response_node_active = node_mask & (r_node != 0.0)
        response_edge_active = edge_mask & (r_edge != 0.0)
        response_active = int(np.count_nonzero(response_node_active)) + int(
            np.count_nonzero(response_edge_active)
        )
        audit["response_active_targets"] = int(audit["response_active_targets"]) + response_active

        node_coactive = response_node_active & (c_node != 0.0)
        edge_coactive = response_edge_active & (c_edge != 0.0)
        audit["response_contest_coactive_targets"] = int(
            audit["response_contest_coactive_targets"]
        ) + int(np.count_nonzero(node_coactive)) + int(np.count_nonzero(edge_coactive))
        audit["response_contest_opposite_sign_targets"] = int(
            audit["response_contest_opposite_sign_targets"]
        ) + int(np.count_nonzero(node_coactive & (np.signbit(r_node) != np.signbit(c_node)))) + int(
            np.count_nonzero(edge_coactive & (np.signbit(r_edge) != np.signbit(c_edge)))
        )
        audit["response_actual_sign_disagreement_targets"] = int(
            audit["response_actual_sign_disagreement_targets"]
        ) + int(
            np.count_nonzero(
                response_node_active
                & (a_node != 0.0)
                & (np.signbit(r_node) != np.signbit(a_node))
            )
        ) + int(
            np.count_nonzero(
                response_edge_active
                & (a_edge != 0.0)
                & (np.signbit(r_edge) != np.signbit(a_edge))
            )
        )

        audit["per_target_clip_candidate_targets"] = int(
            audit["per_target_clip_candidate_targets"]
        ) + int(np.count_nonzero(np.abs(a_node[node_mask]) > node_clip)) + int(
            np.count_nonzero(np.abs(a_edge[edge_mask]) > edge_clip)
        )
        raw_l1 = float(
            np.sum(np.minimum(np.abs(a_node[node_mask]), node_clip), dtype=np.float64)
            + np.sum(np.minimum(np.abs(a_edge[edge_mask]), edge_clip), dtype=np.float64)
        )
        if raw_l1 > max_l1:
            audit["global_l1_envelope_candidate_rows"] = int(
                audit["global_l1_envelope_candidate_rows"]
            ) + 1


def _finalize_temporal_eligibility_mixing_audit(audit: dict[str, Any]) -> dict[str, Any]:
    result = dict(audit)
    response_carriers = int(result["response_mark_carriers"])
    mixed_carriers = int(result["response_contest_mixed_carriers"])
    response_abs = float(result["response_mark_abs_sum"])
    mixed_response_abs = float(result["mixed_response_mark_abs_sum"])
    access_response_abs = float(result["counterfactual_access_response_mark_abs_sum"])
    access_contest_abs = float(result["counterfactual_access_contest_mark_abs_sum"])
    result["response_carrier_remixed_fraction"] = (
        float(mixed_carriers / response_carriers) if response_carriers else None
    )
    result["response_abs_mass_remixed_fraction"] = (
        float(mixed_response_abs / response_abs) if response_abs > 0.0 else None
    )
    result["counterfactual_access_response_share_of_response_plus_contest"] = (
        float(access_response_abs / (access_response_abs + access_contest_abs))
        if access_response_abs + access_contest_abs > 0.0
        else None
    )
    raw_response = float(result["raw_response_update_abs_sum"])
    raw_contest = float(result["raw_contest_update_abs_sum"])
    raw_output_response = float(result["raw_output_response_update_abs_sum"])
    raw_output_contest = float(result["raw_output_contest_update_abs_sum"])
    response_targets = int(result["response_active_targets"])
    result["raw_response_share_of_response_plus_contest_update_abs"] = (
        raw_response / (raw_response + raw_contest)
        if raw_response + raw_contest > 0.0
        else None
    )
    result["raw_output_response_share_of_response_plus_contest_update_abs"] = (
        raw_output_response / (raw_output_response + raw_output_contest)
        if raw_output_response + raw_output_contest > 0.0
        else None
    )
    result["response_actual_sign_disagreement_fraction"] = (
        float(result["response_actual_sign_disagreement_targets"]) / response_targets
        if response_targets
        else None
    )
    result["response_contest_coactive_fraction"] = (
        float(result["response_contest_coactive_targets"]) / response_targets
        if response_targets
        else None
    )
    coactive_targets = int(result["response_contest_coactive_targets"])
    result["response_contest_opposite_sign_fraction_given_coactive"] = (
        float(result["response_contest_opposite_sign_targets"]) / coactive_targets
        if coactive_targets
        else None
    )
    component_abs = raw_response + raw_contest + float(result["raw_older_update_abs_sum"])
    output_component_abs = (
        raw_output_response
        + raw_output_contest
        + float(result["raw_output_older_update_abs_sum"])
    )
    for name, value in (
        ("response", raw_response),
        ("contest", raw_contest),
        ("older", float(result["raw_older_update_abs_sum"])),
    ):
        result[f"raw_{name}_share_of_all_component_update_abs"] = (
            value / component_abs if component_abs > 0.0 else None
        )
    for name, value in (
        ("response", raw_output_response),
        ("contest", raw_output_contest),
        ("older", float(result["raw_output_older_update_abs_sum"])),
    ):
        result[f"raw_output_{name}_share_of_all_component_update_abs"] = (
            value / output_component_abs if output_component_abs > 0.0 else None
        )
    result["raw_actual_to_component_abs_ratio"] = (
        float(result["raw_actual_update_abs_sum"]) / component_abs
        if component_abs > 0.0
        else None
    )
    result["raw_output_actual_to_component_abs_ratio"] = (
        float(result["raw_output_actual_update_abs_sum"]) / output_component_abs
        if output_component_abs > 0.0
        else None
    )
    result["interpretation_boundary"] = (
        "Observer-only decomposition. Legacy runtime uses one scalar eligibility per node/edge; "
        "the v12 dual-basis runtime keeps role-neutral slow/fast exponential traces and an inherited signed readout mix without phase/event identity. "
        "The access update decomposition is restricted to rows with delivered interaction feedback "
        "and reconstructs raw pre-clip proposals from the real modulation batch; response/contest/older "
        "components are never runtime state and cannot select a historical event or target."
    )
    return result


def _new_feedback_modulation_specificity_audit() -> dict[str, Any]:
    return {
        "schema": "observer-interaction-conditioned-modulation-specificity-v3",
        "access_shadow_steps": 0,
        "interaction_reception_rows": 0,
        "captured_activation_rows": 0,
        "full_shadow_action_exact_rows": 0,
        "full_shadow_modulation_exact_rows": 0,
        "interaction_direct_route_rows": 0,
        "interaction_structural_route_rows": 0,
        "interaction_exchangeable_coordinate_route_rows": 0,
        "interaction_slot_mismatch_rows": 0,
        "interaction_active_feedback_paths_on_reception_rows": 0,
        "interaction_structural_path_units_on_reception_rows": 0,
        "interaction_occupied_slots_on_reception_rows": 0,
        "interaction_reception_rows_with_one_occupied_slot": 0,
        "interaction_reception_rows_with_multiple_occupied_slots": 0,
        "interaction_only_route_rows": 0,
        "base_feedback_route_rows": 0,
        "interaction_changed_graph_modulation_rows": 0,
        "interaction_changed_action_potential_rows": 0,
        "interaction_graph_modulation_sign_flip_rows": 0,
        "interaction_input_abs_sum": 0.0,
        "interaction_direct_contribution_abs_sum": 0.0,
        "full_graph_modulation_abs_sum_on_direct_routes": 0.0,
        "cut_graph_modulation_abs_sum_on_direct_routes": 0.0,
        "interaction_graph_modulation_marginal_abs_sum": 0.0,
        "interaction_action_potential_marginal_l1_sum": 0.0,
        "subject_visible": False,
        "policy_consumer": False,
        "subject_graph_consumer": False,
        "random_stream_consumer": False,
        "reward_or_value_semantics": False,
        "changes_runtime_state": False,
        "interaction_routing_schema": None,
    }


def _due_interaction_feedback_rows(sim: Simulation) -> np.ndarray:
    """Observer-only rows whose ordinary A6 inbox has an event due this tick."""
    storage = sim.subject_vm.storage
    owner = sim.subject_vm.interaction_event_reception_owner
    if storage is None or owner is None:
        return np.empty(0, dtype=np.int32)
    snapshot = owner.snapshot_state()
    due_subjects: set[int] = set()
    for records in snapshot.get("records", {}).values():
        for record in records:
            if int(record["available_tick"]) == int(sim.tick):
                due_subjects.add(int(record["receiver_subject_id"]))
    if not due_subjects:
        return np.empty(0, dtype=np.int32)
    occupied = np.flatnonzero(storage.occupied).astype(np.int32)
    selected = [
        int(row)
        for row in occupied.tolist()
        if int(storage.owner_subject_id[row]) in due_subjects
    ]
    return np.asarray(selected, dtype=np.int32)


def _step_with_activation_capture(
    sim: Simulation, capture_rows: np.ndarray
) -> tuple[Any, Any]:
    """Run one authoritative step while capturing selected activation rows in memory.

    This deliberately uses the existing contribution-trace executor but does not
    enable its file writer.  The temporary method overrides affect only observer
    row selection/staging; policy, graph execution and random streams are untouched.
    """
    wanted = np.asarray(capture_rows, dtype=np.int32)
    if wanted.size == 0:
        return sim.step(), None
    if sim.subject_vm_activation_contribution_trace_enabled:
        raise RuntimeError("F1 modulation-specificity audit requires no external activation trace writer")
    captured: dict[str, Any] = {"batch": None}

    def _rows(active: np.ndarray) -> np.ndarray:
        active_rows = np.asarray(active, dtype=np.int32)
        return active_rows[np.isin(active_rows, wanted)]

    def _stage(batch: Any) -> None:
        captured["batch"] = batch

    setattr(sim, "_subject_vm_activation_contribution_rows", _rows)
    setattr(sim, "_stage_subject_vm_activation_contribution_trace", _stage)
    try:
        stats = sim.step()
    finally:
        delattr(sim, "_subject_vm_activation_contribution_rows")
        delattr(sim, "_stage_subject_vm_activation_contribution_trace")
    return stats, captured["batch"]


def _clipped_graph_mean(storage: Any, row: int) -> np.float32:
    expressed = np.asarray(storage.node_expressed[row], dtype=bool)
    if not np.any(expressed):
        return np.float32(0.0)
    value = float(np.mean(storage.node_state[row, expressed, 0].astype(np.float64)))
    clip = float(storage.cfg.feedback_plasticity.modulation_clip)
    return np.float32(np.clip(value, -clip, clip))


def _record_feedback_modulation_specificity(
    audit: dict[str, Any],
    sim: Simulation,
    *,
    pre_storage: Any | None,
    contribution_trace: Any | None,
) -> None:
    """Shadow-replay current interaction feedback without changing authoritative state.

    Full replay reconstructs the authoritative SubjectVM activation from the
    pre-access storage snapshot and captured objective inputs.  The paired shadow
    then zeroes only this tick's A6/A9 interaction-carrier slots while preserving
    the same previous-Action/Objective-Fact feedback, graph, learned parameters,
    eligibility state and inputs.  No shadow result is consumed by the subject.
    """
    if pre_storage is None or contribution_trace is None:
        return
    reception = sim.subject_vm.last_interaction_event_reception
    authoritative = sim.subject_vm.last_feedback_plasticity_batch
    if reception is None or authoritative is None or int(reception.size) == 0:
        return
    rows = np.asarray(contribution_trace.rows, dtype=np.int32)
    if rows.size == 0:
        return
    if int(contribution_trace.tick) != int(reception.tick):
        raise RuntimeError("F1 modulation-specificity trace/reception tick mismatch")
    records_by_row = {
        int(record["world_row"]): record for record in contribution_trace.records
    }
    if set(records_by_row) != set(map(int, rows.tolist())):
        raise RuntimeError("F1 modulation-specificity contribution trace row mismatch")
    inputs = np.asarray(
        [records_by_row[int(row)]["input_values"] for row in rows.tolist()],
        dtype=np.float32,
    )
    feedback = read_latest_objective_feedback(
        pre_storage,
        rows=rows,
        tick=int(contribution_trace.tick),
        fact_clip=float(pre_storage.cfg.feedback_ingress.fact_clip),
        interaction_reception=reception,
    )
    full_storage = pre_storage.clone()
    full = execute_activation(
        full_storage,
        rows=rows,
        input_values=inputs,
        tick=int(contribution_trace.tick),
        output_width=len(Action),
        feedback_values=feedback.values,
        feedback_event_ids=feedback.event_ids,
        feedback_event_ticks=feedback.event_ticks,
    )
    cut_values = np.asarray(feedback.values, dtype=np.float32).copy()
    interaction_start = SUBJECT_VM_FEEDBACK_EVENT_WIDTH
    interaction_stop = interaction_start + (
        int(pre_storage.cfg.feedback_ingress.interaction_event_slots)
        * SUBJECT_VM_INTERACTION_EVENT_CARRIER_WIDTH
    )
    cut_values[:, interaction_start:interaction_stop] = np.float32(0.0)
    cut_storage = pre_storage.clone()
    cut = execute_activation(
        cut_storage,
        rows=rows,
        input_values=inputs,
        tick=int(contribution_trace.tick),
        output_width=len(Action),
        feedback_values=cut_values,
        feedback_event_ids=feedback.event_ids,
        feedback_event_ticks=feedback.event_ticks,
    )
    if full.feedback_plasticity is None or cut.feedback_plasticity is None:
        raise RuntimeError("F1 modulation-specificity shadow missing feedback plasticity batch")

    authoritative_index = {
        int(row): index for index, row in enumerate(authoritative.rows.tolist())
    }
    receiver_entities = set(map(int, reception.receiver_entity_ids.tolist()))
    audit["access_shadow_steps"] = int(audit["access_shadow_steps"]) + 1
    for local_index, row in enumerate(rows.tolist()):
        entity_id = int(pre_storage.owner_entity_id[row])
        if entity_id not in receiver_entities:
            continue
        record = records_by_row[int(row)]
        auth_index = authoritative_index.get(int(row))
        if auth_index is None:
            continue
        audit["interaction_reception_rows"] = int(audit["interaction_reception_rows"]) + 1
        audit["captured_activation_rows"] = int(audit["captured_activation_rows"]) + 1

        authoritative_action = np.asarray(record["action_potentials"], dtype=np.float32)
        if np.array_equal(authoritative_action, full.action_potentials[local_index]):
            audit["full_shadow_action_exact_rows"] = int(
                audit["full_shadow_action_exact_rows"]
            ) + 1
        authoritative_mod = np.float32(authoritative.modulation[auth_index])
        if np.asarray(authoritative_mod).view(np.uint32) == np.asarray(
            full.feedback_plasticity.modulation[local_index], dtype=np.float32
        ).view(np.uint32):
            audit["full_shadow_modulation_exact_rows"] = int(
                audit["full_shadow_modulation_exact_rows"]
            ) + 1

        all_feedback_nodes = np.flatnonzero(
            pre_storage.node_expressed[row]
            & (pre_storage.node_feedback_port[row] >= 0)
        )
        expressed_feedback_nodes = np.flatnonzero(
            pre_storage.node_expressed[row]
            & (pre_storage.node_feedback_port[row] >= interaction_start)
            & (pre_storage.node_feedback_port[row] < interaction_stop)
        )
        interaction_matrix = feedback.values[
            local_index, interaction_start:interaction_stop
        ].reshape(
            int(pre_storage.cfg.feedback_ingress.interaction_event_slots),
            SUBJECT_VM_INTERACTION_EVENT_CARRIER_WIDTH,
        )
        occupied_slots = np.any(interaction_matrix != 0.0, axis=1)
        occupied_slot_count = int(np.count_nonzero(occupied_slots))
        routing_schema = str(pre_storage.cfg.feedback_ingress.interaction_event_routing_schema)
        audit["interaction_routing_schema"] = routing_schema
        audit["interaction_active_feedback_paths_on_reception_rows"] = int(
            audit["interaction_active_feedback_paths_on_reception_rows"]
        ) + int(all_feedback_nodes.size)
        audit["interaction_structural_path_units_on_reception_rows"] = int(
            audit["interaction_structural_path_units_on_reception_rows"]
        ) + int(expressed_feedback_nodes.size)
        audit["interaction_occupied_slots_on_reception_rows"] = int(
            audit["interaction_occupied_slots_on_reception_rows"]
        ) + occupied_slot_count
        if occupied_slot_count == 1:
            audit["interaction_reception_rows_with_one_occupied_slot"] = int(
                audit["interaction_reception_rows_with_one_occupied_slot"]
            ) + 1
        elif occupied_slot_count > 1:
            audit["interaction_reception_rows_with_multiple_occupied_slots"] = int(
                audit["interaction_reception_rows_with_multiple_occupied_slots"]
            ) + 1
        structural_route = bool(expressed_feedback_nodes.size)
        if structural_route:
            audit["interaction_structural_route_rows"] = int(
                audit["interaction_structural_route_rows"]
            ) + 1
        exchangeable_coordinate_route = False
        for node in expressed_feedback_nodes.tolist():
            port = int(pre_storage.node_feedback_port[row, node])
            relative = int(port - interaction_start)
            carrier_coordinate = relative % SUBJECT_VM_INTERACTION_EVENT_CARRIER_WIDTH
            if np.any(interaction_matrix[:, carrier_coordinate] != 0.0):
                exchangeable_coordinate_route = True
                break
        if exchangeable_coordinate_route:
            audit["interaction_exchangeable_coordinate_route_rows"] = int(
                audit["interaction_exchangeable_coordinate_route_rows"]
            ) + 1
        direct_contribution_abs = 0.0
        for node in expressed_feedback_nodes.tolist():
            port = int(pre_storage.node_feedback_port[row, node])
            if routing_schema == SUBJECT_VM_INTERACTION_EVENT_ROUTING_PERMUTATION_INVARIANT_SUM_SCHEMA:
                relative = int(port - interaction_start)
                carrier_coordinate = relative % SUBJECT_VM_INTERACTION_EVENT_CARRIER_WIDTH
                routed_value = float(
                    np.sum(interaction_matrix[:, carrier_coordinate], dtype=np.float64)
                )
            else:
                routed_value = float(feedback.values[local_index, port])
            direct_contribution_abs += abs(
                routed_value * float(pre_storage.node_feedback_gate[row, node])
            )
        interaction_values = feedback.values[
            local_index, interaction_start:interaction_stop
        ].astype(np.float64)
        audit["interaction_input_abs_sum"] = float(audit["interaction_input_abs_sum"]) + float(
            np.sum(np.abs(interaction_values), dtype=np.float64)
        )
        audit["interaction_direct_contribution_abs_sum"] = float(
            audit["interaction_direct_contribution_abs_sum"]
        ) + direct_contribution_abs
        direct_route = direct_contribution_abs != 0.0
        if exchangeable_coordinate_route and not direct_route:
            audit["interaction_slot_mismatch_rows"] = int(
                audit["interaction_slot_mismatch_rows"]
            ) + 1
        if not direct_route:
            continue
        audit["interaction_direct_route_rows"] = int(audit["interaction_direct_route_rows"]) + 1
        full_routed = bool(full.feedback_plasticity.feedback_routed[local_index])
        cut_routed = bool(cut.feedback_plasticity.feedback_routed[local_index])
        if full_routed and not cut_routed:
            audit["interaction_only_route_rows"] = int(audit["interaction_only_route_rows"]) + 1
        if cut_routed:
            audit["base_feedback_route_rows"] = int(audit["base_feedback_route_rows"]) + 1

        full_graph_mod = _clipped_graph_mean(full_storage, int(row))
        cut_graph_mod = _clipped_graph_mean(cut_storage, int(row))
        marginal = np.float32(full_graph_mod - cut_graph_mod)
        audit["full_graph_modulation_abs_sum_on_direct_routes"] = float(
            audit["full_graph_modulation_abs_sum_on_direct_routes"]
        ) + abs(float(full_graph_mod))
        audit["cut_graph_modulation_abs_sum_on_direct_routes"] = float(
            audit["cut_graph_modulation_abs_sum_on_direct_routes"]
        ) + abs(float(cut_graph_mod))
        audit["interaction_graph_modulation_marginal_abs_sum"] = float(
            audit["interaction_graph_modulation_marginal_abs_sum"]
        ) + abs(float(marginal))
        if np.asarray(full_graph_mod).view(np.uint32) != np.asarray(cut_graph_mod).view(np.uint32):
            audit["interaction_changed_graph_modulation_rows"] = int(
                audit["interaction_changed_graph_modulation_rows"]
            ) + 1
        if (
            float(full_graph_mod) != 0.0
            and float(cut_graph_mod) != 0.0
            and np.signbit(full_graph_mod) != np.signbit(cut_graph_mod)
        ):
            audit["interaction_graph_modulation_sign_flip_rows"] = int(
                audit["interaction_graph_modulation_sign_flip_rows"]
            ) + 1

        action_delta = full.action_potentials[local_index].astype(np.float64) - cut.action_potentials[
            local_index
        ].astype(np.float64)
        action_l1 = float(np.sum(np.abs(action_delta), dtype=np.float64))
        audit["interaction_action_potential_marginal_l1_sum"] = float(
            audit["interaction_action_potential_marginal_l1_sum"]
        ) + action_l1
        if not np.array_equal(
            full.action_potentials[local_index], cut.action_potentials[local_index]
        ):
            audit["interaction_changed_action_potential_rows"] = int(
                audit["interaction_changed_action_potential_rows"]
            ) + 1


def _finalize_feedback_modulation_specificity_audit(
    audit: dict[str, Any]
) -> dict[str, Any]:
    result = dict(audit)
    reception = int(result["interaction_reception_rows"])
    direct = int(result["interaction_direct_route_rows"])
    structural = int(result["interaction_structural_route_rows"])
    exchangeable = int(result["interaction_exchangeable_coordinate_route_rows"])
    active_path_units = int(result["interaction_active_feedback_paths_on_reception_rows"])
    structural_path_units = int(result["interaction_structural_path_units_on_reception_rows"])
    changed_mod = int(result["interaction_changed_graph_modulation_rows"])
    changed_action = int(result["interaction_changed_action_potential_rows"])
    full_abs = float(result["full_graph_modulation_abs_sum_on_direct_routes"])
    cut_abs = float(result["cut_graph_modulation_abs_sum_on_direct_routes"])
    marginal_abs = float(result["interaction_graph_modulation_marginal_abs_sum"])
    result["full_shadow_action_exact_fraction"] = (
        float(result["full_shadow_action_exact_rows"]) / reception if reception else None
    )
    result["full_shadow_modulation_exact_fraction"] = (
        float(result["full_shadow_modulation_exact_rows"]) / reception if reception else None
    )
    result["interaction_direct_route_fraction_of_reception"] = (
        direct / reception if reception else None
    )
    result["interaction_structural_route_fraction_of_reception"] = (
        structural / reception if reception else None
    )
    result["interaction_exchangeable_coordinate_route_fraction_of_reception"] = (
        exchangeable / reception if reception else None
    )
    result["interaction_direct_fraction_given_structural_route"] = (
        direct / structural if structural else None
    )
    result["interaction_slot_mismatch_fraction_given_structural_route"] = (
        float(result["interaction_slot_mismatch_rows"]) / structural if structural else None
    )
    result["interaction_exchangeable_gain_over_direct_fraction"] = (
        (exchangeable - direct) / reception if reception else None
    )
    result["interaction_structural_path_fraction_of_active_feedback_paths_on_reception_rows"] = (
        structural_path_units / active_path_units if active_path_units else None
    )
    result["interaction_mean_occupied_slots_per_reception_row"] = (
        float(result["interaction_occupied_slots_on_reception_rows"]) / reception
        if reception else None
    )
    result["interaction_single_occupied_slot_fraction_of_reception"] = (
        float(result["interaction_reception_rows_with_one_occupied_slot"]) / reception
        if reception else None
    )
    result["interaction_only_route_fraction_of_direct"] = (
        float(result["interaction_only_route_rows"]) / direct if direct else None
    )
    result["interaction_changed_graph_modulation_fraction_of_direct"] = (
        changed_mod / direct if direct else None
    )
    result["interaction_changed_action_potential_fraction_of_direct"] = (
        changed_action / direct if direct else None
    )
    result["interaction_graph_modulation_marginal_abs_to_full_abs_ratio"] = (
        marginal_abs / full_abs if full_abs > 0.0 else None
    )
    result["cut_graph_modulation_abs_to_full_abs_ratio"] = (
        cut_abs / full_abs if full_abs > 0.0 else None
    )
    result["interpretation_boundary"] = (
        "Observer-only exact shadow replay. The full shadow must reproduce the authoritative "
        "Action potentials and feedback-plasticity modulation before the paired shadow is read. "
        "The intervention zeros only the current activation tick's low-semantic A6/A9 interaction "
        "carrier slots while preserving previous Action/Objective-Fact feedback, graph state, learned "
        "parameters, eligibility and objective inputs. Shadow outputs never enter policy, graph state, "
        "plasticity, inheritance or world settlement. This diagnoses modulation specificity; it does "
        "not create a temporal selector, response credit slot, reward or value authority. "
        "The exchangeability decomposition remains observer-only. Under legacy positional routing it "
        "measures the counterfactual coordinate hit that would ignore arbitrary slot index. Under the "
        "v11 permutation-invariant runtime mode, actual direct-route accounting uses the configured "
        "family-sum semantics while the raw all-event reception slots remain available to the observer. "
        "No shadow output or exchangeability statistic is subject-visible."
    )
    return result

def _new_acquired_parameter_mediation_audit() -> dict[str, Any]:
    return {
        "response_observations": 0,
        "rows_with_any_acquired_delta": 0,
        "rows_with_output_node_bias_delta": 0,
        "all_node_bias_delta_abs_sum": 0.0,
        "output_node_bias_delta_abs_sum": 0.0,
        "nonoutput_node_bias_delta_abs_sum": 0.0,
        "edge_gate_delta_abs_sum": 0.0,
        "output_node_bias_delta_abs_max": 0.0,
        "edge_gate_delta_abs_max": 0.0,
        "output_node_bias_delta_abs_sum_by_action": [0.0] * len(Action),
        "subject_visible": False,
        "policy_consumer": False,
        "subject_graph_consumer": False,
        "random_stream_consumer": False,
        "reward_or_value_semantics": False,
    }


def _observe_acquired_parameter_mediation(
    audit: dict[str, Any],
    sim: Simulation,
    *,
    responder_ids: list[int],
) -> None:
    storage = sim.subject_vm.storage
    if storage is None:
        return
    for entity_id in responder_ids:
        row = _row_for_id(sim, int(entity_id))
        if row is None:
            continue
        audit["response_observations"] = int(audit["response_observations"]) + 1
        node_delta = storage.node_learned_bias_delta[row].astype(np.float64)
        edge_delta = storage.edge_learned_forward_gate_delta[row].astype(np.float64)
        expressed_nodes = storage.node_expressed[row]
        output_nodes = expressed_nodes & (storage.node_output_port[row] >= 0)
        nonoutput_nodes = expressed_nodes & ~output_nodes
        node_abs = np.abs(node_delta)
        edge_abs = np.abs(edge_delta)
        all_sum = float(np.sum(node_abs[expressed_nodes], dtype=np.float64))
        output_sum = float(np.sum(node_abs[output_nodes], dtype=np.float64))
        nonoutput_sum = float(np.sum(node_abs[nonoutput_nodes], dtype=np.float64))
        edge_sum = float(np.sum(edge_abs[storage.edge_expressed[row]], dtype=np.float64))
        if all_sum > 0.0 or edge_sum > 0.0:
            audit["rows_with_any_acquired_delta"] = int(audit["rows_with_any_acquired_delta"]) + 1
        if output_sum > 0.0:
            audit["rows_with_output_node_bias_delta"] = int(audit["rows_with_output_node_bias_delta"]) + 1
        audit["all_node_bias_delta_abs_sum"] = float(audit["all_node_bias_delta_abs_sum"]) + all_sum
        audit["output_node_bias_delta_abs_sum"] = float(audit["output_node_bias_delta_abs_sum"]) + output_sum
        audit["nonoutput_node_bias_delta_abs_sum"] = float(audit["nonoutput_node_bias_delta_abs_sum"]) + nonoutput_sum
        audit["edge_gate_delta_abs_sum"] = float(audit["edge_gate_delta_abs_sum"]) + edge_sum
        audit["output_node_bias_delta_abs_max"] = max(
            float(audit["output_node_bias_delta_abs_max"]),
            float(np.max(node_abs[output_nodes], initial=0.0)),
        )
        audit["edge_gate_delta_abs_max"] = max(
            float(audit["edge_gate_delta_abs_max"]),
            float(np.max(edge_abs[storage.edge_expressed[row]], initial=0.0)),
        )
        by_action = audit["output_node_bias_delta_abs_sum_by_action"]
        for node in np.flatnonzero(output_nodes).tolist():
            action = int(storage.node_output_port[row, node])
            if 0 <= action < len(Action):
                by_action[action] = float(by_action[action]) + float(node_abs[node])


def _finalize_acquired_parameter_mediation_audit(audit: dict[str, Any]) -> dict[str, Any]:
    result = dict(audit)
    rows = int(audit["response_observations"])
    result["mean_output_node_bias_delta_abs_per_response"] = (
        float(audit["output_node_bias_delta_abs_sum"]) / rows if rows else 0.0
    )
    result["mean_edge_gate_delta_abs_per_response"] = (
        float(audit["edge_gate_delta_abs_sum"]) / rows if rows else 0.0
    )
    result["output_delta_row_fraction"] = (
        int(audit["rows_with_output_node_bias_delta"]) / rows if rows else 0.0
    )
    return result


def _new_feedback_modulation_audit() -> dict[str, Any]:
    return {
        "schema": "f1-feedback-modulation-audit-v1",
        "phases": {
            phase: {
                "rows": 0,
                "routed_rows": 0,
                "nonzero_rows": 0,
                "positive_rows": 0,
                "negative_rows": 0,
                "abs_modulation_sum": 0.0,
                "abs_modulation_max": 0.0,
            }
            for phase in ("response", "contest", "access")
        },
    }


def _observe_feedback_modulation(audit: dict[str, Any], sim: Simulation, *, phase: str) -> None:
    """Observer-only read of the already-applied selector-free modulation batch."""
    batch = sim.subject_vm.last_feedback_plasticity_batch
    if batch is None:
        return
    bucket = audit["phases"][phase]
    values = np.asarray(batch.modulation, dtype=np.float64)
    routed = np.asarray(batch.feedback_routed, dtype=bool)
    bucket["rows"] += int(values.size)
    bucket["routed_rows"] += int(np.count_nonzero(routed))
    nonzero = values != 0.0
    bucket["nonzero_rows"] += int(np.count_nonzero(nonzero))
    bucket["positive_rows"] += int(np.count_nonzero(values > 0.0))
    bucket["negative_rows"] += int(np.count_nonzero(values < 0.0))
    absolute = np.abs(values)
    bucket["abs_modulation_sum"] += float(np.sum(absolute, dtype=np.float64))
    if absolute.size:
        bucket["abs_modulation_max"] = max(
            float(bucket["abs_modulation_max"]), float(np.max(absolute))
        )


def _finalize_feedback_modulation_audit(audit: dict[str, Any]) -> dict[str, Any]:
    result = {"schema": audit["schema"], "phases": {}}
    for phase, raw in audit["phases"].items():
        bucket = dict(raw)
        nonzero = int(bucket["nonzero_rows"])
        routed = int(bucket["routed_rows"])
        bucket["mean_abs_modulation_per_nonzero_row"] = (
            float(bucket["abs_modulation_sum"]) / nonzero if nonzero else None
        )
        bucket["nonzero_fraction_of_routed"] = (
            float(nonzero / routed) if routed else None
        )
        result["phases"][phase] = bucket
    result["subject_visible"] = False
    result["policy_consumer"] = False
    result["subject_graph_consumer"] = False
    result["random_stream_consumer"] = False
    result["reward_or_value_semantics"] = False
    return result


def _new_policy_decision_eligibility_audit() -> dict[str, Any]:
    return {
        "schema": "observer-sampled-policy-causal-eligibility-v2",
        "decision_eligibility_schema": SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA,
        "commit_batches": 0,
        "rows": 0,
        "eligible_output_nodes": 0,
        "marked_output_nodes": 0,
        "eligible_causal_nodes": 0,
        "marked_causal_nodes": 0,
        "eligible_causal_edges": 0,
        "marked_causal_edges": 0,
        "score_abs_sum": 0.0,
        "mark_abs_sum": 0.0,
    }


def _observe_policy_decision_eligibility(audit: dict[str, Any], sim: Simulation) -> None:
    batch = sim.subject_vm.last_policy_decision_eligibility_batch
    if batch is None:
        return
    audit["commit_batches"] = int(audit["commit_batches"]) + 1
    audit["rows"] = int(audit["rows"]) + int(batch.rows.size)
    audit["eligible_output_nodes"] = int(audit["eligible_output_nodes"]) + int(
        np.sum(batch.eligible_output_nodes, dtype=np.int64)
    )
    audit["marked_output_nodes"] = int(audit["marked_output_nodes"]) + int(
        np.sum(batch.marked_output_nodes, dtype=np.int64)
    )
    audit["eligible_causal_nodes"] = int(audit["eligible_causal_nodes"]) + int(
        np.sum(batch.eligible_causal_nodes, dtype=np.int64)
    )
    audit["marked_causal_nodes"] = int(audit["marked_causal_nodes"]) + int(
        np.sum(batch.marked_causal_nodes, dtype=np.int64)
    )
    audit["eligible_causal_edges"] = int(audit["eligible_causal_edges"]) + int(
        np.sum(batch.eligible_causal_edges, dtype=np.int64)
    )
    audit["marked_causal_edges"] = int(audit["marked_causal_edges"]) + int(
        np.sum(batch.marked_causal_edges, dtype=np.int64)
    )
    audit["score_abs_sum"] = float(audit["score_abs_sum"]) + float(
        np.sum(batch.score_abs_sum, dtype=np.float64)
    )
    audit["mark_abs_sum"] = float(audit["mark_abs_sum"]) + float(
        np.sum(batch.mark_abs_sum, dtype=np.float64)
    )


def _finalize_policy_decision_eligibility_audit(audit: dict[str, Any]) -> dict[str, Any]:
    result = dict(audit)
    eligible = int(result["eligible_output_nodes"])
    result["marked_fraction_of_eligible_output_nodes"] = (
        float(result["marked_output_nodes"] / eligible) if eligible else None
    )
    eligible_nodes = int(result["eligible_causal_nodes"])
    eligible_edges = int(result["eligible_causal_edges"])
    result["marked_fraction_of_eligible_causal_nodes"] = (
        float(result["marked_causal_nodes"] / eligible_nodes) if eligible_nodes else None
    )
    result["marked_fraction_of_eligible_causal_edges"] = (
        float(result["marked_causal_edges"] / eligible_edges) if eligible_edges else None
    )
    result.update({
        "commit_after_categorical_sample": True,
        "sampled_action_fact_consumer": True,
        "current_policy_reentry_consumer": False,
        "world_outcome_consumer": False,
        "feedback_consumer": False,
        "phase_or_event_identity": False,
        "reward_or_value_semantics": False,
    })
    return result


def _refill_once(sim: Simulation, p: Parameters) -> None:
    sim.environment.object_store.material_state[:, :] = np.float32(
        p.material_per_channel_per_object
    )


def _prime_learning_standing_variation(
    sim: Simulation, rows: np.ndarray, *, seed: int, p: Parameters
) -> dict[str, Any]:
    """Create outcome-free heritable standing variation before selection.

    The temporary runtime receives no world state, no consequence and no
    selection.  Mutation is identity-derived by the normal SubjectVM birth
    owner.  Only structural arrays are copied into the real founders; all
    dynamic state/eligibility is left freshly initialized.
    """
    rows = np.asarray(rows, dtype=np.int32)
    count = int(rows.size)
    capacity = count * 2
    parent = np.arange(count, dtype=np.int32)
    child = np.arange(count, capacity, dtype=np.int32)
    entity_ids = np.zeros(capacity, dtype=np.uint64)
    subject_ids = np.zeros(capacity, dtype=np.uint64)
    entity_ids[parent] = sim.entities.entity_id[rows]
    subject_ids[parent] = sim.entities.primary_subject_id[rows]
    variation_cfg = _subject_vm_config(
        p, plasticity_enabled=True, mutation_profile="standing"
    )
    runtime = SubjectVMRuntime.initialize(
        variation_cfg,
        entity_capacity=capacity,
        active_rows=parent,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    bootstrap = prime_role_free_mixing_standing_variation(runtime, parent, seed=seed)
    generation_records: list[dict[str, int]] = []
    for generation in range(1, p.standing_variation_generations + 1):
        base = np.uint64((int(seed) + generation) * 1_000_000)
        entity_ids[child] = base + np.arange(1, count + 1, dtype=np.uint64)
        subject_ids[child] = base + np.uint64(500_000) + np.arange(1, count + 1, dtype=np.uint64)
        runtime.inherit_births(parent, child, entity_ids, subject_ids)
        storage = runtime.storage
        assert storage is not None
        feedback = storage.node_expressed[child] & (storage.node_feedback_port[child] >= 0)
        node_plasticity = (storage.node_plasticity_flags[child] & LOCAL_ELIGIBILITY_FLAG) != 0
        edge_plasticity = (storage.plasticity_flags[child] & LOCAL_ELIGIBILITY_FLAG) != 0
        generation_records.append(
            {
                "generation": generation,
                "subjects_with_feedback_path": int(np.count_nonzero(np.any(feedback, axis=1))),
                "subjects_with_local_plasticity": int(
                    np.count_nonzero(np.any(node_plasticity, axis=1) | np.any(edge_plasticity, axis=1))
                ),
                "subjects_with_both": int(
                    np.count_nonzero(
                        np.any(feedback, axis=1)
                        & (np.any(node_plasticity, axis=1) | np.any(edge_plasticity, axis=1))
                    )
                ),
            }
        )
        runtime.release_deaths(parent, entity_ids, subject_ids)
        entity_ids[parent] = 0
        subject_ids[parent] = 0
        parent, child = child, parent

    source = runtime.storage
    destination = sim.subject_vm.storage
    assert source is not None and destination is not None
    for name in destination.structural_array_names():
        getattr(destination, name)[rows] = getattr(source, name)[parent]
    destination.validate_internal()
    outputs_balanced = all(
        sorted(int(value) for value in destination.node_output_port[row, destination.node_expressed[row]].tolist())
        == list(range(8))
        for row in rows.tolist()
    )
    return {
        "schema": STANDING_VARIATION_SCHEMA,
        "bootstrap_schema": bootstrap["schema"],
        "topology_accounting": asdict(runtime.topology_evolution_accounting),
        "generations": p.standing_variation_generations,
        "uses_world_state": False,
        "uses_outcome": False,
        "uses_reward_or_value": False,
        "uses_attribution_selector": False,
        "all_action_outputs_once": bool(outputs_balanced),
        "generation_records": generation_records,
    }


def _response_action_counts(
    sim: Simulation, pre_active: np.ndarray, pre_entity_ids: np.ndarray, responder_ids: list[int]
) -> list[int]:
    counts = [0] * len(Action)
    decision = sim.last_policy_decision
    if decision is None:
        return counts
    actions = np.asarray(decision.action, dtype=np.int16)
    ids = np.asarray(pre_entity_ids, dtype=np.uint64)
    if actions.shape != pre_active.shape or ids.shape != pre_active.shape:
        return counts
    # last_policy_decision is aligned to the pre-step active row set.  Use the
    # pre-step stable IDs rather than post-step row contents because death/birth
    # compaction may reuse a row during Simulation.step().
    by_id = {
        int(entity_id): int(actions[index])
        for index, entity_id in enumerate(ids.tolist())
        if int(entity_id) != 0
    }
    for entity_id in responder_ids:
        action = by_id.get(int(entity_id))
        if action is not None and 0 <= action < len(Action):
            counts[action] += 1
    return counts


def _phenotype_metrics(sim: Simulation) -> dict[str, Any]:
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("F1 requires SubjectVM storage")
    rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
    feedback = storage.node_expressed[rows] & (storage.node_feedback_port[rows] >= 0)
    node_plasticity = (storage.node_plasticity_flags[rows] & LOCAL_ELIGIBILITY_FLAG) != 0
    edge_plasticity = (storage.plasticity_flags[rows] & LOCAL_ELIGIBILITY_FLAG) != 0
    plasticity = np.any(node_plasticity, axis=1) | np.any(edge_plasticity, axis=1)
    feedback_subject = np.any(feedback, axis=1)
    return {
        "alive": int(rows.size),
        "subjects_with_feedback_path": int(np.count_nonzero(feedback_subject)),
        "subjects_with_local_plasticity": int(np.count_nonzero(plasticity)),
        "subjects_with_both": int(np.count_nonzero(feedback_subject & plasticity)),
        "feedback_path_count": int(np.count_nonzero(feedback)),
        "node_plasticity_carrier_count": int(np.count_nonzero(node_plasticity)),
        "edge_plasticity_carrier_count": int(np.count_nonzero(edge_plasticity)),
    }


def _lineage_health(sim: Simulation) -> dict[str, Any]:
    rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
    if not rows.size:
        return {
            "alive": 0,
            "living_lineages": 0,
            "largest_lineage_members": 0,
            "largest_lineage_fraction": 0.0,
        }
    lineages = np.asarray(sim.entities.lineage_id[rows], dtype=np.uint64)
    _ids, counts = np.unique(lineages, return_counts=True)
    largest = int(np.max(counts)) if counts.size else 0
    return {
        "alive": int(rows.size),
        "living_lineages": int(counts.size),
        "largest_lineage_members": largest,
        "largest_lineage_fraction": float(largest / rows.size),
    }


def _clear_acquired_write(sim: Simulation) -> float:
    storage = sim.subject_vm.storage
    if storage is None:
        return 0.0
    reverted = float(
        np.sum(np.abs(storage.node_learned_bias_delta), dtype=np.float64)
        + np.sum(np.abs(storage.edge_learned_forward_gate_delta), dtype=np.float64)
    )
    storage.node_learned_bias_delta.fill(np.float32(0.0))
    storage.edge_learned_forward_gate_delta.fill(np.float32(0.0))
    return reverted


def _new_response_leverage_audit() -> dict[str, dict[str, float | int]]:
    """Observer-only response-to-world leverage ledger.

    This ledger never enters SubjectVM/policy/random streams. It asks whether
    the catalytic world actually gives different objective consequences to the
    physical response states that ordinary Actions can create.
    """
    return {
        f"{regime}:{mode}": {
            "response_slots": 0,
            "response_attached_slots": 0,
            "scheduled_contest_slots": 0,
            "realized_requester_present_slots": 0,
            "retained_after_contest_slots": 0,
            "lost_after_contest_slots": 0,
            "response_attached_with_realized_requester_slots": 0,
            "retained_after_contest_with_requester_slots": 0,
            "lost_after_contest_with_requester_slots": 0,
            "requester_became_carrier_slots": 0,
            "responder_survived_access_slots": 0,
            "responder_resource_gain_total": 0.0,
            "responder_integrity_loss_total": 0.0,
            "requester_integrity_loss_total": 0.0,
        }
        for regime in ("high", "low")
        for mode in ("free", "contained", "exposed")
    }


def _custody_mode_name(mode: int) -> str:
    if int(mode) == int(ObjectCustodyMode.ATTACHED_CONTAINED):
        return "contained"
    if int(mode) == int(ObjectCustodyMode.ATTACHED_EXPOSED):
        return "exposed"
    return "free"


def _finalize_response_leverage_audit(
    raw: dict[str, dict[str, float | int]],
) -> dict[str, Any]:
    buckets: dict[str, dict[str, float | int | None]] = {}
    for key, source in raw.items():
        row = dict(source)
        slots = int(source["response_slots"])
        attached = int(source["response_attached_slots"])
        realized = int(source["realized_requester_present_slots"])
        retained = int(source["retained_after_contest_slots"])
        attached_with_requester = int(source["response_attached_with_realized_requester_slots"])
        retained_with_requester = int(source["retained_after_contest_with_requester_slots"])
        row["response_attached_fraction"] = float(attached / slots) if slots else None
        row["retention_fraction_given_attached"] = float(retained / attached) if attached else None
        row["retention_fraction_given_realized_requester_and_attached"] = (
            float(retained_with_requester / attached_with_requester)
            if attached_with_requester
            else None
        )
        row["mean_responder_resource_gain_per_slot"] = (
            float(source["responder_resource_gain_total"]) / slots if slots else None
        )
        row["mean_responder_integrity_loss_per_slot"] = (
            float(source["responder_integrity_loss_total"]) / slots if slots else None
        )
        row["mean_requester_integrity_loss_per_realized_requester"] = (
            float(source["requester_integrity_loss_total"]) / realized if realized else None
        )
        buckets[key] = row
    return {
        "schema": "observer-response-physical-leverage-v1",
        "subject_visible": False,
        "policy_consumer": False,
        "subject_graph_consumer": False,
        "random_stream_consumer": False,
        "reward_or_value_semantics": False,
        "buckets": buckets,
    }


def _temporal_basis_structure_audit(sim: Simulation) -> dict[str, Any]:
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("F1 temporal basis audit requires SubjectVM storage")
    rows = np.flatnonzero(storage.occupied).astype(np.int32)
    if rows.size:
        node_mask = storage.node_expressed[rows] & ((storage.node_plasticity_flags[rows] & LOCAL_ELIGIBILITY_FLAG) != 0)
        edge_mask = storage.edge_expressed[rows] & ((storage.plasticity_flags[rows] & LOCAL_ELIGIBILITY_FLAG) != 0)
        node_mix = storage.node_eligibility_temporal_mix[rows][node_mask].astype(np.float64)
        edge_mix = storage.edge_eligibility_temporal_mix[rows][edge_mask].astype(np.float64)
    else:
        node_mix = np.empty(0, dtype=np.float64)
        edge_mix = np.empty(0, dtype=np.float64)
    values = np.concatenate((node_mix, edge_mix))
    slow_decay = float(storage.cfg.eligibility.decay)
    fast_decay = slow_decay**2
    # Generic age-1/age-2 basis signatures are [d, d^2] and [d^2, d^4].
    # Their non-zero determinant proves that adjacent elapsed times are
    # linearly distinguishable without storing a phase/event label.
    adjacent_age_basis_abs_determinant = abs(
        slow_decay * (fast_decay**2) - (slow_decay**2) * fast_decay
    )
    return {
        "schema": "f1-role-neutral-temporal-basis-structure-audit-v1",
        "eligibility_temporal_basis_schema": storage.cfg.eligibility.temporal_basis_schema,
        "slow_decay": slow_decay,
        "fast_decay": fast_decay,
        "adjacent_age_basis_abs_determinant": float(adjacent_age_basis_abs_determinant),
        "adjacent_age_basis_linearly_independent": bool(adjacent_age_basis_abs_determinant > 0.0),
        "temporal_mix_clip": float(storage.cfg.eligibility.temporal_mix_clip),
        "active_carriers": int(values.size),
        "nonzero_temporal_mix_carriers": int(np.count_nonzero(values)),
        "positive_temporal_mix_carriers": int(np.count_nonzero(values > 0.0)),
        "negative_temporal_mix_carriers": int(np.count_nonzero(values < 0.0)),
        "temporal_mix_abs_sum": float(np.sum(np.abs(values), dtype=np.float64)),
        "temporal_mix_abs_max": float(np.max(np.abs(values))) if values.size else 0.0,
        "subject_visible": False,
        "policy_consumer": False,
        "reward_or_value_semantics": False,
        "phase_or_event_identity": False,
    }


def _feedback_structure_coordinate_audit(sim: Simulation) -> dict[str, Any]:
    """Observer-only structural audit of graph-visible feedback coordinates.

    This reuses the same coordinate partition already exercised by FB-I5/FB-M1
    instead of inventing a new selector. It does not ask whether a coordinate is
    good/bad; it only reports whether surviving hereditary feedback paths cover
    previous-Action, Objective-Fact, or delayed interaction-carrier coordinates
    and which ordinary Action output node those direct paths can reach.
    """

    storage = sim.subject_vm.storage
    rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
    classes = (
        "previous_action",
        "objective_fact",
        "interaction_presence",
        "interaction_signed_delta",
        "other",
    )
    counts = {name: 0 for name in classes}
    nonzero_gate_counts = {name: 0 for name in classes}
    abs_gate_mass = {name: 0.0 for name in classes}
    direct_output_abs_mass = {name: [0.0] * len(Action) for name in classes}
    output_local_plasticity_count = [0] * len(Action)
    output_local_plasticity_abs_gate_mass = [0.0] * len(Action)
    if storage is None or rows.size == 0:
        return {
            "schema": "f1-feedback-structure-coordinate-audit-v1",
            "alive": int(rows.size),
            "path_count_by_coordinate_class": counts,
            "nonzero_gate_path_count_by_coordinate_class": nonzero_gate_counts,
            "abs_feedback_gate_mass_by_coordinate_class": abs_gate_mass,
            "direct_feedback_to_action_output_abs_mass": direct_output_abs_mass,
            "output_node_local_plasticity_count_by_action": output_local_plasticity_count,
            "output_node_local_plasticity_abs_gate_mass_by_action": output_local_plasticity_abs_gate_mass,
            "subject_visible": False,
            "policy_consumer": False,
            "subject_graph_consumer": False,
            "reward_or_value_semantics": False,
        }

    interaction_start = int(SUBJECT_VM_FEEDBACK_EVENT_WIDTH)
    interaction_stop = interaction_start + int(
        storage.cfg.feedback_ingress.interaction_event_slots
    ) * int(SUBJECT_VM_INTERACTION_EVENT_CARRIER_WIDTH)

    def classify(port: int) -> str:
        if 0 <= port < int(SUBJECT_VM_FEEDBACK_ACTION_WIDTH):
            return "previous_action"
        if int(SUBJECT_VM_FEEDBACK_ACTION_WIDTH) <= port < int(SUBJECT_VM_FEEDBACK_EVENT_WIDTH):
            return "objective_fact"
        if interaction_start <= port < interaction_stop:
            relative = port - interaction_start
            return "interaction_presence" if relative % int(SUBJECT_VM_INTERACTION_EVENT_CARRIER_WIDTH) == 0 else "interaction_signed_delta"
        return "other"

    for row in rows.tolist():
        for node in np.flatnonzero(storage.node_expressed[row]).tolist():
            output = int(storage.node_output_port[row, node])
            if 0 <= output < len(Action) and (
                int(storage.node_plasticity_flags[row, node]) & int(LOCAL_ELIGIBILITY_FLAG)
            ):
                output_local_plasticity_count[output] += 1
                output_local_plasticity_abs_gate_mass[output] += abs(
                    float(storage.node_eligibility_gate[row, node])
                    * float(storage.node_output_gate[row, node])
                )
            port = int(storage.node_feedback_port[row, node])
            if port < 0:
                continue
            name = classify(port)
            gate = float(storage.node_feedback_gate[row, node])
            counts[name] += 1
            abs_gate_mass[name] += abs(gate)
            if gate != 0.0:
                nonzero_gate_counts[name] += 1
            if 0 <= output < len(Action):
                direct_output_abs_mass[name][output] += abs(
                    gate * float(storage.node_output_gate[row, node])
                )

    return {
        "schema": "f1-feedback-structure-coordinate-audit-v1",
        "alive": int(rows.size),
        "path_count_by_coordinate_class": counts,
        "nonzero_gate_path_count_by_coordinate_class": nonzero_gate_counts,
        "abs_feedback_gate_mass_by_coordinate_class": abs_gate_mass,
        "direct_feedback_to_action_output_abs_mass": direct_output_abs_mass,
        "output_node_local_plasticity_count_by_action": output_local_plasticity_count,
        "output_node_local_plasticity_abs_gate_mass_by_action": output_local_plasticity_abs_gate_mass,
        "subject_visible": False,
        "policy_consumer": False,
        "subject_graph_consumer": False,
        "reward_or_value_semantics": False,
    }


def _learning_structure_diversity(sim: Simulation) -> dict[str, Any]:
    storage = sim.subject_vm.storage
    rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
    if storage is None or rows.size == 0:
        return {
            "distinct_learning_structure_signatures": 0,
            "largest_learning_structure_signature_members": 0,
            "largest_learning_structure_signature_fraction": 0.0,
        }
    counts: dict[bytes, int] = {}
    for row in rows.tolist():
        word = b"".join((
            # Generic recurrent dynamics are part of the heritable learning
            # structure in F1-v5, not a frozen experiment scaffold.
            storage.node_operator_id[row].tobytes(),
            storage.node_activation_phase[row].tobytes(),
            storage.node_output_port[row].tobytes(),
            storage.edge_source[row].tobytes(),
            storage.edge_target[row].tobytes(),
            storage.edge_delay[row].tobytes(),
            storage.edge_forward_gate[row].tobytes(),
            storage.edge_bandwidth[row].tobytes(),
            storage.node_feedback_port[row].tobytes(),
            storage.node_feedback_gate[row].tobytes(),
            storage.node_plasticity_flags[row].tobytes(),
            storage.node_eligibility_gate[row].tobytes(),
            storage.plasticity_flags[row].tobytes(),
            storage.edge_eligibility_gate[row].tobytes(),
        ))
        counts[word] = counts.get(word, 0) + 1
    largest = max(counts.values(), default=0)
    return {
        "distinct_learning_structure_signatures": len(counts),
        "largest_learning_structure_signature_members": int(largest),
        "largest_learning_structure_signature_fraction": float(largest / rows.size),
    }


def _trajectory_snapshot(sim: Simulation, *, cycle: int) -> dict[str, Any]:
    return {
        "cycle": int(cycle),
        "world_tick": int(sim.tick),
        "lineage_health": _lineage_health(sim),
        "phenotype": _phenotype_metrics(sim),
        "learning_structure_diversity": _learning_structure_diversity(sim),
        "feedback_structure_coordinate_audit": _feedback_structure_coordinate_audit(sim),
        "births": int(sim.total_births),
        "deaths": int(sim.total_deaths),
        "topology_mutation_accounting": asdict(sim.subject_vm.topology_evolution_accounting),
        "feedback_mutation_accounting": asdict(sim.subject_vm.feedback_ingress_accounting),
        "plasticity_mutation_accounting": asdict(sim.subject_vm.feedback_plasticity_accounting),
    }


def _run_arm(*, seed: int, arm: str, output_root: Path, p: Parameters) -> dict[str, Any]:
    if arm not in ARMS:
        raise ValueError(f"unknown F1 arm: {arm}")
    intact = arm == ARMS[0]
    cfg = _formal_cfg(seed=seed, p=p)
    requested_backend = _backend_for_founders(p.founders)
    sim = Simulation(cfg, output_root / f"{seed}_{arm}", backend=requested_backend)
    initial = np.flatnonzero(sim.entities.alive).astype(np.int32)
    # Equal detection support.  The inherited linear-policy strategy slice is
    # deliberately neutralized: otherwise founder-specific static Action biases
    # are a direct shortcut around the feedback-learning route.
    sim.entities.genotype[initial, 0] = np.float32(1.0)
    sim.entities.information_store[initial] = np.float32(1.0)
    initial_strategy_shortcut_audit = _neutralize_inherited_strategy_shortcut(sim, initial)
    standing = _prime_learning_standing_variation(sim, initial, seed=seed, p=p)
    starting = _phenotype_metrics(sim)
    initial_temporal_basis_structure_audit = _temporal_basis_structure_audit(sim)
    initial_lineage_health = _lineage_health(sim)
    minimum_alive = int(initial_lineage_health["alive"])
    minimum_living_lineages = int(initial_lineage_health["living_lineages"])
    maximum_lineage_fraction = float(initial_lineage_health["largest_lineage_fraction"])
    trajectory = [_trajectory_snapshot(sim, cycle=0)]
    write_cut_reverted_l1 = 0.0

    store = sim.environment.object_store
    custody = sim.environment.object_custody_system
    staging_geometry_audit = _staging_geometry_audit(sim)
    if not bool(staging_geometry_audit["contact_clear"]):
        raise RuntimeError(
            "F1 helper staging point overlaps ordinary object contact geometry"
        )
    response_actions_high = np.zeros(len(Action), dtype=np.int64)
    response_actions_low = np.zeros(len(Action), dtype=np.int64)
    response_modes_high = np.zeros(3, dtype=np.int64)  # free/contained/exposed after response
    response_modes_low = np.zeros(3, dtype=np.int64)
    scheduled_contests = 0
    quiet_slots = 0
    role_words: list[str] = []
    original_responder_resource_gain = 0.0
    post_contest_carrier_resource_gain = 0.0
    material_reset_events = 0
    contest_regime_high_cycles = 0
    contest_regime_low_cycles = 0
    response_leverage_raw = _new_response_leverage_audit()
    response_policy_readout_raw = _new_policy_readout_audit()
    feedback_modulation_raw = _new_feedback_modulation_audit()
    feedback_modulation_specificity_raw = _new_feedback_modulation_specificity_audit()
    acquired_parameter_mediation_raw = _new_acquired_parameter_mediation_audit()
    phase_physical_delta_raw = _new_phase_physical_delta_audit()
    temporal_eligibility_mixing_raw = _new_temporal_eligibility_mixing_audit()
    policy_decision_eligibility_raw = _new_policy_decision_eligibility_audit()
    response_cause_persistence_raw = _new_response_cause_persistence_audit()

    for cycle in range(p.cycles):
        high = _regime_high(seed, cycle, p)
        contest_regime_high_cycles += int(high)
        contest_regime_low_cycles += int(not high)
        responders, requesters = _role_ids(
            sim, seed=seed, cycle=cycle, count=p.objects_per_cycle
        )
        role_words.append(
            f"{cycle}:{int(high)}:R={','.join(map(str, responders))}:Q={','.join(map(str, requesters))}"
        )

        # Response phase: no requester is physically present.  Thus the current
        # contest regime has no same-tick partner cue.  Every Action remains in
        # ordinary policy competition; only REST/SIGNAL have existing custody
        # transitions, the other six retain their normal semantics.
        _stage_far(sim)
        _refill_once(sim, p)
        material_reset_events += int(store.count)
        for index in range(store.count):
            oid = int(store.object_id[index])
            if int(store.carrier_entity_id[index]) != 0:
                custody.stage_release(store, object_id=oid)
            x, y = _object_position(index, store.count)
            store.x[index] = np.float32(x)
            store.y[index] = np.float32(y)
        for index, entity_id in enumerate(responders):
            row = _row_for_id(sim, entity_id)
            if row is not None:
                x, y = _object_position(index, store.count)
                sim.entities.x[row] = np.float32(x)
                sim.entities.y[row] = np.float32(y)
        pre_active = np.flatnonzero(sim.entities.alive).astype(np.int32)
        pre_entity_ids = sim.entities.entity_id[pre_active].copy()
        _observe_acquired_parameter_mediation(
            acquired_parameter_mediation_raw, sim, responder_ids=responders
        )
        pre_response_eligibility = _eligibility_snapshot_by_entity(sim, responders)
        phase_before = _physical_audit_snapshot(sim)
        sim.step()
        _observe_policy_decision_eligibility(policy_decision_eligibility_raw, sim)
        post_response_eligibility = _eligibility_snapshot_by_entity(sim, responders)
        _record_phase_physical_delta(
            phase_physical_delta_raw, phase="response", before=phase_before,
            after=_physical_audit_snapshot(sim),
        )
        _observe_feedback_modulation(feedback_modulation_raw, sim, phase="response")
        _observe_policy_readout(
            response_policy_readout_raw,
            sim,
            pre_entity_ids=pre_entity_ids,
            responder_ids=responders,
            cycle=cycle,
        )
        if not intact:
            write_cut_reverted_l1 += _clear_acquired_write(sim)
        phase_lineage = _lineage_health(sim)
        minimum_alive = min(minimum_alive, int(phase_lineage["alive"]))
        minimum_living_lineages = min(
            minimum_living_lineages, int(phase_lineage["living_lineages"])
        )
        maximum_lineage_fraction = max(
            maximum_lineage_fraction, float(phase_lineage["largest_lineage_fraction"])
        )
        counts = _response_action_counts(sim, pre_active, pre_entity_ids, responders)
        if high:
            response_actions_high += np.asarray(counts, dtype=np.int64)
        else:
            response_actions_low += np.asarray(counts, dtype=np.int64)
        modes = response_modes_high if high else response_modes_low
        cycle_leverage: list[dict[str, Any]] = []
        regime_name = "high" if high else "low"
        for index in range(min(len(responders), store.count)):
            mode = int(store.custody_mode[index])
            if mode == int(ObjectCustodyMode.ATTACHED_CONTAINED):
                modes[1] += 1
            elif mode == int(ObjectCustodyMode.ATTACHED_EXPOSED):
                modes[2] += 1
            else:
                modes[0] += 1
            mode_name = _custody_mode_name(mode)
            key = f"{regime_name}:{mode_name}"
            bucket = response_leverage_raw[key]
            bucket["response_slots"] = int(bucket["response_slots"]) + 1
            responder_id = int(responders[index])
            requester_id = int(requesters[index]) if index < len(requesters) else 0
            response_attached = int(store.carrier_entity_id[index]) == responder_id
            if response_attached:
                bucket["response_attached_slots"] = int(bucket["response_attached_slots"]) + 1
            scheduled = bool(_contest_slot(seed, cycle, index, p))
            if scheduled:
                bucket["scheduled_contest_slots"] = int(bucket["scheduled_contest_slots"]) + 1
            cycle_leverage.append({
                "index": int(index),
                "key": key,
                "responder_id": responder_id,
                "requester_id": requester_id,
                "response_attached": bool(response_attached),
                "scheduled": scheduled,
            })

        response_custody_provenance = _response_custody_provenance_by_object(
            sim, responders
        )

        # Contest phase: requesters are staged only after the response Action.
        # The object-slot schedule depends only on seed/cycle/index, not on any
        # subject phenotype, outcome or lineage performance.
        _stage_far(sim)
        # Preserve CAT-R0's already-qualified fixed material flux per world
        # tick.  This reset is population-independent and occurs before the
        # ordinary contest owner runs; it does not depend on phenotype/action.
        _refill_once(sim, p)
        material_reset_events += int(store.count)
        for index, entity_id in enumerate(requesters):
            if index >= store.count:
                quiet_slots += 1
                continue
            # Keep the current carrier at the object's pre-staging location on
            # every slot.  Otherwise _stage_far() followed by custody sync would
            # drag quiet-slot attached objects to the common far point and turn
            # the later access phase into an accidental many-actor contest.
            x = float(store.x[index])
            y = float(store.y[index])
            carrier_id = int(store.carrier_entity_id[index])
            carrier_row = _row_for_id(sim, carrier_id) if carrier_id else None
            if carrier_row is not None:
                sim.entities.x[carrier_row] = np.float32(x)
                sim.entities.y[carrier_row] = np.float32(y)
            if not _contest_slot(seed, cycle, index, p):
                quiet_slots += 1
                continue
            scheduled_contests += 1
            row = _row_for_id(sim, entity_id)
            if row is None:
                continue
            sim.entities.x[row] = np.float32(x)
            sim.entities.y[row] = np.float32(y)
        for observation in cycle_leverage:
            responder_row = _row_for_id(sim, int(observation["responder_id"]))
            requester_row = _row_for_id(sim, int(observation["requester_id"]))
            requester_present = bool(observation["scheduled"] and requester_row is not None)
            observation["requester_present"] = requester_present
            observation["responder_integrity_before_contest"] = (
                None if responder_row is None else float(sim.entities.integrity[responder_row])
            )
            observation["requester_integrity_before_contest"] = (
                None if requester_row is None else float(sim.entities.integrity[requester_row])
            )
            if requester_present:
                bucket = response_leverage_raw[str(observation["key"])]
                bucket["realized_requester_present_slots"] = (
                    int(bucket["realized_requester_present_slots"]) + 1
                )
        sim.environment.sync_object_custody(sim.entities)
        phase_before = _physical_audit_snapshot(sim)
        sim.step()
        _observe_policy_decision_eligibility(policy_decision_eligibility_raw, sim)
        post_contest_eligibility = _eligibility_snapshot_by_entity(sim, responders)
        _record_response_cause_persistence(
            response_cause_persistence_raw,
            sim,
            response_provenance=response_custody_provenance,
        )
        temporal_credit_decomposition = _record_temporal_eligibility_mixing(
            temporal_eligibility_mixing_raw,
            sim,
            pre_response=pre_response_eligibility,
            post_response=post_response_eligibility,
            post_contest=post_contest_eligibility,
        )
        _record_phase_physical_delta(
            phase_physical_delta_raw, phase="contest", before=phase_before,
            after=_physical_audit_snapshot(sim),
        )
        _observe_feedback_modulation(feedback_modulation_raw, sim, phase="contest")
        if not intact:
            write_cut_reverted_l1 += _clear_acquired_write(sim)
        phase_lineage = _lineage_health(sim)
        minimum_alive = min(minimum_alive, int(phase_lineage["alive"]))
        minimum_living_lineages = min(
            minimum_living_lineages, int(phase_lineage["living_lineages"])
        )
        maximum_lineage_fraction = max(
            maximum_lineage_fraction, float(phase_lineage["largest_lineage_fraction"])
        )
        for observation in cycle_leverage:
            index = int(observation["index"])
            bucket = response_leverage_raw[str(observation["key"])]
            responder_id = int(observation["responder_id"])
            requester_id = int(observation["requester_id"])
            current_carrier = int(store.carrier_entity_id[index]) if index < store.count else 0
            if bool(observation["response_attached"]):
                if bool(observation.get("requester_present", False)):
                    bucket["response_attached_with_realized_requester_slots"] = (
                        int(bucket["response_attached_with_realized_requester_slots"]) + 1
                    )
                if current_carrier == responder_id:
                    bucket["retained_after_contest_slots"] = (
                        int(bucket["retained_after_contest_slots"]) + 1
                    )
                    if bool(observation.get("requester_present", False)):
                        bucket["retained_after_contest_with_requester_slots"] = (
                            int(bucket["retained_after_contest_with_requester_slots"]) + 1
                        )
                else:
                    bucket["lost_after_contest_slots"] = (
                        int(bucket["lost_after_contest_slots"]) + 1
                    )
                    if bool(observation.get("requester_present", False)):
                        bucket["lost_after_contest_with_requester_slots"] = (
                            int(bucket["lost_after_contest_with_requester_slots"]) + 1
                        )
            if requester_id > 0 and current_carrier == requester_id:
                bucket["requester_became_carrier_slots"] = (
                    int(bucket["requester_became_carrier_slots"]) + 1
                )
            responder_row = _row_for_id(sim, responder_id)
            requester_row = _row_for_id(sim, requester_id) if requester_id else None
            responder_before = observation.get("responder_integrity_before_contest")
            requester_before = observation.get("requester_integrity_before_contest")
            if responder_row is not None and responder_before is not None:
                bucket["responder_integrity_loss_total"] = float(
                    bucket["responder_integrity_loss_total"]
                ) + max(0.0, float(responder_before) - float(sim.entities.integrity[responder_row]))
                observation["responder_resource_before_access"] = float(
                    np.sum(sim.entities.resource_store[responder_row], dtype=np.float64)
                )
            else:
                observation["responder_resource_before_access"] = None
            if requester_row is not None and requester_before is not None:
                bucket["requester_integrity_loss_total"] = float(
                    bucket["requester_integrity_loss_total"]
                ) + max(0.0, float(requester_before) - float(sim.entities.integrity[requester_row]))

        # Access phase: no requester is staged.  Remaining object material is
        # not transferred by a helper; ordinary OI1 alone may move it into the
        # carrier's resource store.  This is the causal lifecycle benefit seam
        # missing from CAT-R0 source-health.
        _stage_far(sim)
        # F1 uses a third ordinary world tick for post-contest access.  Refill
        # here as well so adding that causal observation phase does not dilute
        # the world's material flux relative to CAT-R0.
        _refill_once(sim, p)
        material_reset_events += int(store.count)
        before_by_carrier: dict[int, float] = {}
        original_responder_by_carrier: dict[int, int] = {}
        for index, responder_id in enumerate(responders):
            if index >= store.count:
                continue
            carrier_id = int(store.carrier_entity_id[index])
            carrier_row = _row_for_id(sim, carrier_id) if carrier_id else None
            if carrier_row is None:
                continue
            # Stage only the ordinary current carrier for post-contest access.
            # The original responder is not teleported to the object if it no
            # longer carries it, so the access seam cannot grant a study-helper
            # recovery after losing physical custody.
            x = float(store.x[index])
            y = float(store.y[index])
            sim.entities.x[carrier_row] = np.float32(x)
            sim.entities.y[carrier_row] = np.float32(y)
            before_by_carrier[carrier_id] = float(
                np.sum(sim.entities.resource_store[carrier_row], dtype=np.float64)
            )
            original_responder_by_carrier[carrier_id] = int(responder_id)
        access_precarrier_by_object = {
            int(store.object_id[index]): int(store.carrier_entity_id[index])
            for index in range(store.count)
        }
        access_staged_carriers = set(before_by_carrier)
        access_storage = sim.subject_vm.storage
        access_entity_by_row = (
            {}
            if access_storage is None
            else {
                int(row): int(access_storage.owner_entity_id[row])
                for row in np.flatnonzero(access_storage.occupied).tolist()
            }
        )
        sim.environment.sync_object_custody(sim.entities)
        modulation_capture_rows = _due_interaction_feedback_rows(sim)
        modulation_pre_storage = (
            None
            if modulation_capture_rows.size == 0 or sim.subject_vm.storage is None
            else sim.subject_vm.storage.clone()
        )
        phase_before = _physical_audit_snapshot(sim)
        _, modulation_contribution_trace = _step_with_activation_capture(
            sim, modulation_capture_rows
        )
        _observe_policy_decision_eligibility(policy_decision_eligibility_raw, sim)
        _record_phase_physical_delta(
            phase_physical_delta_raw, phase="access", before=phase_before,
            after=_physical_audit_snapshot(sim),
        )
        access_bucket = phase_physical_delta_raw["access"]
        for result in sim.last_subject_object_custody_action_results or ():
            if (
                not result.success
                and result.contested
                and result.failure == ObjectCustodyTransitionFailure.CONTESTED_ACCESS_LOST
            ):
                actor = int(result.actor_entity_id)
                precarrier = int(access_precarrier_by_object.get(int(result.object_id), 0))
                if actor == precarrier and actor != 0:
                    access_bucket["custody_loss_actor_was_target_precarrier"] = (
                        int(access_bucket["custody_loss_actor_was_target_precarrier"]) + 1
                    )
                elif actor in access_staged_carriers:
                    access_bucket["custody_loss_actor_was_any_staged_carrier"] = (
                        int(access_bucket["custody_loss_actor_was_any_staged_carrier"]) + 1
                    )
                else:
                    access_bucket["custody_loss_actor_was_not_staged_carrier"] = (
                        int(access_bucket["custody_loss_actor_was_not_staged_carrier"]) + 1
                    )
        _observe_feedback_modulation(feedback_modulation_raw, sim, phase="access")
        _record_feedback_modulation_specificity(
            feedback_modulation_specificity_raw,
            sim,
            pre_storage=modulation_pre_storage,
            contribution_trace=modulation_contribution_trace,
        )
        _record_temporal_credit_update_decomposition(
            temporal_eligibility_mixing_raw,
            sim,
            decomposition=temporal_credit_decomposition,
            access_entity_by_row=access_entity_by_row,
        )
        if not intact:
            write_cut_reverted_l1 += _clear_acquired_write(sim)
        phase_lineage = _lineage_health(sim)
        minimum_alive = min(minimum_alive, int(phase_lineage["alive"]))
        minimum_living_lineages = min(
            minimum_living_lineages, int(phase_lineage["living_lineages"])
        )
        maximum_lineage_fraction = max(
            maximum_lineage_fraction, float(phase_lineage["largest_lineage_fraction"])
        )
        for observation in cycle_leverage:
            bucket = response_leverage_raw[str(observation["key"])]
            responder_id = int(observation["responder_id"])
            responder_row = _row_for_id(sim, responder_id)
            if responder_row is not None:
                bucket["responder_survived_access_slots"] = (
                    int(bucket["responder_survived_access_slots"]) + 1
                )
                before = observation.get("responder_resource_before_access")
                if before is not None:
                    gain = max(
                        0.0,
                        float(np.sum(sim.entities.resource_store[responder_row], dtype=np.float64))
                        - float(before),
                    )
                    bucket["responder_resource_gain_total"] = float(
                        bucket["responder_resource_gain_total"]
                    ) + gain
        for carrier_id, before in before_by_carrier.items():
            row = _row_for_id(sim, carrier_id)
            if row is None:
                continue
            gain = max(
                0.0,
                float(np.sum(sim.entities.resource_store[row], dtype=np.float64)) - before,
            )
            post_contest_carrier_resource_gain += gain
            if int(original_responder_by_carrier[carrier_id]) == int(carrier_id):
                original_responder_resource_gain += gain

        if (cycle + 1) % p.diagnostic_interval_cycles == 0 or cycle + 1 == p.cycles:
            living_for_shortcut_audit = np.flatnonzero(sim.entities.alive).astype(np.int32)
            shortcut_audit = _strategy_shortcut_audit(sim, living_for_shortcut_audit)
            if shortcut_audit["nonzero_gene_count"] != 0:
                raise RuntimeError(
                    "F1 inherited linear-policy shortcut reappeared during ecology"
                )
            trajectory.append(_trajectory_snapshot(sim, cycle=cycle + 1))

    final = _phenotype_metrics(sim)
    final_lineage_health = _lineage_health(sim)
    storage = sim.subject_vm.storage
    assert storage is not None
    living_rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
    final_strategy_shortcut_audit = _strategy_shortcut_audit(sim, living_rows)
    if final_strategy_shortcut_audit["nonzero_gene_count"] != 0:
        raise RuntimeError("F1 final population regained a static inherited-policy shortcut")
    final_lifetime_acquired_delta_l1 = float(
        np.sum(np.abs(storage.node_learned_bias_delta[living_rows]), dtype=np.float64)
        + np.sum(
            np.abs(storage.edge_learned_forward_gate_delta[living_rows]),
            dtype=np.float64,
        )
    )
    interaction = sim.subject_object_interaction_system.audit_payload()
    custody_audit = custody.audit_payload()
    action_counts = [int(x) for x in sim.action_counts.tolist()]
    actions_observed = int(sum(value > 0 for value in action_counts))
    world_ticks = int(p.cycles * 3)
    expected_material_reset_events = world_ticks * p.objects_per_cycle
    observed_material_budget = (
        material_reset_events * 4 * p.material_per_channel_per_object
    )
    expected_material_budget = world_ticks * p.material_budget_per_world_tick
    return {
        "arm": arm,
        "seed": int(seed),
        "cycles": int(p.cycles),
        "world_ticks": world_ticks,
        "requested_backend": requested_backend,
        "execution_backend": str(sim.execution_backend),
        "standing_variation": standing,
        "starting_phenotype": starting,
        "initial_temporal_basis_structure_audit": initial_temporal_basis_structure_audit,
        "final_phenotype": final,
        "final_temporal_basis_structure_audit": _temporal_basis_structure_audit(sim),
        "final_feedback_structure_coordinate_audit": _feedback_structure_coordinate_audit(sim),
        "initial_lineage_health": initial_lineage_health,
        "final_lineage_health": final_lineage_health,
        "trajectory": trajectory,
        "minimum_alive_observed": int(minimum_alive),
        "minimum_living_lineages_observed": int(minimum_living_lineages),
        "maximum_lineage_fraction_observed": float(maximum_lineage_fraction),
        "final_alive": int(np.count_nonzero(sim.entities.alive)),
        "births": int(sim.total_births),
        "deaths": int(sim.total_deaths),
        "action_counts": action_counts,
        "actions_observed": actions_observed,
        "initial_inherited_policy_shortcut_audit": initial_strategy_shortcut_audit,
        "final_inherited_policy_shortcut_audit": final_strategy_shortcut_audit,
        "response_action_counts_high_regime": response_actions_high.tolist(),
        "response_action_counts_low_regime": response_actions_low.tolist(),
        "response_custody_modes_high_regime": response_modes_high.tolist(),
        "response_custody_modes_low_regime": response_modes_low.tolist(),
        "high_regime_cycles": contest_regime_high_cycles,
        "low_regime_cycles": contest_regime_low_cycles,
        "scheduled_contest_slots": int(scheduled_contests),
        "quiet_slots": int(quiet_slots),
        "post_contest_carrier_resource_gain": float(post_contest_carrier_resource_gain),
        "original_responder_resource_gain": float(original_responder_resource_gain),
        "material_reset_events": int(material_reset_events),
        "observed_material_budget": float(observed_material_budget),
        "expected_material_budget": float(expected_material_budget),
        "role_schedule_fingerprint": hashlib.sha256("\n".join(role_words).encode()).hexdigest(),
        "response_physical_leverage_audit": _finalize_response_leverage_audit(
            response_leverage_raw
        ),
        "response_policy_output_differential_audit": _finalize_policy_readout_audit(
            response_policy_readout_raw
        ),
        "feedback_modulation_audit": _finalize_feedback_modulation_audit(
            feedback_modulation_raw
        ),
        "feedback_modulation_specificity_audit": _finalize_feedback_modulation_specificity_audit(
            feedback_modulation_specificity_raw
        ),
        "acquired_parameter_mediation_audit": _finalize_acquired_parameter_mediation_audit(
            acquired_parameter_mediation_raw
        ),
        "phase_physical_delta_audit": phase_physical_delta_raw,
        "staging_geometry_audit": staging_geometry_audit,
        "temporal_eligibility_mixing_audit": _finalize_temporal_eligibility_mixing_audit(
            temporal_eligibility_mixing_raw
        ),
        "sampled_policy_causal_eligibility_audit": _finalize_policy_decision_eligibility_audit(
            policy_decision_eligibility_raw
        ),
        "response_cause_persistence_audit": _finalize_response_cause_persistence_audit(
            response_cause_persistence_raw
        ),
        # Private development-only payload removed by run_development after
        # paired action comparison; never serialized into the result JSON.
        "_response_action_words": list(response_policy_readout_raw["action_words"]),
        "interaction_audit": interaction,
        "custody_audit": custody_audit,
        "topology_evolution_accounting": asdict(sim.subject_vm.topology_evolution_accounting),
        "feedback_accounting": asdict(sim.subject_vm.feedback_ingress_accounting),
        "feedback_plasticity_accounting": asdict(sim.subject_vm.feedback_plasticity_accounting),
        "final_lifetime_acquired_delta_l1": final_lifetime_acquired_delta_l1,
        "plasticity_write_cut_reverted_l1": float(write_cut_reverted_l1),
        "knowledge_policy_influence_enabled": bool(sim.cfg.knowledge.policy_influence_enabled),
        "knowledge_sparse_selection_enabled": bool(sim.cfg.knowledge.sparse_selection_enabled),
        "a7_attribution_binder_used": False,
        "stage3b_association_enabled": sim.cfg.subject_vm.association.schema != "disabled",
        "stage3c_target_binding_enabled": sim.cfg.subject_vm.target_binding.schema != "disabled",
        "scalar_reward_or_value_input": False,
        "study_helper": {
            "standing_variation_is_outcome_free": True,
            "response_phase_has_future_contest_cue": False,
            "contest_schedule_reads_subject_state": False,
            "contest_schedule_reads_population_or_fitness": False,
            "resource_access_after_contest_uses_ordinary_oi1_only": True,
            "access_phase_stages_current_carrier_only": True,
            "quiet_contest_slots_preserve_carrier_object_geometry": True,
            "all_eight_actions_remain_policy_candidates_subject_to_ordinary_masks": True,
            "inherited_linear_policy_strategy_shortcut_neutralized": True,
            "inherited_linear_policy_strategy_mutation_enabled": False,
            "systematic_action_preference_must_come_from_subject_vm_potentials": True,
            "lifetime_acquired_parameter_delta_inherited": False,
            "ecological_learning_structure_mutation_enabled": True,
            "feedback_network_dynamics_evolution_enabled": True,
            "topology_node_expression_mutation_enabled": False,
            "topology_edge_expression_mutation_enabled": False,
            "topology_action_output_identity_mutation_enabled": False,
            "standing_and_ecological_mutation_timescales_separated": True,
            "standing_topology_mutation_probability": p.standing_topology_mutation_probability,
            "ecological_topology_mutation_probability": p.ecological_topology_mutation_probability,
            "standing_feedback_mutation_probability": p.standing_feedback_mutation_probability,
            "ecological_feedback_mutation_probability": p.ecological_feedback_mutation_probability,
            "standing_plasticity_mutation_probability": p.standing_plasticity_mutation_probability,
            "ecological_plasticity_mutation_probability": p.ecological_plasticity_mutation_probability,
            "ecological_mutation_incidence_basis": "project-generic-inherited-policy-per-birth-v1",
            "ecological_mutation_reads_outcome_or_fitness": False,
            "plasticity_write_cut_reverts_after_each_world_step": bool(not intact),
            "plasticity_write_cut_preserves_update_cost": True,
            "experience_density_multiplier": int(p.experience_density_multiplier),
            "experience_density_keeps_per_event_world_consequence_parameters_fixed": True,
            "experience_density_guarantees_aggregate_physical_cost_exposure_fixed": False,
            "experience_density_preserves_total_material_flux": (
                abs(p.material_budget_per_world_tick - 1.6 * (p.founders / 64.0)) <= 1e-12
            ),
            "fixed_material_budget_is_population_independent": (
                material_reset_events == expected_material_reset_events
                and abs(observed_material_budget - expected_material_budget) <= 1e-9
            ),
            "material_flux_matches_scaled_cat_r0_per_world_tick": (
                abs(p.material_budget_per_world_tick - 1.6 * (p.founders / 64.0)) <= 1e-12
            ),
            "material_flux_per_founder_matches_cat_r0": (
                abs((p.material_budget_per_world_tick / p.founders) - (1.6 / 64.0)) <= 1e-12
            ),
            "response_physical_leverage_audit_subject_visible": False,
            "response_physical_leverage_audit_policy_consumer": False,
            "response_physical_leverage_audit_subject_graph_consumer": False,
            "response_policy_output_differential_audit_subject_visible": False,
            "response_policy_output_differential_audit_policy_consumer": False,
            "feedback_modulation_audit_subject_visible": False,
            "feedback_modulation_audit_policy_consumer": False,
            "feedback_modulation_specificity_audit_subject_visible": False,
            "feedback_modulation_specificity_audit_policy_consumer": False,
            "feedback_modulation_specificity_audit_changes_runtime_state": False,
            "acquired_parameter_mediation_audit_subject_visible": False,
            "acquired_parameter_mediation_audit_policy_consumer": False,
            "phase_physical_delta_audit_subject_visible": False,
            "staging_geometry_audit_subject_visible": False,
            "staging_geometry_contact_clear": bool(staging_geometry_audit["contact_clear"]),
            "temporal_eligibility_mixing_audit_subject_visible": False,
            "temporal_eligibility_mixing_audit_changes_eligibility_state": False,
            "sampled_policy_decision_eligibility_enabled": bool(
                sim.subject_vm.policy_decision_eligibility_enabled
            ),
            "feedback_plasticity_eligibility_source_schema": (
                sim.cfg.subject_vm.feedback_plasticity.eligibility_source_schema
            ),
            "sampled_policy_causal_eligibility_sampled_action_fact_consumer": True,
            "sampled_policy_causal_eligibility_current_policy_reentry_consumer": False,
            "sampled_policy_causal_eligibility_world_outcome_consumer": False,
            "sampled_policy_causal_eligibility_feedback_consumer": False,
            "sampled_policy_causal_eligibility_phase_or_event_identity": False,
            "sampled_policy_causal_eligibility_reward_or_value_semantics": False,
            "response_cause_persistence_audit_subject_visible": False,
            "response_cause_persistence_audit_policy_consumer": False,
            "phase_physical_delta_audit_policy_consumer": False,
            "feedback_structure_coordinate_audit_subject_visible": False,
            "feedback_structure_coordinate_audit_policy_consumer": False,
        },
    }


def run_development(
    *,
    seeds: tuple[int, ...],
    output: Path,
    cycles: int,
    max_workers: int,
    population_scale: int = 1,
    experience_density_multiplier: int = 1,
) -> dict[str, Any]:
    if population_scale not in (1, 2, 4, 8):
        raise ValueError("F1 development population_scale must be 1, 2, 4 or 8")
    if experience_density_multiplier not in (1, 2):
        raise ValueError("F1 development experience_density_multiplier must be 1 or 2")
    p = replace(
        Parameters(),
        cycles=int(cycles),
        founders=64 * int(population_scale),
        max_entities=192 * int(population_scale),
        objects_per_cycle=(16 * int(population_scale) * int(experience_density_multiplier)),
        material_per_channel_per_object=(0.025 / int(experience_density_multiplier)),
        experience_density_multiplier=int(experience_density_multiplier),
    )
    p.validate()
    if max_workers < 1:
        raise ValueError("max_workers must be positive")
    jobs = [(seed, arm) for seed in seeds for arm in ARMS]

    def _job(job: tuple[int, str]) -> dict[str, Any]:
        seed, arm = job
        return _run_arm(seed=seed, arm=arm, output_root=output.parent / f"{output.stem}_runtime", p=p)

    # ProcessPool requires a module-level callable on spawn platforms, so keep
    # development serialization unless caller asks for >1 and use the wrapper
    # below through starmap-like tuples.
    if max_workers == 1:
        records = [_job(job) for job in jobs]
    else:
        worker_jobs = [(seed, arm, str(output.parent / f"{output.stem}_runtime"), asdict(p)) for seed, arm in jobs]
        with ProcessPoolExecutor(max_workers=min(max_workers, len(worker_jobs))) as pool:
            records = list(pool.map(_development_worker, worker_jobs))
    records.sort(key=lambda row: (int(row["seed"]), str(row["arm"])))
    by_seed: dict[str, dict[str, Any]] = {}
    for seed in seeds:
        pair = {row["arm"]: row for row in records if int(row["seed"]) == int(seed)}
        intact = pair[ARMS[0]]
        cut = pair[ARMS[1]]
        def _action_map_from_words(words: list[str]) -> dict[tuple[int, int], int]:
            parsed: dict[tuple[int, int], int] = {}
            for word in words:
                cycle_text, entity_text, action_text = str(word).split(":", 2)
                parsed[(int(cycle_text), int(entity_text))] = int(action_text)
            return parsed

        intact_actions = _action_map_from_words(intact["_response_action_words"])
        cut_actions = _action_map_from_words(cut["_response_action_words"])
        shared_slots = sorted(set(intact_actions) & set(cut_actions))
        paired_action_divergences = sum(
            intact_actions[key] != cut_actions[key] for key in shared_slots
        )
        divergence_by_block: dict[str, dict[str, int | float]] = {}
        block_width = int(p.diagnostic_interval_cycles)
        for block_start in range(0, int(p.cycles), block_width):
            block_end = min(int(p.cycles), block_start + block_width)
            block_slots = [key for key in shared_slots if block_start <= key[0] < block_end]
            block_divergences = sum(
                intact_actions[key] != cut_actions[key] for key in block_slots
            )
            divergence_by_block[f"{block_start}:{block_end}"] = {
                "shared_slots": int(len(block_slots)),
                "action_divergences": int(block_divergences),
                "divergence_fraction": (
                    float(block_divergences / len(block_slots)) if block_slots else 0.0
                ),
            }
        by_seed[str(seed)] = {
            "intact_minus_cut_final_alive": int(intact["final_alive"]) - int(cut["final_alive"]),
            "intact_minus_cut_births": int(intact["births"]) - int(cut["births"]),
            "intact_minus_cut_original_responder_resource_gain": float(intact["original_responder_resource_gain"]) - float(cut["original_responder_resource_gain"]),
            "intact_lifetime_updates": int(intact["feedback_plasticity_accounting"]["updated_nodes"]) + int(intact["feedback_plasticity_accounting"]["updated_edges"]),
            "intact_l1_delta": float(intact["feedback_plasticity_accounting"]["total_applied_l1_delta"]),
            "both_arms_all_eight_actions_observed": bool(intact["actions_observed"] == len(Action) and cut["actions_observed"] == len(Action)),
            "paired_response_shared_slots": int(len(shared_slots)),
            "paired_response_action_divergences": int(paired_action_divergences),
            "paired_response_action_divergence_fraction": (
                float(paired_action_divergences / len(shared_slots)) if shared_slots else None
            ),
            "intact_only_response_slots": int(len(set(intact_actions) - set(cut_actions))),
            "cut_only_response_slots": int(len(set(cut_actions) - set(intact_actions))),
            "paired_response_divergence_by_cycle_block": divergence_by_block,
        }
    for row in records:
        row.pop("_response_action_words", None)
    payload = {
        "schema": DEVELOPMENT_SCHEMA,
        "stage": STAGE,
        "status": "DEVELOPMENT-NOT-FORMAL",
        "seeds": list(map(int, seeds)),
        "parameters": asdict(p),
        "arms": list(ARMS),
        "records": records,
        "paired_summary": by_seed,
        "claim_boundary": (
            "Development only.  This can diagnose attributable-interaction exposure density, evolvable feedback-network dynamics, standing variation, ordinary physical leverage, static-policy-shortcut removal and whether selector-free lifetime plasticity begins to alter behavior/lifecycle.  It cannot qualify reinforcement learning, attribution, ThoughtEvent credit, propagated knowledge or inherited acquired content."
        ),
    }
    _write_json(output, payload)
    return payload


def _development_worker(job: tuple[int, str, str, dict[str, Any]]) -> dict[str, Any]:
    seed, arm, root, raw = job
    return _run_arm(
        seed=int(seed),
        arm=str(arm),
        output_root=Path(root),
        p=Parameters(**raw),
    )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="F1 catalytic endogenous feedback-network incubation development")
    sub = parser.add_subparsers(dest="command", required=True)
    development = sub.add_parser("development")
    development.add_argument("--output", type=Path, required=True)
    development.add_argument("--cycles", type=int, default=64)
    development.add_argument("--seeds", nargs="*", type=int, default=list(DEVELOPMENT_SEEDS[:2]))
    development.add_argument("--max-workers", type=int, default=1)
    development.add_argument("--population-scale", type=int, choices=(1, 2, 4, 8), default=1)
    development.add_argument("--experience-density", type=int, choices=(1, 2), default=1)
    args = parser.parse_args(argv)
    if args.command == "development":
        result = run_development(
            seeds=tuple(args.seeds),
            output=args.output,
            cycles=args.cycles,
            max_workers=args.max_workers,
            population_scale=args.population_scale,
            experience_density_multiplier=args.experience_density,
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
