from __future__ import annotations

from dataclasses import dataclass, field
import json
import math
from pathlib import Path
from typing import Any

from .subject_vm.config import (
    SUBJECT_VM_EPISTEMIC_INGRESS_WIDTH,
    SubjectVMConfig,
    load_subject_vm_config,
    validate_subject_vm_config,
)
from .subject_vm.ownership import RoutingOwnershipView, validate_routing_ownership


@dataclass(frozen=True)
class RunConfig:
    seed: int
    ticks: int
    metrics_period: int
    checkpoint_period: int
    # Complete action/trajectory records are opt-in.  Keeping the list empty
    # preserves the small, aggregate-only output of the reference runner.
    trajectory_subject_ids: tuple[int, ...] = ()
    # Device harvest planning keeps the same resolution/commit contract.
    # It is enabled for the GPU hybrid path after fixed-seed plan and
    # 100k-entity profiling checks; set false to profile the CPU key builder
    # while retaining the device allocation/commit stages.
    gpu_harvest_conflict_planner: bool = True
    # Scientific mode forbids direct action replacement and opt-in heuristic
    # controllers.  Entertainment mode keeps those mechanisms available for
    # demos without allowing their output to masquerade as scientific data.
    experiment_mode: str = "scientific"
    evolution_evaluation_period: int = 500
    validation_mode: bool = False
    # GPU-capable runs use the hybrid accelerator by default.  CPU remains the
    # deterministic fallback when CUDA/CuPy is unavailable.  The explicit
    # strict-reference mode is retained for diagnostics and historical replay;
    # CPU/GPU semantic validation belongs to the parity suite rather than the
    # production run path.
    gpu_semantics_mode: str = "hybrid-accelerated"
    # CuPy retains freed blocks in its default allocator cache.  A population
    # whose active batch grows every tick can otherwise leave a staircase of
    # obsolete block sizes resident.  The bounded policy releases only unused
    # blocks at end-of-step boundaries; live arrays and world semantics are
    # unaffected.
    gpu_memory_pool_policy: str = "bounded-cache-v1"
    gpu_memory_pool_cache_limit_bytes: int = 536870912
    gpu_memory_pool_trim_period: int = 1
    # Full-world bundles are opt-in because they are larger than the legacy
    # analysis-only NPZ snapshots.  When enabled they use checkpoint_period.
    full_checkpoint_enabled: bool = False
    # Optional exact checkpoint ticks. These complement checkpoint_period and
    # are especially useful for phase-matched multi-seed experiments.
    checkpoint_ticks: tuple[int, ...] = ()
    # Optional observational diagnostics for long multi-seed runs.  These
    # fields never feed back into policy or world state and are disabled by
    # default so archived evolution_progress JSONL remains unchanged.
    long_run_diagnostics_enabled: bool = False
    long_run_diagnostics_schema: str = "disabled"
    # Optional local analysis grid.  This remains purely observational and is
    # disabled by default so archived long-run schemas remain byte-compatible.
    spatial_stress_diagnostics_enabled: bool = False
    spatial_stress_diagnostics_schema: str = "disabled"
    spatial_stress_regions_x: int = 4
    spatial_stress_regions_y: int = 4
    # Analysis-only spatial partition. v1 keeps a fixed region count over
    # normalized world coordinates; scale consequences are published in
    # provenance rather than silently treated as invariant.
    spatial_stress_region_schema: str = "normalized-fixed-count-grid-v1"
    # Optional observational subject-succession diagnostics. The tracker uses
    # stable entity IDs to compare social-group memberships across refreshes;
    # it never changes group labels or candidate-subject graph state.
    subject_structure_diagnostics_enabled: bool = False
    subject_structure_diagnostics_schema: str = "disabled"
    # Optional multiscale environment/subject exposure atlas. Each scale is a
    # normalized fixed-count partition expressed as [regions_x, regions_y].
    # Empty scales keep archived configurations and outputs unchanged.
    environment_atlas_diagnostics_enabled: bool = False
    environment_atlas_diagnostics_schema: str = "disabled"
    environment_atlas_scales: tuple[tuple[int, int], ...] = ()
    # Optional observational diagnostics for within-group functional
    # differentiation.  This records realized harvest, conversion, exchange,
    # signalling and movement contributions without feeding any label or score
    # back into policy, relations, groups, lifecycle or environment.
    group_function_diagnostics_enabled: bool = False
    group_function_diagnostics_schema: str = "disabled"
    group_function_window_ticks: int = 120
    # Optional observational audit for role-neutral reconnaissance pressure.
    # It records whether inherited sensing, signalling and receiver behaviour
    # form a physically useful chain; it never labels roles or feeds policy.
    reconnaissance_diagnostics_enabled: bool = False
    reconnaissance_diagnostics_schema: str = "disabled"
    reconnaissance_window_ticks: int = 120


@dataclass(frozen=True)
class WorldConfig:
    width: float
    height: float
    grid_x: int
    grid_y: int
    initial_entities: int
    max_entities: int
    periodic: bool


@dataclass(frozen=True)
class ResourceFieldComponentConfig:
    """One entity-independent spatiotemporal resource-field component.

    ``traveling-wave-v1`` uses ``wave_vector`` and a signed temporal phase.
    ``moving-province-v1`` uses a periodic Gaussian province whose center
    drifts by ``drift_per_period`` every configured period.  All components
    are normalized to zero spatial mean and unit absolute amplitude before
    their configured amplitude is applied, so they redistribute a channel's
    renewal target rather than silently adding global material.
    """

    schema: str
    amplitude: float
    temporal_period: int
    temporal_phase: float = 0.0
    temporal_direction: int = 1
    wave_vector: tuple[float, float] = (0.0, 0.0)
    center: tuple[float, float] = (0.5, 0.5)
    radius: float = 0.2
    drift_per_period: tuple[float, float] = (0.0, 0.0)


@dataclass(frozen=True)
class EnvironmentObjectConfig:
    """One sparse objective environment object.

    Material coordinates are objective world-state quantities, not subject-visible
    channels or rewards.  Physical fields are descriptive world state.  ENV-B may
    change material coordinates only through the separately declared generic
    process-operator contract.
    """

    object_id: int
    position: tuple[float, float]
    material_state: tuple[float, float, float, float]
    mass: float = 1.0
    temperature: float = 0.0
    integrity: float = 1.0
    mobility: float = 0.0


@dataclass(frozen=True)
class EnvironmentObjectProcessConfig:
    """One low-semantic world/object process declaration for ENV-B."""

    process_id: int
    operator: str
    source_object_id: int
    source_material_channel: int
    target_object_id: int = 0
    target_material_channel: int = 0
    amount_per_tick: float = 0.0
    emission_channel: int = 0
    emission_gain: float = 0.0


@dataclass(frozen=True)
class EnvironmentObjectProcessGateConfig:
    """One objective abiotic opportunity window for an ENV-F process.

    Gates constrain whether a configured world/object process is physically
    available at a tick.  They do not read entity state, fitness, population,
    lineage, or outcome variables.  Multiple gates on one process combine by
    logical AND.
    """

    process_id: int
    field: str
    sample_at: str
    lower_bound: float
    upper_bound: float


@dataclass(frozen=True)
class EnvironmentConfig:
    resource_regeneration: tuple[float, float, float, float]
    resource_capacity: tuple[float, float, float, float]
    season_period: int
    season_amplitude: float
    signal_decay: float
    signal_diffusion: float
    # Legacy propagation is uniform and isotropic.  The opt-in terrain schema
    # changes only physical transport conductance; it does not route or reward
    # semantic content.
    signal_propagation_schema: str = "uniform-isotropic-v1"
    signal_terrain_resistance_fraction: float = 0.0
    # Signal transport is a separate physical layer from locomotion terrain.
    # Archived terrain-resisted propagation remains available, while the
    # independent-openness schema can represent hard-to-traverse but highly
    # visible ridges, easy corridors with poor visibility, fog, canopy, or
    # other communication media without changing movement resistance.
    signal_medium_schema: str = "disabled"
    signal_medium_conductance_fraction: float = 0.0
    signal_openness_floor: float = 1.0
    signal_openness_amplitude: float = 0.0
    signal_openness_period: int = 0
    signal_openness_wave_x: float = 1.0
    signal_openness_wave_y: float = 0.0
    signal_openness_phase_offset: float = 0.0
    # Legacy runs retain the original globally synchronized four-channel
    # resource field.  The heterogeneous schema adds spatial phase offsets
    # without changing the action vocabulary or hard-coding a preferred niche.
    schema: str = "legacy-four-channel-v1"
    resource_temporal_phase_offsets: tuple[float, float, float, float] = (
        0.0, 1.3, 2.6, 3.9
    )
    # Number of additional seasonal cycles across the world in x/y.
    resource_spatial_phase_x: tuple[float, float, float, float] = (0.0, 0.0, 0.0, 0.0)
    resource_spatial_phase_y: tuple[float, float, float, float] = (0.0, 0.0, 0.0, 0.0)
    # D0 orthogonal-resource schema. These fields are inert for legacy and v1
    # heterogeneous environments. Wave vectors are expressed in normalized
    # world cycles, while each channel has its own temporal period, amplitude,
    # and diffusion scale.
    resource_cycle_periods: tuple[int, int, int, int] = (120, 173, 229, 307)
    resource_cycle_amplitudes: tuple[float, float, float, float] = (
        0.55, 0.50, 0.45, 0.40
    )
    resource_primary_wave_vectors: tuple[
        tuple[float, float],
        tuple[float, float],
        tuple[float, float],
        tuple[float, float],
    ] = ((1.0, 0.0), (0.0, 1.0), (1.0, 1.0), (1.0, -1.0))
    resource_secondary_wave_vectors: tuple[
        tuple[float, float],
        tuple[float, float],
        tuple[float, float],
        tuple[float, float],
    ] = ((2.0, 1.0), (1.0, 2.0), (2.0, -1.0), (1.0, -2.0))
    resource_primary_wave_amplitudes: tuple[float, float, float, float] = (
        0.24, 0.22, 0.20, 0.18
    )
    resource_secondary_wave_amplitudes: tuple[float, float, float, float] = (
        0.14, 0.13, 0.12, 0.11
    )
    resource_diffusion_rates: tuple[float, float, float, float] = (
        0.002, 0.006, 0.012, 0.020
    )
    # V5 composable resource geography.  Each channel may combine any number
    # of entity-independent traveling waves and moving provinces.  The empty
    # default is inert and is removed from frozen scientific config identity.
    resource_field_components: tuple[
        tuple[ResourceFieldComponentConfig, ...],
        tuple[ResourceFieldComponentConfig, ...],
        tuple[ResourceFieldComponentConfig, ...],
        tuple[ResourceFieldComponentConfig, ...],
    ] = ((), (), (), ())
    resource_field_baselines: tuple[float, float, float, float] = (
        0.50, 0.50, 0.50, 0.50
    )
    resource_field_floor: float = 0.02
    resource_field_ceiling: float = 0.98
    # V6 composable non-resource abiotic geography.  These fields reuse the
    # same entity-independent zero-mean component grammar as v5 resources.
    abiotic_field_schema: str = "disabled"
    terrain_field_baseline: float = 0.0
    terrain_field_components: tuple[ResourceFieldComponentConfig, ...] = ()
    signal_openness_field_baseline: float = 1.0
    signal_openness_field_components: tuple[ResourceFieldComponentConfig, ...] = ()
    hazard_field_baseline: float = 0.5
    hazard_field_components: tuple[ResourceFieldComponentConfig, ...] = ()
    # ENV-A sparse multi-axis object substrate.  Disabled + empty is exactly
    # inert and stripped from frozen configuration identities.  Object order in
    # source JSON is not semantic; load_config canonicalizes by object_id.
    environment_object_schema: str = "disabled"
    environment_objects: tuple[EnvironmentObjectConfig, ...] = ()
    # ENV-B generic process operators. Disabled + empty preserves the exact
    # identity and inert behavior of ENV-A and all older configurations.
    environment_object_process_schema: str = "disabled"
    environment_object_processes: tuple[EnvironmentObjectProcessConfig, ...] = ()
    # ENV-C execution policy is an implementation/scaling choice over the frozen
    # ENV-B process semantics.  Eager remains the compatibility default.
    environment_object_process_execution_schema: str = "eager-reference-v1"
    # ENV-F objective abiotic opportunity windows.  Disabled + empty is inert.
    # Gates sample the composable abiotic fields at source/target object cells;
    # they never inspect entity, population, lineage, group, or outcome state.
    environment_object_process_gate_schema: str = "disabled"
    environment_object_process_gates: tuple[EnvironmentObjectProcessGateConfig, ...] = ()
    # ENV-E1 world-only material closure contract.  The active schema does not
    # add a new operator; it requires all configured material-changing object
    # processes to form one strongly connected, inventory-conserving cycle.
    environment_material_closure_schema: str = "disabled"
    # ENV-D environment-side partial observation. Disabled defaults are inert.
    # Matrices map objective world/perception features into replaceable carrier
    # coordinates; they do not define Subject Graph ports or semantic labels.
    environment_object_observation_schema: str = "disabled"
    environment_transduction_schema: str = "disabled"
    environment_object_observation_radius: float = 0.0
    environment_object_observation_capacity: int = 0
    environment_field_transduction_matrix: tuple[tuple[float, ...], ...] = ()
    environment_object_transduction_matrix: tuple[tuple[float, ...], ...] = ()
    # ENV-E2 low-semantic Subject/Object interaction ownership seam.  Disabled
    # defaults are inert and stripped from frozen config identity.  Intent
    # production is deliberately not owned by policy or Subject Graph here.
    environment_subject_object_interaction_schema: str = "disabled"
    environment_subject_object_contact_radius: float = 0.0
    environment_subject_object_energy_cost_per_material_unit: float = 0.0
    # ENV-E3 physical object custody/containment/exposure. Social ownership is
    # intentionally absent: carrier_entity_id is a physical relation key only.
    environment_object_custody_schema: str = "disabled"
    environment_object_contained_emission_scale: float = 0.0
    environment_object_contained_structure_scale: float = 0.0
    environment_object_detection_threshold: float = 0.0
    environment_object_contested_access_schema: str = "disabled"
    environment_object_contained_access_base_probability: float = 0.0
    # Compatibility default for active ENV-E3 contested access is 0.5. Disabled
    # configurations keep this field at 0.0 and strip it from config identity.
    environment_object_exposed_access_base_probability: float = 0.0
    environment_object_contested_agility_scale: float = 0.0
    # Objective manipulation/contest settlement costs. These are physical
    # world costs, not reward/value channels. Disabled/default zero remains inert.
    environment_object_custody_transition_energy_cost: float = 0.0
    environment_object_contested_failure_integrity_cost: float = 0.0
    # Per-contained-object carrier maintenance paid each ordinary tick.  This
    # creates an objective protection/exposure trade-off without a reward channel.
    environment_object_contained_maintenance_energy_cost: float = 0.0
    # D1-R structured provinces concentrate each channel into distinct
    # periodic source regions while preserving the channel's global mean
    # renewal scale.  They are environment geometry, not entity or role labels.
    resource_province_centers: tuple[
        tuple[float, float],
        tuple[float, float],
        tuple[float, float],
        tuple[float, float],
    ] = ((0.18, 0.18), (0.82, 0.22), (0.24, 0.80), (0.78, 0.76))
    resource_province_radii: tuple[float, float, float, float] = (
        0.16, 0.18, 0.20, 0.17
    )
    resource_province_contrasts: tuple[float, float, float, float] = (
        0.85, 0.82, 0.80, 0.84
    )
    # Relative intensity of the role-neutral antipodal source/processing copy.
    # D1-R used 0.35.  Raising it redistributes the same global channel mean
    # across multiple equivalent circuits instead of adding material.
    resource_province_secondary_weight: float = 0.35
    resource_processing_province_offsets: tuple[
        tuple[float, float],
        tuple[float, float],
        tuple[float, float],
        tuple[float, float],
    ] = ((0.28, 0.20), (-0.24, 0.26), (0.26, -0.22), (-0.28, -0.24))
    # D3-E opt-in abiotic processing support.  The field reuses the same
    # role-free four-channel wave basis as persistent renewal but is shifted by
    # a quarter cycle.  It carries no material and has no entity, lineage, or
    # group feedback.  A zero amplitude keeps archived configurations inert.
    resource_processing_schema: str = "disabled"
    resource_processing_support_amplitude: float = 0.0
    harvest_channel_multipliers: tuple[float, float, float, float] = (
        1.0, 0.45, 0.25, 0.18
    )
    # Per raw-resource channel effects on: energy, integrity, material,
    # information, fertility.  The matrix is used only by the heterogeneous
    # schema; the legacy branch preserves its historical direct mapping.
    resource_effect_matrix: tuple[
        tuple[float, float, float, float, float],
        tuple[float, float, float, float, float],
        tuple[float, float, float, float, float],
        tuple[float, float, float, float, float],
    ] = (
        (1.0, 0.0, 0.0, 0.0, 0.0),
        (0.0, 0.05, 0.0, 0.0, 0.0),
        (0.0, 0.0, 0.0, 1.0, 0.0),
        (0.0, 0.0, 0.0, 0.0, 1.0),
    )
    hazard_spatial_phase_x: float = 0.0
    hazard_spatial_phase_y: float = 0.0
    hazard_temporal_multiplier: float = 1.0
    hazard_secondary_amplitude: float = 0.0
    # Optional local, decaying physical trace deposited by death events.  It
    # is not a global death oracle: only the local field and its gradient can
    # enter the existing danger observation boundary.
    mortality_trace_schema: str = "disabled"
    mortality_trace_decay: float = 0.0
    mortality_trace_diffusion: float = 0.0
    mortality_trace_deposit: float = 0.0
    mortality_trace_max: float = 1.0
    mortality_trace_observation_weight: float = 0.0
    # Optional low-coupling additive field process. The core passes only a
    # normalized grid and tick and accepts only a scalar hazard contribution;
    # no entity, policy, relation, lineage or knowledge state crosses this
    # boundary. External implementations are registered as trusted plugins.
    environment_process_schema: str = "disabled"
    environment_process_parameters: dict[str, Any] | None = None
    # v0.22 compatibility adapter for the former in-core synthetic moving
    # Gaussian field. New configurations should use environment_process_*.
    moving_hazard_schema: str = "disabled"
    moving_hazard_source_count: int = 0
    moving_hazard_amplitude: float = 0.0
    moving_hazard_radius: float = 0.12
    moving_hazard_speed: float = 0.0
    moving_hazard_phase_offset: float = 0.0
    # Optional non-biological physiological environment.  This adds three
    # independent fields without changing resource identity: local oxygen
    # availability, terrain resistance, and mechanical wear.  The fields are
    # inert unless the explicit schema is enabled.
    physiology_environment_schema: str = "disabled"
    oxygen_floor: float = 1.0
    oxygen_amplitude: float = 0.0
    oxygen_period: int = 311
    oxygen_wave_x: float = 1.0
    oxygen_wave_y: float = -0.5
    oxygen_phase_offset: float = 0.0
    terrain_floor: float = 0.0
    terrain_amplitude: float = 0.0
    terrain_wave_x: float = 0.5
    terrain_wave_y: float = 1.5
    terrain_phase_offset: float = 0.0
    wear_floor: float = 0.0
    wear_amplitude: float = 0.0
    wear_period: int = 419
    wear_wave_x: float = -1.5
    wear_wave_y: float = 0.75
    wear_phase_offset: float = 0.0


REPRODUCTION_GENETIC_EXCHANGE_DISABLED_SCHEMA = "disabled"
REPRODUCTION_GENETIC_EXCHANGE_LOCAL_RECIPROCAL_SCHEMA = (
    "local-reciprocal-accepted-reproduce-hash-greedy-v1"
)
REPRODUCTION_TRANSACTION_INDEPENDENT_SCHEMA = "independent-birth-v1"
REPRODUCTION_TRANSACTION_LOCAL_RECIPROCAL_JOINT_SCHEMA = (
    "local-reciprocal-joint-birth-v1"
)
NATAL_DISPERSAL_DISABLED_SCHEMA = "disabled"
NATAL_DISPERSAL_INHERITED_ENERGY_COSTED_ISOTROPIC_SCHEMA = (
    "inherited-energy-costed-isotropic-natal-dispersal-v1"
)


@dataclass(frozen=True)
class EntityConfig:
    relation_slots: int
    maintenance_cost: float
    movement_cost: float
    signal_cost: float
    share_amount: float
    harvest_rate: float
    reproduction_threshold: float
    reproduction_cost: float
    initial_energy: float
    max_energy: float
    max_age: int
    # Legacy configs use a fixed threshold and dissipative newborn fraction.
    # Conservative schemas transfer explicit parent energy to offspring. The
    # fixed schema is a non-heritable demographic substrate; the inherited
    # schema uses morphology gene 6. ``reproduction_cost`` denotes event
    # overhead and the parent retains the configured reserve after paying
    # overhead plus investment.
    reproduction_schema: str = "legacy-fixed-threshold-loss-v1"
    reproduction_parent_reserve: float = 0.0
    reproduction_investment_levels: tuple[float, ...] = (0.0,)
    # Capacity contention is a model rule, not an execution optimization.
    # Missing fields retain the historical stable-ID ordering so archived
    # configs remain replayable; bundled current configs opt into the neutral
    # stateless rule explicitly.
    reproduction_capacity_arbitration: str = "stable-id-v1"
    # Birth-transaction ownership is distinct from ancestry.  Historical
    # independent births remain the default; the joint schema is default-off.
    reproduction_transaction_schema: str = REPRODUCTION_TRANSACTION_INDEPENDENT_SCHEMA
    # Optional natural genetic exchange is a post-resolution heredity rule.
    # Disabled is exact historical single-parent reproduction.  The first
    # enabled schema pairs only independently accepted local REPRODUCE actors;
    # it does not change ordinary eligibility, capacity or reproduction cost.
    reproduction_genetic_exchange_schema: str = REPRODUCTION_GENETIC_EXCHANGE_DISABLED_SCHEMA
    # Optional birth-stage spatial dispersal is a distinct life-history owner.
    # Disabled is exact historical parent-local placement.  The first enabled
    # schema appends one inherited scalar locus and debits newborn energy for
    # realized isotropic displacement; it never reads mate/genetic identity.
    natal_dispersal_schema: str = NATAL_DISPERSAL_DISABLED_SCHEMA
    natal_dispersal_max_distance: float = 0.0
    natal_dispersal_energy_per_distance: float = 0.0
    # Existing morphology genes 1..4 are activated only by this explicit
    # schema.  Their normalized total budget prevents an all-positive free
    # advantage and turns resource specialization into a genuine trade-off.
    resource_affinity_schema: str = "disabled"
    resource_affinity_strength: float = 0.0
    resource_affinity_min_efficiency: float = 0.25
    resource_affinity_max_efficiency: float = 1.75
    # Harvest requests historically extract every channel at a fixed rate.
    # The explicit selective schema instead spends the same total extraction
    # budget on one locally available channel chosen through inherited affinity.
    harvest_allocation_schema: str = "uniform-channel-rates-v1"
    # Morphology gene 6 can allocate a fixed evidence budget between direct
    # physical hazard and the delayed mortality trace.  It is inert unless the
    # explicit schema is enabled.
    danger_evidence_schema: str = "disabled"
    danger_evidence_strength: float = 0.0
    danger_evidence_min_efficiency: float = 0.25
    danger_evidence_max_efficiency: float = 1.75
    # Morphology gene 7 can select the spatial scale of the existing resource
    # utility gradient. Disabled configs retain the historical radius-one
    # central difference. Larger radii provide broader but less local spatial
    # information and pay separate structure, use, and development costs.
    resource_sensing_schema: str = "disabled"
    resource_sensing_radius_levels: tuple[int, ...] = (1,)
    resource_sensing_maintenance_energy_per_radius: float = 0.0
    resource_sensing_use_energy_per_radius: float = 0.0
    resource_sensing_development_energy_per_radius: float = 0.0
    # D1-T opt-in physical trade-offs.  Disabled defaults preserve archived
    # studies.  Raw stores may burden mobility; simultaneous rival harvest may
    # impose local contest costs; the existing inherited sensing reach may be
    # shared with danger observation without introducing a new gene.
    resource_load_schema: str = "disabled"
    resource_load_speed_penalty_fraction: float = 0.0
    resource_load_movement_energy_fraction: float = 0.0
    resource_contest_schema: str = "disabled"
    resource_contest_energy_cost_per_pressure: float = 0.0
    resource_contest_integrity_damage_per_pressure: float = 0.0
    resource_contest_pressure_retention: float = 0.0
    resource_contest_signal_weight: float = 0.0
    resource_contest_radius_cells: int = 0
    danger_sensing_schema: str = "disabled"
    danger_message_direction_schema: str = "disabled"
    danger_message_direction_weight: float = 0.0


SIGNAL_ACTION_EMISSION_LEGACY_SCHEMA = "legacy-public-plus-direct-v1"
SIGNAL_ACTION_EMISSION_ROLE_NEUTRAL_DIRECT_ONLY_SCHEMA = "role-neutral-direct-only-v1"
DIRECT_MESSAGE_INGRESS_LEGACY_SCHEMA = "legacy-fold-into-semantic-summary-v1"
DIRECT_MESSAGE_INGRESS_SUBJECT_VM_ROLE_NEUTRAL_SCHEMA = "subject-vm-role-neutral-carrier-v1"
SIGNAL_TARGET_SELECTION_FIXED_FIRST_SCHEMA = "fixed-first-sampled-partner-v1"
SIGNAL_TARGET_SELECTION_SUBJECT_VM_SCHEMA = "subject-vm-target-projection-v1"


@dataclass(frozen=True)
class InformationConfig:
    channel_loss: float
    receiver_noise: float
    classification_error: float
    memory_decay: float
    max_signal_delay: int
    direct_message_capacity: int = 16
    source_noise: float = 0.0
    # Action-emission ownership.  Archived/default runs retain the historical
    # public resource/danger/social field plus direct-message side effect.  The
    # opt-in role-neutral mode suppresses those designer-semantic public field
    # emissions and requires Subject-Graph direct carriers.
    signal_action_emission_schema: str = SIGNAL_ACTION_EMISSION_LEGACY_SCHEMA
    # Direct-message receiver ingress.  The historical path folds decoded
    # direct carriers back into the semantic resource/danger/social summary
    # consumed by the inherited policy.  The role-neutral path keeps that
    # semantic summary field-only and publishes direct carriers only to the
    # existing Subject-VM signal-0/1/2 ports.
    direct_message_ingress_schema: str = DIRECT_MESSAGE_INGRESS_LEGACY_SCHEMA
    signal_target_selection_schema: str = SIGNAL_TARGET_SELECTION_FIXED_FIRST_SCHEMA
    # Which physical resource state a SIGNAL action reports.  Archived runs use
    # the pre-action observation; the opt-in v2 path samples the authoritative
    # post-harvest field so implicit depletion competition reaches the resource
    # channel without inventing extra damage.
    resource_signal_observation_schema: str = "pre-action-local-v1"
    # Optional direct-message attenuation through distance and terrain.
    direct_message_propagation_schema: str = "unbounded-direct-v1"
    direct_message_distance_decay_per_cell: float = 0.0
    direct_message_terrain_resistance_fraction: float = 0.0
    # v2 direct transport reads the independent signal-openness layer rather
    # than reusing locomotion terrain.  The legacy terrain field remains exact
    # for archived configs.
    direct_message_medium_resistance_fraction: float = 0.0
    # Field-emission delivery cadence for the current resource/danger/social
    # channels.  A period greater than one is an explicit aggregation delay:
    # events queue until that channel's next flush, while field propagation
    # itself continues at the simulation tick cadence.
    signal_flush_periods: tuple[int, ...] = (1, 1, 1)


KNOWLEDGE_EPISTEMIC_SCHEMA = "dynamic-knowledge-epistemic-v1"
EPISTEMIC_PACKET_DISABLED_SCHEMA = "disabled"
EPISTEMIC_PACKET_SCHEMA = "subject-thought-token-packet-v1"


@dataclass(frozen=True)
class EpistemicPacketConfig:
    """Default-off fixed packet physical/resource contract.

    Token width, quantization clip and wire width are frozen by the packet
    schema and therefore intentionally are not configurable here.
    """

    schema: str = EPISTEMIC_PACKET_DISABLED_SCHEMA
    enabled: bool = False
    send_base_energy_cost: float = 0.0
    send_energy_per_byte: float = 0.0
    receive_energy_per_byte: float = 0.0
    receive_byte_budget_per_tick: int = 0
    damage_probability_per_payload_byte: float = 0.0


@dataclass(frozen=True)
class KnowledgeConfig:
    """Dynamic knowledge-copy settings for K1/K2/K3/K4.

    K3 is separately gated and never changes the meaning of the legacy 128
    inherited linear-policy genes.  K4 is a diagnostic-only candidate-subject
    graph and cannot affect policy or world commits.
    """

    enabled: bool = False
    schema: str = "dynamic-knowledge-k1-v1"
    epistemic_packet: EpistemicPacketConfig = EpistemicPacketConfig()
    initial_content_count: int = 0
    initial_holders_fraction: float = 0.0
    holder_capacity_bytes: int = 0
    encoded_bytes_per_copy: int = 64
    maintenance_energy_per_byte: float = 0.0
    transfer_period: int = 1
    transfer_probability: float = 0.0
    attention_slots_per_tick: int = 1
    transfer_base_energy_cost: float = 0.0
    transfer_energy_per_byte: float = 0.0
    receive_energy_per_byte: float = 0.0
    forget_probability: float = 0.0
    capacity_eviction: str = "oldest-copy-v1"
    log_transfer_events: bool = False

    # K2 local consequence learning.  These fields are inert when disabled.
    learning_enabled: bool = False
    outcome_schema: str = "local-outcome-v1"
    experience_creation_enabled: bool = True
    experience_creation_requires_free_capacity: bool = True
    verification_energy_cost: float = 0.0
    confidence_learning_rate: float = 0.25
    confidence_decay_per_tick: float = 0.0
    initial_experience_confidence: float = 0.25
    max_updates_per_outcome: int = 1
    log_outcome_updates: bool = False

    # K3 sparse local-outcome residuals.  All fields are inert unless the
    # separately versioned policy and knowledge schemas are enabled.
    policy_influence_enabled: bool = False
    policy_residual_schema: str = "sparse-local-outcome-residual-v1"
    policy_min_confidence: float = 0.0
    policy_min_local_samples: int = 1
    policy_sample_saturation: float = 4.0
    policy_unverified_transfer_weight: float = 0.25
    policy_outcome_scales: tuple[float, float, float, float, float] = (1.0, 1.0, 1.0, 1.0, 1.0)
    policy_outcome_clip: float = 1.0
    policy_max_abs_logit_residual: float = 1.0
    log_policy_contributions: bool = False

    # High-extensibility latent knowledge.  Variable-length content payloads
    # are routed through separately versioned inherited quantized L1/L2
    # parameters and publish only to the action-logit residual boundary.
    latent_policy_enabled: bool = False
    latent_schema: str = "variable-latent-knowledge-v1"
    latent_router_schema: str = "quantized-linear-latent-router-v1"
    latent_length_levels: tuple[int, ...] = (4, 8, 16, 32)
    # Width of the deterministic latent projection shared by L1 and L2.
    latent_router_hidden_width: int = 8
    # L2-only inherited MLP width.  The activation is an exact integer hard-tanh.
    latent_router_mlp_hidden_width: int = 8
    latent_router_activation_clip: float = 1.0
    latent_value_quantization_scale: int = 4096
    latent_router_weight_quantization_scale: int = 2048
    latent_outcome_injection: float = 0.5
    latent_base_encoded_bytes: int = 32
    latent_bytes_per_value: int = 2
    latent_length_mutation_probability: float = 0.125
    latent_max_abs_logit_residual: float = 1.0

    # Optional physical cost for executing the latent router.  The engine may
    # build a diagnostic plan for any carrier, but only carriers that can pay
    # the deterministic preflight cost publish their residuals to policy.
    routing_cost_enabled: bool = False
    routing_cost_schema: str = "latent-routing-compute-cost-v1"
    routing_budget_mode: str = "all-or-none-per-entity-v1"
    routing_base_energy_cost: float = 0.0
    routing_energy_per_latent_dimension: float = 0.0
    routing_energy_per_mac: float = 0.0
    routing_energy_per_active_hidden_unit: float = 0.0
    routing_energy_per_emitted_action: float = 0.0
    routing_energy_per_saturation: float = 0.0
    routing_energy_per_clipped_output: float = 0.0
    # Dense per-entity audit publication is observational and can be disabled
    # independently of the authoritative cost mechanism and aggregate counters.
    log_routing_costs: bool = True

    # Optional quantized recurrent working memory.  The legacy float32 EMA
    # remains the default when this separately versioned schema is disabled.
    working_memory_enabled: bool = False
    working_memory_schema: str = "quantized-working-memory-v1"
    working_memory_width: int = 4
    working_memory_quantization_scale: int = 4096
    working_memory_activation_clip: float = 1.0
    working_memory_base_energy_cost: float = 0.0
    working_memory_energy_per_dimension: float = 0.0
    working_memory_energy_per_saturation: float = 0.0
    log_working_memory_updates: bool = True

    # Optional sparse Query-Key selection.  Full dynamic knowledge remains in
    # the variable-length SoA; Top-k is an ephemeral per-tick device workset.
    sparse_selection_enabled: bool = False
    sparse_selection_schema: str = "sparse-query-key-topk-router-v1"
    sparse_selection_top_k: int = 4
    # Capacity can remain a fixed config value (legacy semantics) or become an
    # inherited discrete trait.  The levels are ordered capacity/cost options;
    # no category semantics are attached to them.
    sparse_selection_capacity_schema: str = "fixed-config-topk-v1"
    sparse_selection_capacity_levels: tuple[int, ...] = (0, 1, 2, 4, 8)
    sparse_selection_score_clip: int = 1_000_000_000
    sparse_selection_base_energy_cost: float = 0.0
    sparse_selection_energy_per_candidate: float = 0.0
    sparse_selection_energy_per_selected_copy: float = 0.0
    log_sparse_selection_events: bool = True

    # K4 candidate knowledge-subject diagnostics.  This layer is observational
    # and is inert unless explicitly enabled.
    candidate_tracking_enabled: bool = False
    candidate_schema: str = "knowledge-subject-candidate-v1"
    candidate_graph_schema: str = "candidate-subject-graph-v1"
    candidate_update_period: int = 10
    candidate_region_grid_x: int = 8
    candidate_region_grid_y: int = 8


@dataclass(frozen=True)
class DifferentiationConfig:
    """D1 inherited effective capacities over fixed physical maxima."""

    enabled: bool = False
    schema: str = "disabled"
    working_memory_min_dimensions: int = 0
    working_memory_max_dimensions: int = 4
    knowledge_min_bytes: int = 0
    knowledge_max_bytes: int = 512
    knowledge_quantum_bytes: int = 32
    relation_min_slots: int = 0
    relation_max_slots: int = 8
    attention_min_slots: int = 0
    attention_max_slots: int = 4
    mutation_probability: float = 0.02
    mutation_std: float = 0.12
    maintenance_energy_per_working_memory_dimension: float = 0.0
    maintenance_energy_per_knowledge_byte: float = 0.0
    maintenance_energy_per_relation_slot: float = 0.0
    maintenance_energy_per_attention_slot: float = 0.0
    development_energy_per_working_memory_dimension: float = 0.0
    development_energy_per_knowledge_byte: float = 0.0
    development_energy_per_relation_slot: float = 0.0
    development_energy_per_attention_slot: float = 0.0


@dataclass(frozen=True)
class FunctionalModuleConfig:
    """Bounded inherited modules over existing harvest ports.

    The v1 schema is the archived additive D2-A architecture.  The v2 schema
    adds a fixed acyclic signal bus between the same four slots.  The v3 schema
    retains that hierarchy and adds versioned locomotion, field-signal, and
    material-to-integrity repair output primitives.
    """

    enabled: bool = False
    schema: str = "disabled"
    module_count: int = 4
    input_schema: str = "internal-needs-local-resources-v1"
    output_schema: str = "harvest-channel-zero-sum-residual-v1"
    coupling_schema: str = "disabled"
    expression_threshold: float = 0.25
    max_residual_fraction: float = 0.5
    mutation_probability: float = 0.03
    mutation_std: float = 0.16
    maintenance_energy_per_expression: float = 0.0
    development_energy_per_expression: float = 0.0
    maintenance_energy_per_coupling_weight: float = 0.0
    development_energy_per_coupling_weight: float = 0.0
    maintenance_energy_per_embodied_weight: float = 0.0
    development_energy_per_embodied_weight: float = 0.0
    max_movement_speed_fraction: float = 0.0
    max_signal_strength_fraction: float = 0.0
    repair_material_per_tick: float = 0.0
    repair_integrity_per_material: float = 0.0
    repair_energy_per_material: float = 0.0
    maintenance_energy_per_physiology_weight: float = 0.0
    development_energy_per_physiology_weight: float = 0.0


@dataclass(frozen=True)
class PhysiologyConfig:
    """Opt-in lower-level body substrates for versioned functional modules.

    The archived v4 schema exposes four coarse body drives.  The v5 schema
    adds inherited transport/metabolism parameters, fatigue, finite messenger
    precursor, and two decaying regulatory buses.  Functional modules publish
    neural/regulatory drives; actual execution remains limited by body state,
    inherited capacities, environmental supply, and conserved use costs.
    """

    enabled: bool = False
    schema: str = "disabled"
    initial_oxygenation: float = 1.0
    initial_tissue_condition: float = 1.0
    initial_structure_condition: float = 1.0
    oxygen_uptake_per_tick: float = 0.0
    basal_oxygen_use_per_tick: float = 0.0
    movement_oxygen_use_per_tick: float = 0.0
    signal_oxygen_use_per_tick: float = 0.0
    repair_oxygen_use_per_material: float = 0.0
    perfusion_energy_per_tick: float = 0.0
    hypoxia_threshold: float = 0.0
    hypoxia_tissue_damage_per_tick: float = 0.0
    terrain_speed_penalty_fraction: float = 0.0
    terrain_energy_cost_fraction: float = 0.0
    wear_tissue_damage_per_tick: float = 0.0
    wear_structure_damage_per_tick: float = 0.0
    tissue_damage_integrity_fraction: float = 0.0
    structure_damage_integrity_fraction: float = 0.0
    repair_material_per_tick: float = 0.0
    repair_energy_per_material: float = 0.0
    repair_tissue_per_material: float = 0.0
    repair_structure_per_material: float = 0.0
    max_movement_speed_fraction: float = 0.0
    max_signal_strength_fraction: float = 0.0
    oxygen_gradient_weight: float = 0.0

    # v5 bounded regulatory physiology.  These remain inert for the archived
    # oxygen-tissue-structure-v1 schema.
    initial_metabolic_fatigue: float = 0.0
    initial_mobilization_messenger: float = 0.0
    initial_maintenance_messenger: float = 0.0
    initial_messenger_precursor: float = 1.0
    messenger_synthesis_per_tick: float = 0.0
    messenger_decay_per_tick: float = 0.0
    messenger_precursor_use_per_unit: float = 0.0
    messenger_precursor_recovery_per_tick: float = 0.0
    messenger_precursor_material_per_unit: float = 0.0
    messenger_energy_per_unit: float = 0.0
    computation_energy_per_load: float = 0.0
    computation_oxygen_per_load: float = 0.0
    fatigue_gain_per_work: float = 0.0
    fatigue_gain_per_hypoxia: float = 0.0
    fatigue_clearance_per_tick: float = 0.0
    mobilization_speed_gain: float = 0.0
    mobilization_signal_gain: float = 0.0
    mobilization_oxygen_cost_gain: float = 0.0
    maintenance_repair_gain: float = 0.0
    maintenance_clearance_gain: float = 0.0
    maintenance_speed_penalty: float = 0.0
    gene_mutation_probability: float = 0.0
    gene_mutation_std: float = 0.0
    maintenance_energy_per_capacity: float = 0.0
    development_energy_per_capacity: float = 0.0

    # v6 resource buffering and delayed conversion. These arrays remain inert
    # unless the explicit resource-metabolism physiology schema is selected.
    resource_store_base_capacity: tuple[float, float, float, float] = (0.0, 0.0, 0.0, 0.0)
    resource_conversion_per_tick: tuple[float, float, float, float] = (0.0, 0.0, 0.0, 0.0)
    resource_store_decay_per_tick: tuple[float, float, float, float] = (0.0, 0.0, 0.0, 0.0)
    # D3-E per-unit execution cost for actual raw-store conversion.  The cost
    # is charged before body outcomes are realized and is preserved by the
    # spatial-support ablation.
    resource_processing_energy_per_unit: tuple[float, float, float, float] = (
        0.0, 0.0, 0.0, 0.0
    )
    # D1-R role-neutral complementary production network.  Under the explicit
    # schema, rows define raw-channel stoichiometry and recipe effects define
    # the same five conserved body outcomes used by the world kernel.
    resource_conversion_network_schema: str = "independent-channel-effects-v1"
    resource_recipe_stoichiometry: tuple[
        tuple[float, float, float, float],
        tuple[float, float, float, float],
        tuple[float, float, float, float],
        tuple[float, float, float, float],
    ] = (
        (1.0, 0.0, 0.0, 0.0),
        (0.0, 1.0, 0.0, 0.0),
        (0.0, 0.0, 1.0, 0.0),
        (0.0, 0.0, 0.0, 1.0),
    )
    resource_recipe_effect_matrix: tuple[
        tuple[float, float, float, float, float],
        tuple[float, float, float, float, float],
        tuple[float, float, float, float, float],
        tuple[float, float, float, float, float],
    ] = (
        (0.0, 0.0, 0.0, 0.0, 0.0),
        (0.0, 0.0, 0.0, 0.0, 0.0),
        (0.0, 0.0, 0.0, 0.0, 0.0),
        (0.0, 0.0, 0.0, 0.0, 0.0),
    )
    resource_recipe_rate_per_tick: tuple[float, float, float, float] = (
        0.0, 0.0, 0.0, 0.0
    )


@dataclass(frozen=True)
class PolicyConfig:
    temperature: float
    partner_samples: int
    mutation_std: float
    # Per-gene mutation incidence.  Mutation magnitude is conditional on this
    # gate; separating incidence from magnitude prevents a 128-gene strategy
    # from receiving 128 independent perturbations at every birth.
    mutation_probability: float = 0.01
    schema: str = "inherited-linear-policy-v1"
    subject_object_intent_schema: str = "disabled"
    subject_object_intent_max_request_amount: float = 0.0
    # SUBJ-OM1: inherited, value-free mediation of an already selected
    # locomotor action's direction by ENV-D local object observations.
    subject_object_movement_mediation_schema: str = "disabled"
    # Generic Subject-Graph entity-address -> bearing mediation for an already
    # sampled MOVE_SOCIAL. Stable identity is actionable only while currently detected.
    subject_entity_targeted_movement_mediation_schema: str = "disabled"
    # SUBJ-OA1: subject-owned actuator bridge from the already-selected
    # canonical Action to low-semantic ENV-E3A custody transitions.  The map
    # is a frozen actuator wiring, not a value/reward table.
    subject_object_custody_action_schema: str = "disabled"
    subject_object_custody_action_map: tuple[int, ...] = (0, 0, 0, 0, 0, 0, 0, 0)


@dataclass(frozen=True)
class SocialConfig:
    group_update_period: int
    trust_group_threshold: float
    group_min_members: int
    relation_decay: float
    trust_gain_share: float
    trust_loss_failed: float
    # Relationship values historically changed by fixed constants on SHARE
    # success/failure.  The opt-in interest-feedback schema keeps the same
    # fixed-capacity relation store but delays value updates until a window of
    # realized bilateral material costs and receipts can be settled.
    relation_update_schema: str = "fixed-share-trust-v1"
    interest_feedback_window_ticks: int = 0
    interest_feedback_learning_rate: float = 0.0
    interest_feedback_min_material: float = 0.0
    # Knowledge supplied by a partner can be verified long after transfer.
    # The v2 schema therefore keeps a separate long-horizon evidence window
    # instead of forcing every consequence through the short material ratio.
    knowledge_interest_window_ticks: int = 0
    knowledge_interest_learning_rate: float = 0.0
    knowledge_interest_min_evidence: float = 0.0
    # Legacy configs keep fixed periodic recomputation.  The adaptive schema
    # refreshes only after a topology-relevant relation change, a predicted
    # trust-threshold decay crossing, or a bounded maximum staleness interval.
    group_update_mode: str = "periodic-v1"
    group_update_min_period: int = 1
    group_update_max_period: int = 0
    # Candidate-group labels are a measurement rule, not an ontological fact.
    group_label_schema: str = "trusted-directed-fixed-round-min-label-v1"
    group_label_propagation_rounds: int = 8
    # Existing SHARE intents can optionally carry one bounded raw-resource
    # channel in addition to energy.  Channel choice follows realized owner
    # surplus and receiver room; no role, genotype or group label is rewarded.
    share_schema: str = "energy-only-v1"
    resource_share_amount: float = 0.0
    resource_share_reserve_fraction: float = 0.25


@dataclass(frozen=True)
class ControlConfig:
    """Entertainment controller settings; all heuristic behaviour is opt-in."""

    heuristic_social_guidance: bool = False
    heuristic_social_guidance_weight: float = 0.25
    # The recovery intervention deterministically selects this fraction of
    # the living cohort.  It only affects the entertainment-only
    # ``independent-foraging-override`` action-replacement intervention.
    autonomy_recovery_fraction: float = 0.25
    autonomy_activation_energy_fraction: float = 0.35
    autonomy_harvest_threshold: float = 0.05


@dataclass(frozen=True)
class SimulationConfig:
    run: RunConfig
    world: WorldConfig
    environment: EnvironmentConfig
    entities: EntityConfig
    information: InformationConfig
    knowledge: KnowledgeConfig
    differentiation: DifferentiationConfig
    functional_modules: FunctionalModuleConfig
    physiology: PhysiologyConfig
    policy: PolicyConfig
    social: SocialConfig
    control: ControlConfig
    subject_vm: SubjectVMConfig = field(default_factory=SubjectVMConfig)

    @property
    def cell_width(self) -> float:
        return self.world.width / self.world.grid_x

    @property
    def cell_height(self) -> float:
        return self.world.height / self.world.grid_y


def _require(mapping: dict[str, Any], key: str) -> Any:
    if key not in mapping:
        raise ValueError(f"Missing configuration section: {key}")
    return mapping[key]


def _probability(name: str, value: float) -> float:
    if not 0.0 <= value <= 1.0:
        raise ValueError(f"{name} must be in [0, 1], got {value}")
    return value


def _load_field_components(environment_raw: dict[str, Any], key: str) -> tuple[ResourceFieldComponentConfig, ...]:
    result: list[ResourceFieldComponentConfig] = []
    for raw_component in environment_raw.get(key, ()):
        component = dict(raw_component)
        result.append(ResourceFieldComponentConfig(
            schema=str(component.get("schema", "traveling-wave-v1")),
            amplitude=float(component.get("amplitude", 0.0)),
            temporal_period=int(component.get("temporal_period", 1)),
            temporal_phase=float(component.get("temporal_phase", 0.0)),
            temporal_direction=int(component.get("temporal_direction", 1)),
            wave_vector=tuple(float(v) for v in component.get("wave_vector", (0.0, 0.0))),
            center=tuple(float(v) for v in component.get("center", (0.5, 0.5))),
            radius=float(component.get("radius", 0.2)),
            drift_per_period=tuple(float(v) for v in component.get("drift_per_period", (0.0, 0.0))),
        ))
    return tuple(result)


def _load_resource_field_components(
    environment_raw: dict[str, Any],
) -> tuple[
    tuple[ResourceFieldComponentConfig, ...],
    tuple[ResourceFieldComponentConfig, ...],
    tuple[ResourceFieldComponentConfig, ...],
    tuple[ResourceFieldComponentConfig, ...],
]:
    raw_channels = environment_raw.get("resource_field_components", ((), (), (), ()))
    return tuple(_load_field_components({"channel": raw_components}, "channel") for raw_components in raw_channels)  # type: ignore[return-value]


def _load_environment_objects(environment_raw: dict[str, Any]) -> tuple[EnvironmentObjectConfig, ...]:
    objects: list[EnvironmentObjectConfig] = []
    for raw_object in environment_raw.get("environment_objects", ()):
        item = dict(raw_object)
        raw_object_id = item["object_id"]
        if not isinstance(raw_object_id, int) or isinstance(raw_object_id, bool):
            raise ValueError("environment object_id must be an integer")
        objects.append(
            EnvironmentObjectConfig(
                object_id=raw_object_id,
                position=tuple(float(v) for v in item["position"]),
                material_state=tuple(float(v) for v in item["material_state"]),
                mass=float(item.get("mass", 1.0)),
                temperature=float(item.get("temperature", 0.0)),
                integrity=float(item.get("integrity", 1.0)),
                mobility=float(item.get("mobility", 0.0)),
            )
        )
    return tuple(sorted(objects, key=lambda item: item.object_id))


def _load_environment_object_processes(
    environment_raw: dict[str, Any],
) -> tuple[EnvironmentObjectProcessConfig, ...]:
    processes: list[EnvironmentObjectProcessConfig] = []
    for raw_process in environment_raw.get("environment_object_processes", ()):
        item = dict(raw_process)
        raw_process_id = item["process_id"]
        if not isinstance(raw_process_id, int) or isinstance(raw_process_id, bool):
            raise ValueError("environment object process_id must be an integer")
        for key in (
            "source_object_id",
            "target_object_id",
            "source_material_channel",
            "target_material_channel",
            "emission_channel",
        ):
            raw_value = item.get(key, 0)
            if not isinstance(raw_value, int) or isinstance(raw_value, bool):
                raise ValueError(f"environment object process {key} must be an integer")
        processes.append(
            EnvironmentObjectProcessConfig(
                process_id=raw_process_id,
                operator=str(item["operator"]),
                source_object_id=int(item["source_object_id"]),
                source_material_channel=int(item.get("source_material_channel", 0)),
                target_object_id=int(item.get("target_object_id", 0)),
                target_material_channel=int(item.get("target_material_channel", 0)),
                amount_per_tick=float(item.get("amount_per_tick", 0.0)),
                emission_channel=int(item.get("emission_channel", 0)),
                emission_gain=float(item.get("emission_gain", 0.0)),
            )
        )
    return tuple(sorted(processes, key=lambda item: item.process_id))


def _load_environment_object_process_gates(
    environment_raw: dict[str, Any],
) -> tuple[EnvironmentObjectProcessGateConfig, ...]:
    gates: list[EnvironmentObjectProcessGateConfig] = []
    for raw_gate in environment_raw.get("environment_object_process_gates", ()):
        item = dict(raw_gate)
        raw_process_id = item["process_id"]
        if not isinstance(raw_process_id, int) or isinstance(raw_process_id, bool):
            raise ValueError("environment object process gate process_id must be an integer")
        gates.append(
            EnvironmentObjectProcessGateConfig(
                process_id=raw_process_id,
                field=str(item["field"]),
                sample_at=str(item.get("sample_at", "source")),
                lower_bound=float(item["lower_bound"]),
                upper_bound=float(item["upper_bound"]),
            )
        )
    return tuple(
        sorted(
            gates,
            key=lambda item: (item.process_id, item.field, item.sample_at),
        )
    )


def load_config(path: str | Path) -> SimulationConfig:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    information_raw = _require(raw, "information")
    policy_raw = dict(_require(raw, "policy"))
    # Accepted for old run files, but no longer used: action preferences are
    # inherited genome data rather than a global hand-authored group weight.
    policy_raw.pop("group_influence", None)
    policy_raw["subject_object_custody_action_map"] = tuple(
        int(value) for value in policy_raw.get("subject_object_custody_action_map", (0, 0, 0, 0, 0, 0, 0, 0))
    )
    cfg = SimulationConfig(
        run=RunConfig(
            **{
                **_require(raw, "run"),
                "trajectory_subject_ids": tuple(_require(raw, "run").get("trajectory_subject_ids", ())),
                "gpu_harvest_conflict_planner": _require(raw, "run").get(
                    "gpu_harvest_conflict_planner", True
                ),
                "checkpoint_ticks": tuple(
                    int(value) for value in _require(raw, "run").get("checkpoint_ticks", ())
                ),
                "environment_atlas_scales": tuple(
                    tuple(int(value) for value in scale)
                    for scale in _require(raw, "run").get(
                        "environment_atlas_scales", ()
                    )
                ),
            }
        ),
        world=WorldConfig(**_require(raw, "world")),
        environment=EnvironmentConfig(
            resource_regeneration=tuple(_require(raw, "environment")["resource_regeneration"]),
            resource_capacity=tuple(_require(raw, "environment")["resource_capacity"]),
            season_period=_require(raw, "environment")["season_period"],
            season_amplitude=_require(raw, "environment")["season_amplitude"],
            signal_decay=_require(raw, "environment")["signal_decay"],
            signal_diffusion=_require(raw, "environment")["signal_diffusion"],
            signal_propagation_schema=str(
                _require(raw, "environment").get(
                    "signal_propagation_schema", "uniform-isotropic-v1"
                )
            ),
            signal_terrain_resistance_fraction=float(
                _require(raw, "environment").get(
                    "signal_terrain_resistance_fraction", 0.0
                )
            ),
            signal_medium_schema=str(
                _require(raw, "environment").get("signal_medium_schema", "disabled")
            ),
            signal_medium_conductance_fraction=float(
                _require(raw, "environment").get(
                    "signal_medium_conductance_fraction", 0.0
                )
            ),
            signal_openness_floor=float(
                _require(raw, "environment").get("signal_openness_floor", 1.0)
            ),
            signal_openness_amplitude=float(
                _require(raw, "environment").get("signal_openness_amplitude", 0.0)
            ),
            signal_openness_period=int(
                _require(raw, "environment").get("signal_openness_period", 0)
            ),
            signal_openness_wave_x=float(
                _require(raw, "environment").get("signal_openness_wave_x", 1.0)
            ),
            signal_openness_wave_y=float(
                _require(raw, "environment").get("signal_openness_wave_y", 0.0)
            ),
            signal_openness_phase_offset=float(
                _require(raw, "environment").get(
                    "signal_openness_phase_offset", 0.0
                )
            ),
            schema=_require(raw, "environment").get(
                "schema", "legacy-four-channel-v1"
            ),
            resource_temporal_phase_offsets=tuple(
                _require(raw, "environment").get(
                    "resource_temporal_phase_offsets", (0.0, 1.3, 2.6, 3.9)
                )
            ),
            resource_spatial_phase_x=tuple(
                _require(raw, "environment").get(
                    "resource_spatial_phase_x", (0.0, 0.0, 0.0, 0.0)
                )
            ),
            resource_spatial_phase_y=tuple(
                _require(raw, "environment").get(
                    "resource_spatial_phase_y", (0.0, 0.0, 0.0, 0.0)
                )
            ),
            resource_cycle_periods=tuple(
                int(value)
                for value in _require(raw, "environment").get(
                    "resource_cycle_periods", (120, 173, 229, 307)
                )
            ),
            resource_cycle_amplitudes=tuple(
                float(value)
                for value in _require(raw, "environment").get(
                    "resource_cycle_amplitudes", (0.55, 0.50, 0.45, 0.40)
                )
            ),
            resource_primary_wave_vectors=tuple(
                tuple(float(component) for component in vector)
                for vector in _require(raw, "environment").get(
                    "resource_primary_wave_vectors",
                    ((1.0, 0.0), (0.0, 1.0), (1.0, 1.0), (1.0, -1.0)),
                )
            ),
            resource_secondary_wave_vectors=tuple(
                tuple(float(component) for component in vector)
                for vector in _require(raw, "environment").get(
                    "resource_secondary_wave_vectors",
                    ((2.0, 1.0), (1.0, 2.0), (2.0, -1.0), (1.0, -2.0)),
                )
            ),
            resource_primary_wave_amplitudes=tuple(
                float(value)
                for value in _require(raw, "environment").get(
                    "resource_primary_wave_amplitudes", (0.24, 0.22, 0.20, 0.18)
                )
            ),
            resource_secondary_wave_amplitudes=tuple(
                float(value)
                for value in _require(raw, "environment").get(
                    "resource_secondary_wave_amplitudes", (0.14, 0.13, 0.12, 0.11)
                )
            ),
            resource_diffusion_rates=tuple(
                float(value)
                for value in _require(raw, "environment").get(
                    "resource_diffusion_rates", (0.002, 0.006, 0.012, 0.020)
                )
            ),
            resource_field_components=_load_resource_field_components(
                _require(raw, "environment")
            ),
            resource_field_baselines=tuple(
                float(value)
                for value in _require(raw, "environment").get(
                    "resource_field_baselines", (0.50, 0.50, 0.50, 0.50)
                )
            ),
            resource_field_floor=float(
                _require(raw, "environment").get("resource_field_floor", 0.02)
            ),
            resource_field_ceiling=float(
                _require(raw, "environment").get("resource_field_ceiling", 0.98)
            ),
            abiotic_field_schema=str(_require(raw, "environment").get("abiotic_field_schema", "disabled")),
            terrain_field_baseline=float(_require(raw, "environment").get("terrain_field_baseline", 0.0)),
            terrain_field_components=_load_field_components(_require(raw, "environment"), "terrain_field_components"),
            signal_openness_field_baseline=float(_require(raw, "environment").get("signal_openness_field_baseline", 1.0)),
            signal_openness_field_components=_load_field_components(_require(raw, "environment"), "signal_openness_field_components"),
            hazard_field_baseline=float(_require(raw, "environment").get("hazard_field_baseline", 0.5)),
            hazard_field_components=_load_field_components(_require(raw, "environment"), "hazard_field_components"),
            environment_object_schema=str(
                _require(raw, "environment").get("environment_object_schema", "disabled")
            ),
            environment_objects=_load_environment_objects(_require(raw, "environment")),
            environment_object_process_schema=str(
                _require(raw, "environment").get("environment_object_process_schema", "disabled")
            ),
            environment_object_processes=_load_environment_object_processes(
                _require(raw, "environment")
            ),
            environment_object_process_execution_schema=str(
                _require(raw, "environment").get(
                    "environment_object_process_execution_schema", "eager-reference-v1"
                )
            ),
            environment_object_process_gate_schema=str(
                _require(raw, "environment").get(
                    "environment_object_process_gate_schema", "disabled"
                )
            ),
            environment_object_process_gates=_load_environment_object_process_gates(
                _require(raw, "environment")
            ),
            environment_material_closure_schema=str(
                _require(raw, "environment").get(
                    "environment_material_closure_schema", "disabled"
                )
            ),
            environment_object_observation_schema=str(
                _require(raw, "environment").get("environment_object_observation_schema", "disabled")
            ),
            environment_transduction_schema=str(
                _require(raw, "environment").get("environment_transduction_schema", "disabled")
            ),
            environment_object_observation_radius=float(
                _require(raw, "environment").get("environment_object_observation_radius", 0.0)
            ),
            environment_object_observation_capacity=int(
                _require(raw, "environment").get("environment_object_observation_capacity", 0)
            ),
            environment_field_transduction_matrix=tuple(
                tuple(float(v) for v in row) for row in _require(raw, "environment").get("environment_field_transduction_matrix", ())
            ),
            environment_object_transduction_matrix=tuple(
                tuple(float(v) for v in row) for row in _require(raw, "environment").get("environment_object_transduction_matrix", ())
            ),
            environment_subject_object_interaction_schema=str(
                _require(raw, "environment").get("environment_subject_object_interaction_schema", "disabled")
            ),
            environment_subject_object_contact_radius=float(
                _require(raw, "environment").get("environment_subject_object_contact_radius", 0.0)
            ),
            environment_subject_object_energy_cost_per_material_unit=float(
                _require(raw, "environment").get("environment_subject_object_energy_cost_per_material_unit", 0.0)
            ),
            environment_object_custody_schema=str(
                _require(raw, "environment").get("environment_object_custody_schema", "disabled")
            ),
            environment_object_contained_emission_scale=float(
                _require(raw, "environment").get("environment_object_contained_emission_scale", 0.0)
            ),
            environment_object_contained_structure_scale=float(
                _require(raw, "environment").get("environment_object_contained_structure_scale", 0.0)
            ),
            environment_object_detection_threshold=float(
                _require(raw, "environment").get("environment_object_detection_threshold", 0.0)
            ),
            environment_object_contested_access_schema=str(
                _require(raw, "environment").get("environment_object_contested_access_schema", "disabled")
            ),
            environment_object_contained_access_base_probability=float(
                _require(raw, "environment").get("environment_object_contained_access_base_probability", 0.0)
            ),
            environment_object_exposed_access_base_probability=float(
                _require(raw, "environment").get(
                    "environment_object_exposed_access_base_probability",
                    0.5
                    if _require(raw, "environment").get("environment_object_custody_schema", "disabled")
                    == "identity-preserving-object-custody-v1"
                    and _require(raw, "environment").get("environment_object_contested_access_schema", "disabled")
                    == "detection-agility-contested-access-v1"
                    else 0.0,
                )
            ),
            environment_object_contested_agility_scale=float(
                _require(raw, "environment").get("environment_object_contested_agility_scale", 0.0)
            ),
            environment_object_custody_transition_energy_cost=float(
                _require(raw, "environment").get("environment_object_custody_transition_energy_cost", 0.0)
            ),
            environment_object_contested_failure_integrity_cost=float(
                _require(raw, "environment").get("environment_object_contested_failure_integrity_cost", 0.0)
            ),
            environment_object_contained_maintenance_energy_cost=float(
                _require(raw, "environment").get("environment_object_contained_maintenance_energy_cost", 0.0)
            ),
            resource_province_centers=tuple(
                tuple(float(component) for component in center)
                for center in _require(raw, "environment").get(
                    "resource_province_centers",
                    ((0.18, 0.18), (0.82, 0.22), (0.24, 0.80), (0.78, 0.76)),
                )
            ),
            resource_province_radii=tuple(
                float(value)
                for value in _require(raw, "environment").get(
                    "resource_province_radii", (0.16, 0.18, 0.20, 0.17)
                )
            ),
            resource_province_contrasts=tuple(
                float(value)
                for value in _require(raw, "environment").get(
                    "resource_province_contrasts", (0.85, 0.82, 0.80, 0.84)
                )
            ),
            resource_province_secondary_weight=float(
                _require(raw, "environment").get(
                    "resource_province_secondary_weight", 0.35
                )
            ),
            resource_processing_province_offsets=tuple(
                tuple(float(component) for component in offset)
                for offset in _require(raw, "environment").get(
                    "resource_processing_province_offsets",
                    ((0.28, 0.20), (-0.24, 0.26), (0.26, -0.22), (-0.28, -0.24)),
                )
            ),
            resource_processing_schema=str(
                _require(raw, "environment").get(
                    "resource_processing_schema", "disabled"
                )
            ),
            resource_processing_support_amplitude=float(
                _require(raw, "environment").get(
                    "resource_processing_support_amplitude", 0.0
                )
            ),
            harvest_channel_multipliers=tuple(
                _require(raw, "environment").get(
                    "harvest_channel_multipliers", (1.0, 0.45, 0.25, 0.18)
                )
            ),
            resource_effect_matrix=tuple(
                tuple(row)
                for row in _require(raw, "environment").get(
                    "resource_effect_matrix",
                    (
                        (1.0, 0.0, 0.0, 0.0, 0.0),
                        (0.0, 0.05, 0.0, 0.0, 0.0),
                        (0.0, 0.0, 0.0, 1.0, 0.0),
                        (0.0, 0.0, 0.0, 0.0, 1.0),
                    ),
                )
            ),
            hazard_spatial_phase_x=float(
                _require(raw, "environment").get("hazard_spatial_phase_x", 0.0)
            ),
            hazard_spatial_phase_y=float(
                _require(raw, "environment").get("hazard_spatial_phase_y", 0.0)
            ),
            hazard_temporal_multiplier=float(
                _require(raw, "environment").get("hazard_temporal_multiplier", 1.0)
            ),
            hazard_secondary_amplitude=float(
                _require(raw, "environment").get("hazard_secondary_amplitude", 0.0)
            ),
            mortality_trace_schema=str(
                _require(raw, "environment").get("mortality_trace_schema", "disabled")
            ),
            mortality_trace_decay=float(
                _require(raw, "environment").get("mortality_trace_decay", 0.0)
            ),
            mortality_trace_diffusion=float(
                _require(raw, "environment").get("mortality_trace_diffusion", 0.0)
            ),
            mortality_trace_deposit=float(
                _require(raw, "environment").get("mortality_trace_deposit", 0.0)
            ),
            mortality_trace_max=float(
                _require(raw, "environment").get("mortality_trace_max", 1.0)
            ),
            mortality_trace_observation_weight=float(
                _require(raw, "environment").get(
                    "mortality_trace_observation_weight", 0.0
                )
            ),
            environment_process_schema=str(
                _require(raw, "environment").get(
                    "environment_process_schema", "disabled"
                )
            ),
            environment_process_parameters=dict(
                _require(raw, "environment").get(
                    "environment_process_parameters", {}
                )
            ),
            moving_hazard_schema=str(
                _require(raw, "environment").get("moving_hazard_schema", "disabled")
            ),
            moving_hazard_source_count=int(
                _require(raw, "environment").get("moving_hazard_source_count", 0)
            ),
            moving_hazard_amplitude=float(
                _require(raw, "environment").get("moving_hazard_amplitude", 0.0)
            ),
            moving_hazard_radius=float(
                _require(raw, "environment").get("moving_hazard_radius", 0.12)
            ),
            moving_hazard_speed=float(
                _require(raw, "environment").get("moving_hazard_speed", 0.0)
            ),
            moving_hazard_phase_offset=float(
                _require(raw, "environment").get("moving_hazard_phase_offset", 0.0)
            ),
            physiology_environment_schema=str(
                _require(raw, "environment").get(
                    "physiology_environment_schema", "disabled"
                )
            ),
            oxygen_floor=float(
                _require(raw, "environment").get("oxygen_floor", 1.0)
            ),
            oxygen_amplitude=float(
                _require(raw, "environment").get("oxygen_amplitude", 0.0)
            ),
            oxygen_period=int(
                _require(raw, "environment").get("oxygen_period", 311)
            ),
            oxygen_wave_x=float(
                _require(raw, "environment").get("oxygen_wave_x", 1.0)
            ),
            oxygen_wave_y=float(
                _require(raw, "environment").get("oxygen_wave_y", -0.5)
            ),
            oxygen_phase_offset=float(
                _require(raw, "environment").get("oxygen_phase_offset", 0.0)
            ),
            terrain_floor=float(
                _require(raw, "environment").get("terrain_floor", 0.0)
            ),
            terrain_amplitude=float(
                _require(raw, "environment").get("terrain_amplitude", 0.0)
            ),
            terrain_wave_x=float(
                _require(raw, "environment").get("terrain_wave_x", 0.5)
            ),
            terrain_wave_y=float(
                _require(raw, "environment").get("terrain_wave_y", 1.5)
            ),
            terrain_phase_offset=float(
                _require(raw, "environment").get("terrain_phase_offset", 0.0)
            ),
            wear_floor=float(
                _require(raw, "environment").get("wear_floor", 0.0)
            ),
            wear_amplitude=float(
                _require(raw, "environment").get("wear_amplitude", 0.0)
            ),
            wear_period=int(
                _require(raw, "environment").get("wear_period", 419)
            ),
            wear_wave_x=float(
                _require(raw, "environment").get("wear_wave_x", -1.5)
            ),
            wear_wave_y=float(
                _require(raw, "environment").get("wear_wave_y", 0.75)
            ),
            wear_phase_offset=float(
                _require(raw, "environment").get("wear_phase_offset", 0.0)
            ),
        ),
        entities=EntityConfig(
            **{
                **_require(raw, "entities"),
                "resource_sensing_radius_levels": tuple(
                    int(value)
                    for value in _require(raw, "entities").get(
                        "resource_sensing_radius_levels", (1,)
                    )
                ),
                "reproduction_investment_levels": tuple(
                    float(value)
                    for value in _require(raw, "entities").get(
                        "reproduction_investment_levels", (0.0,)
                    )
                ),
            }
        ),
        information=InformationConfig(
            **{
                **information_raw,
                "signal_flush_periods": tuple(information_raw.get("signal_flush_periods", (1, 1, 1))),
            }
        ),
        knowledge=KnowledgeConfig(
            **{
                **raw.get("knowledge", {}),
                "epistemic_packet": EpistemicPacketConfig(
                    **raw.get("knowledge", {}).get("epistemic_packet", {})
                ),
                "policy_outcome_scales": tuple(
                    raw.get("knowledge", {}).get(
                        "policy_outcome_scales", (1.0, 1.0, 1.0, 1.0, 1.0)
                    )
                ),
                "latent_length_levels": tuple(
                    raw.get("knowledge", {}).get(
                        "latent_length_levels", (4, 8, 16, 32)
                    )
                ),
                "sparse_selection_capacity_levels": tuple(
                    raw.get("knowledge", {}).get(
                        "sparse_selection_capacity_levels", (0, 1, 2, 4, 8)
                    )
                ),
            }
        ),
        differentiation=DifferentiationConfig(**raw.get("differentiation", {})),
        functional_modules=FunctionalModuleConfig(**raw.get("functional_modules", {})),
        physiology=PhysiologyConfig(
            **{
                **raw.get("physiology", {}),
                "resource_store_base_capacity": tuple(
                    raw.get("physiology", {}).get(
                        "resource_store_base_capacity", (0.0, 0.0, 0.0, 0.0)
                    )
                ),
                "resource_conversion_per_tick": tuple(
                    raw.get("physiology", {}).get(
                        "resource_conversion_per_tick", (0.0, 0.0, 0.0, 0.0)
                    )
                ),
                "resource_store_decay_per_tick": tuple(
                    raw.get("physiology", {}).get(
                        "resource_store_decay_per_tick", (0.0, 0.0, 0.0, 0.0)
                    )
                ),
                "resource_processing_energy_per_unit": tuple(
                    raw.get("physiology", {}).get(
                        "resource_processing_energy_per_unit",
                        (0.0, 0.0, 0.0, 0.0),
                    )
                ),
                "resource_recipe_stoichiometry": tuple(
                    tuple(float(component) for component in row)
                    for row in raw.get("physiology", {}).get(
                        "resource_recipe_stoichiometry",
                        ((1.0, 0.0, 0.0, 0.0), (0.0, 1.0, 0.0, 0.0),
                         (0.0, 0.0, 1.0, 0.0), (0.0, 0.0, 0.0, 1.0)),
                    )
                ),
                "resource_recipe_effect_matrix": tuple(
                    tuple(float(component) for component in row)
                    for row in raw.get("physiology", {}).get(
                        "resource_recipe_effect_matrix",
                        ((0.0, 0.0, 0.0, 0.0, 0.0),) * 4,
                    )
                ),
                "resource_recipe_rate_per_tick": tuple(
                    float(value)
                    for value in raw.get("physiology", {}).get(
                        "resource_recipe_rate_per_tick", (0.0, 0.0, 0.0, 0.0)
                    )
                ),
            }
        ),
        policy=PolicyConfig(**policy_raw),
        social=SocialConfig(**_require(raw, "social")),
        control=ControlConfig(**raw.get("control", {})),
        subject_vm=load_subject_vm_config(raw.get("subject_vm")),
    )
    validate_config(cfg)
    return cfg


def validate_config(cfg: SimulationConfig) -> None:
    validate_subject_vm_config(cfg.subject_vm)
    validate_routing_ownership(
        RoutingOwnershipView(
            subject_vm_activation_enabled=cfg.subject_vm.activation_enabled,
            knowledge_policy_influence_enabled=cfg.knowledge.policy_influence_enabled,
            latent_router_enabled=cfg.knowledge.latent_policy_enabled,
            working_memory_router_enabled=cfg.knowledge.working_memory_enabled,
            sparse_selection_router_enabled=cfg.knowledge.sparse_selection_enabled,
        )
    )
    epistemic_schema = cfg.knowledge.schema == KNOWLEDGE_EPISTEMIC_SCHEMA
    epistemic_ingress = bool(cfg.subject_vm.activation.epistemic_ingress.enabled)
    epistemic_readback = bool(cfg.subject_vm.epistemic_readback.enabled)
    if epistemic_readback and not epistemic_schema:
        raise ValueError("SubjectVM epistemic readback requires dynamic-knowledge-epistemic-v1")
    if epistemic_schema:
        if not epistemic_ingress:
            raise ValueError("epistemic knowledge requires SubjectVM epistemic ingress")
        if not cfg.subject_vm.activation_enabled or not cfg.subject_vm.trace_enabled:
            raise ValueError("epistemic knowledge requires active SubjectVM trace production")
        if (
            int(cfg.subject_vm.trace.token_width) != SUBJECT_VM_EPISTEMIC_INGRESS_WIDTH - 1
            or float(cfg.subject_vm.trace.token_clip) != 8.0
        ):
            raise ValueError("epistemic packet v1 requires the production 24D clip-8 ThoughtToken")
        if int(cfg.information.direct_message_capacity) <= 0:
            raise ValueError("epistemic packet requires direct physical message capacity")
        if int(cfg.knowledge.holder_capacity_bytes) < 64:
            raise ValueError("epistemic packet requires at least one 64-byte holder slot")
        if int(cfg.knowledge.attention_slots_per_tick) <= 0:
            raise ValueError("epistemic packet requires positive receiver attention capacity")
        if int(cfg.knowledge.epistemic_packet.receive_byte_budget_per_tick) < 64:
            raise ValueError("epistemic packet receive budget must admit one whole 64-byte packet")
    elif epistemic_ingress:
        raise ValueError("SubjectVM epistemic ingress requires dynamic-knowledge-epistemic-v1")
    if cfg.world.initial_entities <= 0:
        raise ValueError("initial_entities must be positive")
    if cfg.world.max_entities < cfg.world.initial_entities:
        raise ValueError("max_entities must be >= initial_entities")
    if cfg.world.grid_x <= 0 or cfg.world.grid_y <= 0:
        raise ValueError("grid dimensions must be positive")
    transaction_schema = cfg.entities.reproduction_transaction_schema
    if transaction_schema not in {
        REPRODUCTION_TRANSACTION_INDEPENDENT_SCHEMA,
        REPRODUCTION_TRANSACTION_LOCAL_RECIPROCAL_JOINT_SCHEMA,
    }:
        raise ValueError(
            "entities.reproduction_transaction_schema must be one of: "
            f"{REPRODUCTION_TRANSACTION_INDEPENDENT_SCHEMA!r}, "
            f"{REPRODUCTION_TRANSACTION_LOCAL_RECIPROCAL_JOINT_SCHEMA!r}"
        )
    if (
        transaction_schema == REPRODUCTION_TRANSACTION_LOCAL_RECIPROCAL_JOINT_SCHEMA
        and not cfg.world.periodic
    ):
        raise ValueError("local reciprocal joint reproduction requires periodic world geometry")
    exchange_schema = cfg.entities.reproduction_genetic_exchange_schema
    if exchange_schema not in {
        REPRODUCTION_GENETIC_EXCHANGE_DISABLED_SCHEMA,
        REPRODUCTION_GENETIC_EXCHANGE_LOCAL_RECIPROCAL_SCHEMA,
    }:
        raise ValueError(
            "entities.reproduction_genetic_exchange_schema must be one of: "
            f"{REPRODUCTION_GENETIC_EXCHANGE_DISABLED_SCHEMA!r}, "
            f"{REPRODUCTION_GENETIC_EXCHANGE_LOCAL_RECIPROCAL_SCHEMA!r}"
        )
    if (
        exchange_schema == REPRODUCTION_GENETIC_EXCHANGE_LOCAL_RECIPROCAL_SCHEMA
        and not cfg.world.periodic
    ):
        raise ValueError("local reciprocal reproduction genetic exchange requires periodic world geometry")
    if (
        transaction_schema == REPRODUCTION_TRANSACTION_LOCAL_RECIPROCAL_JOINT_SCHEMA
        and exchange_schema != REPRODUCTION_GENETIC_EXCHANGE_DISABLED_SCHEMA
    ):
        raise ValueError(
            "joint reproduction transaction requires reproduction_genetic_exchange_schema='disabled'"
        )
    natal_dispersal_schema = cfg.entities.natal_dispersal_schema
    if natal_dispersal_schema not in {
        NATAL_DISPERSAL_DISABLED_SCHEMA,
        NATAL_DISPERSAL_INHERITED_ENERGY_COSTED_ISOTROPIC_SCHEMA,
    }:
        raise ValueError(
            "entities.natal_dispersal_schema must be 'disabled' or "
            f"{NATAL_DISPERSAL_INHERITED_ENERGY_COSTED_ISOTROPIC_SCHEMA!r}"
        )
    natal_dispersal_values = (
        cfg.entities.natal_dispersal_max_distance,
        cfg.entities.natal_dispersal_energy_per_distance,
    )
    if any(not math.isfinite(value) or value < 0.0 for value in natal_dispersal_values):
        raise ValueError("natal dispersal distance and energy cost must be finite and non-negative")
    if natal_dispersal_schema == NATAL_DISPERSAL_DISABLED_SCHEMA:
        if any(value != 0.0 for value in natal_dispersal_values):
            raise ValueError("disabled natal dispersal requires zero distance and energy cost")
    else:
        if not all(value > 0.0 for value in natal_dispersal_values):
            raise ValueError("enabled natal dispersal requires positive distance and energy cost")
        if cfg.entities.natal_dispersal_max_distance > 0.5 * min(
            cfg.world.width, cfg.world.height
        ):
            raise ValueError(
                "natal dispersal max distance cannot exceed half the minimum world extent"
            )
    reproduction_schema = cfg.entities.reproduction_schema
    if reproduction_schema not in {
        "legacy-fixed-threshold-loss-v1",
        "fixed-conservative-offspring-investment-v3",
        "inherited-conservative-offspring-investment-v2",
    }:
        raise ValueError(
            "entities.reproduction_schema must be "
            "'legacy-fixed-threshold-loss-v1', "
            "'fixed-conservative-offspring-investment-v3', or "
            "'inherited-conservative-offspring-investment-v2'"
        )
    reproduction_values = (
        cfg.entities.reproduction_threshold,
        cfg.entities.reproduction_cost,
        cfg.entities.reproduction_parent_reserve,
    )
    if any(not math.isfinite(value) or value < 0.0 for value in reproduction_values):
        raise ValueError("reproduction thresholds, overhead, and reserve must be finite and non-negative")
    investment_levels = tuple(float(value) for value in cfg.entities.reproduction_investment_levels)
    if not investment_levels or any(
        not math.isfinite(value) or value < 0.0 for value in investment_levels
    ):
        raise ValueError("reproduction investment levels must be finite and non-negative")
    if tuple(sorted(set(investment_levels))) != investment_levels:
        raise ValueError("reproduction investment levels must be strictly increasing")
    if reproduction_schema == "legacy-fixed-threshold-loss-v1":
        if investment_levels != (0.0,) or cfg.entities.reproduction_parent_reserve != 0.0:
            raise ValueError(
                "legacy reproduction requires investment levels (0.0,) and zero parent reserve"
            )
        if cfg.entities.reproduction_threshold < cfg.entities.reproduction_cost:
            raise ValueError("legacy reproduction threshold must cover its fixed cost")
    else:
        if not all(value > 0.0 for value in investment_levels):
            raise ValueError("conservative reproduction investment levels must be positive")
        if reproduction_schema == "fixed-conservative-offspring-investment-v3":
            if len(investment_levels) != 1:
                raise ValueError(
                    "fixed conservative reproduction requires exactly one investment level"
                )
            fixed_requirement = (
                cfg.entities.reproduction_cost
                + investment_levels[0]
                + cfg.entities.reproduction_parent_reserve
            )
            if not math.isclose(
                cfg.entities.reproduction_threshold,
                fixed_requirement,
                rel_tol=0.0,
                abs_tol=1e-9,
            ):
                raise ValueError(
                    "fixed conservative reproduction threshold must equal "
                    "overhead + endowment + parent reserve"
                )
        elif cfg.entities.danger_evidence_schema == "inherited-direct-trace-mixture-v1":
            raise ValueError(
                "inherited reproduction investment and inherited danger mixture both use morphology gene 6"
            )
        if max(investment_levels) + cfg.entities.reproduction_cost + cfg.entities.reproduction_parent_reserve > cfg.entities.max_energy:
            raise ValueError(
                "maximum reproduction investment, overhead, and reserve must fit max_energy"
            )

    sensing_schema = cfg.entities.resource_sensing_schema
    if sensing_schema not in {
        "disabled",
        "inherited-discrete-gradient-radius-v1",
        "inherited-affinity-routed-gradient-radius-v2",
        "inherited-affinity-budgeted-gradient-radius-v3",
        "inherited-demand-gated-affinity-budgeted-gradient-radius-v4",
    }:
        raise ValueError(
            "entities.resource_sensing_schema must be 'disabled', "
            "'inherited-discrete-gradient-radius-v1', "
            "'inherited-affinity-routed-gradient-radius-v2', "
            "'inherited-affinity-budgeted-gradient-radius-v3', or "
            "'inherited-demand-gated-affinity-budgeted-gradient-radius-v4'"
        )
    sensing_levels = tuple(int(value) for value in cfg.entities.resource_sensing_radius_levels)
    if not sensing_levels or any(value <= 0 for value in sensing_levels):
        raise ValueError("resource sensing radius levels must be positive")
    if tuple(sorted(set(sensing_levels))) != sensing_levels:
        raise ValueError("resource sensing radius levels must be strictly increasing")
    max_periodic_radius = min(cfg.world.grid_x, cfg.world.grid_y) // 2
    if max(sensing_levels) > max_periodic_radius:
        raise ValueError("resource sensing radius exceeds half the smallest grid dimension")
    sensing_costs = (
        cfg.entities.resource_sensing_maintenance_energy_per_radius,
        cfg.entities.resource_sensing_use_energy_per_radius,
        cfg.entities.resource_sensing_development_energy_per_radius,
    )
    if any(not math.isfinite(value) or value < 0.0 for value in sensing_costs):
        raise ValueError("resource sensing costs must be finite and non-negative")
    if sensing_schema == "disabled":
        if sensing_levels != (1,) or any(value != 0.0 for value in sensing_costs):
            raise ValueError(
                "disabled resource sensing requires radius level (1,) and zero costs"
            )
    elif not all(value > 0.0 for value in sensing_costs):
        raise ValueError(
            "inherited resource sensing requires positive maintenance, use, and development costs"
        )
    if (
        sensing_schema in {
            "inherited-affinity-routed-gradient-radius-v2",
            "inherited-affinity-budgeted-gradient-radius-v3",
            "inherited-demand-gated-affinity-budgeted-gradient-radius-v4",
        }
        and cfg.entities.resource_affinity_schema
        != "normalized-four-resource-affinity-v1"
    ):
        raise ValueError(
            "channel-routed resource sensing requires normalized four-resource affinity"
        )
    if (
        sensing_schema
        == "inherited-demand-gated-affinity-budgeted-gradient-radius-v4"
        and cfg.physiology.schema
        not in {
            "transport-metabolism-messenger-tissue-resource-v5",
            "transport-metabolism-messenger-tissue-resource-v6",
            "transport-metabolism-messenger-tissue-resource-v7",
            "transport-metabolism-messenger-tissue-resource-v8",
            "transport-metabolism-messenger-tissue-resource-v9",
            "transport-metabolism-messenger-tissue-resource-v10",
            "transport-metabolism-messenger-tissue-resource-v11",
        }
    ):
        raise ValueError(
            "demand-gated resource sensing requires conservative per-channel storage"
        )
    if (
        not math.isfinite(cfg.world.width)
        or not math.isfinite(cfg.world.height)
        or cfg.world.width <= 0.0
        or cfg.world.height <= 0.0
    ):
        raise ValueError("world width and height must be finite and positive")
    if cfg.run.ticks <= 0:
        raise ValueError("ticks must be positive")
    if any(int(value) < 0 for value in cfg.run.checkpoint_ticks):
        raise ValueError("run.checkpoint_ticks must be non-negative")
    if tuple(sorted(set(int(value) for value in cfg.run.checkpoint_ticks))) != tuple(
        int(value) for value in cfg.run.checkpoint_ticks
    ):
        raise ValueError("run.checkpoint_ticks must be sorted and unique")
    if not isinstance(cfg.run.gpu_harvest_conflict_planner, bool):
        raise ValueError("run.gpu_harvest_conflict_planner must be a boolean")
    if cfg.run.experiment_mode not in {"scientific", "entertainment"}:
        raise ValueError("run.experiment_mode must be 'scientific' or 'entertainment'")
    if cfg.run.evolution_evaluation_period <= 0:
        raise ValueError("run.evolution_evaluation_period must be positive")
    if cfg.run.long_run_diagnostics_schema not in {
        "disabled",
        "long-run-evolution-diagnostics-v1",
    }:
        raise ValueError(
            "run.long_run_diagnostics_schema must be 'disabled' or "
            "'long-run-evolution-diagnostics-v1'"
        )
    if cfg.run.long_run_diagnostics_enabled != (
        cfg.run.long_run_diagnostics_schema == "long-run-evolution-diagnostics-v1"
    ):
        raise ValueError(
            "long-run diagnostics enabled/schema fields must agree"
        )
    if cfg.run.spatial_stress_diagnostics_schema not in {
        "disabled",
        "spatial-local-stress-diagnostics-v1",
        "spatial-local-stress-culture-diagnostics-v2",
    }:
        raise ValueError(
            "run.spatial_stress_diagnostics_schema must be 'disabled' or "
            "'spatial-local-stress-diagnostics-v1' or 'spatial-local-stress-culture-diagnostics-v2'"
        )
    if cfg.run.spatial_stress_diagnostics_enabled != (
        cfg.run.spatial_stress_diagnostics_schema
        in {
            "spatial-local-stress-diagnostics-v1",
            "spatial-local-stress-culture-diagnostics-v2",
        }
    ):
        raise ValueError(
            "spatial stress diagnostics enabled/schema fields must agree"
        )
    if cfg.run.spatial_stress_regions_x <= 0 or cfg.run.spatial_stress_regions_y <= 0:
        raise ValueError("spatial stress diagnostic region dimensions must be positive")
    if cfg.run.spatial_stress_region_schema != "normalized-fixed-count-grid-v1":
        raise ValueError(
            "run.spatial_stress_region_schema must be "
            "'normalized-fixed-count-grid-v1'"
        )
    if (
        cfg.run.spatial_stress_regions_x > cfg.world.grid_x
        or cfg.run.spatial_stress_regions_y > cfg.world.grid_y
    ):
        raise ValueError(
            "spatial stress diagnostic grid cannot exceed the physical world grid"
        )
    if cfg.run.subject_structure_diagnostics_schema not in {
        "disabled",
        "stable-membership-subject-succession-v1",
    }:
        raise ValueError(
            "run.subject_structure_diagnostics_schema must be 'disabled' or "
            "'stable-membership-subject-succession-v1'"
        )
    if cfg.run.subject_structure_diagnostics_enabled != (
        cfg.run.subject_structure_diagnostics_schema
        == "stable-membership-subject-succession-v1"
    ):
        raise ValueError(
            "subject structure diagnostics enabled/schema fields must agree"
        )
    if cfg.run.environment_atlas_diagnostics_schema not in {
        "disabled",
        "multiscale-subject-environment-atlas-v1",
        "multiscale-subject-environment-atlas-v2",
    }:
        raise ValueError(
            "run.environment_atlas_diagnostics_schema must be 'disabled', "
            "'multiscale-subject-environment-atlas-v1', or "
            "'multiscale-subject-environment-atlas-v2'"
        )
    if cfg.run.environment_atlas_diagnostics_enabled != (
        cfg.run.environment_atlas_diagnostics_schema
        in {
            "multiscale-subject-environment-atlas-v1",
            "multiscale-subject-environment-atlas-v2",
        }
    ):
        raise ValueError(
            "environment atlas diagnostics enabled/schema fields must agree"
        )
    if cfg.run.environment_atlas_diagnostics_enabled and not cfg.run.environment_atlas_scales:
        raise ValueError(
            "enabled environment atlas diagnostics require at least one scale"
        )
    seen_atlas_scales: set[tuple[int, int]] = set()
    for scale in cfg.run.environment_atlas_scales:
        if len(scale) != 2:
            raise ValueError("each environment atlas scale must contain [x, y]")
        regions_x, regions_y = (int(scale[0]), int(scale[1]))
        if regions_x <= 0 or regions_y <= 0:
            raise ValueError("environment atlas scale dimensions must be positive")
        if regions_x > cfg.world.grid_x or regions_y > cfg.world.grid_y:
            raise ValueError(
                "environment atlas scales cannot exceed the physical world grid"
            )
        normalized_scale = (regions_x, regions_y)
        if normalized_scale in seen_atlas_scales:
            raise ValueError("environment atlas scales must be unique")
        seen_atlas_scales.add(normalized_scale)
    if not cfg.run.environment_atlas_diagnostics_enabled and cfg.run.environment_atlas_scales:
        raise ValueError(
            "disabled environment atlas diagnostics require an empty scale list"
        )
    if cfg.run.group_function_diagnostics_schema not in {
        "disabled",
        "group-functional-division-diagnostics-v1",
    }:
        raise ValueError(
            "run.group_function_diagnostics_schema must be 'disabled' or "
            "'group-functional-division-diagnostics-v1'"
        )
    if cfg.run.group_function_diagnostics_enabled != (
        cfg.run.group_function_diagnostics_schema
        == "group-functional-division-diagnostics-v1"
    ):
        raise ValueError(
            "group function diagnostics enabled/schema fields must agree"
        )
    if (
        not isinstance(cfg.run.group_function_window_ticks, int)
        or isinstance(cfg.run.group_function_window_ticks, bool)
        or cfg.run.group_function_window_ticks <= 0
    ):
        raise ValueError(
            "run.group_function_window_ticks must be a positive integer"
        )
    if cfg.run.reconnaissance_diagnostics_schema not in {
        "disabled",
        "reconnaissance-pressure-chain-diagnostics-v1",
    }:
        raise ValueError(
            "run.reconnaissance_diagnostics_schema must be 'disabled' or "
            "'reconnaissance-pressure-chain-diagnostics-v1'"
        )
    if cfg.run.reconnaissance_diagnostics_enabled != (
        cfg.run.reconnaissance_diagnostics_schema
        == "reconnaissance-pressure-chain-diagnostics-v1"
    ):
        raise ValueError(
            "reconnaissance diagnostics enabled/schema fields must agree"
        )
    if (
        not isinstance(cfg.run.reconnaissance_window_ticks, int)
        or isinstance(cfg.run.reconnaissance_window_ticks, bool)
        or cfg.run.reconnaissance_window_ticks <= 0
    ):
        raise ValueError(
            "run.reconnaissance_window_ticks must be a positive integer"
        )
    if cfg.entities.resource_load_schema not in {
        "disabled",
        "raw-store-mobility-burden-v1",
    }:
        raise ValueError(
            "entities.resource_load_schema must be 'disabled' or "
            "'raw-store-mobility-burden-v1'"
        )
    if cfg.entities.resource_contest_schema not in {
        "disabled",
        "co-located-harvest-contest-v1",
        "rival-harvest-depletion-pressure-v2",
    }:
        raise ValueError(
            "entities.resource_contest_schema must be 'disabled', "
            "'co-located-harvest-contest-v1', or "
            "'rival-harvest-depletion-pressure-v2'"
        )
    if cfg.entities.danger_sensing_schema not in {
        "disabled",
        "shared-inherited-radius-v1",
    }:
        raise ValueError(
            "entities.danger_sensing_schema must be 'disabled' or "
            "'shared-inherited-radius-v1'"
        )
    if cfg.entities.danger_message_direction_schema not in {
        "disabled",
        "source-bearing-direct-message-v1",
    }:
        raise ValueError(
            "entities.danger_message_direction_schema must be 'disabled' or "
            "'source-bearing-direct-message-v1'"
        )
    for name, value in (
        ("resource_load_speed_penalty_fraction", cfg.entities.resource_load_speed_penalty_fraction),
        ("resource_load_movement_energy_fraction", cfg.entities.resource_load_movement_energy_fraction),
        ("resource_contest_energy_cost_per_pressure", cfg.entities.resource_contest_energy_cost_per_pressure),
        ("resource_contest_integrity_damage_per_pressure", cfg.entities.resource_contest_integrity_damage_per_pressure),
        ("resource_contest_pressure_retention", cfg.entities.resource_contest_pressure_retention),
        ("resource_contest_signal_weight", cfg.entities.resource_contest_signal_weight),
        ("danger_message_direction_weight", cfg.entities.danger_message_direction_weight),
    ):
        if not math.isfinite(float(value)) or float(value) < 0.0:
            raise ValueError(f"entities.{name} must be finite and non-negative")
    if cfg.entities.resource_load_speed_penalty_fraction > 1.0:
        raise ValueError(
            "entities.resource_load_speed_penalty_fraction must be at most 1"
        )
    if cfg.entities.resource_contest_pressure_retention > 1.0:
        raise ValueError(
            "entities.resource_contest_pressure_retention must be at most 1"
        )
    if (
        cfg.entities.resource_contest_schema
        == "rival-harvest-depletion-pressure-v2"
        and (
            cfg.entities.resource_contest_energy_cost_per_pressure != 0.0
            or cfg.entities.resource_contest_integrity_damage_per_pressure != 0.0
        )
    ):
        raise ValueError(
            "rival-harvest-depletion-pressure-v2 uses natural resource depletion "
            "and requires zero synthetic energy/integrity contest costs"
        )
    if (
        not isinstance(cfg.entities.resource_contest_radius_cells, int)
        or isinstance(cfg.entities.resource_contest_radius_cells, bool)
        or not 0 <= cfg.entities.resource_contest_radius_cells <= 2
    ):
        raise ValueError(
            "entities.resource_contest_radius_cells must be an integer in [0, 2]"
        )
    if cfg.entities.resource_load_schema == "disabled" and (
        cfg.entities.resource_load_speed_penalty_fraction != 0.0
        or cfg.entities.resource_load_movement_energy_fraction != 0.0
    ):
        raise ValueError("disabled resource load schema requires zero costs")
    if cfg.entities.resource_contest_schema == "disabled" and any(
        value != 0.0
        for value in (
            cfg.entities.resource_contest_energy_cost_per_pressure,
            cfg.entities.resource_contest_integrity_damage_per_pressure,
            cfg.entities.resource_contest_pressure_retention,
            cfg.entities.resource_contest_signal_weight,
            cfg.entities.resource_contest_radius_cells,
        )
    ):
        raise ValueError("disabled resource contest schema requires zero parameters")
    if cfg.entities.danger_message_direction_schema == "disabled" and (
        cfg.entities.danger_message_direction_weight != 0.0
    ):
        raise ValueError(
            "disabled danger message direction requires zero weight"
        )
    if cfg.entities.danger_message_direction_schema != "disabled" and (
        cfg.entities.resource_contest_schema == "disabled"
        or cfg.entities.danger_message_direction_weight <= 0.0
    ):
        raise ValueError(
            "source-bearing danger messages require enabled contest and positive weight"
        )
    if cfg.entities.danger_sensing_schema != "disabled" and (
        cfg.entities.resource_sensing_schema == "disabled"
    ):
        raise ValueError(
            "shared inherited danger sensing requires enabled resource sensing"
        )
    if not isinstance(cfg.run.full_checkpoint_enabled, bool):
        raise ValueError("run.full_checkpoint_enabled must be a boolean")
    if not isinstance(cfg.run.validation_mode, bool):
        raise ValueError("run.validation_mode must be a boolean")
    if cfg.run.gpu_semantics_mode not in {"strict-reference", "hybrid-accelerated"}:
        raise ValueError(
            "run.gpu_semantics_mode must be one of: "
            "'strict-reference', 'hybrid-accelerated'"
        )
    if cfg.run.gpu_memory_pool_policy not in {
        "bounded-cache-v1",
        "unbounded-default-v1",
    }:
        raise ValueError(
            "run.gpu_memory_pool_policy must be one of: "
            "'bounded-cache-v1', 'unbounded-default-v1'"
        )
    if (
        not isinstance(cfg.run.gpu_memory_pool_cache_limit_bytes, int)
        or isinstance(cfg.run.gpu_memory_pool_cache_limit_bytes, bool)
        or cfg.run.gpu_memory_pool_cache_limit_bytes < 0
    ):
        raise ValueError(
            "run.gpu_memory_pool_cache_limit_bytes must be a non-negative integer"
        )
    if (
        not isinstance(cfg.run.gpu_memory_pool_trim_period, int)
        or isinstance(cfg.run.gpu_memory_pool_trim_period, bool)
        or cfg.run.gpu_memory_pool_trim_period <= 0
    ):
        raise ValueError(
            "run.gpu_memory_pool_trim_period must be a positive integer"
        )
    if len(cfg.environment.resource_regeneration) != 4 or len(cfg.environment.resource_capacity) != 4:
        raise ValueError("MVP requires exactly four resource channels")
    if any(v < 0 for v in cfg.environment.resource_regeneration):
        raise ValueError("resource regeneration cannot be negative")
    if any(v <= 0 for v in cfg.environment.resource_capacity):
        raise ValueError("resource capacities must be positive")
    if cfg.environment.schema not in {
        "legacy-four-channel-v1",
        "spatially-asynchronous-multiniche-v1",
        "orthogonal-four-resource-niche-v1",
        "orthogonal-four-resource-renewal-v2",
        "persistent-multiscale-four-resource-renewal-v3",
        "structured-province-resource-network-v4",
        "composable-spatiotemporal-four-resource-renewal-v5",
    }:
        raise ValueError(
            "environment.schema must be 'legacy-four-channel-v1', "
            "'spatially-asynchronous-multiniche-v1', or "
            "'orthogonal-four-resource-niche-v1', or "
            "'orthogonal-four-resource-renewal-v2', or "
            "'persistent-multiscale-four-resource-renewal-v3', or "
            "'composable-spatiotemporal-four-resource-renewal-v5'"
        )
    for name, values in (
        ("resource_temporal_phase_offsets", cfg.environment.resource_temporal_phase_offsets),
        ("resource_spatial_phase_x", cfg.environment.resource_spatial_phase_x),
        ("resource_spatial_phase_y", cfg.environment.resource_spatial_phase_y),
        ("harvest_channel_multipliers", cfg.environment.harvest_channel_multipliers),
    ):
        if len(values) != 4 or any(not math.isfinite(float(value)) for value in values):
            raise ValueError(f"environment.{name} must contain four finite values")
    if any(value < 0.0 for value in cfg.environment.harvest_channel_multipliers):
        raise ValueError("environment.harvest_channel_multipliers cannot be negative")
    if (
        len(cfg.environment.resource_field_baselines) != 4
        or any(
            not math.isfinite(float(value))
            for value in cfg.environment.resource_field_baselines
        )
    ):
        raise ValueError(
            "environment.resource_field_baselines must contain four finite values"
        )
    if (
        not math.isfinite(float(cfg.environment.resource_field_floor))
        or not math.isfinite(float(cfg.environment.resource_field_ceiling))
        or not 0.0 <= float(cfg.environment.resource_field_floor)
        < float(cfg.environment.resource_field_ceiling)
        <= 1.0
    ):
        raise ValueError(
            "environment resource field floor/ceiling must satisfy 0 <= floor < ceiling <= 1"
        )
    components = cfg.environment.resource_field_components
    if len(components) != 4:
        raise ValueError(
            "environment.resource_field_components must contain four channel lists"
        )
    composable = (
        cfg.environment.schema
        == "composable-spatiotemporal-four-resource-renewal-v5"
    )
    if composable:
        for channel, channel_components in enumerate(components):
            if not channel_components:
                raise ValueError(
                    "composable resource fields require at least one component per channel"
                )
            baseline = float(cfg.environment.resource_field_baselines[channel])
            if not (
                float(cfg.environment.resource_field_floor) < baseline
                < float(cfg.environment.resource_field_ceiling)
            ):
                raise ValueError(
                    "composable resource baselines must lie strictly within floor/ceiling"
                )
            amplitude_total = 0.0
            for component in channel_components:
                if component.schema not in {
                    "traveling-wave-v1",
                    "moving-province-v1",
                }:
                    raise ValueError(
                        "resource field component schema must be traveling-wave-v1 "
                        "or moving-province-v1"
                    )
                if (
                    not math.isfinite(float(component.amplitude))
                    or float(component.amplitude) <= 0.0
                ):
                    raise ValueError(
                        "resource field component amplitudes must be positive and finite"
                    )
                amplitude_total += float(component.amplitude)
                if (
                    not isinstance(component.temporal_period, int)
                    or isinstance(component.temporal_period, bool)
                    or component.temporal_period <= 0
                ):
                    raise ValueError(
                        "resource field component temporal periods must be positive integers"
                    )
                if component.temporal_direction not in {-1, 0, 1}:
                    raise ValueError(
                        "resource field component temporal_direction must be -1, 0, or 1"
                    )
                if not math.isfinite(float(component.temporal_phase)):
                    raise ValueError(
                        "resource field component temporal phases must be finite"
                    )
                for name, vector in (
                    ("wave_vector", component.wave_vector),
                    ("center", component.center),
                    ("drift_per_period", component.drift_per_period),
                ):
                    if len(vector) != 2 or any(
                        not math.isfinite(float(value)) for value in vector
                    ):
                        raise ValueError(
                            f"resource field component {name} must contain two finite values"
                        )
                if component.schema == "traveling-wave-v1" and (
                    abs(float(component.wave_vector[0]))
                    + abs(float(component.wave_vector[1]))
                    <= 1.0e-12
                ):
                    raise ValueError(
                        "traveling resource waves require a non-zero wave vector"
                    )
                if component.schema == "moving-province-v1" and not (
                    0.0 < float(component.radius) <= 0.5
                ):
                    raise ValueError(
                        "moving resource province radius must be in (0, 0.5]"
                    )
            available = min(
                baseline - float(cfg.environment.resource_field_floor),
                float(cfg.environment.resource_field_ceiling) - baseline,
            )
            if amplitude_total > available + 1.0e-12:
                raise ValueError(
                    "resource field component amplitudes exceed the channel's "
                    "floor/ceiling-preserving budget"
                )
        if any(
            value < 0.0 or value > 0.25
            for value in cfg.environment.resource_diffusion_rates
        ):
            raise ValueError(
                "composable resource diffusion rates must be in [0, 0.25]"
            )
    else:
        defaults = EnvironmentConfig.__dataclass_fields__
        if (
            any(components)
            or cfg.environment.resource_field_baselines
            != defaults["resource_field_baselines"].default
            or cfg.environment.resource_field_floor
            != defaults["resource_field_floor"].default
            or cfg.environment.resource_field_ceiling
            != defaults["resource_field_ceiling"].default
        ):
            raise ValueError(
                "composable resource field settings require the composable "
                "spatiotemporal schema"
            )

    for name, values in (
        ("resource_cycle_periods", cfg.environment.resource_cycle_periods),
        ("resource_cycle_amplitudes", cfg.environment.resource_cycle_amplitudes),
        (
            "resource_primary_wave_amplitudes",
            cfg.environment.resource_primary_wave_amplitudes,
        ),
        (
            "resource_secondary_wave_amplitudes",
            cfg.environment.resource_secondary_wave_amplitudes,
        ),
        ("resource_diffusion_rates", cfg.environment.resource_diffusion_rates),
    ):
        if len(values) != 4 or any(not math.isfinite(float(value)) for value in values):
            raise ValueError(f"environment.{name} must contain four finite values")
    for name, vectors in (
        ("resource_primary_wave_vectors", cfg.environment.resource_primary_wave_vectors),
        ("resource_secondary_wave_vectors", cfg.environment.resource_secondary_wave_vectors),
    ):
        if len(vectors) != 4 or any(
            len(vector) != 2
            or any(not math.isfinite(float(component)) for component in vector)
            for vector in vectors
        ):
            raise ValueError(f"environment.{name} must be shaped [4, 2] with finite values")
    if cfg.environment.schema in {
        "orthogonal-four-resource-niche-v1",
        "orthogonal-four-resource-renewal-v2",
        "persistent-multiscale-four-resource-renewal-v3",
        "structured-province-resource-network-v4",
    }:
        if any(int(value) <= 0 for value in cfg.environment.resource_cycle_periods):
            raise ValueError("orthogonal resource cycle periods must be positive")
        if any(
            value < 0.0 or value >= 1.0
            for value in cfg.environment.resource_cycle_amplitudes
        ):
            raise ValueError("orthogonal resource cycle amplitudes must be in [0, 1)")
        if any(
            value < 0.0 or value > 0.45
            for value in cfg.environment.resource_primary_wave_amplitudes
        ) or any(
            value < 0.0 or value > 0.45
            for value in cfg.environment.resource_secondary_wave_amplitudes
        ):
            raise ValueError("orthogonal resource wave amplitudes must be in [0, 0.45]")
        if any(
            primary + secondary > 0.45 + 1e-12
            for primary, secondary in zip(
                cfg.environment.resource_primary_wave_amplitudes,
                cfg.environment.resource_secondary_wave_amplitudes,
                strict=True,
            )
        ):
            raise ValueError("orthogonal resource wave amplitude sums cannot exceed 0.45")
        if any(
            value < 0.0 or value > 0.25
            for value in cfg.environment.resource_diffusion_rates
        ):
            raise ValueError("orthogonal resource diffusion rates must be in [0, 0.25]")
        primary_vectors = tuple(
            (float(vector[0]), float(vector[1]))
            for vector in cfg.environment.resource_primary_wave_vectors
        )
        if len(set(primary_vectors)) != 4 or any(
            abs(x) + abs(y) <= 1e-12 for x, y in primary_vectors
        ):
            raise ValueError(
                "orthogonal resource primary wave vectors must be four distinct non-zero modes"
            )
        if cfg.environment.schema in {
            "persistent-multiscale-four-resource-renewal-v3",
            "structured-province-resource-network-v4",
        }:
            primary_scale_keys = {
                round(float(x) * float(x) + float(y) * float(y), 12)
                for x, y in primary_vectors
            }
            if len(primary_scale_keys) != 4:
                raise ValueError(
                    "multiscale resource renewal requires four distinct primary spatial scales"
                )
            secondary_vectors = tuple(
                (float(vector[0]), float(vector[1]))
                for vector in cfg.environment.resource_secondary_wave_vectors
            )
            if any(abs(x) + abs(y) <= 1e-12 for x, y in secondary_vectors):
                raise ValueError(
                    "multiscale resource secondary wave vectors must be non-zero"
                )
    for name, vectors in (
        ("resource_province_centers", cfg.environment.resource_province_centers),
        (
            "resource_processing_province_offsets",
            cfg.environment.resource_processing_province_offsets,
        ),
    ):
        if len(vectors) != 4 or any(
            len(vector) != 2
            or any(not math.isfinite(float(component)) for component in vector)
            for vector in vectors
        ):
            raise ValueError(
                f"environment.{name} must be shaped [4, 2] with finite values"
            )
    for center in cfg.environment.resource_province_centers:
        if any(float(component) < 0.0 or float(component) >= 1.0 for component in center):
            raise ValueError(
                "environment.resource_province_centers must use normalized [0, 1) coordinates"
            )
    if len(cfg.environment.resource_province_radii) != 4 or any(
        not math.isfinite(float(value)) or not 0.02 <= float(value) <= 0.5
        for value in cfg.environment.resource_province_radii
    ):
        raise ValueError(
            "environment.resource_province_radii must contain four values in [0.02, 0.5]"
        )
    if len(cfg.environment.resource_province_contrasts) != 4 or any(
        not math.isfinite(float(value)) or not 0.0 <= float(value) <= 0.95
        for value in cfg.environment.resource_province_contrasts
    ):
        raise ValueError(
            "environment.resource_province_contrasts must contain four values in [0, 0.95]"
        )
    secondary_weight = float(cfg.environment.resource_province_secondary_weight)
    if not math.isfinite(secondary_weight) or not 0.0 <= secondary_weight <= 1.0:
        raise ValueError(
            "environment.resource_province_secondary_weight must be in [0, 1]"
        )
    if cfg.environment.schema != "structured-province-resource-network-v4":
        defaults = EnvironmentConfig.__dataclass_fields__
        if (
            cfg.environment.resource_province_centers
            != defaults["resource_province_centers"].default
            or cfg.environment.resource_province_radii
            != defaults["resource_province_radii"].default
            or cfg.environment.resource_province_contrasts
            != defaults["resource_province_contrasts"].default
            or cfg.environment.resource_province_secondary_weight
            != defaults["resource_province_secondary_weight"].default
            or cfg.environment.resource_processing_province_offsets
            != defaults["resource_processing_province_offsets"].default
        ):
            raise ValueError(
                "resource province geometry is configurable only under structured-province-resource-network-v4"
            )

    if cfg.environment.resource_processing_schema not in {
        "disabled",
        "phase-shifted-channel-processing-support-v1",
    }:
        raise ValueError(
            "environment.resource_processing_schema must be 'disabled' or "
            "'phase-shifted-channel-processing-support-v1'"
        )
    processing_amplitude = float(
        cfg.environment.resource_processing_support_amplitude
    )
    if not math.isfinite(processing_amplitude) or not 0.0 <= processing_amplitude < 1.0:
        raise ValueError(
            "environment.resource_processing_support_amplitude must be in [0, 1)"
        )
    if cfg.environment.resource_processing_schema == "disabled":
        if processing_amplitude != 0.0:
            raise ValueError(
                "disabled resource processing support requires zero amplitude"
            )
    elif (
        cfg.environment.schema not in {
            "orthogonal-four-resource-renewal-v2",
            "persistent-multiscale-four-resource-renewal-v3",
            "structured-province-resource-network-v4",
        }
        or processing_amplitude <= 0.0
    ):
        raise ValueError(
            "phase-shifted processing support requires persistent orthogonal renewal "
            "and positive amplitude"
        )
    if len(cfg.environment.resource_effect_matrix) != 4 or any(
        len(row) != 5 for row in cfg.environment.resource_effect_matrix
    ):
        raise ValueError("environment.resource_effect_matrix must be shaped [4, 5]")
    if any(
        not math.isfinite(float(value)) or value < 0.0
        for row in cfg.environment.resource_effect_matrix
        for value in row
    ):
        raise ValueError("environment.resource_effect_matrix must be finite and non-negative")
    for name, value in (
        ("hazard_spatial_phase_x", cfg.environment.hazard_spatial_phase_x),
        ("hazard_spatial_phase_y", cfg.environment.hazard_spatial_phase_y),
        ("hazard_temporal_multiplier", cfg.environment.hazard_temporal_multiplier),
        ("hazard_secondary_amplitude", cfg.environment.hazard_secondary_amplitude),
    ):
        if not math.isfinite(float(value)):
            raise ValueError(f"environment.{name} must be finite")
    if cfg.environment.hazard_temporal_multiplier <= 0.0:
        raise ValueError("environment.hazard_temporal_multiplier must be positive")
    if not 0.0 <= cfg.environment.hazard_secondary_amplitude <= 0.5:
        raise ValueError("environment.hazard_secondary_amplitude must be in [0, 0.5]")
    if cfg.environment.mortality_trace_schema not in {
        "disabled",
        "local-decaying-mortality-trace-v1",
    }:
        raise ValueError(
            "environment.mortality_trace_schema must be 'disabled' or "
            "'local-decaying-mortality-trace-v1'"
        )
    for name, value in (
        ("mortality_trace_decay", cfg.environment.mortality_trace_decay),
        ("mortality_trace_diffusion", cfg.environment.mortality_trace_diffusion),
        ("mortality_trace_deposit", cfg.environment.mortality_trace_deposit),
        ("mortality_trace_max", cfg.environment.mortality_trace_max),
        (
            "mortality_trace_observation_weight",
            cfg.environment.mortality_trace_observation_weight,
        ),
    ):
        if not math.isfinite(float(value)):
            raise ValueError(f"environment.{name} must be finite")
    if not 0.0 <= cfg.environment.mortality_trace_decay <= 1.0:
        raise ValueError("environment.mortality_trace_decay must be in [0, 1]")
    if not 0.0 <= cfg.environment.mortality_trace_diffusion <= 0.25:
        raise ValueError("environment.mortality_trace_diffusion must be in [0, 0.25]")
    if cfg.environment.mortality_trace_deposit < 0.0:
        raise ValueError("environment.mortality_trace_deposit cannot be negative")
    if cfg.environment.mortality_trace_max <= 0.0:
        raise ValueError("environment.mortality_trace_max must be positive")
    if cfg.environment.mortality_trace_observation_weight < 0.0:
        raise ValueError(
            "environment.mortality_trace_observation_weight cannot be negative"
        )
    if cfg.environment.abiotic_field_schema not in {"disabled", "composable-spatiotemporal-abiotic-fields-v1"}:
        raise ValueError("environment.abiotic_field_schema must be disabled or composable-spatiotemporal-abiotic-fields-v1")
    abiotic_specs = (
        ("terrain", cfg.environment.terrain_field_baseline, cfg.environment.terrain_field_components, 0.0),
        ("signal_openness", cfg.environment.signal_openness_field_baseline, cfg.environment.signal_openness_field_components, 1.0),
        ("hazard", cfg.environment.hazard_field_baseline, cfg.environment.hazard_field_components, 0.5),
    )
    abiotic_enabled = cfg.environment.abiotic_field_schema == "composable-spatiotemporal-abiotic-fields-v1"
    if not abiotic_enabled:
        for name, baseline, field_components, default_baseline in abiotic_specs:
            if float(baseline) != default_baseline or field_components:
                raise ValueError(f"disabled abiotic compositor requires inert {name} defaults")
    else:
        if not any(items for _, _, items, _ in abiotic_specs):
            raise ValueError("enabled abiotic compositor requires at least one component")
        for name, baseline, items, _ in abiotic_specs:
            if not math.isfinite(float(baseline)) or not 0.0 <= float(baseline) <= 1.0:
                raise ValueError(f"environment.{name}_field_baseline must be in [0, 1]")
            total = 0.0
            for component in items:
                if component.schema not in {"traveling-wave-v1", "moving-province-v1"}:
                    raise ValueError(f"environment {name} component schema must be traveling-wave-v1 or moving-province-v1")
                if not math.isfinite(float(component.amplitude)) or component.amplitude <= 0.0:
                    raise ValueError(f"environment {name} component amplitudes must be positive and finite")
                total += float(component.amplitude)
                if not isinstance(component.temporal_period, int) or isinstance(component.temporal_period, bool) or component.temporal_period <= 0:
                    raise ValueError(f"environment {name} component temporal periods must be positive integers")
                if component.temporal_direction not in {-1, 0, 1}:
                    raise ValueError(f"environment {name} component temporal_direction must be -1, 0, or 1")
                if component.schema == "traveling-wave-v1" and (len(component.wave_vector) != 2 or not all(math.isfinite(float(v)) for v in component.wave_vector)):
                    raise ValueError(f"environment {name} traveling wave requires a finite 2-vector")
                if component.schema == "moving-province-v1":
                    if len(component.center) != 2 or len(component.drift_per_period) != 2:
                        raise ValueError(f"environment {name} moving province requires 2D center/drift")
                    if not math.isfinite(float(component.radius)) or component.radius <= 0.0:
                        raise ValueError(f"environment {name} moving province radius must be positive")
            if total > min(float(baseline), 1.0-float(baseline)) + 1e-12:
                raise ValueError(f"environment {name} component amplitudes exceed baseline boundary margin")
        if cfg.environment.terrain_field_components and (cfg.environment.terrain_floor != 0.0 or cfg.environment.terrain_amplitude != 0.0):
            raise ValueError("composable terrain cannot be combined with legacy terrain waveform")
        if cfg.environment.signal_openness_field_components and any(value != default for value, default in ((cfg.environment.signal_openness_floor,1.0),(cfg.environment.signal_openness_amplitude,0.0),(cfg.environment.signal_openness_period,0),(cfg.environment.signal_openness_wave_x,1.0),(cfg.environment.signal_openness_wave_y,0.0),(cfg.environment.signal_openness_phase_offset,0.0))):
            raise ValueError("composable signal openness cannot be combined with legacy openness waveform")
        if cfg.environment.hazard_field_components and any(value != default for value, default in ((cfg.environment.hazard_spatial_phase_x,0.0),(cfg.environment.hazard_spatial_phase_y,0.0),(cfg.environment.hazard_temporal_multiplier,1.0),(cfg.environment.hazard_secondary_amplitude,0.0))):
            raise ValueError("composable hazard cannot be combined with legacy hazard extensions")

    if cfg.environment.environment_object_schema not in {
        "disabled",
        "sparse-multi-axis-object-substrate-v1",
    }:
        raise ValueError(
            "environment.environment_object_schema must be disabled or "
            "sparse-multi-axis-object-substrate-v1"
        )
    object_specs = tuple(cfg.environment.environment_objects)
    if cfg.environment.environment_object_schema == "disabled":
        if object_specs:
            raise ValueError("disabled environment object substrate requires an empty object list")
    else:
        if not object_specs:
            raise ValueError("enabled environment object substrate requires at least one object")
        object_ids = tuple(int(item.object_id) for item in object_specs)
        if tuple(sorted(object_ids)) != object_ids:
            raise ValueError("environment objects must be canonicalized by object_id")
        if len(set(object_ids)) != len(object_ids):
            raise ValueError("environment object IDs must be unique")
        for item in object_specs:
            if item.object_id <= 0 or item.object_id > (1 << 64) - 1:
                raise ValueError("environment object IDs must fit positive uint64")
            if len(item.position) != 2 or not all(math.isfinite(float(v)) for v in item.position):
                raise ValueError("environment object positions must be finite 2-vectors")
            x, y = (float(v) for v in item.position)
            if not (0.0 <= x < cfg.world.width and 0.0 <= y < cfg.world.height):
                raise ValueError("environment object positions must lie inside world bounds")
            if len(item.material_state) != 4 or any(
                not math.isfinite(float(v)) or float(v) < 0.0
                for v in item.material_state
            ):
                raise ValueError("environment object material_state must contain four finite non-negative values")
            if not math.isfinite(float(item.mass)) or float(item.mass) <= 0.0:
                raise ValueError("environment object mass must be positive and finite")
            if not math.isfinite(float(item.temperature)):
                raise ValueError("environment object temperature must be finite")
            if not math.isfinite(float(item.integrity)) or not 0.0 <= float(item.integrity) <= 1.0:
                raise ValueError("environment object integrity must be in [0, 1]")
            if not math.isfinite(float(item.mobility)) or not 0.0 <= float(item.mobility) <= 1.0:
                raise ValueError("environment object mobility must be in [0, 1]")

    observation_schema = cfg.environment.environment_object_observation_schema
    transduction_schema = cfg.environment.environment_transduction_schema
    if observation_schema not in {"disabled", "partial-object-field-observation-v1"}:
        raise ValueError("environment_object_observation_schema must be disabled or partial-object-field-observation-v1")
    if observation_schema == "disabled":
        if (
            transduction_schema != "disabled"
            or cfg.environment.environment_object_observation_radius != 0.0
            or cfg.environment.environment_object_observation_capacity != 0
            or cfg.environment.environment_field_transduction_matrix
            or cfg.environment.environment_object_transduction_matrix
        ):
            raise ValueError("disabled ENV-D observation requires inert observation/transduction settings")
    else:
        if cfg.environment.environment_object_schema != "sparse-multi-axis-object-substrate-v1":
            raise ValueError("ENV-D object observation requires the sparse object substrate")
        if transduction_schema != "configurable-linear-carrier-transduction-v1":
            raise ValueError("ENV-D requires configurable-linear-carrier-transduction-v1")
        if not math.isfinite(float(cfg.environment.environment_object_observation_radius)) or cfg.environment.environment_object_observation_radius <= 0.0:
            raise ValueError("ENV-D observation radius must be positive and finite")
        if not isinstance(cfg.environment.environment_object_observation_capacity, int) or isinstance(cfg.environment.environment_object_observation_capacity, bool) or cfg.environment.environment_object_observation_capacity <= 0:
            raise ValueError("ENV-D observation capacity must be a positive integer")
        field_matrix = cfg.environment.environment_field_transduction_matrix
        object_matrix = cfg.environment.environment_object_transduction_matrix
        if len(field_matrix) != 4 or any(len(row) != 5 for row in field_matrix):
            raise ValueError("ENV-D field transduction matrix must be shaped [4, 5]")
        if len(object_matrix) != 4 or any(len(row) != 8 for row in object_matrix):
            raise ValueError("ENV-D object transduction matrix must be shaped [4, 8]")
        if any(not math.isfinite(float(v)) for row in field_matrix for v in row) or any(not math.isfinite(float(v)) for row in object_matrix for v in row):
            raise ValueError("ENV-D transduction matrices must be finite")
        if not any(abs(float(v)) > 0.0 for row in field_matrix for v in row) or not any(abs(float(v)) > 0.0 for row in object_matrix for v in row):
            raise ValueError("ENV-D transduction matrices must contain at least one non-zero weight")

    interaction_schema = cfg.environment.environment_subject_object_interaction_schema
    if interaction_schema not in {"disabled", "conservative-contact-transfer-deposit-v1"}:
        raise ValueError(
            "environment_subject_object_interaction_schema must be disabled or "
            "conservative-contact-transfer-deposit-v1"
        )
    if interaction_schema == "disabled":
        if (
            float(cfg.environment.environment_subject_object_contact_radius) != 0.0
            or float(cfg.environment.environment_subject_object_energy_cost_per_material_unit) != 0.0
        ):
            raise ValueError("disabled ENV-E2 interaction requires inert radius/cost settings")
    else:
        if cfg.environment.environment_object_schema != "sparse-multi-axis-object-substrate-v1":
            raise ValueError("ENV-E2 interaction requires the sparse object substrate")
        from .differentiation.physiology import resource_metabolism_enabled
        if not resource_metabolism_enabled(cfg):
            raise ValueError("ENV-E2 interaction requires subject raw resource_store physiology")
        radius = float(cfg.environment.environment_subject_object_contact_radius)
        cost = float(cfg.environment.environment_subject_object_energy_cost_per_material_unit)
        if not math.isfinite(radius) or radius <= 0.0:
            raise ValueError("ENV-E2 contact radius must be positive and finite")
        if not math.isfinite(cost) or cost < 0.0:
            raise ValueError("ENV-E2 material interaction energy cost must be finite and non-negative")

    custody_schema = cfg.environment.environment_object_custody_schema
    contest_schema = cfg.environment.environment_object_contested_access_schema
    if custody_schema not in {"disabled", "identity-preserving-object-custody-v1"}:
        raise ValueError("environment_object_custody_schema must be disabled or identity-preserving-object-custody-v1")
    custody_values = (
        float(cfg.environment.environment_object_contained_emission_scale),
        float(cfg.environment.environment_object_contained_structure_scale),
        float(cfg.environment.environment_object_detection_threshold),
        float(cfg.environment.environment_object_contained_access_base_probability),
        float(cfg.environment.environment_object_exposed_access_base_probability),
        float(cfg.environment.environment_object_contested_agility_scale),
    )
    if custody_schema == "disabled":
        if contest_schema != "disabled" or any(value != 0.0 for value in custody_values):
            raise ValueError("disabled ENV-E3 custody requires inert exposure/contest settings")
    else:
        if cfg.environment.environment_object_schema != "sparse-multi-axis-object-substrate-v1":
            raise ValueError("ENV-E3 custody requires the sparse object substrate")
        if contest_schema not in {"disabled", "detection-agility-contested-access-v1"}:
            raise ValueError("environment_object_contested_access_schema is invalid")
        (
            emission_scale, structure_scale, detection_threshold, contained_base_access,
            exposed_base_access, agility_scale,
        ) = custody_values
        if not (0.0 <= emission_scale <= 1.0 and 0.0 <= structure_scale <= 1.0):
            raise ValueError("ENV-E3 contained exposure scales must be in [0,1]")
        if not math.isfinite(detection_threshold) or detection_threshold < 0.0:
            raise ValueError("ENV-E3 detection threshold must be finite and non-negative")
        if contest_schema == "disabled":
            if contained_base_access != 0.0 or exposed_base_access != 0.0 or agility_scale != 0.0:
                raise ValueError("disabled ENV-E3 contested access requires inert contest settings")
        else:
            if not (0.0 < contained_base_access < 1.0):
                raise ValueError("ENV-E3 contained access base probability must be in (0,1)")
            if not (0.0 < exposed_base_access < 1.0):
                raise ValueError("ENV-E3 exposed access base probability must be in (0,1)")
            if not math.isfinite(agility_scale) or agility_scale <= 0.0:
                raise ValueError("ENV-E3 contested agility scale must be positive and finite")

    transition_energy_cost = float(cfg.environment.environment_object_custody_transition_energy_cost)
    contested_failure_integrity_cost = float(cfg.environment.environment_object_contested_failure_integrity_cost)
    if not math.isfinite(transition_energy_cost) or transition_energy_cost < 0.0:
        raise ValueError("ENV-E3 custody transition energy cost must be finite and non-negative")
    if not math.isfinite(contested_failure_integrity_cost) or contested_failure_integrity_cost < 0.0:
        raise ValueError("ENV-E3 contested failure integrity cost must be finite and non-negative")
    contained_maintenance_energy_cost = float(cfg.environment.environment_object_contained_maintenance_energy_cost)
    if not math.isfinite(contained_maintenance_energy_cost) or contained_maintenance_energy_cost < 0.0:
        raise ValueError("ENV-E3 contained maintenance energy cost must be finite and non-negative")
    if custody_schema == "disabled" and (
        transition_energy_cost != 0.0
        or contested_failure_integrity_cost != 0.0
        or contained_maintenance_energy_cost != 0.0
    ):
        raise ValueError("disabled ENV-E3 custody requires inert transition settlement costs")

    intent_schema = cfg.policy.subject_object_intent_schema
    if intent_schema not in {"disabled", "inherited-linear-local-object-intent-v1"}:
        raise ValueError(
            "policy.subject_object_intent_schema must be disabled or "
            "inherited-linear-local-object-intent-v1"
        )
    max_request = float(cfg.policy.subject_object_intent_max_request_amount)
    if intent_schema == "disabled":
        if max_request != 0.0:
            raise ValueError("disabled subject-object intent owner requires zero max request amount")
    else:
        if interaction_schema != "conservative-contact-transfer-deposit-v1":
            raise ValueError("subject-object intent owner requires enabled ENV-E2 interaction")
        if cfg.environment.environment_object_observation_schema != "partial-object-field-observation-v1":
            raise ValueError("subject-object intent owner requires enabled ENV-D object observation")
        if not math.isfinite(max_request) or max_request <= 0.0:
            raise ValueError("subject-object intent max request amount must be positive and finite")

    movement_mediation_schema = cfg.policy.subject_object_movement_mediation_schema
    if movement_mediation_schema not in {"disabled", "inherited-linear-object-bearing-direction-v1"}:
        raise ValueError(
            "policy.subject_object_movement_mediation_schema must be disabled or "
            "inherited-linear-object-bearing-direction-v1"
        )
    entity_targeted_movement_schema = cfg.policy.subject_entity_targeted_movement_mediation_schema
    if entity_targeted_movement_schema not in {
        "disabled", "current-observed-entity-targeted-move-social-v1"
    }:
        raise ValueError(
            "policy.subject_entity_targeted_movement_mediation_schema must be disabled or "
            "current-observed-entity-targeted-move-social-v1"
        )
    if entity_targeted_movement_schema != "disabled" and movement_mediation_schema != "disabled":
        raise ValueError(
            "entity-targeted and subject-object movement mediation are mutually exclusive in v1"
        )
    if movement_mediation_schema != "disabled":
        if cfg.environment.environment_object_observation_schema != "partial-object-field-observation-v1":
            raise ValueError("subject-object movement mediation requires enabled ENV-D object observation")

    custody_action_schema = cfg.policy.subject_object_custody_action_schema
    custody_action_map = tuple(int(value) for value in cfg.policy.subject_object_custody_action_map)
    if custody_action_schema not in {"disabled", "canonical-action-local-custody-transition-v1"}:
        raise ValueError(
            "policy.subject_object_custody_action_schema must be disabled or "
            "canonical-action-local-custody-transition-v1"
        )
    if len(custody_action_map) != 8 or any(value < 0 or value > 3 for value in custody_action_map):
        raise ValueError("subject-object custody action map must contain exactly 8 transition codes in [0,3]")
    if custody_action_schema == "disabled":
        if any(custody_action_map):
            raise ValueError("disabled subject-object custody action owner requires an inert zero map")
    else:
        if not any(custody_action_map):
            raise ValueError("enabled subject-object custody action owner requires at least one mapped transition")
        if cfg.environment.environment_object_observation_schema != "partial-object-field-observation-v1":
            raise ValueError("subject-object custody action owner requires enabled ENV-D object observation")
        if interaction_schema != "conservative-contact-transfer-deposit-v1":
            raise ValueError("subject-object custody action owner requires enabled ENV-E2 contact physics")
        if custody_schema != "identity-preserving-object-custody-v1":
            raise ValueError("subject-object custody action owner requires enabled ENV-E3 custody")

    if cfg.environment.environment_object_process_schema not in {
        "disabled",
        "generic-object-process-operators-v1",
    }:
        raise ValueError(
            "environment.environment_object_process_schema must be disabled or "
            "generic-object-process-operators-v1"
        )
    process_specs = tuple(cfg.environment.environment_object_processes)
    execution_schema = cfg.environment.environment_object_process_execution_schema
    if execution_schema not in {"eager-reference-v1", "sparse-dirty-scheduler-v1"}:
        raise ValueError(
            "environment.environment_object_process_execution_schema must be "
            "eager-reference-v1 or sparse-dirty-scheduler-v1"
        )
    if cfg.environment.environment_object_process_schema == "disabled":
        if process_specs:
            raise ValueError("disabled environment object processes require an empty process list")
        if execution_schema != "eager-reference-v1":
            raise ValueError(
                "disabled environment object processes require eager-reference-v1 execution"
            )
    else:
        if cfg.environment.environment_object_schema != "sparse-multi-axis-object-substrate-v1":
            raise ValueError("environment object processes require the sparse multi-axis object substrate")
        if not process_specs:
            raise ValueError("enabled environment object processes require at least one process")
        process_ids = tuple(int(item.process_id) for item in process_specs)
        if tuple(sorted(process_ids)) != process_ids:
            raise ValueError("environment object processes must be canonicalized by process_id")
        if len(set(process_ids)) != len(process_ids):
            raise ValueError("environment object process IDs must be unique")
        object_id_set = {int(item.object_id) for item in object_specs}
        for item in process_specs:
            if item.process_id <= 0 or item.process_id > (1 << 64) - 1:
                raise ValueError("environment object process IDs must fit positive uint64")
            if item.operator not in {"transfer", "transform", "emit", "decay"}:
                raise ValueError("environment object process operator must be transfer, transform, emit, or decay")
            if item.source_object_id not in object_id_set:
                raise ValueError("environment object process source_object_id must reference an existing object")
            if not 0 <= item.source_material_channel < 4:
                raise ValueError("environment object process source material channel must be in [0, 3]")
            if item.operator == "transfer":
                if item.target_object_id not in object_id_set or item.target_object_id == item.source_object_id:
                    raise ValueError("transfer target_object_id must reference a different existing object")
                if not 0 <= item.target_material_channel < 4:
                    raise ValueError("transfer target material channel must be in [0, 3]")
            elif item.operator in {"transform", "decay"}:
                if item.target_object_id != 0:
                    raise ValueError(f"{item.operator} is object-local and requires target_object_id=0")
                if not 0 <= item.target_material_channel < 4 or item.target_material_channel == item.source_material_channel:
                    raise ValueError(f"{item.operator} target material channel must be a different channel in [0, 3]")
            else:
                if item.target_object_id != 0:
                    raise ValueError("emit requires target_object_id=0")
                if not 0 <= item.emission_channel < 4:
                    raise ValueError("emit emission channel must be in [0, 3]")
            if item.operator == "emit":
                if item.target_material_channel != 0:
                    raise ValueError("emit requires target_material_channel=0")
                if item.amount_per_tick != 0.0:
                    raise ValueError("emit does not consume material and requires amount_per_tick=0")
                if not math.isfinite(float(item.emission_gain)) or float(item.emission_gain) < 0.0:
                    raise ValueError("emit emission_gain must be finite and non-negative")
            else:
                if item.emission_channel != 0:
                    raise ValueError("non-emit object processes require emission_channel=0")
                if not math.isfinite(float(item.amount_per_tick)) or float(item.amount_per_tick) <= 0.0:
                    raise ValueError("material-changing object processes require positive finite amount_per_tick")
                if item.emission_gain != 0.0:
                    raise ValueError("non-emit object processes require emission_gain=0")

    gate_schema = cfg.environment.environment_object_process_gate_schema
    gate_specs = tuple(cfg.environment.environment_object_process_gates)
    if gate_schema not in {"disabled", "abiotic-process-window-gates-v1"}:
        raise ValueError(
            "environment.environment_object_process_gate_schema must be disabled or "
            "abiotic-process-window-gates-v1"
        )
    if gate_schema == "disabled":
        if gate_specs:
            raise ValueError("disabled environment object process gates require an empty gate list")
    else:
        if cfg.environment.environment_object_process_schema != "generic-object-process-operators-v1":
            raise ValueError("ENV-F abiotic process gates require enabled generic object processes")
        if cfg.environment.abiotic_field_schema != "composable-spatiotemporal-abiotic-fields-v1":
            raise ValueError("ENV-F abiotic process gates require composable abiotic fields")
        if not gate_specs:
            raise ValueError("enabled ENV-F abiotic process gates require at least one gate")
        process_by_id = {int(item.process_id): item for item in process_specs}
        seen_gate_keys: set[tuple[int, str, str]] = set()
        spatial_component_seen = False
        component_by_field = {
            "terrain": cfg.environment.terrain_field_components,
            "signal_openness": cfg.environment.signal_openness_field_components,
            "hazard": cfg.environment.hazard_field_components,
        }
        for gate in gate_specs:
            if int(gate.process_id) not in process_by_id:
                raise ValueError("ENV-F process gate process_id must reference an existing process")
            if gate.field not in component_by_field:
                raise ValueError("ENV-F process gate field must be terrain, signal_openness, or hazard")
            if gate.sample_at not in {"source", "target"}:
                raise ValueError("ENV-F process gate sample_at must be source or target")
            process = process_by_id[int(gate.process_id)]
            if gate.sample_at == "target" and process.operator != "transfer":
                raise ValueError("ENV-F target sampling is only defined for transfer processes")
            if not (math.isfinite(gate.lower_bound) and math.isfinite(gate.upper_bound)):
                raise ValueError("ENV-F process gate bounds must be finite")
            if not 0.0 <= gate.lower_bound <= gate.upper_bound <= 1.0:
                raise ValueError("ENV-F process gate bounds must satisfy 0 <= lower <= upper <= 1")
            key = (int(gate.process_id), gate.field, gate.sample_at)
            if key in seen_gate_keys:
                raise ValueError("ENV-F process gates must be unique per process/field/sample location")
            seen_gate_keys.add(key)
            if component_by_field[gate.field]:
                spatial_component_seen = True
        if not spatial_component_seen:
            raise ValueError("ENV-F process gates require at least one gated abiotic field component")

    from se.env.material_closure import validate_material_cycle_contract
    closure_schema = cfg.environment.environment_material_closure_schema
    if closure_schema != "disabled":
        if cfg.environment.environment_object_process_schema != "generic-object-process-operators-v1":
            raise ValueError("ENV-E1 material closure requires generic object processes")
        validate_material_cycle_contract(
            schema=closure_schema,
            object_specs=object_specs,
            process_specs=process_specs,
        )
    if cfg.environment.signal_propagation_schema not in {
        "uniform-isotropic-v1",
        "terrain-resisted-diffusion-v1",
        "independent-openness-diffusion-v2",
    }:
        raise ValueError(
            "environment.signal_propagation_schema must be uniform, "
            "terrain-resisted, or independent-openness"
        )
    if (
        not math.isfinite(cfg.environment.signal_terrain_resistance_fraction)
        or not 0.0 <= cfg.environment.signal_terrain_resistance_fraction <= 1.0
    ):
        raise ValueError(
            "environment.signal_terrain_resistance_fraction must be in [0, 1]"
        )
    if (
        cfg.environment.signal_propagation_schema == "uniform-isotropic-v1"
        and cfg.environment.signal_terrain_resistance_fraction != 0.0
    ):
        raise ValueError(
            "uniform signal propagation requires zero terrain resistance"
        )
    if (
        cfg.environment.signal_propagation_schema
        == "terrain-resisted-diffusion-v1"
        and cfg.environment.physiology_environment_schema != "oxygen-terrain-wear-mosaic-v1"
        and not (abiotic_enabled and bool(cfg.environment.terrain_field_components))
    ):
        raise ValueError("terrain-resisted signal propagation requires an active terrain field")
    if cfg.environment.signal_medium_schema not in {
        "disabled",
        "independent-openness-mosaic-v1",
    }:
        raise ValueError(
            "environment.signal_medium_schema must be disabled or "
            "independent-openness-mosaic-v1"
        )
    for name, value in (
        (
            "signal_medium_conductance_fraction",
            cfg.environment.signal_medium_conductance_fraction,
        ),
        ("signal_openness_floor", cfg.environment.signal_openness_floor),
        ("signal_openness_amplitude", cfg.environment.signal_openness_amplitude),
        ("signal_openness_wave_x", cfg.environment.signal_openness_wave_x),
        ("signal_openness_wave_y", cfg.environment.signal_openness_wave_y),
        ("signal_openness_phase_offset", cfg.environment.signal_openness_phase_offset),
    ):
        if not math.isfinite(float(value)):
            raise ValueError(f"environment.{name} must be finite")
    if not 0.0 <= cfg.environment.signal_medium_conductance_fraction <= 1.0:
        raise ValueError(
            "environment.signal_medium_conductance_fraction must be in [0, 1]"
        )
    if not 0.0 <= cfg.environment.signal_openness_floor <= 1.0:
        raise ValueError("environment.signal_openness_floor must be in [0, 1]")
    if not 0.0 <= cfg.environment.signal_openness_amplitude <= 1.0:
        raise ValueError("environment.signal_openness_amplitude must be in [0, 1]")
    if cfg.environment.signal_openness_period < 0:
        raise ValueError("environment.signal_openness_period cannot be negative")
    independent_signal = (
        cfg.environment.signal_propagation_schema
        == "independent-openness-diffusion-v2"
    )
    if independent_signal and cfg.environment.signal_medium_schema != (
        "independent-openness-mosaic-v1"
    ):
        raise ValueError(
            "independent signal propagation requires an independent signal medium"
        )
    if cfg.environment.signal_openness_field_components and (not independent_signal or cfg.environment.signal_medium_schema != "independent-openness-mosaic-v1"):
        raise ValueError("composable signal openness requires independent-openness propagation and medium")
    if not independent_signal and any(
        value != default
        for value, default in (
            (cfg.environment.signal_medium_conductance_fraction, 0.0),
            (cfg.environment.signal_openness_floor, 1.0),
            (cfg.environment.signal_openness_amplitude, 0.0),
            (cfg.environment.signal_openness_period, 0),
            (cfg.environment.signal_openness_wave_x, 1.0),
            (cfg.environment.signal_openness_wave_y, 0.0),
            (cfg.environment.signal_openness_phase_offset, 0.0),
        )
    ):
        raise ValueError(
            "inactive independent signal medium requires default parameters"
        )
    if cfg.environment.physiology_environment_schema not in {
        "disabled",
        "oxygen-terrain-wear-mosaic-v1",
    }:
        raise ValueError(
            "environment.physiology_environment_schema must be 'disabled' or "
            "'oxygen-terrain-wear-mosaic-v1'"
        )
    physiology_environment_values = (
        cfg.environment.oxygen_floor,
        cfg.environment.oxygen_amplitude,
        cfg.environment.oxygen_wave_x,
        cfg.environment.oxygen_wave_y,
        cfg.environment.oxygen_phase_offset,
        cfg.environment.terrain_floor,
        cfg.environment.terrain_amplitude,
        cfg.environment.terrain_wave_x,
        cfg.environment.terrain_wave_y,
        cfg.environment.terrain_phase_offset,
        cfg.environment.wear_floor,
        cfg.environment.wear_amplitude,
        cfg.environment.wear_wave_x,
        cfg.environment.wear_wave_y,
        cfg.environment.wear_phase_offset,
    )
    if any(not math.isfinite(float(value)) for value in physiology_environment_values):
        raise ValueError("physiological environment fields must be finite")
    if cfg.environment.oxygen_period <= 0 or cfg.environment.wear_period <= 0:
        raise ValueError("physiological environment periods must be positive")
    for name, floor, amplitude in (
        ("oxygen", cfg.environment.oxygen_floor, cfg.environment.oxygen_amplitude),
        ("terrain", cfg.environment.terrain_floor, cfg.environment.terrain_amplitude),
        ("wear", cfg.environment.wear_floor, cfg.environment.wear_amplitude),
    ):
        if floor < 0.0 or floor > 1.0 or amplitude < 0.0 or amplitude > 1.0:
            raise ValueError(
                f"environment {name} floor/amplitude must each be in [0, 1]"
            )
        if floor + amplitude > 1.0 + 1.0e-12:
            raise ValueError(
                f"environment {name} floor plus amplitude cannot exceed 1"
            )
    if (
        cfg.environment.physiology_environment_schema == "disabled"
        and (
            cfg.environment.oxygen_floor != 1.0
            or cfg.environment.oxygen_amplitude != 0.0
            or cfg.environment.terrain_floor != 0.0
            or cfg.environment.terrain_amplitude != 0.0
            or cfg.environment.wear_floor != 0.0
            or cfg.environment.wear_amplitude != 0.0
        )
    ):
        raise ValueError(
            "disabled physiological environment requires neutral oxygen/terrain/wear fields"
        )
    if (
        cfg.environment.mortality_trace_schema != "disabled"
        and (
            cfg.environment.mortality_trace_deposit <= 0.0
            or cfg.environment.mortality_trace_observation_weight <= 0.0
        )
    ):
        raise ValueError(
            "enabled mortality trace requires positive deposit and observation weight"
        )
    if cfg.environment.moving_hazard_schema not in {
        "disabled",
        "moving-gaussian-hazard-sources-v1",
    }:
        raise ValueError(
            "environment.moving_hazard_schema must be 'disabled' or "
            "'moving-gaussian-hazard-sources-v1'"
        )
    if cfg.environment.moving_hazard_source_count < 0:
        raise ValueError("environment.moving_hazard_source_count cannot be negative")
    for name, value in (
        ("moving_hazard_amplitude", cfg.environment.moving_hazard_amplitude),
        ("moving_hazard_radius", cfg.environment.moving_hazard_radius),
        ("moving_hazard_speed", cfg.environment.moving_hazard_speed),
        ("moving_hazard_phase_offset", cfg.environment.moving_hazard_phase_offset),
    ):
        if not math.isfinite(float(value)):
            raise ValueError(f"environment.{name} must be finite")
    if cfg.environment.moving_hazard_amplitude < 0.0:
        raise ValueError("environment.moving_hazard_amplitude cannot be negative")
    if cfg.environment.moving_hazard_radius <= 0.0 or cfg.environment.moving_hazard_radius > 0.5:
        raise ValueError("environment.moving_hazard_radius must be in (0, 0.5]")
    if cfg.environment.moving_hazard_speed < 0.0:
        raise ValueError("environment.moving_hazard_speed cannot be negative")
    if cfg.environment.moving_hazard_schema != "disabled" and (
        cfg.environment.moving_hazard_source_count <= 0
        or cfg.environment.moving_hazard_amplitude <= 0.0
    ):
        raise ValueError(
            "enabled moving hazards require positive source count and amplitude"
        )
    # Generic extension validation is registry-backed and intentionally lives
    # behind a local import so configuration types do not depend on concrete
    # plugin implementations.
    from se.env.process import validate_environment_process_config

    validate_environment_process_config(cfg.environment)
    if cfg.entities.resource_affinity_schema not in {
        "disabled",
        "normalized-four-resource-affinity-v1",
    }:
        raise ValueError(
            "entities.resource_affinity_schema must be 'disabled' or "
            "'normalized-four-resource-affinity-v1'"
        )
    if cfg.entities.resource_affinity_strength < 0.0:
        raise ValueError("entities.resource_affinity_strength cannot be negative")
    if cfg.entities.harvest_allocation_schema not in {
        "uniform-channel-rates-v1",
        "affinity-sampled-exclusive-harvest-v1",
    }:
        raise ValueError(
            "entities.harvest_allocation_schema must be "
            "'uniform-channel-rates-v1' or "
            "'affinity-sampled-exclusive-harvest-v1'"
        )
    if (
        cfg.entities.harvest_allocation_schema
        == "affinity-sampled-exclusive-harvest-v1"
        and cfg.entities.resource_affinity_schema
        != "normalized-four-resource-affinity-v1"
    ):
        raise ValueError("selective harvest requires inherited resource affinity")
    if (
        cfg.entities.harvest_allocation_schema
        == "affinity-sampled-exclusive-harvest-v1"
        and not any(
            value > 0.0 for value in cfg.environment.harvest_channel_multipliers
        )
    ):
        raise ValueError("selective harvest requires a positive extraction budget")
    if (
        cfg.entities.resource_affinity_min_efficiency <= 0.0
        or cfg.entities.resource_affinity_max_efficiency
        < cfg.entities.resource_affinity_min_efficiency
    ):
        raise ValueError("resource affinity efficiency bounds are invalid")
    if (
        cfg.entities.resource_affinity_schema != "disabled"
        and cfg.environment.schema not in {
            "spatially-asynchronous-multiniche-v1",
            "orthogonal-four-resource-niche-v1",
            "orthogonal-four-resource-renewal-v2",
            "persistent-multiscale-four-resource-renewal-v3",
            "structured-province-resource-network-v4",
            "composable-spatiotemporal-four-resource-renewal-v5",
        }
    ):
        raise ValueError("resource affinity requires a heterogeneous environment schema")
    if cfg.entities.danger_evidence_schema not in {
        "disabled",
        "inherited-direct-trace-mixture-v1",
    }:
        raise ValueError(
            "entities.danger_evidence_schema must be 'disabled' or "
            "'inherited-direct-trace-mixture-v1'"
        )
    if not math.isfinite(float(cfg.entities.danger_evidence_strength)) or not 0.0 <= cfg.entities.danger_evidence_strength <= 1.0:
        raise ValueError("entities.danger_evidence_strength must be in [0, 1]")
    if (
        cfg.entities.danger_evidence_min_efficiency <= 0.0
        or cfg.entities.danger_evidence_max_efficiency
        < cfg.entities.danger_evidence_min_efficiency
        or cfg.entities.danger_evidence_max_efficiency >= 2.0
    ):
        raise ValueError("danger evidence efficiency bounds are invalid")
    if (
        cfg.entities.danger_evidence_schema != "disabled"
        and cfg.environment.mortality_trace_schema == "disabled"
    ):
        raise ValueError("inherited danger evidence mixing requires mortality trace")
    _probability("channel_loss", cfg.information.channel_loss)
    _probability("classification_error", cfg.information.classification_error)
    if cfg.information.receiver_noise < 0:
        raise ValueError("receiver_noise cannot be negative")
    if cfg.information.source_noise < 0:
        raise ValueError("source_noise cannot be negative")
    if cfg.information.max_signal_delay < 0:
        raise ValueError("max_signal_delay cannot be negative")
    if cfg.information.direct_message_capacity < 0:
        raise ValueError("direct_message_capacity cannot be negative")
    if cfg.information.signal_action_emission_schema not in {
        SIGNAL_ACTION_EMISSION_LEGACY_SCHEMA,
        SIGNAL_ACTION_EMISSION_ROLE_NEUTRAL_DIRECT_ONLY_SCHEMA,
    }:
        raise ValueError("information.signal_action_emission_schema is unsupported")
    if cfg.information.direct_message_ingress_schema not in {
        DIRECT_MESSAGE_INGRESS_LEGACY_SCHEMA,
        DIRECT_MESSAGE_INGRESS_SUBJECT_VM_ROLE_NEUTRAL_SCHEMA,
    }:
        raise ValueError("information.direct_message_ingress_schema is unsupported")
    if cfg.information.signal_target_selection_schema not in {
        SIGNAL_TARGET_SELECTION_FIXED_FIRST_SCHEMA, SIGNAL_TARGET_SELECTION_SUBJECT_VM_SCHEMA,
    }:
        raise ValueError("information.signal_target_selection_schema is unsupported")
    if cfg.subject_vm.entity_relation_working_set_enabled and int(
        cfg.subject_vm.activation.entity_reference_capacity
    ) < int(cfg.policy.partner_samples) + 1:
        raise ValueError(
            "Subject-VM entity reference capacity must cover policy.partner_samples + 1"
        )
    if cfg.information.signal_target_selection_schema == SIGNAL_TARGET_SELECTION_SUBJECT_VM_SCHEMA:
        if cfg.information.signal_action_emission_schema != SIGNAL_ACTION_EMISSION_ROLE_NEUTRAL_DIRECT_ONLY_SCHEMA:
            raise ValueError("Subject-VM signal target selection requires role-neutral direct-only signalling")
        if not cfg.subject_vm.signal_target_projection_enabled:
            raise ValueError("Subject-VM signal target selection requires target projection")
        if int(cfg.subject_vm.signal_target_projection.target_width) != int(cfg.policy.partner_samples):
            raise ValueError("Subject-VM signal target projection width must equal policy.partner_samples")
    if (
        cfg.information.signal_action_emission_schema
        == SIGNAL_ACTION_EMISSION_ROLE_NEUTRAL_DIRECT_ONLY_SCHEMA
    ):
        if cfg.information.direct_message_capacity <= 0:
            raise ValueError("role-neutral direct-only signalling requires direct-message capacity")
        if (
            cfg.information.direct_message_ingress_schema
            != DIRECT_MESSAGE_INGRESS_SUBJECT_VM_ROLE_NEUTRAL_SCHEMA
        ):
            raise ValueError("role-neutral direct-only signalling requires role-neutral Subject-VM ingress")
        if not cfg.subject_vm.signal_projection_enabled:
            raise ValueError("role-neutral direct-only signalling requires Subject-VM signal projection")
    if cfg.information.resource_signal_observation_schema not in {
        "pre-action-local-v1",
        "post-harvest-current-v2",
    }:
        raise ValueError(
            "information.resource_signal_observation_schema must be "
            "'pre-action-local-v1' or 'post-harvest-current-v2'"
        )
    if cfg.information.direct_message_propagation_schema not in {
        "unbounded-direct-v1",
        "terrain-distance-attenuated-v1",
        "openness-distance-attenuated-v2",
    }:
        raise ValueError(
            "information.direct_message_propagation_schema is unsupported"
        )
    for name, value in (
        (
            "direct_message_distance_decay_per_cell",
            cfg.information.direct_message_distance_decay_per_cell,
        ),
        (
            "direct_message_terrain_resistance_fraction",
            cfg.information.direct_message_terrain_resistance_fraction,
        ),
        (
            "direct_message_medium_resistance_fraction",
            cfg.information.direct_message_medium_resistance_fraction,
        ),
    ):
        if not math.isfinite(float(value)) or float(value) < 0.0:
            raise ValueError(f"information.{name} must be finite and non-negative")
    if cfg.information.direct_message_terrain_resistance_fraction > 1.0:
        raise ValueError(
            "information.direct_message_terrain_resistance_fraction must be at most 1"
        )
    if cfg.information.direct_message_medium_resistance_fraction > 1.0:
        raise ValueError(
            "information.direct_message_medium_resistance_fraction must be at most 1"
        )
    if (
        cfg.information.direct_message_propagation_schema == "unbounded-direct-v1"
        and (
            cfg.information.direct_message_distance_decay_per_cell != 0.0
            or cfg.information.direct_message_terrain_resistance_fraction != 0.0
            or cfg.information.direct_message_medium_resistance_fraction != 0.0
        )
    ):
        raise ValueError(
            "unbounded direct-message propagation requires zero attenuation"
        )
    if (
        cfg.information.direct_message_propagation_schema
        == "terrain-distance-attenuated-v1"
        and cfg.environment.physiology_environment_schema != "oxygen-terrain-wear-mosaic-v1"
        and not (abiotic_enabled and bool(cfg.environment.terrain_field_components))
    ):
        raise ValueError("terrain-attenuated direct messages require an active terrain field")
    if (
        cfg.information.direct_message_propagation_schema
        == "openness-distance-attenuated-v2"
        and cfg.environment.signal_medium_schema
        != "independent-openness-mosaic-v1"
    ):
        raise ValueError(
            "openness-attenuated direct messages require an independent signal medium"
        )
    if (
        cfg.information.direct_message_propagation_schema
        != "openness-distance-attenuated-v2"
        and cfg.information.direct_message_medium_resistance_fraction != 0.0
    ):
        raise ValueError(
            "inactive direct signal medium requires zero medium resistance"
        )
    if len(cfg.information.signal_flush_periods) != 3 or any(
        not isinstance(period, int) or isinstance(period, bool) or period <= 0
        for period in cfg.information.signal_flush_periods
    ):
        raise ValueError("information.signal_flush_periods must contain three positive integers")

    if cfg.social.group_update_period <= 0:
        raise ValueError("social.group_update_period must be positive")
    if cfg.social.relation_update_schema not in {
        "fixed-share-trust-v1",
        "delayed-material-interest-v1",
        "delayed-multichannel-interest-v2",
    }:
        raise ValueError(
            "social.relation_update_schema must be fixed-share-trust-v1, "
            "delayed-material-interest-v1, or delayed-multichannel-interest-v2"
        )
    feedback_values = (
        cfg.social.interest_feedback_learning_rate,
        cfg.social.interest_feedback_min_material,
        cfg.social.knowledge_interest_learning_rate,
        cfg.social.knowledge_interest_min_evidence,
    )
    if any(not math.isfinite(float(value)) or value < 0.0 for value in feedback_values):
        raise ValueError("social interest-feedback parameters must be finite and non-negative")
    if cfg.social.relation_update_schema == "fixed-share-trust-v1":
        if (
            cfg.social.interest_feedback_window_ticks != 0
            or cfg.social.interest_feedback_learning_rate != 0.0
            or cfg.social.interest_feedback_min_material != 0.0
            or cfg.social.knowledge_interest_window_ticks != 0
            or cfg.social.knowledge_interest_learning_rate != 0.0
            or cfg.social.knowledge_interest_min_evidence != 0.0
        ):
            raise ValueError(
                "fixed SHARE trust requires neutral interest-feedback parameters"
            )
    else:
        if cfg.social.interest_feedback_window_ticks <= 0:
            raise ValueError("delayed interest requires a positive material window")
        if cfg.social.interest_feedback_learning_rate <= 0.0:
            raise ValueError("delayed interest requires a positive material learning rate")
        if cfg.social.interest_feedback_learning_rate > 1.0:
            raise ValueError("interest-feedback learning rate cannot exceed 1")
        if cfg.social.interest_feedback_min_material <= 0.0:
            raise ValueError("delayed interest requires positive minimum material")
        if cfg.social.relation_update_schema == "delayed-material-interest-v1":
            if (
                cfg.social.knowledge_interest_window_ticks != 0
                or cfg.social.knowledge_interest_learning_rate != 0.0
                or cfg.social.knowledge_interest_min_evidence != 0.0
            ):
                raise ValueError("material-only interest requires neutral knowledge parameters")
        else:
            if cfg.social.knowledge_interest_window_ticks <= 0:
                raise ValueError("multichannel interest requires a positive knowledge window")
            if not 0.0 < cfg.social.knowledge_interest_learning_rate <= 1.0:
                raise ValueError("knowledge-interest learning rate must be in (0, 1]")
            if cfg.social.knowledge_interest_min_evidence <= 0.0:
                raise ValueError("multichannel interest requires positive knowledge evidence")
    if cfg.social.group_update_mode not in {
        "periodic-v1",
        "adaptive-topology-v1",
    }:
        raise ValueError(
            "social.group_update_mode must be 'periodic-v1' or "
            "'adaptive-topology-v1'"
        )
    if cfg.social.group_label_schema != "trusted-directed-fixed-round-min-label-v1":
        raise ValueError(
            "social.group_label_schema must be "
            "'trusted-directed-fixed-round-min-label-v1'"
        )
    if cfg.social.group_label_propagation_rounds < 0:
        raise ValueError("social.group_label_propagation_rounds cannot be negative")
    if cfg.social.share_schema not in {
        "energy-only-v1",
        "energy-and-raw-resource-need-balanced-v1",
    }:
        raise ValueError(
            "social.share_schema must be 'energy-only-v1' or "
            "'energy-and-raw-resource-need-balanced-v1'"
        )
    if (
        not math.isfinite(float(cfg.social.resource_share_amount))
        or cfg.social.resource_share_amount < 0.0
    ):
        raise ValueError("social.resource_share_amount must be finite and non-negative")
    _probability(
        "social.resource_share_reserve_fraction",
        cfg.social.resource_share_reserve_fraction,
    )
    if cfg.social.share_schema == "energy-only-v1":
        if cfg.social.resource_share_amount != 0.0:
            raise ValueError(
                "energy-only share schema requires zero resource_share_amount"
            )
    elif cfg.social.resource_share_amount <= 0.0:
        raise ValueError(
            "raw-resource share schema requires positive resource_share_amount"
        )
    if cfg.social.group_update_min_period <= 0:
        raise ValueError("social.group_update_min_period must be positive")
    if cfg.social.group_update_max_period < 0:
        raise ValueError("social.group_update_max_period cannot be negative")
    if (
        cfg.social.group_update_mode == "adaptive-topology-v1"
        and cfg.social.group_update_max_period
        and cfg.social.group_update_max_period
        < cfg.social.group_update_min_period
    ):
        raise ValueError(
            "social.group_update_max_period cannot be below the minimum period"
        )

    if not isinstance(cfg.knowledge.enabled, bool):
        raise ValueError("knowledge.enabled must be a boolean")
    if cfg.knowledge.schema not in {
        "dynamic-knowledge-k1-v1",
        "dynamic-knowledge-k2-v1",
        "dynamic-knowledge-k3-v1",
        "dynamic-knowledge-k4-v1",
        "dynamic-knowledge-latent-v1",
        KNOWLEDGE_EPISTEMIC_SCHEMA,
    }:
        raise ValueError(
            "knowledge.schema must be one of: 'dynamic-knowledge-k1-v1', "
            "'dynamic-knowledge-k2-v1', 'dynamic-knowledge-k3-v1', "
            "'dynamic-knowledge-k4-v1', 'dynamic-knowledge-latent-v1', "
            f"{KNOWLEDGE_EPISTEMIC_SCHEMA!r}"
        )
    if cfg.knowledge.initial_content_count < 0:
        raise ValueError("knowledge.initial_content_count cannot be negative")
    _probability("knowledge.initial_holders_fraction", cfg.knowledge.initial_holders_fraction)
    if cfg.knowledge.holder_capacity_bytes < 0:
        raise ValueError("knowledge.holder_capacity_bytes cannot be negative")
    if cfg.knowledge.encoded_bytes_per_copy <= 0:
        raise ValueError("knowledge.encoded_bytes_per_copy must be positive")
    if cfg.knowledge.transfer_period <= 0:
        raise ValueError("knowledge.transfer_period must be positive")
    _probability("knowledge.transfer_probability", cfg.knowledge.transfer_probability)
    _probability("knowledge.forget_probability", cfg.knowledge.forget_probability)
    if cfg.knowledge.attention_slots_per_tick < 0:
        raise ValueError("knowledge.attention_slots_per_tick cannot be negative")
    if any(
        value < 0.0
        for value in (
            cfg.knowledge.maintenance_energy_per_byte,
            cfg.knowledge.transfer_base_energy_cost,
            cfg.knowledge.transfer_energy_per_byte,
            cfg.knowledge.receive_energy_per_byte,
        )
    ):
        raise ValueError("knowledge energy costs cannot be negative")
    if cfg.knowledge.capacity_eviction != "oldest-copy-v1":
        raise ValueError("knowledge.capacity_eviction must be 'oldest-copy-v1'")
    if not isinstance(cfg.knowledge.log_transfer_events, bool):
        raise ValueError("knowledge.log_transfer_events must be a boolean")
    if not isinstance(cfg.knowledge.learning_enabled, bool):
        raise ValueError("knowledge.learning_enabled must be a boolean")
    if cfg.knowledge.outcome_schema != "local-outcome-v1":
        raise ValueError("knowledge.outcome_schema must be 'local-outcome-v1'")
    if not isinstance(cfg.knowledge.experience_creation_enabled, bool):
        raise ValueError("knowledge.experience_creation_enabled must be a boolean")
    if not isinstance(cfg.knowledge.experience_creation_requires_free_capacity, bool):
        raise ValueError(
            "knowledge.experience_creation_requires_free_capacity must be a boolean"
        )
    if cfg.knowledge.verification_energy_cost < 0.0:
        raise ValueError("knowledge.verification_energy_cost cannot be negative")
    _probability(
        "knowledge.confidence_learning_rate",
        cfg.knowledge.confidence_learning_rate,
    )
    _probability(
        "knowledge.confidence_decay_per_tick",
        cfg.knowledge.confidence_decay_per_tick,
    )
    _probability(
        "knowledge.initial_experience_confidence",
        cfg.knowledge.initial_experience_confidence,
    )
    if cfg.knowledge.max_updates_per_outcome <= 0:
        raise ValueError("knowledge.max_updates_per_outcome must be positive")
    if not isinstance(cfg.knowledge.log_outcome_updates, bool):
        raise ValueError("knowledge.log_outcome_updates must be a boolean")
    if cfg.knowledge.learning_enabled and cfg.knowledge.schema not in {
        "dynamic-knowledge-k2-v1",
        "dynamic-knowledge-k3-v1",
        "dynamic-knowledge-k4-v1",
        "dynamic-knowledge-latent-v1",
    }:
        raise ValueError(
            "knowledge.learning_enabled requires K2 or K3 knowledge schema"
        )
    if cfg.knowledge.learning_enabled and not cfg.knowledge.enabled:
        raise ValueError("knowledge.learning_enabled requires knowledge.enabled")
    if cfg.knowledge.enabled and cfg.knowledge.holder_capacity_bytes <= 0:
        raise ValueError("enabled knowledge requires a positive holder_capacity_bytes")
    knowledge_response_slots = int(cfg.subject_vm.feedback_ingress.knowledge_response_slots)
    if knowledge_response_slots > 0:
        if not cfg.knowledge.enabled:
            raise ValueError("subject_vm knowledge response ingress requires knowledge.enabled")
        if cfg.knowledge.policy_influence_enabled:
            raise ValueError(
                "subject_vm knowledge response ingress forbids legacy knowledge policy influence"
            )
        if cfg.knowledge.sparse_selection_enabled:
            raise ValueError(
                "subject_vm knowledge response ingress forbids legacy sparse knowledge selection"
            )
        minimum_copy_bytes = int(cfg.knowledge.encoded_bytes_per_copy)
        if cfg.knowledge.latent_policy_enabled:
            minimum_copy_bytes = int(cfg.knowledge.latent_base_encoded_bytes) + int(
                min(cfg.knowledge.latent_length_levels)
            ) * int(cfg.knowledge.latent_bytes_per_value)
        maximum_holder_copies = int(cfg.knowledge.holder_capacity_bytes) // max(
            minimum_copy_bytes, 1
        )
        if knowledge_response_slots < maximum_holder_copies:
            raise ValueError(
                "subject_vm knowledge response ingress must expose all physically possible holder copies"
            )
    packet = cfg.knowledge.epistemic_packet
    if not isinstance(packet.enabled, bool):
        raise ValueError("knowledge.epistemic_packet.enabled must be a boolean")
    if packet.enabled:
        if packet.schema != EPISTEMIC_PACKET_SCHEMA:
            raise ValueError("enabled epistemic packet requires subject-thought-token-packet-v1")
        for name, value in (
            ("send_base_energy_cost", packet.send_base_energy_cost),
            ("send_energy_per_byte", packet.send_energy_per_byte),
            ("receive_energy_per_byte", packet.receive_energy_per_byte),
        ):
            if not math.isfinite(value) or value < 0.0:
                raise ValueError(f"knowledge.epistemic_packet.{name} must be finite and non-negative")
        if packet.receive_byte_budget_per_tick <= 0:
            raise ValueError("enabled epistemic packet requires positive receive byte budget")
        _probability(
            "knowledge.epistemic_packet.damage_probability_per_payload_byte",
            packet.damage_probability_per_payload_byte,
        )
    elif packet != EpistemicPacketConfig():
        raise ValueError("disabled epistemic packet requires exact disabled defaults")

    epistemic_schema = cfg.knowledge.schema == KNOWLEDGE_EPISTEMIC_SCHEMA
    if epistemic_schema:
        if not cfg.knowledge.enabled or not packet.enabled:
            raise ValueError("epistemic knowledge schema requires enabled knowledge and packet")
        if cfg.knowledge.initial_content_count != 0 or cfg.knowledge.initial_holders_fraction != 0.0:
            raise ValueError("epistemic knowledge forbids legacy seeded content")
        if cfg.knowledge.transfer_probability != 0.0:
            raise ValueError("epistemic knowledge forbids legacy KnowledgeSystem transfer")
        if cfg.knowledge.learning_enabled:
            raise ValueError("epistemic knowledge forbids legacy context/action/outcome learning")
        if cfg.knowledge.policy_influence_enabled or cfg.knowledge.latent_policy_enabled:
            raise ValueError("epistemic knowledge forbids legacy Action-residual routers")
        if cfg.knowledge.working_memory_enabled or cfg.knowledge.sparse_selection_enabled:
            raise ValueError("epistemic knowledge forbids legacy knowledge router auxiliaries")
        if cfg.knowledge.candidate_tracking_enabled:
            raise ValueError("epistemic knowledge forbids legacy candidate tracking")
        if int(cfg.subject_vm.feedback_ingress.knowledge_response_slots) != 0:
            raise ValueError("epistemic knowledge forbids the legacy fixed knowledge-response bus")
    elif packet.enabled:
        raise ValueError("epistemic packet is only admitted under dynamic-knowledge-epistemic-v1")

    if not isinstance(cfg.knowledge.policy_influence_enabled, bool):
        raise ValueError("knowledge.policy_influence_enabled must be a boolean")
    if cfg.knowledge.policy_residual_schema not in {
        "sparse-local-outcome-residual-v1",
        "quantized-variable-latent-residual-v1",
        "quantized-variable-latent-mlp-residual-v1",
    }:
        raise ValueError("unknown knowledge.policy_residual_schema")
    _probability("knowledge.policy_min_confidence", cfg.knowledge.policy_min_confidence)
    if cfg.knowledge.policy_min_local_samples < 0:
        raise ValueError("knowledge.policy_min_local_samples cannot be negative")
    if cfg.knowledge.policy_sample_saturation <= 0.0:
        raise ValueError("knowledge.policy_sample_saturation must be positive")
    _probability(
        "knowledge.policy_unverified_transfer_weight",
        cfg.knowledge.policy_unverified_transfer_weight,
    )
    if (
        len(cfg.knowledge.policy_outcome_scales) != 5
        or any(not math.isfinite(v) or v <= 0.0 for v in cfg.knowledge.policy_outcome_scales)
    ):
        raise ValueError("knowledge.policy_outcome_scales must contain five positive finite values")
    if not math.isfinite(cfg.knowledge.policy_outcome_clip) or cfg.knowledge.policy_outcome_clip <= 0.0:
        raise ValueError("knowledge.policy_outcome_clip must be positive and finite")
    if (
        not math.isfinite(cfg.knowledge.policy_max_abs_logit_residual)
        or cfg.knowledge.policy_max_abs_logit_residual <= 0.0
    ):
        raise ValueError("knowledge.policy_max_abs_logit_residual must be positive and finite")
    if not isinstance(cfg.knowledge.log_policy_contributions, bool):
        raise ValueError("knowledge.log_policy_contributions must be a boolean")
    if not isinstance(cfg.knowledge.latent_policy_enabled, bool):
        raise ValueError("knowledge.latent_policy_enabled must be a boolean")
    if cfg.knowledge.latent_schema != "variable-latent-knowledge-v1":
        raise ValueError("unknown knowledge.latent_schema")
    if cfg.knowledge.latent_router_schema not in {
        "quantized-linear-latent-router-v1",
        "quantized-mlp-latent-router-v1",
    }:
        raise ValueError("unknown knowledge.latent_router_schema")
    levels = cfg.knowledge.latent_length_levels
    if (
        not levels
        or tuple(sorted(set(levels))) != tuple(levels)
        or any(not isinstance(value, int) or isinstance(value, bool) or value <= 0 or value > 256 for value in levels)
    ):
        raise ValueError("knowledge.latent_length_levels must be unique ascending integers in [1, 256]")
    if cfg.knowledge.latent_router_hidden_width <= 0 or cfg.knowledge.latent_router_hidden_width > 32:
        raise ValueError("knowledge.latent_router_hidden_width must be in [1, 32]")
    if (
        cfg.knowledge.latent_router_mlp_hidden_width <= 0
        or cfg.knowledge.latent_router_mlp_hidden_width > 32
    ):
        raise ValueError("knowledge.latent_router_mlp_hidden_width must be in [1, 32]")
    if (
        not math.isfinite(cfg.knowledge.latent_router_activation_clip)
        or cfg.knowledge.latent_router_activation_clip <= 0.0
        or cfg.knowledge.latent_router_activation_clip > 8.0
    ):
        raise ValueError(
            "knowledge.latent_router_activation_clip must be finite and in (0, 8]"
        )
    if cfg.knowledge.latent_value_quantization_scale <= 0:
        raise ValueError("knowledge.latent_value_quantization_scale must be positive")
    if cfg.knowledge.latent_router_weight_quantization_scale <= 0:
        raise ValueError("knowledge.latent_router_weight_quantization_scale must be positive")
    if not math.isfinite(cfg.knowledge.latent_outcome_injection) or cfg.knowledge.latent_outcome_injection < 0.0:
        raise ValueError("knowledge.latent_outcome_injection must be finite and non-negative")
    if cfg.knowledge.latent_base_encoded_bytes <= 0 or cfg.knowledge.latent_bytes_per_value <= 0:
        raise ValueError("latent encoded byte parameters must be positive")
    _probability(
        "knowledge.latent_length_mutation_probability",
        cfg.knowledge.latent_length_mutation_probability,
    )
    if (
        not math.isfinite(cfg.knowledge.latent_max_abs_logit_residual)
        or cfg.knowledge.latent_max_abs_logit_residual <= 0.0
    ):
        raise ValueError("knowledge.latent_max_abs_logit_residual must be positive and finite")
    if not isinstance(cfg.knowledge.routing_cost_enabled, bool):
        raise ValueError("knowledge.routing_cost_enabled must be a boolean")
    if not isinstance(cfg.knowledge.log_routing_costs, bool):
        raise ValueError("knowledge.log_routing_costs must be a boolean")
    if cfg.knowledge.routing_cost_schema != "latent-routing-compute-cost-v1":
        raise ValueError("unknown knowledge.routing_cost_schema")
    if cfg.knowledge.routing_budget_mode != "all-or-none-per-entity-v1":
        raise ValueError("unknown knowledge.routing_budget_mode")
    for name, value in (
        ("routing_base_energy_cost", cfg.knowledge.routing_base_energy_cost),
        ("routing_energy_per_latent_dimension", cfg.knowledge.routing_energy_per_latent_dimension),
        ("routing_energy_per_mac", cfg.knowledge.routing_energy_per_mac),
        ("routing_energy_per_active_hidden_unit", cfg.knowledge.routing_energy_per_active_hidden_unit),
        ("routing_energy_per_emitted_action", cfg.knowledge.routing_energy_per_emitted_action),
        ("routing_energy_per_saturation", cfg.knowledge.routing_energy_per_saturation),
        ("routing_energy_per_clipped_output", cfg.knowledge.routing_energy_per_clipped_output),
    ):
        if not math.isfinite(value) or value < 0.0:
            raise ValueError(f"knowledge.{name} must be finite and non-negative")
    if cfg.knowledge.routing_cost_enabled and not cfg.knowledge.latent_policy_enabled:
        raise ValueError("knowledge.routing_cost_enabled requires latent policy")
    if not isinstance(cfg.knowledge.working_memory_enabled, bool):
        raise ValueError("knowledge.working_memory_enabled must be a boolean")
    if not isinstance(cfg.knowledge.log_working_memory_updates, bool):
        raise ValueError(
            "knowledge.log_working_memory_updates must be a boolean"
        )
    if cfg.knowledge.working_memory_schema != "quantized-working-memory-v1":
        raise ValueError("unknown knowledge.working_memory_schema")
    if cfg.knowledge.working_memory_width != 4:
        raise ValueError("knowledge.working_memory_width must currently be exactly 4")
    if cfg.knowledge.working_memory_quantization_scale <= 0:
        raise ValueError("knowledge.working_memory_quantization_scale must be positive")
    if (
        not math.isfinite(cfg.knowledge.working_memory_activation_clip)
        or cfg.knowledge.working_memory_activation_clip <= 0.0
        or cfg.knowledge.working_memory_activation_clip > 8.0
    ):
        raise ValueError("knowledge.working_memory_activation_clip must be in (0, 8]")
    for name, value in (
        ("working_memory_base_energy_cost", cfg.knowledge.working_memory_base_energy_cost),
        ("working_memory_energy_per_dimension", cfg.knowledge.working_memory_energy_per_dimension),
        ("working_memory_energy_per_saturation", cfg.knowledge.working_memory_energy_per_saturation),
        ("sparse_selection_base_energy_cost", cfg.knowledge.sparse_selection_base_energy_cost),
        ("sparse_selection_energy_per_candidate", cfg.knowledge.sparse_selection_energy_per_candidate),
        ("sparse_selection_energy_per_selected_copy", cfg.knowledge.sparse_selection_energy_per_selected_copy),
    ):
        if not math.isfinite(value) or value < 0.0:
            raise ValueError(f"knowledge.{name} must be finite and non-negative")
    if not isinstance(cfg.knowledge.sparse_selection_enabled, bool):
        raise ValueError("knowledge.sparse_selection_enabled must be a boolean")
    if not isinstance(cfg.knowledge.log_sparse_selection_events, bool):
        raise ValueError(
            "knowledge.log_sparse_selection_events must be a boolean"
        )
    if cfg.knowledge.sparse_selection_schema != "sparse-query-key-topk-router-v1":
        raise ValueError("unknown knowledge.sparse_selection_schema")
    if cfg.knowledge.sparse_selection_top_k < 0 or cfg.knowledge.sparse_selection_top_k > 64:
        raise ValueError("knowledge.sparse_selection_top_k must be in [0, 64]")
    if cfg.knowledge.sparse_selection_capacity_schema not in {
        "fixed-config-topk-v1", "inherited-discrete-topk-v1"
    }:
        raise ValueError("unknown knowledge.sparse_selection_capacity_schema")
    capacity_levels = cfg.knowledge.sparse_selection_capacity_levels
    if (
        not capacity_levels
        or tuple(sorted(set(capacity_levels))) != tuple(capacity_levels)
        or any(
            not isinstance(value, int) or isinstance(value, bool)
            or value < 0 or value > 64
            for value in capacity_levels
        )
    ):
        raise ValueError(
            "knowledge.sparse_selection_capacity_levels must be unique ascending integers in [0, 64]"
        )
    if (
        cfg.knowledge.sparse_selection_capacity_schema == "inherited-discrete-topk-v1"
        and not cfg.knowledge.sparse_selection_enabled
    ):
        raise ValueError("inherited sparse-selection capacity requires sparse selection")
    if cfg.knowledge.sparse_selection_score_clip <= 0:
        raise ValueError("knowledge.sparse_selection_score_clip must be positive")
    if cfg.knowledge.working_memory_enabled and not cfg.knowledge.latent_policy_enabled:
        raise ValueError("working memory requires latent policy")
    if cfg.knowledge.sparse_selection_enabled and not cfg.knowledge.latent_policy_enabled:
        raise ValueError("sparse selection requires latent policy")

    if not isinstance(cfg.knowledge.candidate_tracking_enabled, bool):
        raise ValueError("knowledge.candidate_tracking_enabled must be a boolean")
    if cfg.knowledge.candidate_schema != "knowledge-subject-candidate-v1":
        raise ValueError("knowledge.candidate_schema must be 'knowledge-subject-candidate-v1'")
    if cfg.knowledge.candidate_graph_schema != "candidate-subject-graph-v1":
        raise ValueError("knowledge.candidate_graph_schema must be 'candidate-subject-graph-v1'")
    if cfg.knowledge.candidate_update_period <= 0:
        raise ValueError("knowledge.candidate_update_period must be positive")
    if cfg.knowledge.candidate_region_grid_x <= 0 or cfg.knowledge.candidate_region_grid_y <= 0:
        raise ValueError("knowledge candidate region grid dimensions must be positive")
    if cfg.knowledge.candidate_tracking_enabled:
        if not cfg.knowledge.enabled or not cfg.knowledge.learning_enabled:
            raise ValueError("K4 candidate tracking requires enabled K2 learning")
        if cfg.knowledge.schema not in {"dynamic-knowledge-k4-v1", "dynamic-knowledge-latent-v1"}:
            raise ValueError("K4 candidate tracking requires K4 or latent knowledge schema")
        if not cfg.knowledge.policy_influence_enabled:
            raise ValueError("K4 candidate tracking requires K3 policy influence")
    if cfg.policy.schema not in {
        "inherited-linear-policy-v1",
        "inherited-linear-policy-knowledge-residual-v1",
        "inherited-variable-latent-router-v1",
        "inherited-variable-latent-router-mlp-v1",
    }:
        raise ValueError("unknown policy.schema")
    if cfg.knowledge.policy_influence_enabled:
        if not cfg.knowledge.enabled or not cfg.knowledge.learning_enabled:
            raise ValueError("knowledge policy influence requires enabled local learning")
        if cfg.knowledge.latent_policy_enabled:
            if cfg.knowledge.schema != "dynamic-knowledge-latent-v1":
                raise ValueError("latent policy requires dynamic-knowledge-latent-v1")
            if cfg.knowledge.latent_router_schema == "quantized-linear-latent-router-v1":
                if cfg.knowledge.policy_residual_schema != "quantized-variable-latent-residual-v1":
                    raise ValueError("linear latent policy requires its residual schema")
                if cfg.policy.schema != "inherited-variable-latent-router-v1":
                    raise ValueError("linear latent policy requires inherited-variable-latent-router-v1")
            else:
                if cfg.knowledge.policy_residual_schema != "quantized-variable-latent-mlp-residual-v1":
                    raise ValueError("MLP latent policy requires its residual schema")
                if cfg.policy.schema != "inherited-variable-latent-router-mlp-v1":
                    raise ValueError(
                        "MLP latent policy requires inherited-variable-latent-router-mlp-v1"
                    )
        else:
            if cfg.knowledge.schema not in {"dynamic-knowledge-k3-v1", "dynamic-knowledge-k4-v1"}:
                raise ValueError("K3 policy influence requires dynamic-knowledge-k3-v1 or dynamic-knowledge-k4-v1")
            if cfg.knowledge.policy_residual_schema != "sparse-local-outcome-residual-v1":
                raise ValueError("K3 policy influence requires sparse-local-outcome-residual-v1")
            if cfg.policy.schema != "inherited-linear-policy-knowledge-residual-v1":
                raise ValueError("K3 policy influence requires the K3 policy schema")
    elif cfg.policy.schema != "inherited-linear-policy-v1":
        raise ValueError("knowledge policy schema requires policy influence")
    if cfg.knowledge.latent_policy_enabled and not cfg.knowledge.policy_influence_enabled:
        raise ValueError("knowledge.latent_policy_enabled requires policy influence")
    _probability("trust_group_threshold", cfg.social.trust_group_threshold)
    if not isinstance(cfg.control.heuristic_social_guidance, bool):
        raise ValueError("control.heuristic_social_guidance must be a boolean")
    _probability("control.heuristic_social_guidance_weight", cfg.control.heuristic_social_guidance_weight)
    _probability("control.autonomy_recovery_fraction", cfg.control.autonomy_recovery_fraction)
    _probability(
        "control.autonomy_activation_energy_fraction",
        cfg.control.autonomy_activation_energy_fraction,
    )
    if cfg.control.autonomy_harvest_threshold < 0:
        raise ValueError("control.autonomy_harvest_threshold cannot be negative")
    dcfg = cfg.differentiation
    if dcfg.schema not in {"disabled", "inherited-elastic-capacities-v1"}:
        raise ValueError(
            "differentiation.schema must be 'disabled' or "
            "'inherited-elastic-capacities-v1'"
        )
    if dcfg.enabled != (dcfg.schema == "inherited-elastic-capacities-v1"):
        raise ValueError("differentiation enabled/schema fields must agree")
    capacity_bounds = (
        ("working_memory", dcfg.working_memory_min_dimensions, dcfg.working_memory_max_dimensions),
        ("knowledge", dcfg.knowledge_min_bytes, dcfg.knowledge_max_bytes),
        ("relation", dcfg.relation_min_slots, dcfg.relation_max_slots),
        ("attention", dcfg.attention_min_slots, dcfg.attention_max_slots),
    )
    for name, minimum, maximum in capacity_bounds:
        if minimum < 0 or maximum < minimum:
            raise ValueError(f"invalid differentiation {name} capacity bounds")
    if dcfg.knowledge_quantum_bytes <= 0:
        raise ValueError("differentiation.knowledge_quantum_bytes must be positive")
    if (dcfg.knowledge_max_bytes - dcfg.knowledge_min_bytes) % dcfg.knowledge_quantum_bytes:
        raise ValueError("knowledge capacity range must be divisible by its quantum")
    _probability("differentiation.mutation_probability", dcfg.mutation_probability)
    if not math.isfinite(dcfg.mutation_std) or dcfg.mutation_std < 0.0:
        raise ValueError("differentiation.mutation_std must be finite and non-negative")
    d1_costs = (
        dcfg.maintenance_energy_per_working_memory_dimension,
        dcfg.maintenance_energy_per_knowledge_byte,
        dcfg.maintenance_energy_per_relation_slot,
        dcfg.maintenance_energy_per_attention_slot,
        dcfg.development_energy_per_working_memory_dimension,
        dcfg.development_energy_per_knowledge_byte,
        dcfg.development_energy_per_relation_slot,
        dcfg.development_energy_per_attention_slot,
    )
    if any((not math.isfinite(value) or value < 0.0) for value in d1_costs):
        raise ValueError("differentiation capacity costs must be finite and non-negative")
    if dcfg.enabled:
        if not cfg.knowledge.enabled:
            raise ValueError("D1 requires enabled knowledge")
        if not cfg.knowledge.working_memory_enabled:
            if (
                dcfg.working_memory_min_dimensions != 0
                or dcfg.working_memory_max_dimensions != 0
                or dcfg.maintenance_energy_per_working_memory_dimension != 0.0
                or dcfg.development_energy_per_working_memory_dimension != 0.0
            ):
                raise ValueError(
                    "D1 without working-memory runtime requires zero working-memory capacity and costs"
                )
        if cfg.entities.relation_slots <= 0:
            raise ValueError("D1 requires positive physical relation capacity")
        if dcfg.working_memory_max_dimensions > cfg.knowledge.working_memory_width:
            raise ValueError("D1 working-memory maximum exceeds physical working_memory_width")
        if dcfg.knowledge_max_bytes > cfg.knowledge.holder_capacity_bytes:
            raise ValueError("D1 knowledge maximum exceeds physical holder_capacity_bytes")
        if dcfg.relation_max_slots > cfg.entities.relation_slots:
            raise ValueError("D1 relation maximum exceeds physical relation_slots")
        if dcfg.attention_max_slots > cfg.knowledge.attention_slots_per_tick:
            raise ValueError("D1 attention maximum exceeds physical attention_slots_per_tick")

    fcfg = cfg.functional_modules
    additive_schema = "expression-gated-contextual-harvest-v1"
    compositional_schema = "expression-gated-compositional-harvest-v2"
    embodied_schema = "expression-gated-compositional-embodied-v3"
    physiological_schema = "expression-gated-compositional-physiological-v4"
    regulatory_schema = "expression-gated-regulatory-physiology-v5"
    resource_metabolism_schema = "expression-gated-regulatory-resource-metabolism-v6"
    if fcfg.schema not in {
        "disabled", additive_schema, compositional_schema, embodied_schema,
        physiological_schema, regulatory_schema, resource_metabolism_schema,
    }:
        raise ValueError(
            "functional_modules.schema must be 'disabled', "
            "'expression-gated-contextual-harvest-v1', "
            "'expression-gated-compositional-harvest-v2', or "
            "'expression-gated-compositional-embodied-v3', "
            "'expression-gated-compositional-physiological-v4', "
            "'expression-gated-regulatory-physiology-v5', or "
            "'expression-gated-regulatory-resource-metabolism-v6'"
        )
    if fcfg.enabled != (fcfg.schema != "disabled"):
        raise ValueError("functional_modules enabled/schema fields must agree")
    if fcfg.module_count != 4:
        raise ValueError("functional_modules.module_count must be exactly 4")
    expected_input = (
        "internal-homeostasis-local-resources-abiotic-stores-feedforward-v5"
        if fcfg.schema == resource_metabolism_schema
        else "internal-homeostasis-local-resources-abiotic-feedforward-v4"
        if fcfg.schema == regulatory_schema
        else "internal-physiology-local-resources-abiotic-feedforward-v3"
        if fcfg.schema == physiological_schema
        else "internal-needs-local-resources-feedforward-v2"
        if fcfg.schema in {compositional_schema, embodied_schema}
        else "internal-needs-local-resources-v1"
    )
    if fcfg.input_schema != expected_input:
        raise ValueError(
            f"functional_modules.input_schema must be {expected_input!r} "
            f"for schema {fcfg.schema!r}"
        )
    expected_coupling = (
        "lower-slot-signal-modulation-v1"
        if fcfg.schema in {
            compositional_schema, embodied_schema, physiological_schema,
            regulatory_schema, resource_metabolism_schema
        }
        else "disabled"
    )
    if fcfg.coupling_schema != expected_coupling:
        raise ValueError(
            f"functional_modules.coupling_schema must be {expected_coupling!r} "
            f"for schema {fcfg.schema!r}"
        )
    expected_output = (
        "harvest-locomotion-signal-repair-v1"
        if fcfg.schema == embodied_schema
        else "harvest-physiology-drive-v1"
        if fcfg.schema == physiological_schema
        else "harvest-regulatory-drive-v2"
        if fcfg.schema in {regulatory_schema, resource_metabolism_schema}
        else "harvest-channel-zero-sum-residual-v1"
    )
    if fcfg.output_schema != expected_output:
        raise ValueError(
            f"functional_modules.output_schema must be {expected_output!r} "
            f"for schema {fcfg.schema!r}"
        )
    if (
        not math.isfinite(fcfg.expression_threshold)
        or fcfg.expression_threshold < 0.0
        or fcfg.expression_threshold >= 1.0
    ):
        raise ValueError("functional_modules.expression_threshold must be in [0, 1)")
    if (
        not math.isfinite(fcfg.max_residual_fraction)
        or fcfg.max_residual_fraction <= 0.0
        or fcfg.max_residual_fraction > 1.0
    ):
        raise ValueError("functional_modules.max_residual_fraction must be in (0, 1]")
    _probability("functional_modules.mutation_probability", fcfg.mutation_probability)
    if not math.isfinite(fcfg.mutation_std) or fcfg.mutation_std < 0.0:
        raise ValueError("functional_modules.mutation_std must be finite and non-negative")
    functional_costs = (
        fcfg.maintenance_energy_per_expression,
        fcfg.development_energy_per_expression,
        fcfg.maintenance_energy_per_coupling_weight,
        fcfg.development_energy_per_coupling_weight,
        fcfg.maintenance_energy_per_embodied_weight,
        fcfg.development_energy_per_embodied_weight,
        fcfg.maintenance_energy_per_physiology_weight,
        fcfg.development_energy_per_physiology_weight,
        fcfg.max_movement_speed_fraction,
        fcfg.max_signal_strength_fraction,
        fcfg.repair_material_per_tick,
        fcfg.repair_integrity_per_material,
        fcfg.repair_energy_per_material,
    )
    if any((not math.isfinite(value) or value < 0.0) for value in functional_costs):
        raise ValueError(
            "functional module costs and embodied limits must be finite and non-negative"
        )
    if fcfg.max_movement_speed_fraction > 0.75:
        raise ValueError(
            "functional_modules.max_movement_speed_fraction cannot exceed 0.75"
        )
    if fcfg.max_signal_strength_fraction > 1.0:
        raise ValueError(
            "functional_modules.max_signal_strength_fraction cannot exceed 1.0"
        )
    embodied_values = (
        fcfg.max_movement_speed_fraction,
        fcfg.max_signal_strength_fraction,
        fcfg.repair_material_per_tick,
        fcfg.repair_integrity_per_material,
        fcfg.repair_energy_per_material,
        fcfg.maintenance_energy_per_embodied_weight,
        fcfg.development_energy_per_embodied_weight,
    )
    if fcfg.schema not in {embodied_schema, physiological_schema} and any(
        value != 0.0 for value in embodied_values
    ):
        raise ValueError(
            "embodied functional-module settings require the v3 embodied schema"
        )
    if fcfg.schema == embodied_schema and (
        fcfg.max_movement_speed_fraction <= 0.0
        or fcfg.max_signal_strength_fraction <= 0.0
        or fcfg.repair_material_per_tick <= 0.0
        or fcfg.repair_integrity_per_material <= 0.0
        or fcfg.repair_energy_per_material <= 0.0
    ):
        raise ValueError(
            "v3 embodied modules require positive movement, signal, and repair semantics"
        )
    physiology_weight_values = (
        fcfg.maintenance_energy_per_physiology_weight,
        fcfg.development_energy_per_physiology_weight,
    )
    if fcfg.schema not in {
        physiological_schema, regulatory_schema, resource_metabolism_schema
    } and any(
        value != 0.0 for value in physiology_weight_values
    ):
        raise ValueError(
            "physiology router costs require a physiological functional schema"
        )
    pcfg = cfg.physiology
    if pcfg.schema not in {
        "disabled",
        "oxygen-tissue-structure-v1",
        "transport-metabolism-messenger-tissue-v2",
        "transport-metabolism-messenger-tissue-v3",
        "transport-metabolism-messenger-tissue-resource-v4",
        "transport-metabolism-messenger-tissue-resource-v5",
        "transport-metabolism-messenger-tissue-resource-v6",
        "transport-metabolism-messenger-tissue-resource-v7",
        "transport-metabolism-messenger-tissue-resource-v8",
        "transport-metabolism-messenger-tissue-resource-v9",
        "transport-metabolism-messenger-tissue-resource-v10",
        "transport-metabolism-messenger-tissue-resource-v11",
    }:
        raise ValueError(
            "physiology.schema must be 'disabled', 'oxygen-tissue-structure-v1', "
            "'transport-metabolism-messenger-tissue-v2', "
            "'transport-metabolism-messenger-tissue-v3', or "
            "'transport-metabolism-messenger-tissue-resource-v4', or "
            "'transport-metabolism-messenger-tissue-resource-v5', or "
            "'transport-metabolism-messenger-tissue-resource-v6', or "
            "'transport-metabolism-messenger-tissue-resource-v7', or "
            "'transport-metabolism-messenger-tissue-resource-v8', or "
            "'transport-metabolism-messenger-tissue-resource-v9', or "
            "'transport-metabolism-messenger-tissue-resource-v10'"
        )
    if pcfg.enabled != (pcfg.schema != "disabled"):
        raise ValueError("physiology enabled/schema fields must agree")
    physiology_values: list[float] = []

    def _append_physiology_numeric(value: object) -> None:
        if isinstance(value, tuple):
            for item in value:
                _append_physiology_numeric(item)
        elif isinstance(value, (int, float)) and not isinstance(value, bool):
            physiology_values.append(float(value))

    for name in PhysiologyConfig.__dataclass_fields__:
        if name in {
            "enabled",
            "schema",
            "resource_conversion_network_schema",
        }:
            continue
        _append_physiology_numeric(getattr(pcfg, name))
    if any(not math.isfinite(value) or value < 0.0 for value in physiology_values):
        raise ValueError("physiology parameters must be finite and non-negative")
    for name in (
        "resource_store_base_capacity",
        "resource_conversion_per_tick",
        "resource_store_decay_per_tick",
        "resource_processing_energy_per_unit",
    ):
        values = tuple(float(value) for value in getattr(pcfg, name))
        if len(values) != 4:
            raise ValueError(f"physiology.{name} must contain four channels")
    if any(value > 1.0 for value in pcfg.resource_store_decay_per_tick):
        raise ValueError("physiology.resource_store_decay_per_tick values cannot exceed 1")
    for name in (
        "initial_oxygenation",
        "initial_tissue_condition",
        "initial_structure_condition",
        "hypoxia_threshold",
        "terrain_speed_penalty_fraction",
        "terrain_energy_cost_fraction",
        "tissue_damage_integrity_fraction",
        "structure_damage_integrity_fraction",
        "max_movement_speed_fraction",
        "max_signal_strength_fraction",
        "initial_metabolic_fatigue",
        "initial_mobilization_messenger",
        "initial_maintenance_messenger",
        "initial_messenger_precursor",
        "mobilization_speed_gain",
        "mobilization_signal_gain",
        "maintenance_speed_penalty",
    ):
        if float(getattr(pcfg, name)) > 1.0:
            raise ValueError(f"physiology.{name} cannot exceed 1")
    if fcfg.schema in {
        physiological_schema, regulatory_schema, resource_metabolism_schema
    }:
        expected_physiology_schemas = (
            {
                "transport-metabolism-messenger-tissue-resource-v4",
                "transport-metabolism-messenger-tissue-resource-v5",
                "transport-metabolism-messenger-tissue-resource-v6",
                "transport-metabolism-messenger-tissue-resource-v7",
                "transport-metabolism-messenger-tissue-resource-v8",
                "transport-metabolism-messenger-tissue-resource-v9",
                "transport-metabolism-messenger-tissue-resource-v10",
                "transport-metabolism-messenger-tissue-resource-v11",
            }
            if fcfg.schema == resource_metabolism_schema
            else {
                "transport-metabolism-messenger-tissue-v2",
                "transport-metabolism-messenger-tissue-v3",
            }
            if fcfg.schema == regulatory_schema
            else {"oxygen-tissue-structure-v1"}
        )
        if not pcfg.enabled or pcfg.schema not in expected_physiology_schemas:
            raise ValueError(
                f"{fcfg.schema} requires physiology schema in "
                f"{sorted(expected_physiology_schemas)!r}"
            )
        if (
            cfg.environment.physiology_environment_schema
            != "oxygen-terrain-wear-mosaic-v1"
        ):
            raise ValueError(
                "physiological modules require the oxygen-terrain-wear environment"
            )
        required_positive = [
            pcfg.oxygen_uptake_per_tick,
            pcfg.basal_oxygen_use_per_tick,
            pcfg.repair_material_per_tick,
            pcfg.repair_energy_per_material,
            pcfg.repair_tissue_per_material,
            pcfg.repair_structure_per_material,
            pcfg.max_movement_speed_fraction,
            pcfg.max_signal_strength_fraction,
        ]
        if fcfg.schema in {regulatory_schema, resource_metabolism_schema}:
            required_positive.extend(
                [
                    pcfg.messenger_synthesis_per_tick,
                    pcfg.messenger_decay_per_tick,
                    pcfg.messenger_precursor_use_per_unit,
                    pcfg.messenger_precursor_recovery_per_tick,
                    pcfg.messenger_energy_per_unit,
                    pcfg.computation_energy_per_load,
                    pcfg.computation_oxygen_per_load,
                    pcfg.fatigue_gain_per_work,
                    pcfg.fatigue_clearance_per_tick,
                    pcfg.maintenance_energy_per_capacity,
                    pcfg.development_energy_per_capacity,
                ]
            )
            _probability(
                "physiology.gene_mutation_probability",
                pcfg.gene_mutation_probability,
            )
            if pcfg.gene_mutation_std <= 0.0:
                raise ValueError("v5 physiology requires positive gene_mutation_std")
            if pcfg.schema in {
                "transport-metabolism-messenger-tissue-resource-v4",
                "transport-metabolism-messenger-tissue-resource-v5",
                "transport-metabolism-messenger-tissue-resource-v6",
                "transport-metabolism-messenger-tissue-resource-v7",
                "transport-metabolism-messenger-tissue-resource-v8",
                "transport-metabolism-messenger-tissue-resource-v9",
                "transport-metabolism-messenger-tissue-resource-v10",
                "transport-metabolism-messenger-tissue-resource-v11",
            }:
                required_positive.extend(pcfg.resource_store_base_capacity)
                required_positive.extend(pcfg.resource_conversion_per_tick)
                if pcfg.schema in {
        "transport-metabolism-messenger-tissue-resource-v7",
        "transport-metabolism-messenger-tissue-resource-v11",
    }:
                    required_positive.extend(
                        pcfg.resource_processing_energy_per_unit
                    )
        if any(value <= 0.0 for value in required_positive):
            raise ValueError(
                "physiological modules require positive transport, use, repair, and execution semantics"
            )
    elif pcfg.enabled:
        raise ValueError(
            "enabled physiology requires a matching physiological functional schema"
        )
    if pcfg.schema not in {
        "transport-metabolism-messenger-tissue-resource-v4",
        "transport-metabolism-messenger-tissue-resource-v5",
        "transport-metabolism-messenger-tissue-resource-v6",
        "transport-metabolism-messenger-tissue-resource-v7",
        "transport-metabolism-messenger-tissue-resource-v8",
        "transport-metabolism-messenger-tissue-resource-v9",
        "transport-metabolism-messenger-tissue-resource-v10",
        "transport-metabolism-messenger-tissue-resource-v11",
    } and any(
        value != 0.0
        for values in (
            pcfg.resource_store_base_capacity,
            pcfg.resource_conversion_per_tick,
            pcfg.resource_store_decay_per_tick,
            pcfg.resource_processing_energy_per_unit,
        )
        for value in values
    ):
        raise ValueError(
            "resource storage and conversion settings require physiology resource-v4/v5/v6/v7/v8/v9/v10"
        )
    if pcfg.schema in {
        "transport-metabolism-messenger-tissue-resource-v7",
        "transport-metabolism-messenger-tissue-resource-v11",
    }:
        if (
            cfg.environment.resource_processing_schema
            != "phase-shifted-channel-processing-support-v1"
        ):
            raise ValueError(
                "physiology resource-v7 requires phase-shifted channel processing support"
            )
    elif any(value != 0.0 for value in pcfg.resource_processing_energy_per_unit):
        raise ValueError(
            "resource processing execution costs require physiology resource-v7 or v11"
        )
    if pcfg.resource_conversion_network_schema not in {
        "independent-channel-effects-v1",
        "paired-complementary-recipes-v1",
    }:
        raise ValueError(
            "physiology.resource_conversion_network_schema must be "
            "'independent-channel-effects-v1' or 'paired-complementary-recipes-v1'"
        )
    stoichiometry = tuple(
        tuple(float(value) for value in row)
        for row in pcfg.resource_recipe_stoichiometry
    )
    recipe_effects = tuple(
        tuple(float(value) for value in row)
        for row in pcfg.resource_recipe_effect_matrix
    )
    recipe_rates = tuple(float(value) for value in pcfg.resource_recipe_rate_per_tick)
    if len(stoichiometry) != 4 or any(len(row) != 4 for row in stoichiometry):
        raise ValueError(
            "physiology.resource_recipe_stoichiometry must be shaped [4, 4]"
        )
    if len(recipe_effects) != 4 or any(len(row) != 5 for row in recipe_effects):
        raise ValueError(
            "physiology.resource_recipe_effect_matrix must be shaped [4, 5]"
        )
    if len(recipe_rates) != 4:
        raise ValueError(
            "physiology.resource_recipe_rate_per_tick must contain four values"
        )
    if any(
        not math.isfinite(value) or value < 0.0
        for row in (*stoichiometry, *recipe_effects)
        for value in row
    ) or any(not math.isfinite(value) or value < 0.0 for value in recipe_rates):
        raise ValueError(
            "resource recipe parameters must be finite and non-negative"
        )
    if pcfg.resource_conversion_network_schema == "independent-channel-effects-v1":
        if any(recipe_rates) or any(value for row in recipe_effects for value in row):
            raise ValueError(
                "independent conversion requires zero recipe rates and effects"
            )
    else:
        if pcfg.schema != "transport-metabolism-messenger-tissue-resource-v11":
            raise ValueError(
                "paired complementary recipes require physiology resource-v11"
            )
        if cfg.environment.schema != "structured-province-resource-network-v4":
            raise ValueError(
                "paired complementary recipes require the structured province environment"
            )
        if any(rate <= 0.0 for rate in recipe_rates):
            raise ValueError("paired complementary recipe rates must be positive")
        if any(sum(value > 0.0 for value in row) < 2 for row in stoichiometry):
            raise ValueError(
                "each complementary recipe must require at least two raw channels"
            )
        if any(sum(row) <= 0.0 for row in recipe_effects):
            raise ValueError(
                "each complementary recipe must produce at least one body outcome"
            )
        if any(value != 0.0 for row in cfg.environment.resource_effect_matrix for value in row):
            raise ValueError(
                "complementary recipes require zero direct per-channel body effects"
            )

    if fcfg.enabled:
        if cfg.entities.resource_affinity_schema != "normalized-four-resource-affinity-v1":
            raise ValueError("D2-A functional modules require inherited resource affinity")
        if cfg.entities.harvest_allocation_schema != "affinity-sampled-exclusive-harvest-v1":
            raise ValueError("D2-A functional modules require selective harvest allocation")

    if (
        cfg.social.share_schema == "energy-and-raw-resource-need-balanced-v1"
        and pcfg.schema != "transport-metabolism-messenger-tissue-resource-v11"
    ):
        raise ValueError(
            "raw-resource sharing requires physiology resource-v11"
        )

    if cfg.policy.temperature <= 0:
        raise ValueError("policy.temperature must be positive")
    _probability("policy.mutation_probability", cfg.policy.mutation_probability)
    if cfg.entities.relation_slots <= 0:
        raise ValueError("relation_slots must be positive")
    if cfg.entities.reproduction_capacity_arbitration not in {
        "stable-id-v1",
        "stateless-random-v1",
    }:
        raise ValueError(
            "entities.reproduction_capacity_arbitration must be one of: "
            "'stable-id-v1', 'stateless-random-v1'"
        )
