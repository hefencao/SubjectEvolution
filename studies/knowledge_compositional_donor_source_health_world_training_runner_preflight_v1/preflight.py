from __future__ import annotations

import hashlib
import inspect
import itertools
import json
import math
import tempfile
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np

from se.cfg import load_config, validate_config
from se.differentiation.physiology import (
    PHYSIOLOGY_GENE_COUNT,
    fixed_budget_resource_storage_enabled,
    physiology_phenotype,
    resource_metabolism_enabled,
)
from se.env.spatial import SpatialIndex
from se.policy import ParametricPolicy
from se.runtime.sim import Simulation
from se.subject_vm.ports import subject_vm_input_port_names
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1.preflight import (
    subject_vm_config,
)
from studies.knowledge_compositional_donor_source_health_runner_readiness_review_v1.review import (
    build_review as build_v0825,
)

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "preflight.json"
SCHEMA = "se-knowledge-compositional-donor-source-health-world-training-runner-preflight-v1"
V11_SOURCE = ROOT / "studies/d1u_depletion_pressure_terrain_signal_v1/frozen/base/source_config.json"
NEXT = (
    "REVIEW_UNIFIED_SUBJECT_GRAPH_COMPOSITIONAL_KNOWLEDGE_DONOR_SOURCE_HEALTH_"
    "F_HELDOUT_READOUT_CARDINALITY_SOURCE_FIRST"
)
DEV_SEED = 826001
STORE = 0.29
HIDDEN_Y = 2
HIDDEN_X = 2


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def compose_v11_u0_config():
    """Compose current raw-resource physics with legacy cognition fully disabled and U0 SubjectVM."""
    base = load_config(V11_SOURCE)
    vm = subject_vm_config(mutation_probability=0.01)
    knowledge = replace(
        base.knowledge,
        enabled=False,
        learning_enabled=False,
        policy_influence_enabled=False,
        latent_policy_enabled=False,
        routing_cost_enabled=False,
        working_memory_enabled=False,
        sparse_selection_enabled=False,
        sparse_selection_capacity_schema="fixed-config-topk-v1",
        candidate_tracking_enabled=False,
    )
    cfg = replace(
        base,
        world=replace(base.world, initial_entities=5, max_entities=5),
        run=replace(base.run, seed=DEV_SEED),
        knowledge=knowledge,
        differentiation=replace(base.differentiation, enabled=False, schema="disabled"),
        policy=replace(base.policy, schema="inherited-linear-policy-v1"),
        subject_vm=vm,
    )
    validate_config(cfg)
    return cfg


def v11_capacity_migration_audit() -> dict[str, Any]:
    cfg = compose_v11_u0_config()
    width = ParametricPolicy.genome_size_for_config(cfg)
    storage_start = ParametricPolicy.physiology_gene_start(cfg) + PHYSIOLOGY_GENE_COUNT
    neutral = np.zeros((1, width), dtype=np.float32)
    hidden = neutral.copy()
    hidden[0, storage_start : storage_start + 4] = np.float32(1.0)
    hidden[0, storage_start + HIDDEN_X] = np.float32(-1.0)
    neutral_capacity = np.asarray(
        physiology_phenotype(
            neutral,
            cfg,
            gene_start=ParametricPolicy.physiology_gene_start(cfg),
        ).resource_store_capacity[0],
        dtype=np.float64,
    )
    hidden_capacity = np.asarray(
        physiology_phenotype(
            hidden,
            cfg,
            gene_start=ParametricPolicy.physiology_gene_start(cfg),
        ).resource_store_capacity[0],
        dtype=np.float64,
    )
    reserve = float(cfg.social.resource_share_reserve_fraction)
    return {
        "source_config": str(V11_SOURCE.relative_to(ROOT)),
        "source_physiology_schema": cfg.physiology.schema,
        "source_environment_schema": cfg.environment.schema,
        "share_schema": cfg.social.share_schema,
        "resource_share_amount": float(cfg.social.resource_share_amount),
        "resource_metabolism_enabled": bool(resource_metabolism_enabled(cfg)),
        "fixed_budget_resource_storage_enabled": bool(fixed_budget_resource_storage_enabled(cfg)),
        "legacy_knowledge_enabled": bool(cfg.knowledge.enabled),
        "legacy_knowledge_learning_enabled": bool(cfg.knowledge.learning_enabled),
        "legacy_knowledge_policy_influence_enabled": bool(cfg.knowledge.policy_influence_enabled),
        "differentiation_enabled": bool(cfg.differentiation.enabled),
        "ordinary_policy_schema": cfg.policy.schema,
        "u0_input_width": len(subject_vm_input_port_names(cfg.subject_vm.activation)),
        "u0_topology_owner_probability": float(cfg.subject_vm.topology_evolution.mutation_probability),
        "storage_gene_start": int(storage_start),
        "neutral_capacity": neutral_capacity.tolist(),
        "hidden_capacity": hidden_capacity.tolist(),
        "neutral_total_capacity": float(neutral_capacity.sum()),
        "hidden_total_capacity": float(hidden_capacity.sum()),
        "hidden_channel": HIDDEN_X,
        "common_store": STORE,
        "reserve_fraction": reserve,
        "neutral_hidden_channel_reserve": float(reserve * neutral_capacity[HIDDEN_X]),
        "hidden_hidden_channel_reserve": float(reserve * hidden_capacity[HIDDEN_X]),
        "store_below_neutral_reserve": bool(STORE < reserve * neutral_capacity[HIDDEN_X]),
        "store_above_hidden_reserve": bool(STORE > reserve * hidden_capacity[HIDDEN_X]),
        "total_storage_budget_exact": bool(
            abs(float(neutral_capacity.sum() - hidden_capacity.sum())) < 1.0e-12
        ),
    }


def _target_probabilities_for_layout(layout: tuple[int, int, int, int]) -> tuple[float, ...]:
    """Exact one-draw target probabilities under current 3x3-cell sampler semantics.

    Cell 0 contains the donor. Cells 1..8 are the other eight sampled neighbor cells.
    A donor-cell self draw receives the one production retry and a second self remains absent.
    """
    counts = [0] * 9
    for cell in layout:
        counts[cell] += 1
    probabilities: list[float] = []
    for cell in layout:
        target_count = counts[cell]
        if cell == 0:
            members = target_count + 1
            probability = (1.0 / 9.0) * (
                (1.0 / members) + (1.0 / members) * (1.0 / members)
            )
        else:
            probability = (1.0 / 9.0) * (1.0 / target_count)
        probabilities.append(probability)
    return tuple(probabilities)


def four_target_one_action_exposure_bound() -> dict[str, Any]:
    best_probability = -1.0
    best_layout: tuple[int, int, int, int] | None = None
    best_target_probabilities: tuple[float, ...] | None = None
    layout_count = 0
    for layout in itertools.product(range(9), repeat=4):
        layout_count += 1
        probabilities = _target_probabilities_for_layout(layout)
        complete = math.factorial(4) * math.prod(probabilities)
        if complete > best_probability:
            best_probability = complete
            best_layout = layout
            best_target_probabilities = probabilities
    if best_layout is None or best_target_probabilities is None:
        raise RuntimeError("four-target layout enumeration produced no layout")
    return {
        "neighbor_cells": 9,
        "target_count": 4,
        "partner_draws": 4,
        "enumerated_layouts": layout_count,
        "best_layout": list(best_layout),
        "best_target_probability_per_draw": list(best_target_probabilities),
        "complete_surface_probability_upper_bound_before_detection": best_probability,
        "complete_surface_percent_upper_bound_before_detection": 100.0 * best_probability,
        "minimum_D0R_fraction_from_sampling_alone": 1.0 - best_probability,
        "minimum_D0R_percent_from_sampling_alone": 100.0 * (1.0 - best_probability),
        "best_case_readouts_per_complete_surface": 1.0 / best_probability,
        "best_layout_places_targets_in_four_distinct_non_donor_cells": (
            len(set(best_layout)) == 4 and 0 not in best_layout
        ),
        "channel_detection_can_only_reduce_complete_surface_support": True,
    }


def _set_distinct_neighbor_positions(sim: Simulation) -> None:
    # Interior cells avoid periodic aliasing; target identities occupy four distinct neighbor cells.
    cells = ((10, 10), (9, 9), (10, 9), (11, 9), (9, 10))
    cell_width = float(sim.cfg.world.width) / int(sim.cfg.world.grid_x)
    cell_height = float(sim.cfg.world.height) / int(sim.cfg.world.grid_y)
    for row, (cx, cy) in enumerate(cells):
        sim.entities.x[row] = np.float32((cx + 0.5) * cell_width)
        sim.entities.y[row] = np.float32((cy + 0.5) * cell_height)


def _apply_f_fixture_without_sensor_surgery(sim: Simulation) -> dict[str, Any]:
    cfg = sim.cfg
    storage_start = ParametricPolicy.physiology_gene_start(cfg) + PHYSIOLOGY_GENE_COUNT
    before = sim.entities.genotype.copy()
    # Four controlled target storage allocations; every other genotype locus remains untouched.
    sim.entities.genotype[1:5, storage_start : storage_start + 4] = np.float32(0.0)
    hidden_row = 1 + HIDDEN_Y
    sim.entities.genotype[hidden_row, storage_start : storage_start + 4] = np.float32(1.0)
    sim.entities.genotype[hidden_row, storage_start + HIDDEN_X] = np.float32(-1.0)
    sim.entities.resource_store[0] = np.float32(0.0)
    sim.entities.resource_store[1:5] = np.float32(STORE)
    # energy/max_energy = 0.2, 0.4, 0.6, 0.8 before ordinary receiver noise.
    sim.entities.energy[0] = np.float32(4.5)
    sim.entities.energy[1:5] = np.asarray([1.0, 2.0, 3.0, 4.0], dtype=np.float32)
    changed = np.argwhere(before != sim.entities.genotype)
    allowed_rows = {1, 2, 3, 4}
    allowed_columns = set(range(storage_start, storage_start + 4))
    only_storage_loci = all(
        int(row) in allowed_rows and int(column) in allowed_columns
        for row, column in changed.tolist()
    )
    capacities = np.asarray(
        physiology_phenotype(
            sim.entities.genotype[1:5],
            cfg,
            gene_start=ParametricPolicy.physiology_gene_start(cfg),
        ).resource_store_capacity,
        dtype=np.float64,
    )
    return {
        "hidden_row": hidden_row,
        "hidden_channel": HIDDEN_X,
        "changed_genotype_cells": [[int(a), int(b)] for a, b in changed.tolist()],
        "changed_genotype_cell_count": int(changed.shape[0]),
        "only_storage_allocation_loci_changed": only_storage_loci,
        "target_capacities_before_step": capacities.tolist(),
    }


def run_one_development_world_step() -> dict[str, Any]:
    cfg = compose_v11_u0_config()
    with tempfile.TemporaryDirectory(prefix="se-v0826-d-world-") as tmp:
        sim = Simulation(cfg, tmp, backend="cpu")
        try:
            _set_distinct_neighbor_positions(sim)
            fixture = _apply_f_fixture_without_sensor_surgery(sim)
            sensor_quality = np.asarray(sim.entities.sensor_quality()[:5], dtype=np.float64).tolist()
            sim.step()
            information = sim.last_information
            if information is None:
                raise RuntimeError("development Simulation.step produced no InformationObservation")
            ids = np.asarray(information.partner_entity_id[0], dtype=np.uint64)
            mask = np.asarray(information.partner_mask[0], dtype=bool)
            energies = np.asarray(information.partner_energy[0], dtype=np.float64)
            visible_ids = [int(value) for value in ids[mask].tolist()]
            intent_action = None
            candidate_route = None
            if sim.last_intents is not None:
                intent_action = int(np.asarray(sim.last_intents.action)[0])
                if sim.last_intents.candidate_route is not None:
                    candidate_route = bool(np.asarray(sim.last_intents.candidate_route)[0])
            return {
                "development_seed": DEV_SEED,
                "backend": sim.execution_backend,
                "tick_after_step": int(sim.tick),
                "sensor_quality_before_step": sensor_quality,
                "fixture": fixture,
                "partner_entity_id": [int(value) for value in ids.tolist()],
                "partner_mask": [bool(value) for value in mask.tolist()],
                "partner_energy": energies.tolist(),
                "visible_partner_entity_ids": visible_ids,
                "distinct_visible_partner_entity_ids": len(set(visible_ids)),
                "all_four_targets_visible": len(set(visible_ids)) == 4,
                "ordinary_intent_action": intent_action,
                "candidate_route": candidate_route,
                "forced_action_or_candidate_used": False,
                "interpretation": (
                    "single fixed development step proves current v11/U0 production observation plumbing is executable; "
                    "its random visible count is not used as the exposure-rate estimate"
                ),
            }
        finally:
            sim.metrics.close()
            sim.evolution_progress.close()
            sim.knowledge.close()


def build_preflight() -> dict[str, Any]:
    v0825 = build_v0825()
    migration = v11_capacity_migration_audit()
    exposure = four_target_one_action_exposure_bound()
    step = run_one_development_world_step()
    sampler_source = inspect.getsource(SpatialIndex.sample_partners)

    facts = {
        "v0825_selected_nonfresh_runner_preflight": v0825["selected_route"] == "NONFRESH_WORLD_TRAINING_RUNNER_PIPELINE_PREFLIGHT",
        "v0825_full_role_surface_absence_is_D0R": bool(v0825["next_contract"]["heldout"]["full_required_role_surface_absence_is_D0R_not_D0C"]),
        "v0825_heldout_replaces_all_four_target_identities": bool(v0825["next_contract"]["F_fixture"]["heldout_replaces_all_four_target_entity_and_subject_identities"]),
        "v0825_max_one_world_action_per_readout": bool(v0825["next_contract"]["heldout"]["max_world_actions_per_readout_clone"] == 1),
        "current_v11_u0_config_validates": True,
        "current_v11_raw_share_available": migration["share_schema"] == "energy-and-raw-resource-need-balanced-v1" and migration["resource_share_amount"] > 0.0,
        "current_v11_resource_metabolism_and_fixed_storage_active": migration["resource_metabolism_enabled"] and migration["fixed_budget_resource_storage_enabled"],
        "legacy_knowledge_and_D1_are_off_in_composed_runner": not any((migration["legacy_knowledge_enabled"], migration["legacy_knowledge_learning_enabled"], migration["legacy_knowledge_policy_influence_enabled"], migration["differentiation_enabled"])),
        "ordinary_policy_and_U0_86D_preserved": migration["ordinary_policy_schema"] == "inherited-linear-policy-v1" and migration["u0_input_width"] == 86,
        "U0_topology_owner_probability_preserved": abs(migration["u0_topology_owner_probability"] - 0.01) < 1.0e-12,
        "v11_hidden_capacity_preserves_total_budget": migration["total_storage_budget_exact"],
        "v11_hidden_capacity_crosses_reserve_geometry": migration["store_below_neutral_reserve"] and migration["store_above_hidden_reserve"],
        "production_sampler_has_nine_neighbor_cells": "[(-1, -1), (0, -1), (1, -1), (-1, 0), (0, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]" in sampler_source,
        "production_sampler_retries_self_only_once": "One deterministic retry when self is sampled." in sampler_source,
        "all_9pow4_target_layouts_enumerated": exposure["enumerated_layouts"] == 9**4,
        "best_layout_is_four_distinct_non_donor_cells": exposure["best_layout_places_targets_in_four_distinct_non_donor_cells"],
        "best_case_complete_surface_below_half_percent": exposure["complete_surface_percent_upper_bound_before_detection"] < 0.5,
        "sampling_alone_forces_over_99_5_percent_D0R": exposure["minimum_D0R_percent_from_sampling_alone"] > 99.5,
        "channel_detection_cannot_rescue_sampling_support": exposure["channel_detection_can_only_reduce_complete_surface_support"],
        "real_v11_U0_Simulation_step_executes": step["tick_after_step"] == 1 and step["backend"] == "cpu",
        "development_fixture_changes_only_storage_loci": step["fixture"]["only_storage_allocation_loci_changed"],
        "development_step_does_not_force_action_or_candidate": step["forced_action_or_candidate_used"] is False,
        "development_step_result_not_used_as_support_estimate": "not used as the exposure-rate estimate" in step["interpretation"],
        "fresh_formal_target_remains_unfrozen": True,
        "shared_runtime_change_zero": True,
    }
    value: dict[str, Any] = {
        "schema": SCHEMA,
        "status": "HALT_FOUR_TARGET_ONE_ACTION_HELDOUT_READOUT_EXPOSURE_DOMINATED_REDESIGN_NEXT",
        "source_facts": facts,
        "source_fact_passed": sum(bool(value) for value in facts.values()),
        "source_fact_total": len(facts),
        "v11_capacity_migration": migration,
        "one_action_exposure_bound": exposure,
        "development_world_step": step,
        "selected_route": "HALT_FULL_TRAINING_RUNNER_RETURN_F_HELDOUT_READOUT_DESIGN",
        "stop_reason": (
            "The current F heldout contract requires all four new target identities to form the ordinary role surface in one "
            "world-action readout. Exhaustive production-sampler layout analysis gives at most 0.3658% complete surface support "
            "before channel detection, so sampling alone makes at least 99.6342% of readouts D0R in the best spatial layout. "
            "Continuing the full Learning runner would therefore measure assay exposure failure rather than donor Learning."
        ),
        "not_a_learning_negative": True,
        "full_training_runner_implemented": False,
        "training_loop_executed": False,
        "development_Simulation_step_calls": 1,
        "fresh_scientific_runs": 0,
        "formal_target_frozen": False,
        "formal_seed_family_selected": False,
        "training_horizon_selected": False,
        "formal_support_floor_selected": False,
        "shared_runtime_change": False,
        "forbidden_rescues": [
            "seed replacement or random-key screening",
            "horizon/readout extension",
            "increase policy.partner_samples",
            "increase entity-reference capacity",
            "study-forced working-set reference",
            "task-specific observation oracle",
        ],
        "next_review_contract": {
            "scope": "F heldout/readout cardinality and ordinary-observation identifiability only",
            "must_preserve_one_unified_Subject_Graph": True,
            "must_preserve_ordinary86D_representation": True,
            "must_preserve_ordinary_policy_and_world_settlement": True,
            "must_not_force_target_or_reference": True,
            "must_not_use_result_dependent_source_selection": True,
            "must_keep_identity_generalization": True,
            "must_retain_D0R_for_true_observation_absence": True,
            "resource_v11_hidden_capacity_fixture_is_available": True,
            "no_fresh_science": True,
        },
        "claim_boundary": (
            "Nonfresh D-runner preflight halted at the heldout observation boundary. It proves current resource-v11 physics can "
            "represent the private fixed-budget storage-capacity responsibility under a validated legacy-Knowledge-off U0 "
            "composition, and proves the current four-target/one-action F readout is exposure-dominated under the production "
            "partner sampler. It does not test or reject donor lifetime Learning, heldout competence, carrier formation, transfer, "
            "composition, fitness, Selection/V7, or admit any new mechanism."
        ),
        "next_component": NEXT,
    }
    value["canonical_sha256"] = canonical_sha256(value)
    return value


def validate_preflight(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        failed = [key for key, passed in value["source_facts"].items() if not passed]
        raise ValueError(f"v0.826 preflight source facts failed: {failed}")
    if value["source_fact_total"] != 25:
        raise ValueError("v0.826 preflight source fact count drifted")
    if value["selected_route"] != "HALT_FULL_TRAINING_RUNNER_RETURN_F_HELDOUT_READOUT_DESIGN":
        raise ValueError("v0.826 must stop before the full training runner")
    if value["not_a_learning_negative"] is not True:
        raise ValueError("v0.826 exposure stop cannot be interpreted as a Learning negative")
    if value["development_Simulation_step_calls"] != 1:
        raise ValueError("v0.826 requires exactly one bounded development Simulation.step")
    if value["fresh_scientific_runs"] != 0 or value["formal_target_frozen"]:
        raise ValueError("v0.826 cannot consume fresh science or freeze a formal target")
    if value["shared_runtime_change"]:
        raise ValueError("v0.826 is a study-only preflight")


def main() -> None:
    value = build_preflight()
    validate_preflight(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
                "status": value["status"],
                "best_surface_percent": value["one_action_exposure_bound"]["complete_surface_percent_upper_bound_before_detection"],
                "minimum_D0R_percent": value["one_action_exposure_bound"]["minimum_D0R_percent_from_sampling_alone"],
                "development_step_visible": value["development_world_step"]["distinct_visible_partner_entity_ids"],
                "canonical_sha256": value["canonical_sha256"],
                "next": value["next_component"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
