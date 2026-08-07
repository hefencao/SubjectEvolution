"""Signal commit helpers kept outside the simulation orchestrator."""
from __future__ import annotations

from typing import Any

import numpy as np

from se.cfg import SIGNAL_ACTION_EMISSION_ROLE_NEUTRAL_DIRECT_ONLY_SCHEMA
from se.env.danger_evidence import (
    DANGER_EVIDENCE_SCALE,
    danger_evidence_enabled,
    danger_evidence_quantized,
)
from se.env.niches import public_resource_signal
from se.information import SignalEmissionBatch, SignalEmissionPlan
from se.runtime.harvest_contest import DEPLETION_PRESSURE_SCHEMA
from se.subject_vm.signal_projection import SubjectVMSignalProjectionBatch
from se.runtime.signal_transport import (
    current_signal_resources,
    direct_message_transport,
)


def emit_actor_signals(
    simulation: Any,
    actors: np.ndarray,
    cells: np.ndarray,
    local_resources: np.ndarray,
    target_indices: np.ndarray,
    strength_multiplier: np.ndarray | None = None,
) -> tuple[SignalEmissionPlan, int, float, SubjectVMSignalProjectionBatch | None]:
    if actors.size == 0:
        return SignalEmissionPlan(()), 0, 0.0, None
    ent = simulation.entities
    multiplier = (
        np.ones(actors.size, dtype=np.float32)
        if strength_multiplier is None
        else np.asarray(strength_multiplier, dtype=np.float32)
    )
    if multiplier.shape != (actors.size,):
        raise ValueError("signal strength multiplier must match actors")
    role_neutral_direct_only = (
        simulation.cfg.information.signal_action_emission_schema
        == SIGNAL_ACTION_EMISSION_ROLE_NEUTRAL_DIRECT_ONLY_SCHEMA
    )
    if role_neutral_direct_only:
        # This opt-in path deliberately carries no designer-authored public
        # resource/danger/social side channel.  The ordinary SIGNAL action still
        # pays its physical base cost below, while direct carrier content is
        # owned only by the expressed Subject Graph projection.
        plan = SignalEmissionPlan(())
        resource_signal = np.zeros(actors.size, dtype=np.float32)
        public_danger = np.zeros(actors.size, dtype=np.float32)
        group_member = np.zeros(actors.size, dtype=bool)
    else:
        signal_resources = current_signal_resources(
            simulation, cells, local_resources
        )
        resource_signal = public_resource_signal(signal_resources, simulation.cfg)
        strengths_resource = np.clip(resource_signal, 0.0, 2.0) * 0.15 * multiplier
        actor_evidence_q = (
            (
                np.full((actors.size, 2), DANGER_EVIDENCE_SCALE, dtype=np.int32)
                if simulation.danger_evidence_ablation_enabled
                else danger_evidence_quantized(ent.genotype[actors], simulation.cfg)
            )
            if danger_evidence_enabled(simulation.cfg)
            else None
        )
        hazard = (
            simulation.gpu_runtime.danger_for_cells(cells, actor_evidence_q)
            if simulation.gpu_runtime is not None
            else simulation.environment.danger_for_cells(cells, actor_evidence_q)
        )
        contest_signal = (
            np.zeros(actors.size, dtype=np.float32)
            if (
                simulation.cfg.entities.resource_contest_schema
                == DEPLETION_PRESSURE_SCHEMA
            )
            else ent.recent_contest_pressure[actors]
            * np.float32(simulation.cfg.entities.resource_contest_signal_weight)
        )
        public_danger = np.maximum(hazard, contest_signal).astype(np.float32)
        group_member = simulation.social.group_id[actors] != 0
        plan = SignalEmissionPlan(
            (
                SignalEmissionBatch(0, cells, strengths_resource, emitter="actor-resource"),
                SignalEmissionBatch(
                    1, cells, public_danger * 0.15 * multiplier, emitter="actor-danger"
                ),
                SignalEmissionBatch(
                    2,
                    cells,
                    group_member.astype(np.float32) * 0.12 * multiplier,
                    emitter="actor-social",
                ),
            )
        )
    signal_energy = float(simulation.cfg.entities.signal_cost) * np.square(
        multiplier.astype(np.float64)
    )
    ent.energy[actors] -= signal_energy.astype(np.float32)
    valid_target = (target_indices >= 0) & ent.alive[target_indices]
    safe_targets = np.where(valid_target, target_indices, 0)
    transport = direct_message_transport(simulation, actors, target_indices)
    legacy_carriers = np.stack(
        [resource_signal, public_danger, group_member.astype(np.float32)],
        axis=1,
    ).astype(np.float32)
    projection_batch: SubjectVMSignalProjectionBatch | None = None
    direct_carriers = (
        np.zeros_like(legacy_carriers)
        if role_neutral_direct_only
        else legacy_carriers.copy()
    )
    if (
        simulation.direct_messages_enabled
        and simulation.subject_vm.signal_projection_enabled
        and np.any(valid_target)
    ):
        projected_indices = np.flatnonzero(valid_target)
        projection_batch = simulation.subject_vm.project_signal_carriers(
            actors[projected_indices]
        )
        direct_carriers[projected_indices] = projection_batch.carriers
        projection_energy = np.asarray(projection_batch.physical_energy, dtype=np.float64)
        ent.energy[actors[projected_indices]] -= projection_energy.astype(np.float32)
        signal_energy[projected_indices] += projection_energy
    if role_neutral_direct_only and not simulation.subject_vm.signal_projection_enabled:
        raise RuntimeError("role-neutral direct-only signalling requires Subject-VM signal projection")
    payloads = (direct_carriers * transport[:, None]).astype(np.float32)
    direct_messages = 0
    if simulation.direct_messages_enabled:
        direct_messages = simulation.information.emit_direct(
            ent.entity_id[actors],
            ent.entity_id[safe_targets] * valid_target.astype(np.uint64),
            payloads,
            transport,
            simulation.cfg.run.seed,
            simulation.tick,
        )
    return (
        plan,
        direct_messages,
        float(signal_energy.sum(dtype=np.float64)),
        projection_batch,
    )


__all__ = ["emit_actor_signals"]
