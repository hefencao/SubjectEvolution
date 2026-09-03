"""Knowledge outcome-commit owner extracted from lifecycle orchestration."""
from __future__ import annotations

from typing import Any

import numpy as np

from .types import (
    ACQUISITION_PRIVATE_EXPERIENCE,
    ACQUISITION_TRANSFER,
    KnowledgeOutcomePlan,
    KnowledgeStepStats,
    KnowledgeVerificationCreditAudit,
    OUTCOME_ENERGY,
    OUTCOME_INFORMATION,
    OUTCOME_INTEGRITY,
    OUTCOME_MATERIAL,
    OUTCOME_REPRODUCTION_OPPORTUNITY,
    OUTCOME_STATUS_FAILED,
    OUTCOME_STATUS_PARTIAL,
    OUTCOME_STATUS_SUCCESS,
)
from .verification_credit import transferred_copy_verification_credit


class KnowledgeOutcomeMixin:
    """Commit current-tick objective outcomes into local knowledge copies."""

    def commit_outcomes(
        self,
        plan: KnowledgeOutcomePlan,
        *,
        energy: np.ndarray,
        alive: np.ndarray,
        knowledge_capacities: np.ndarray | None = None,
        latent_catalog_builder: Any | None = None,
    ) -> KnowledgeStepStats:
        """Update local copy statistics from committed current-tick outcomes.

        Matching and capacity rules are content-neutral.  The method never
        chooses actions and never exposes a scalar reward; it only updates the
        holder's local multi-dimensional consequence statistics.
        """
        stats = KnowledgeStepStats(
            outcome_records=plan.size,
            outcome_success=int(
                np.count_nonzero(plan.statuses == OUTCOME_STATUS_SUCCESS)
            ),
            outcome_failed=int(
                np.count_nonzero(plan.statuses == OUTCOME_STATUS_FAILED)
            ),
            outcome_partial=int(
                np.count_nonzero(plan.statuses == OUTCOME_STATUS_PARTIAL)
            ),
        )
        self.last_outcome_plan = plan
        self.last_verification_credit_audit = KnowledgeVerificationCreditAudit.empty(
            int(plan.tick)
        )
        if not self.kcfg.enabled or not self.kcfg.learning_enabled or plan.size == 0:
            return stats
        plan.validate(alive.size)
        capacities = (
            np.full(alive.shape, int(self.kcfg.holder_capacity_bytes), dtype=np.int64)
            if knowledge_capacities is None
            else np.asarray(knowledge_capacities, dtype=np.int64)
        )
        if capacities.shape != alive.shape or np.any(capacities < 0):
            raise ValueError("knowledge capacities must align with entity state")

        # Build one canonical index for this tick.  The hot path remains SoA;
        # no per-copy Python object graph is stored between ticks.
        match_index: dict[tuple[int, int, int], list[int]] = {}
        active_rows = np.flatnonzero(self.arena.active[: self.arena.size])
        if active_rows.size:
            content_rows = self.arena.content_id[active_rows].astype(np.int64) - 1
            order = np.argsort(self.arena.copy_id[active_rows], kind="stable")
            for row, content_row in zip(
                active_rows[order], content_rows[order], strict=True
            ):
                if (
                    int(self.arena.acquisition_kind[row]) == ACQUISITION_TRANSFER
                    and int(self.arena.created_tick[row]) >= plan.tick
                ):
                    # A copy received during this same commit cannot validate
                    # itself using the action that caused its receipt.
                    continue
                key = (
                    int(self.arena.holder_subject_id[row]),
                    int(self.catalog.context_key[content_row]),
                    int(self.catalog.action_id[content_row]),
                )
                match_index.setdefault(key, []).append(int(row))

        def record(
            plan_row: int,
            *,
            update_kind: str,
            copy_row: int,
            sample_before: int,
            confidence_before: float,
        ) -> None:
            if self._outcome_writer is None:
                return
            outcome = plan.outcome_vectors[plan_row]
            self._outcome_writer.writerow(
                {
                    "tick": plan.tick,
                    "entity_id": int(plan.entity_ids[plan_row]),
                    "holder_subject_id": int(plan.holder_subject_ids[plan_row]),
                    "context_key": int(plan.context_keys[plan_row]),
                    "action_id": int(plan.action_ids[plan_row]),
                    "status": int(plan.statuses[plan_row]),
                    "failure_reason": int(plan.failure_reasons[plan_row]),
                    "update_kind": update_kind,
                    "copy_id": int(self.arena.copy_id[copy_row]),
                    "content_id": int(self.arena.content_id[copy_row]),
                    "sample_count_before": sample_before,
                    "sample_count_after": int(self.arena.sample_count[copy_row]),
                    "confidence_before": confidence_before,
                    "confidence_after": float(self.arena.confidence[copy_row]),
                    "energy_delta": float(outcome[OUTCOME_ENERGY]),
                    "integrity_delta": float(outcome[OUTCOME_INTEGRITY]),
                    "material_delta": float(outcome[OUTCOME_MATERIAL]),
                    "information_delta": float(outcome[OUTCOME_INFORMATION]),
                    "reproduction_opportunity_delta": float(
                        outcome[OUTCOME_REPRODUCTION_OPPORTUNITY]
                    ),
                }
            )

        credit_receivers: list[int] = []
        credit_receiver_subjects: list[int] = []
        credit_sources: list[int] = []
        credit_quality: list[float] = []
        credit_evidence: list[float] = []
        credit_delays: list[int] = []
        scales = np.asarray(self.kcfg.policy_outcome_scales, dtype=np.float64)

        canonical = np.lexsort((plan.entity_ids, plan.holder_subject_ids))
        verification_cost = float(self.kcfg.verification_energy_cost)
        for plan_row in canonical:
            carrier = int(plan.carrier_indices[plan_row])
            if not bool(alive[carrier]):
                continue
            holder = int(plan.holder_subject_ids[plan_row])
            context = int(plan.context_keys[plan_row])
            action = int(plan.action_ids[plan_row])
            outcome = np.asarray(plan.outcome_vectors[plan_row], dtype=np.float32)
            key = (holder, context, action)
            matches = match_index.get(key, ())
            if matches:
                selected = list(matches[: self.kcfg.max_updates_per_outcome])
                stats.learning_match_limit_skipped += max(
                    len(matches) - len(selected), 0
                )
                for copy_row in selected:
                    if float(energy[carrier]) + 1e-12 < verification_cost:
                        stats.learning_energy_rejected += 1
                        continue
                    if verification_cost:
                        energy[carrier] = np.float32(
                            float(energy[carrier]) - verification_cost
                        )
                        stats.learning_energy += verification_cost
                    sample_before = int(self.arena.sample_count[copy_row])
                    confidence_before = float(self.arena.confidence[copy_row])
                    mean_before = self.arena.outcome_mean[copy_row].copy()
                    if int(self.arena.acquisition_kind[copy_row]) == ACQUISITION_TRANSFER:
                        source_subject = int(self.arena.source_subject_id[copy_row])
                        if source_subject > 0 and source_subject != holder:
                            signed_quality, evidence, delay = (
                                transferred_copy_verification_credit(
                                    outcome=outcome,
                                    prior_mean=mean_before,
                                    outcome_scales=scales,
                                    prior_confidence=confidence_before,
                                    created_tick=int(self.arena.created_tick[copy_row]),
                                    verification_tick=int(plan.tick),
                                )
                            )
                            credit_receivers.append(carrier)
                            credit_receiver_subjects.append(holder)
                            credit_sources.append(source_subject)
                            credit_quality.append(signed_quality)
                            credit_evidence.append(evidence)
                            credit_delays.append(delay)
                    next_sample = sample_before + 1
                    delta = outcome - mean_before
                    mean_after = mean_before + delta / np.float32(next_sample)
                    m2_after = (
                        self.arena.outcome_m2[copy_row]
                        + delta * (outcome - mean_after)
                    )
                    self.arena.outcome_mean[copy_row] = mean_after.astype(
                        np.float32, copy=False
                    )
                    self.arena.outcome_m2[copy_row] = np.maximum(
                        m2_after, 0.0
                    ).astype(np.float32, copy=False)
                    self.arena.sample_count[copy_row] = np.uint32(next_sample)
                    self.arena.confidence[copy_row] = np.float32(
                        confidence_before
                        + self.kcfg.confidence_learning_rate
                        * (1.0 - confidence_before)
                    )
                    was_unverified_transfer = (
                        int(self.arena.acquisition_kind[copy_row])
                        == ACQUISITION_TRANSFER
                        and int(self.arena.last_verified_tick[copy_row]) == 0
                    )
                    self.arena.last_verified_tick[copy_row] = np.uint64(plan.tick)
                    stats.outcome_updates += 1
                    if (
                        int(self.arena.acquisition_kind[copy_row])
                        == ACQUISITION_PRIVATE_EXPERIENCE
                    ):
                        stats.private_experience_updates += 1
                    if was_unverified_transfer:
                        stats.transferred_copies_verified += 1
                    if self.kcfg.candidate_tracking_enabled:
                        self.candidates.record_verification(
                            content_id=int(self.arena.content_id[copy_row]),
                            holder_subject_id=holder,
                            cost=verification_cost,
                            transferred_copy_verified=was_unverified_transfer,
                            tick=plan.tick,
                        )
                    record(
                        int(plan_row),
                        update_kind=(
                            "verify-transfer"
                            if was_unverified_transfer
                            else "update-copy"
                        ),
                        copy_row=copy_row,
                        sample_before=sample_before,
                        confidence_before=confidence_before,
                    )
                continue

            stats.outcome_unmatched += 1
            if not self.kcfg.experience_creation_enabled:
                continue
            encoded_bytes = self._encoded_bytes_for_new_content(
                parent_content_id=0,
                context_key=context,
                action_id=action,
                source_subject_id=holder,
            )
            holder_capacity = int(capacities[carrier])
            if encoded_bytes > holder_capacity:
                stats.learning_capacity_rejected += 1
                continue
            held_bytes = self.arena.holder_bytes(holder)
            required = max(
                held_bytes + encoded_bytes - holder_capacity, 0
            )
            if required and self.kcfg.experience_creation_requires_free_capacity:
                stats.learning_capacity_rejected += 1
                continue
            if required:
                stats.evicted_capacity += self.arena.evict_oldest(holder, required)
            if self.arena.holder_bytes(holder) + encoded_bytes > holder_capacity:
                stats.learning_capacity_rejected += 1
                continue
            if float(energy[carrier]) + 1e-12 < verification_cost:
                stats.learning_energy_rejected += 1
                continue
            if verification_cost:
                energy[carrier] = np.float32(
                    float(energy[carrier]) - verification_cost
                )
                stats.learning_energy += verification_cost
            content_id = self.catalog.append(
                parent_content_id=0,
                context_key=context,
                action_id=action,
                outcome_vector=outcome,
                encoded_bytes=encoded_bytes,
                created_tick=plan.tick,
                source_subject_id=holder,
            )
            if self.kcfg.candidate_tracking_enabled:
                self.candidates.ensure_catalog(self.catalog)
            copy_id = self.arena.append(
                holder_subject_id=holder,
                content_id=content_id,
                source_subject_id=holder,
                confidence=self.kcfg.initial_experience_confidence,
                sample_count=1,
                created_tick=plan.tick,
                last_verified_tick=plan.tick,
                encoded_bytes=encoded_bytes,
                outcome_mean=outcome,
                acquisition_kind=ACQUISITION_PRIVATE_EXPERIENCE,
            )
            copy_row = copy_id - 1
            match_index.setdefault(key, []).append(copy_row)
            stats.outcome_updates += 1
            stats.private_experiences_created += 1
            if self.kcfg.candidate_tracking_enabled:
                self.candidates.record_verification(
                    content_id=content_id,
                    holder_subject_id=holder,
                    cost=verification_cost,
                    transferred_copy_verified=False,
                    tick=plan.tick,
                )
            record(
                int(plan_row),
                update_kind="create-private",
                copy_row=copy_row,
                sample_before=0,
                confidence_before=0.0,
            )

        self.last_verification_credit_audit = KnowledgeVerificationCreditAudit(
            tick=int(plan.tick),
            receiver_entity_indices=np.asarray(credit_receivers, dtype=np.int32),
            receiver_subject_ids=np.asarray(credit_receiver_subjects, dtype=np.uint64),
            source_subject_ids=np.asarray(credit_sources, dtype=np.uint64),
            signed_quality=np.asarray(credit_quality, dtype=np.float32),
            evidence=np.asarray(credit_evidence, dtype=np.float32),
            delay_ticks=np.asarray(credit_delays, dtype=np.uint32),
        )
        self.last_verification_credit_audit.validate(alive.size)

        if self.latent_store is not None:
            if latent_catalog_builder is None:
                self.latent_store.ensure_catalog(self.catalog)
            else:
                latent_catalog_builder(self.latent_store, self.catalog)

        self._write_event(
            {
                "tick": plan.tick,
                "type": "outcome-summary",
                "schema": self.kcfg.outcome_schema,
                "records": stats.outcome_records,
                "success": stats.outcome_success,
                "failed": stats.outcome_failed,
                "partial": stats.outcome_partial,
                "updates": stats.outcome_updates,
                "private_created": stats.private_experiences_created,
                "private_updates": stats.private_experience_updates,
                "transferred_verified": stats.transferred_copies_verified,
                "unmatched": stats.outcome_unmatched,
                "energy_rejected": stats.learning_energy_rejected,
                "capacity_rejected": stats.learning_capacity_rejected,
                "verification_energy": stats.learning_energy,
                "outcome_sum": np.asarray(
                    plan.outcome_vectors, dtype=np.float64
                ).sum(axis=0).tolist(),
            }
        )
        return stats
