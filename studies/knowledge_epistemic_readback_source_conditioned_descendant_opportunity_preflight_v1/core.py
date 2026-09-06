from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np

from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from studies.knowledge_epistemic_readback_activation_composition_preflight_v1.preflight import compose_f1_epistemic

ARM = "intact-lifetime-plasticity"
TOTAL_PHASE_HORIZON = 192


def composed_cfg(*, seed: int, p: f1.Parameters):
    cfg = compose_f1_epistemic(
        outer_mutation_probability=float(p.ecological_topology_mutation_probability)
    )
    return replace(cfg, run=replace(cfg.run, seed=int(seed)))


def _alive_entity_ids(sim) -> set[int]:
    return {
        int(value)
        for value in sim.entities.entity_id[np.flatnonzero(sim.entities.alive)].tolist()
    }


def execute_seed(seed: int, output_root: Path) -> dict[str, Any]:
    """Run exact F1 and prospectively freeze only the first ordinary newborn.

    The source choice is made immediately after the birth commit from stable child
    identity only.  The world then always continues to the existing exact192
    horizon.  Descendant membership is recovered only from production genetic
    parent stable IDs; readback/request/hit/fitness are never consulted.
    """
    p = f1.Parameters()
    original_cfg = f1._formal_cfg
    original_step = f1.Simulation.step
    phase = 0
    selected_source: int | None = None
    selected_source_subject: int | None = None
    source_phase = 0
    descendant_ids: set[int] = set()
    birth_records: list[dict[str, Any]] = []
    direct_descendant_ids: list[int] = []
    all_descendant_ids: list[int] = []
    first_descendant_phase: int | None = None
    source_selection_snapshot: dict[str, Any] | None = None

    def step(sim, *args, **kwargs):
        nonlocal phase, selected_source, selected_source_subject, source_phase
        nonlocal first_descendant_phase, source_selection_snapshot
        before_ids = _alive_entity_ids(sim)
        before_births = int(sim.total_births)
        result = original_step(sim, *args, **kwargs)
        phase += 1
        newborn_rows = [
            int(row)
            for row in np.flatnonzero(sim.entities.alive).tolist()
            if int(sim.entities.entity_id[row]) not in before_ids
        ]
        if int(sim.total_births) - before_births != len(newborn_rows):
            raise RuntimeError("birth/newborn stable-identity accounting mismatch")

        for row in sorted(newborn_rows, key=lambda r: int(sim.entities.entity_id[r])):
            child = int(sim.entities.entity_id[row])
            child_subject = int(sim.entities.primary_subject_id[row])
            count = int(sim.entities.genetic_parent_count[row])
            parent_ids = [
                int(value)
                for value in sim.entities.genetic_parent_entity_ids[row, :count].tolist()
            ]
            parent_subject_ids = [
                int(value)
                for value in sim.entities.genetic_parent_subject_ids[row, :count].tolist()
            ]
            if count != 1:
                raise RuntimeError("development F1 descendant-opportunity control expected single-parent births")
            if not parent_ids or parent_ids[0] <= 0 or parent_subject_ids[0] <= 0:
                raise RuntimeError("birth ancestry stable identity missing")

            is_direct = selected_source is not None and parent_ids[0] == selected_source
            is_lineage_descendant = (
                selected_source is not None
                and (parent_ids[0] == selected_source or parent_ids[0] in descendant_ids)
            )
            if is_lineage_descendant:
                descendant_ids.add(child)
                all_descendant_ids.append(child)
                if is_direct:
                    direct_descendant_ids.append(child)
                if first_descendant_phase is None:
                    first_descendant_phase = phase

            birth_records.append(
                {
                    "phase_step": int(phase),
                    "child_entity_id": child,
                    "child_subject_id": child_subject,
                    "generation": int(sim.entities.generation[row]),
                    "parent_count": count,
                    "parent_entity_ids": parent_ids,
                    "parent_subject_ids": parent_subject_ids,
                    "is_direct_descendant_of_source": bool(is_direct),
                    "is_descendant_of_source_lineage": bool(is_lineage_descendant),
                }
            )

        if selected_source is None and newborn_rows:
            source_row = min(newborn_rows, key=lambda r: int(sim.entities.entity_id[r]))
            selected_source = int(sim.entities.entity_id[source_row])
            selected_source_subject = int(sim.entities.primary_subject_id[source_row])
            source_phase = int(phase)
            source_selection_snapshot = {
                "phase_step": int(phase),
                "entity_id": selected_source,
                "subject_id": selected_source_subject,
                "generation": int(sim.entities.generation[source_row]),
                "parent_count": int(sim.entities.genetic_parent_count[source_row]),
                "parent_entity_ids": [
                    int(value)
                    for value in sim.entities.genetic_parent_entity_ids[
                        source_row, : int(sim.entities.genetic_parent_count[source_row])
                    ].tolist()
                ],
            }
        return result

    f1._formal_cfg = composed_cfg
    f1.Simulation.step = step
    try:
        f1._run_arm(
            seed=int(seed), arm=ARM, output_root=Path(output_root), p=p
        )
    finally:
        f1._formal_cfg = original_cfg
        f1.Simulation.step = original_step

    if phase != TOTAL_PHASE_HORIZON:
        raise RuntimeError(f"exact F1 horizon drift: {phase} != {TOTAL_PHASE_HORIZON}")
    return {
        "seed": int(seed),
        "phase_step_calls": int(phase),
        "selected_source_available": selected_source is not None,
        "selected_source_entity_id": selected_source,
        "selected_source_subject_id": selected_source_subject,
        "selected_source_phase_step": int(source_phase),
        "source_selection_snapshot": source_selection_snapshot,
        "ordinary_birth_count": len(birth_records),
        "direct_descendant_count": len(direct_descendant_ids),
        "descendant_lineage_birth_count": len(all_descendant_ids),
        "direct_descendant_entity_ids": direct_descendant_ids,
        "descendant_lineage_entity_ids": all_descendant_ids,
        "first_descendant_phase_step": first_descendant_phase,
        "birth_records": birth_records,
        "source_selection_uses_readback": False,
        "source_selection_uses_future_survival": False,
        "source_selection_uses_future_reproduction": False,
        "source_selection_uses_request": False,
        "source_selection_uses_hit": False,
        "source_selection_uses_fitness": False,
        "run_until_descendant": False,
        "horizon_extended": False,
    }
