"""Cohesive step-support owners extracted from the Simulation orchestrator."""
from __future__ import annotations

import numpy as np

from ..evolution.progress import BenefitFlowKind, benefit_flow_totals
from ..execution import ShareResolution
from ..information import SignalEmissionPlan
from ..intents import ActionIntentBatch, ActionResolutionBatch
from ..knowledge.working_memory import memory_float_view
from ..subject_vm.action_candidate import (
    SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
    SubjectVMCandidateResidualBatch,
    project_candidate_relation_sidecars,
)
from ..subject_vm.config import (
    subject_vm_candidate_residual_ingress_enabled,
    subject_vm_objective_item_feedback_input_enabled,
)
from .state import StepStats


class SimulationStepSupportMixin:
    """Invariant, residual, boundary-accounting, and signal-flush helpers."""

    def _validate_invariants(self) -> None:
        ent = self.entities
        active = np.flatnonzero(ent.alive)
        inactive = np.flatnonzero(~ent.alive)
        ids = ent.entity_id[active]
        if np.any(ids == 0) or np.unique(ids).size != ids.size:
            raise AssertionError("living entity IDs must be positive and unique")
        if np.any(ent.entity_id[inactive] != 0):
            raise AssertionError("inactive entity slots must not retain entity IDs")
        free = np.asarray(ent.free_slots, dtype=np.int64)
        if free.size != inactive.size or np.unique(free).size != free.size or not np.array_equal(
            np.sort(free), inactive
        ):
            raise AssertionError("alive/free-pool invariant failed")
        if active.size and (
            np.any(~np.isfinite(ent.energy[active]))
            or np.any(ent.energy[active] < -1e-6)
            or np.any(ent.energy[active] > self.cfg.entities.max_energy + 1e-5)
            or np.any(~np.isfinite(ent.integrity[active]))
            or np.any(ent.integrity[active] <= 0.0)
            or np.any(~np.isfinite(ent.fertility[active]))
            or np.any(ent.fertility[active] < 0.0)
        ):
            raise AssertionError("living entity dynamic-state invariant failed")
        if self.cfg.world.periodic and active.size:
            active_x = ent.x[active]
            active_y = ent.y[active]
            invalid_position = (
                ~np.isfinite(active_x)
                | ~np.isfinite(active_y)
                | (active_x < 0.0)
                | (active_x >= self.cfg.world.width)
                | (active_y < 0.0)
                | (active_y >= self.cfg.world.height)
            )
            if np.any(invalid_position):
                local = int(np.flatnonzero(invalid_position)[0])
                slot = int(active[local])
                raise AssertionError(
                    "periodic position invariant failed: "
                    f"slot={slot} entity_id={int(ent.entity_id[slot])} "
                    f"x={float(ent.x[slot])!r} y={float(ent.y[slot])!r} "
                    f"width={self.cfg.world.width!r} height={self.cfg.world.height!r}"
                )
        if np.any(self.social.group_id[~ent.alive] != 0):
            raise AssertionError("dead entities must not retain group membership")
        if active.size and not np.array_equal(
            self.social.effective_capacity[active].astype(np.uint16),
            ent.relation_capacity[active],
        ):
            raise AssertionError("social relation capacity diverged from entity phenotype")
        if np.any(ent.working_memory_capacity > self.cfg.knowledge.working_memory_width):
            raise AssertionError("working-memory capacity exceeds physical width")
        if np.any(ent.knowledge_capacity_bytes > self.cfg.knowledge.holder_capacity_bytes):
            raise AssertionError("knowledge capacity exceeds physical byte limit")
        if np.any(ent.knowledge_attention_capacity > self.cfg.knowledge.attention_slots_per_tick):
            raise AssertionError("attention capacity exceeds physical slot limit")
        if self.cfg.knowledge.working_memory_enabled:
            width = int(self.cfg.knowledge.working_memory_width)
            if ent.working_memory_q.shape != (ent.alive.size, width):
                raise AssertionError("working-memory state shape invariant failed")
            clip_q = max(
                1,
                int(round(
                    float(self.cfg.knowledge.working_memory_activation_clip)
                    * int(self.cfg.knowledge.working_memory_quantization_scale)
                )),
            )
            if active.size and np.any(
                np.abs(ent.working_memory_q[active].astype(np.int32)) > clip_q
            ):
                raise AssertionError("working-memory quantized range invariant failed")
            expected_memory = memory_float_view(
                ent.working_memory_q[active],
                self.cfg.knowledge,
                effective_widths=ent.working_memory_capacity[active],
            )
            if active.size and not np.array_equal(
                ent.memory[active], expected_memory, equal_nan=True
            ):
                raise AssertionError("working-memory float-view invariant failed")
            if inactive.size and (
                np.any(ent.working_memory_q[inactive] != 0)
                or np.any(ent.working_memory_previous_observation_q[inactive] != 0)
            ):
                raise AssertionError("inactive slots retain working-memory state")
        self.environment.validate_object_state()
        self.subject_vm.validate_owners(ent.alive, ent.entity_id, ent.primary_subject_id)
        self.knowledge.validate(ent.alive, ent.primary_subject_id)

    def _stage_subject_vm_world_candidate_residuals(
        self,
        intents: ActionIntentBatch,
        resolutions: ActionResolutionBatch,
    ) -> None:
        """Expose ordinary settlement facts to the optional R3 residual carrier.

        This is a world-owned, value-neutral bridge: a graph candidate that
        was admitted alongside the ordinary policy action receives a finite
        feasibility fact from the resolver (positive on successful settlement,
        negative on failure).  No target is selected here and no candidate is
        ranked.  Rows that lost the ordinary Action compatibility gate remain
        absent from the staged evidence and cannot be scored by E6.
        """

        runtime = self.subject_vm
        candidates = runtime.last_emitted_action_candidates
        if candidates is None:
            return runtime.clear_staged_candidate_residuals()
        normalized = candidates.normalized()
        intent_rows = np.asarray(intents.carrier_index, dtype=np.int32)
        candidate_rows = np.asarray(normalized.rows, dtype=np.int32)
        intent_by_row = {int(row): index for index, row in enumerate(intent_rows.tolist())}
        candidate_by_row = {
            int(row): index for index, row in enumerate(candidate_rows.tolist())
        }
        route = (
            np.zeros(intent_rows.size, dtype=bool)
            if intents.candidate_route is None
            else np.asarray(intents.candidate_route, dtype=bool)
        )
        # Preserve the ordinary settlement fact on the exact retained
        # ObjectiveItem that issued this candidate.  This is a bounded,
        # value-neutral context carrier: it records only world presence,
        # success and age on the existing item owner; it never creates an item,
        # compares candidates or changes policy/arbitration.
        feedback_rows: list[int] = []
        feedback_parent_ids: list[int] = []
        feedback_event_ids: list[int] = []
        feedback_success: list[bool] = []
        parent_values = np.asarray(normalized.objective_item_parent_ids, dtype=np.uint64)
        for row, candidate_index in candidate_by_row.items():
            intent_index = intent_by_row.get(int(row))
            if intent_index is None or not bool(route[intent_index]):
                continue
            parent_id = int(parent_values[candidate_index])
            if parent_id == 0:
                continue
            feedback_rows.append(int(row))
            feedback_parent_ids.append(parent_id)
            feedback_event_ids.append(int(intents.intent_id[intent_index]))
            feedback_success.append(bool(resolutions.success[intent_index]))
        activation_cfg = getattr(getattr(runtime, "cfg", None), "activation", None)
        feedback_context_enabled = activation_cfg is not None and subject_vm_objective_item_feedback_input_enabled(
            activation_cfg
        )
        if (
            feedback_context_enabled
            and feedback_rows
            and bool(getattr(runtime, "entity_relation_working_set_enabled", False))
        ):
            runtime.record_objective_item_feedback(
                rows=np.asarray(feedback_rows, dtype=np.int32),
                parent_item_ids=np.asarray(feedback_parent_ids, dtype=np.uint64),
                event_ids=np.asarray(feedback_event_ids, dtype=np.uint64),
                success=np.asarray(feedback_success, dtype=bool),
                tick=int(intents.submit_tick),
            )
        if not subject_vm_candidate_residual_ingress_enabled(runtime.cfg.feedback_ingress):
            return
        # A pre-mask evaluation is the objective fact for the next cognitive
        # step (for example, a reproduction energy deficit).  Settlement is a
        # separate world consequence and must not overwrite that residual with
        # a one-bit success/failure fact.  Keep the pre-mask batch for both
        # normal ingress and E6 binding when it belongs to this exact cohort.
        pre_mask = runtime._staged_candidate_residuals
        if pre_mask is not None and np.array_equal(
            np.asarray(pre_mask.rows, dtype=np.int32), intent_rows
        ):
            runtime.last_staged_candidate_residuals = pre_mask
            return
        if pre_mask is not None:
            runtime._staged_candidate_residuals = None
        runtime.last_staged_candidate_residuals = None
        present = np.zeros(intent_rows.size, dtype=bool)
        feasible = np.zeros(intent_rows.size, dtype=bool)
        residuals = np.zeros(intent_rows.size, dtype=np.float32)
        max_args = int(np.asarray(normalized.argument_coordinates).shape[1])
        action_ids = np.zeros(intent_rows.size, dtype=np.int16)
        entity_slots = np.full(intent_rows.size, -1, dtype=np.int16)
        entity_ids = np.zeros(intent_rows.size, dtype=np.uint64)
        ordinals = np.zeros(intent_rows.size, dtype=np.int32)
        objective_item_parent_ids = np.zeros(intent_rows.size, dtype=np.uint64)
        argument_coordinates = np.full((intent_rows.size, max_args), -1, dtype=np.int16)
        argument_values = np.zeros((intent_rows.size, max_args), dtype=np.float32)
        relation_sidecars = project_candidate_relation_sidecars(normalized, candidate_by_row, intent_by_row, route, intent_rows.size)
        for row, candidate_index in candidate_by_row.items():
            intent_index = intent_by_row.get(int(row))
            if intent_index is None or not bool(route[intent_index]):
                continue
            present[intent_index] = True
            success = bool(resolutions.success[intent_index])
            feasible[intent_index] = success
            residuals[intent_index] = np.float32(1.0 if success else -1.0)
            action_ids[intent_index] = np.asarray(normalized.action_ids, dtype=np.int16)[
                candidate_index
            ]
            entity_slots[intent_index] = np.asarray(
                normalized.entity_reference_slots, dtype=np.int16
            )[candidate_index]
            entity_ids[intent_index] = np.asarray(
                normalized.entity_reference_entity_ids, dtype=np.uint64
            )[candidate_index]
            ordinals[intent_index] = np.asarray(
                normalized.cognition_ordinals, dtype=np.int32
            )[candidate_index]
            objective_item_parent_ids[intent_index] = np.asarray(
                normalized.objective_item_parent_ids, dtype=np.uint64
            )[candidate_index]
            argument_coordinates[intent_index] = np.asarray(
                normalized.argument_coordinates, dtype=np.int16
            )[candidate_index]
            argument_values[intent_index] = np.asarray(
                normalized.argument_values, dtype=np.float32
            )[candidate_index]
        if not np.any(present):
            return
        residual_batch = SubjectVMCandidateResidualBatch(
            schema=SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
            rows=intent_rows.copy(),
            present=present,
            feasible=feasible,
            residuals=residuals,
            identity_bound=(
                entity_slots >= 0
            ) & (
                entity_ids != 0
            ),
            action_ids=action_ids,
            entity_reference_slots=entity_slots,
            cognition_ordinals=ordinals,
            entity_reference_entity_ids=entity_ids,
            argument_coordinates=argument_coordinates.copy(),
            argument_values=argument_values.copy(),
            objective_item_parent_ids=objective_item_parent_ids,
            **relation_sidecars,
        ).normalized()
        runtime.stage_candidate_residuals(residual_batch)
    @property
    def benefit_internal_energy_total(self) -> float:
        return float(self.benefit_flow_energy_total[BenefitFlowKind.INTERNAL])
    @property
    def benefit_cross_boundary_energy_total(self) -> float:
        return float(
            self.benefit_flow_energy_total[BenefitFlowKind.GROUP_TO_GROUP]
            + self.benefit_flow_energy_total[BenefitFlowKind.GROUP_TO_UNGROUPED]
            + self.benefit_flow_energy_total[BenefitFlowKind.UNGROUPED_TO_GROUP]
        )
    @property
    def benefit_unbounded_energy_total(self) -> float:
        return float(self.benefit_flow_energy_total[BenefitFlowKind.UNBOUNDED])
    def _record_benefit_boundary(
        self,
        share: ShareResolution,
        stats: StepStats,
    ) -> None:
        """Measure realized energy flows against current candidate boundaries."""
        committed = share.success & share.valid_target & (share.amounts > 1e-8)
        if not np.any(committed):
            return
        if share.source_indices is None and share.receiver_indices is None:
            source = share.owner_indices
            receiver = share.target_indices
        elif share.source_indices is not None and share.receiver_indices is not None:
            source = np.asarray(share.source_indices, dtype=np.int32)
            receiver = np.asarray(share.receiver_indices, dtype=np.int32)
        else:
            raise ValueError("share physical transfer indices must be supplied together")
        in_bounds = (
            (source >= 0)
            & (source < self.entities.alive.size)
            & (receiver >= 0)
            & (receiver < self.entities.alive.size)
        )
        safe_source = np.where(in_bounds, source, 0).astype(np.int32)
        safe_receiver = np.where(in_bounds, receiver, 0).astype(np.int32)
        committed &= (
            in_bounds
            & self.entities.alive[safe_source]
            & self.entities.alive[safe_receiver]
            & (safe_source != safe_receiver)
        )
        if not np.any(committed):
            return
        owners = safe_source[committed]
        targets = safe_receiver[committed]
        amounts = np.asarray(share.amounts[committed], dtype=np.float64)
        owner_groups = self.social.group_id[owners]
        target_groups = self.social.group_id[targets]
        flow_totals = benefit_flow_totals(owner_groups, target_groups, amounts)
        stats.benefit_flow_energy += flow_totals
        self.benefit_flow_energy_total += flow_totals
        if self.local_stress_diagnostics is not None:
            self.local_stress_diagnostics.observe_benefits(
                owner_indices=owners,
                target_indices=targets,
                group_ids=self.social.group_id,
                stable_ids=self.entities.entity_id,
                amounts=amounts,
                x=self.entities.x,
                y=self.entities.y,
            )
        stats.lagged_benefit_flow_energy += self.lagged_benefit_boundary.record(
            owner_indices=owners,
            target_indices=targets,
            current_stable_ids=self.entities.entity_id,
            amounts=amounts,
        )
        self.subjects.record_benefit_flows(
            owner_groups,
            target_groups,
            amounts,
            tick=self.tick,
        )
    def _flush_signal_emissions(self, plan: SignalEmissionPlan | None = None) -> None:
        """Commit channel batches whose modeled delivery cadence is due now."""
        # ``self.tick`` is zero-based during a step.  Flush against the
        # completed one-based tick so a period of three delivers after steps
        # 3, 6, ... rather than treating construction tick zero as a flush.
        due_plan = self.signal_scheduler.submit(plan or SignalEmissionPlan(()), self.tick + 1)
        if not due_plan.batches:
            return
        if self.gpu_runtime is None:
            self.information.emit_plan(due_plan)
        else:
            self.gpu_runtime.emit_plan(due_plan)
