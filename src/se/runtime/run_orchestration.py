"""Run/checkpoint orchestration for :class:`se.runtime.sim.Simulation`.

This mixin owns coarse run-loop concerns (metrics cadence, checkpoint cadence,
termination/final metadata).  The authoritative per-tick scientific settlement
remains in ``Simulation.step`` so execution orchestration can evolve without
turning ``sim.py`` back into a monolith.
"""
from __future__ import annotations

import copy
import json
import time
from typing import Any, Callable

import numpy as np

from .. import __version__
from ..policy import Action
from se.subjects.control import AutonomyRecoveryArbiter
from se.experiments.interventions import ExperimentMode
from .functional_execution import physiology_checkpoint_arrays
from .state import StepStats
from .termination import write_run_termination


class SimulationRunOrchestrationMixin:
    def _checkpoint(self) -> None:
        self.knowledge.flush()
        active = np.flatnonzero(self.entities.alive)
        path = self.output_dir / f"checkpoint_{self.tick:08d}.npz"
        np.savez_compressed(
            path,
            tick=np.asarray([self.tick], dtype=np.uint64),
            entity_id=self.entities.entity_id[active],
            x=self.entities.x[active],
            y=self.entities.y[active],
            energy=self.entities.energy[active],
            integrity=self.entities.integrity[active],
            lineage_id=self.entities.lineage_id[active],
            primary_subject_id=self.entities.primary_subject_id[active],
            lineage_subject_id=self.entities.lineage_subject_id[active],
            group_id=self.social.group_id[active],
            genotype=self.entities.genotype[active],
            generation=self.entities.generation[active],
            **physiology_checkpoint_arrays(self),
            harvested_resources_total=self.total_harvested_resources,
            **(
                {
                    "working_memory_q": self.entities.working_memory_q[active],
                    "working_memory_previous_observation_q": (
                        self.entities.working_memory_previous_observation_q[active]
                    ),
                }
                if self.cfg.knowledge.working_memory_enabled else {}
            ),
            **(self.knowledge.checkpoint_arrays() if self.cfg.knowledge.enabled else {}),
            **(
                {
                    "entertainment_override": self.autonomy_restored[active],
                    "entertainment_observation_cohort": (
                        self.autonomy_observation_cohort[active]
                    ),
                }
                if self.experiment_mode is ExperimentMode.ENTERTAINMENT
                else {}
            ),
        )
        if self.cfg.run.full_checkpoint_enabled:
            self.save_full_checkpoint()
    def run(self, until_tick: int | None = None, *, tick_observer: Callable[["Simulation", StepStats | None], None] | None = None, stop_condition: Callable[["Simulation"], str | None] | None = None) -> dict[str, object]:
        """Advance to an absolute tick and finalize outputs.
        Observers are read-only; a stop condition may terminate cleanly after an
        authoritative step without authorizing scientific-effect interpretation.
        """
        target_tick = self.cfg.run.ticks if until_tick is None else int(until_tick)
        if target_tick < self.tick:
            raise ValueError(
                f"until_tick {target_tick} precedes current tick {self.tick}"
            )
        self.write_run_plan(target_tick)
        started = time.perf_counter()
        window_started = started
        run_start_tick = self.tick
        window_start_tick = self.tick
        final_row: dict[str, object] = {}
        last_stats: StepStats | None = None
        last_step_seconds = 0.0
        previous_defer_gpu_field_sync = self._defer_gpu_field_sync
        termination_reason: str | None = None
        if self.gpu_runtime is not None:
            self._defer_gpu_field_sync = True
        try:
            if tick_observer is not None:
                tick_observer(self, None)
            for _ in range(target_tick - self.tick):
                step_started = time.perf_counter()
                stats = self.step()
                self._observe_event_cohort_diagnostics()
                if tick_observer is not None:
                    tick_observer(self, stats)
                elapsed = time.perf_counter() - step_started
                last_stats = stats
                last_step_seconds = elapsed
                if (
                    self.tick % self.cfg.run.metrics_period == 0
                    or self.tick == run_start_tick + 1
                ):
                    reported_at = time.perf_counter()
                    window_ticks = self.tick - window_start_tick
                    window_seconds = reported_at - window_started
                    self.materialize_reporting_state()
                    final_row = self.metric_row(
                        stats,
                        elapsed,
                        wall_elapsed=reported_at - started,
                        window_seconds=window_seconds,
                        window_ticks=window_ticks,
                    )
                    self.metrics.write(final_row)
                    print(
                        f"tick={self.tick:7d} alive={final_row['alive']:7d} "
                        f"groups={final_row['groups']:5d} E={final_row['mean_energy']:.3f} "
                        f"step={elapsed:.3f}s window_avg={final_row['window_seconds_per_tick']:.3f}s "
                        f"wall={final_row['wall_elapsed_seconds']:.1f}s"
                    )
                    window_started = reported_at
                    window_start_tick = self.tick
                periodic_checkpoint = self.tick % self.cfg.run.checkpoint_period == 0
                exact_checkpoint = self.tick in self.cfg.run.checkpoint_ticks
                if periodic_checkpoint or exact_checkpoint:
                    self._checkpoint()
                reason = stop_condition(self) if stop_condition is not None else None
                if reason:
                    termination_reason = str(reason); break
                if not np.any(self.entities.alive):
                    termination_reason = "population-extinct"
                    break
            if not final_row or int(final_row["tick"]) != self.tick:
                reported_at = time.perf_counter()
                window_ticks = self.tick - window_start_tick
                self.materialize_reporting_state()
                final_row = self.metric_row(
                    last_stats if last_stats is not None else StepStats(),
                    last_step_seconds,
                    wall_elapsed=reported_at - started,
                    window_seconds=reported_at - window_started,
                    window_ticks=window_ticks,
                )
                self.metrics.write(final_row)
                print(
                    f"tick={self.tick:7d} alive={final_row['alive']:7d} "
                    f"groups={final_row['groups']:5d} E={final_row['mean_energy']:.3f} "
                    f"step={last_step_seconds:.3f}s window_avg={final_row['window_seconds_per_tick']:.3f}s "
                    f"wall={final_row['wall_elapsed_seconds']:.1f}s"
                )
        finally:
            self.sync_host_semantic_state()
            self._defer_gpu_field_sync = previous_defer_gpu_field_sync
            self.metrics.close()
            self.evolution_progress.close()
            self.knowledge.close()
            if self.subject_structure_diagnostics is not None:
                self.subject_structure_diagnostics.close()
            if self.environment_atlas_diagnostics is not None:
                self.environment_atlas_diagnostics.close()
            if self.group_function_diagnostics is not None:
                self.group_function_diagnostics.close()
            if self.reconnaissance_diagnostics is not None:
                self.reconnaissance_diagnostics.close()
            self._close_observation_outputs()
        interventions_metadata: dict[str, object] = {
            "social_control_enabled": self.social_control_enabled,
            "social_connections_enabled": self.social_connections_enabled,
            "direct_messages_enabled": self.direct_messages_enabled,
            "freeze_genotype": self.freeze_genotype,
            "capacity_ablation_enabled": self.capacity_ablation_enabled,
            "resource_sensing_ablation_enabled": self.resource_sensing_ablation_enabled,
            "resource_conversion_allocation_ablation_enabled": self.resource_conversion_allocation_ablation_enabled,
            "resource_store_allocation_ablation_enabled": self.resource_store_allocation_ablation_enabled,
            "resource_recycling_ablation_enabled": self.resource_recycling_ablation_enabled,
            "environment_spatial_reversed": self.environment.spatial_reversed,
            "environment_resource_spatial_reversed": bool(
                getattr(self.environment, "resource_spatial_reversed", False)
            ),
            "mortality_trace_schema": self.cfg.environment.mortality_trace_schema,
            "environment_process": dict(
                self.environment.environment_process_metadata
            ),
            "history": self.intervention_history,
        }
        control_metadata: dict[str, object] = {
            "arbiter": type(self.control_arbiter).__name__,
            "base_arbiter": (
                type(self.control_arbiter.base).__name__
                if isinstance(self.control_arbiter, AutonomyRecoveryArbiter)
                else type(self.control_arbiter).__name__
            ),
        }
        if self.experiment_mode is ExperimentMode.ENTERTAINMENT:
            control_metadata.update(
                {
                    "heuristic_social_guidance_enabled": (
                        self.cfg.control.heuristic_social_guidance
                    ),
                    "heuristic_social_guidance_weight": (
                        self.cfg.control.heuristic_social_guidance_weight
                    ),
                    "heuristic_guidance_actions": self.heuristic_guidance_actions,
                }
            )
            interventions_metadata["direct_action_override_enabled"] = (
                self.autonomy_recovery_enabled
            )
            control_metadata["entertainment_action_override"] = {
                "module": "independent-foraging-v1",
                "treatment_tick": self.autonomy_recovery_tick,
                "cohort_tick": self.autonomy_cohort_tick,
                "treated": self.autonomy_recovery_enabled,
                "configured_fraction": self.cfg.control.autonomy_recovery_fraction,
                "cohort_size": int(self.autonomy_recovery_cohort_ids.size),
                "cohort_entity_ids": self.autonomy_recovery_cohort_ids.tolist(),
                "cohort_alive": int(
                    np.count_nonzero(
                        self.autonomy_observation_cohort & self.entities.alive
                    )
                ),
                "treated_alive": int(
                    np.count_nonzero(self.autonomy_restored & self.entities.alive)
                ),
                "module_actions": self.autonomy_module_actions,
                "harvest_attempts": self.autonomy_harvest_attempts,
                "harvest_successes": self.autonomy_harvest_successes,
            }
        termination = write_run_termination(
            self.output_dir,
            requested_tick=target_tick,
            completed_tick=self.tick,
            reason=termination_reason,
        )
        metadata = {
            "version": __version__,
            "termination": termination,
            "execution_backend": self.execution_backend,
            "gpu_semantics_mode": self.gpu_semantics_mode,
            "gpu_device_validated": self.gpu_device_validated,
            "gpu_acceleration_enabled": self.gpu_acceleration_enabled,
            "gpu_fallback_used": self.gpu_fallback_used,
            "gpu_fallback_reason": self.gpu_fallback_reason,
            "experiment_mode": self.experiment_mode.value,
            "scientific_validity": self.scientific_validity(),
            "ticks_completed": self.tick,
            "checkpoint_lineage": copy.deepcopy(self.checkpoint_lineage),
            "event_log_scope": ("post-checkpoint" if self.checkpoint_lineage else "full-run"),
            "wall_seconds": time.perf_counter() - started,
            "final": final_row,
            "action_counts": {action.name: int(self.action_counts[action]) for action in Action},
            "subject_graph": self.subjects.summary(),
            "subject_structure_diagnostics": (
                self.subject_structure_diagnostics.summary()
                if self.subject_structure_diagnostics is not None
                else None
            ),
            "environment_atlas_diagnostics": (
                self.environment_atlas_diagnostics.summary()
                if self.environment_atlas_diagnostics is not None
                else None
            ),
            "group_function_diagnostics": (
                self.group_function_diagnostics.summary()
                if self.group_function_diagnostics is not None
                else None
            ),
            "environment_object_processes": (self.environment.object_process_system.audit_payload() if self.environment.object_process_system.enabled else None),
            "environment_object_process_opportunity": (
                self.environment.object_process_opportunity_system.audit_payload()
                if self.environment.object_process_opportunity_system.enabled else None
            ),
            "environment_material_closure": (
                self.environment.material_closure_system.audit_payload(
                    self.environment.object_store, self.environment.object_process_system
                )
                if self.environment.material_closure_system.enabled else None
            ),
            "model_rules": {
                "reproduction_capacity_arbitration": (
                    self.cfg.entities.reproduction_capacity_arbitration
                ),
                "same_tick_deaths_release_birth_slots": False,
                "capacity_rejection_reproduction_cost": 0.0,
            },
            "evolution_progress": {
                "period": self.cfg.run.evolution_evaluation_period,
                "evaluations": len(self.evolution_progress.records),
                "last": (
                    self.evolution_progress.records[-1]
                    if self.evolution_progress.records
                    else None
                ),
            },
            "interventions": interventions_metadata,
            "control": control_metadata,
            "group_planning": {
                "planner": type(self.group_label_planner).__name__,
                "label_schema": self.cfg.social.group_label_schema,
                "propagation_rounds": self.cfg.social.group_label_propagation_rounds,
                "trust_threshold": self.cfg.social.trust_group_threshold,
                "minimum_members": self.cfg.social.group_min_members,
                "last_plan_tick": self.last_group_plan.tick,
                "last_plan_groups": self.last_group_plan.group_count,
                "last_plan_members": self.last_group_plan.member_count,
            },
            "device_entity_state": {
                "version": self.entity_device_version,
                "last_commit_bytes": (
                    self.last_entity_device_commit.semantic_transfer_nbytes
                    if self.last_entity_device_commit is not None
                    else 0
                ),
            },
            "environment_object_observation": self.environment.object_observation_system.audit_payload(),
            "environment_object_custody": (
                self.environment.object_custody_system.audit_payload()
                if self.environment.object_custody_system.enabled else None
            ),
            "environment_subject_object_interaction": (
                self.subject_object_interaction_system.audit_payload()
                if self.subject_object_interaction_system.enabled else None
            ),
            "subject_object_intent_owner": (
                self.subject_object_intent_system.audit_payload()
                if self.subject_object_intent_system.enabled else None
            ),
            "subject_object_movement_mediation": (
                self.subject_object_movement_system.audit_payload()
                if self.subject_object_movement_system.enabled else None
            ),
            "subject_object_custody_action_owner": (
                self.subject_object_custody_action_system.audit_payload()
                if self.subject_object_custody_action_system.enabled else None
            ),
            "knowledge": self.knowledge.summary(),
        }
        (self.output_dir / "scientific_validity.json").write_text(json.dumps(self.scientific_validity(), ensure_ascii=False, indent=2), encoding="utf-8")
        (self.output_dir / "run_metadata.json").write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        final_row["termination"] = termination
        return final_row


__all__ = ["SimulationRunOrchestrationMixin"]
