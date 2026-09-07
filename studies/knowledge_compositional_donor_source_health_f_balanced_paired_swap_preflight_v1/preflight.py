from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np

from se.differentiation.physiology import PHYSIOLOGY_GENE_COUNT, physiology_phenotype
from se.env.spatial import SpatialIndex
from se.execution import ActionResolutionSnapshot, DeterministicActionConflictResolver
from se.information import InformationSystem
from se.intents import ActionIntentBatch, empty_resolutions
from se.policy import Action, ParametricPolicy
from se.runtime.share_settlement import commit_shares, finalize_share_capacity
from se.runtime.subject_vm_activation import _stage_pre_mask_candidate_residuals
from se.subject_vm import SubjectVMRuntime
from se.subject_vm.action_candidate import (
    SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
    SubjectVMActionCandidateBatch,
    evaluate_action_candidates,
)
from studies.knowledge_compositional_donor_source_health_f_heldout_cardinality_review_v1.review import (
    build_review as build_v0827,
)
from studies.knowledge_compositional_donor_source_health_world_training_runner_preflight_v1.preflight import (
    compose_v11_u0_config,
)

HERE = Path(__file__).resolve().parent
OUT = HERE / "preflight.json"
SCHEMA = "se-knowledge-compositional-donor-source-health-f-balanced-paired-swap-preflight-v1"
NEXT = "REVIEW_UNIFIED_SUBJECT_GRAPH_COMPOSITIONAL_KNOWLEDGE_DONOR_SOURCE_HEALTH_F_BALANCED_PAIRED_SWAP_RESULT_SOURCE_FIRST"
DEV_SEED_START = 828000
DEV_CONTEXTS = 2048
STORE = 0.29
REQUEST = 0.10
FIXED_X = 2
Y_CUE = 0.8
Z_CUES = (0.2, 0.4, 0.6)
ENTITY_IDS = np.asarray([828100, 828101, 828102, 828103, 828104], dtype=np.uint64)
SUBJECT_IDS = np.asarray([828200, 828201, 828202, 828203, 828204], dtype=np.uint64)
PARTITION_A = {828101, 828102}
PARTITION_B = {828103, 828104}


def _json_default(value: Any):
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(f"unsupported JSON value: {type(value)!r}")


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=_json_default).encode()
    ).hexdigest()


def _spatial_fixture(cfg):
    spatial = SpatialIndex(
        cfg.world.grid_x,
        cfg.world.grid_y,
        cfg.world.width,
        cfg.world.height,
        periodic=cfg.world.periodic,
        backend="cpu",
    )
    cell_width = float(cfg.world.width) / int(cfg.world.grid_x)
    cell_height = float(cfg.world.height) / int(cfg.world.grid_y)
    # Donor at center; four targets occupy four distinct non-donor neighbor cells,
    # the v0.827 best-support geometry. Position is held fixed across all arms.
    cells = ((10, 10), (9, 9), (10, 9), (11, 9), (9, 10))
    x = np.asarray([(cx + 0.5) * cell_width for cx, _ in cells], dtype=np.float32)
    y = np.asarray([(cy + 0.5) * cell_height for _, cy in cells], dtype=np.float32)
    spatial.build(x, y, np.ones(5, dtype=bool))
    return spatial, np.asarray(spatial.entity_cells[[0]], dtype=np.int32)


def _energy_for_orientation(cfg, z: float, orientation: int) -> np.ndarray:
    max_energy = float(cfg.entities.max_energy)
    energy = np.full(5, 0.5 * max_energy, dtype=np.float32)
    if orientation == 0:
        energy[1:3] = np.float32(Y_CUE * max_energy)
        energy[3:5] = np.float32(z * max_energy)
    else:
        energy[1:3] = np.float32(z * max_energy)
        energy[3:5] = np.float32(Y_CUE * max_energy)
    return energy


def _has_common_mask(partner_ids: np.ndarray) -> bool:
    visible = {int(v) for v in np.asarray(partner_ids, dtype=np.uint64).tolist() if int(v) != 0}
    return bool(visible & PARTITION_A) and bool(visible & PARTITION_B)


def _analytic_common_mask_probability(channel_loss: float, sensor_quality: float) -> float:
    # In the selected best layout each target occupies one distinct neighbor cell,
    # so one draw reaches partition A with probability 2/9 and B with 2/9.
    detection = min(max((1.0 - float(channel_loss)) * float(sensor_quality), 0.0), 1.0)
    per_partition = (2.0 / 9.0) * detection
    both_partitions = 1.0 - 2.0 * (1.0 - per_partition) ** 4 + (1.0 - 2.0 * per_partition) ** 4
    return float(both_partitions)


def actual_common_mask_audit() -> dict[str, Any]:
    cfg = compose_v11_u0_config()
    spatial, donor_cells = _spatial_fixture(cfg)
    active = np.asarray([0], dtype=np.int32)
    group_id = np.zeros(5, dtype=np.int32)
    sensor_quality = np.ones(5, dtype=np.float32)
    info = InformationSystem(cfg)
    support = 0
    orientation_identity_mask_equal = True
    contrast_identity_mask_equal = True
    reference_surfaces: list[tuple[tuple[int, ...], tuple[bool, ...]]] = []
    first_contrast_surfaces: list[tuple[tuple[int, ...], tuple[bool, ...]]] | None = None
    cue_delta_only_when_visible = True
    for offset in range(DEV_CONTEXTS):
        run_seed = DEV_SEED_START + (offset // 16)
        tick = offset % 16
        partners = np.asarray(
            spatial.sample_partners(active, ENTITY_IDS, run_seed, tick, 4), dtype=np.int32
        )
        context_surfaces: list[tuple[tuple[int, ...], tuple[bool, ...]]] = []
        for z in Z_CUES:
            arm_obs = []
            for orientation in (0, 1):
                observation = info.observe(
                    active=active,
                    stable_ids=ENTITY_IDS,
                    cell_ids=donor_cells,
                    partners=partners,
                    energy=_energy_for_orientation(cfg, z, orientation),
                    group_id=group_id,
                    sensor_quality=sensor_quality,
                    run_seed=run_seed,
                    tick=tick,
                )
                ids = tuple(int(v) for v in observation.partner_entity_id[0].tolist())
                mask = tuple(bool(v) for v in observation.partner_mask[0].tolist())
                energies = np.asarray(observation.partner_energy[0], dtype=np.float64)
                arm_obs.append((ids, mask, energies))
            orientation_identity_mask_equal &= arm_obs[0][0] == arm_obs[1][0] and arm_obs[0][1] == arm_obs[1][1]
            # Same keyed receiver noise means a target whose physical cue changes changes
            # only its energy fact; missing entries stay exact zero in both orientations.
            same_ids = np.asarray(arm_obs[0][0], dtype=np.uint64)
            same_mask = np.asarray(arm_obs[0][1], dtype=bool)
            for draw in range(4):
                if not same_mask[draw] or int(same_ids[draw]) == 0:
                    cue_delta_only_when_visible &= arm_obs[0][2][draw] == 0.0 and arm_obs[1][2][draw] == 0.0
            context_surfaces.append((arm_obs[0][0], arm_obs[0][1]))
        if first_contrast_surfaces is None:
            first_contrast_surfaces = context_surfaces.copy()
        # z value is not part of partner sampling/detection; all three contrasts
        # must therefore expose exactly the same identity/mask surface at this key.
        contrast_identity_mask_equal &= len(set(context_surfaces)) == 1
        surface = context_surfaces[0]
        reference_surfaces.append(surface)
        if _has_common_mask(np.asarray(surface[0], dtype=np.uint64)):
            support += 1
    empirical = support / DEV_CONTEXTS
    analytic = _analytic_common_mask_probability(cfg.information.channel_loss, 1.0)
    quality_grid = (0.1, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0)
    curve = {
        f"{quality:.2f}": _analytic_common_mask_probability(cfg.information.channel_loss, quality)
        for quality in quality_grid
    }
    return {
        "development_context_schema": "128 sequential run seeds x 16 ticks each",
        "development_seed_start": DEV_SEED_START,
        "development_run_seed_count": DEV_CONTEXTS // 16,
        "development_ticks_per_seed": 16,
        "development_contexts": DEV_CONTEXTS,
        "reference_sensor_quality": 1.0,
        "channel_loss": float(cfg.information.channel_loss),
        "support_contexts": support,
        "empirical_detection_adjusted_common_mask_fraction": empirical,
        "empirical_detection_adjusted_common_mask_percent": 100.0 * empirical,
        "analytic_reference_fraction": analytic,
        "analytic_reference_percent": 100.0 * analytic,
        "empirical_vs_analytic_absolute_error": abs(empirical - analytic),
        "orientation_identity_mask_exact_all_contexts": orientation_identity_mask_equal,
        "three_contrasts_identity_mask_exact_all_contexts": contrast_identity_mask_equal,
        "missing_cue_entries_zero_in_both_orientations": cue_delta_only_when_visible,
        "quality_curve_fraction": curve,
        "quality_curve_is_monotone": all(a <= b for a, b in zip(list(curve.values()), list(curve.values())[1:])),
        "quality_curve_is_observer_only_not_formal_gate": True,
        "formal_source_must_use_its_actual_sensor_quality_and_D0R": True,
    }


def _v11_capacity_genotypes(cfg, hidden_target_row: int) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    width = ParametricPolicy.genome_size_for_config(cfg)
    start = ParametricPolicy.physiology_gene_start(cfg)
    storage_start = start + PHYSIOLOGY_GENE_COUNT
    neutral = np.zeros((5, width), dtype=np.float32)
    hidden = neutral.copy()
    hidden[hidden_target_row, storage_start : storage_start + 4] = np.float32(1.0)
    hidden[hidden_target_row, storage_start + FIXED_X] = np.float32(-1.0)
    neutral_capacity = np.asarray(
        physiology_phenotype(neutral, cfg, gene_start=start).resource_store_capacity,
        dtype=np.float64,
    )
    hidden_capacity = np.asarray(
        physiology_phenotype(hidden, cfg, gene_start=start).resource_store_capacity,
        dtype=np.float64,
    )
    return neutral, hidden, neutral_capacity, hidden_capacity


def _candidate(target_row: int) -> SubjectVMActionCandidateBatch:
    return SubjectVMActionCandidateBatch(
        schema=SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
        rows=np.asarray([0], dtype=np.int32),
        action_ids=np.asarray([int(Action.SHARE)], dtype=np.int16),
        entity_reference_slots=np.asarray([target_row], dtype=np.int16),
        entity_reference_entity_ids=np.asarray([ENTITY_IDS[target_row]], dtype=np.uint64),
        argument_coordinates=np.asarray([[1 + FIXED_X]], dtype=np.int16),
        argument_values=np.asarray([[REQUEST]], dtype=np.float32),
        cognition_ordinals=np.asarray([1], dtype=np.int32),
    ).normalized()


class _ResidualRuntime:
    def __init__(self, cfg, candidate) -> None:
        self.cfg = cfg.subject_vm
        self.last_emitted_action_candidates = candidate
        self.last_emitted_cognition_operation = None
        self.entity_relation_working_set_enabled = False

    def evaluate_action_candidates(self, candidates, *, supply, demand):
        return evaluate_action_candidates(candidates, supply=supply, demand=demand)

    def record_candidate_results(self, **_kwargs) -> None:
        return None

    def stage_candidate_residuals_for_rows(self, *_args) -> None:
        return None


def _residual_for_genotype(cfg, genotype: np.ndarray, target_row: int) -> tuple[bool, float]:
    stores = np.full((5, 4), STORE, dtype=np.float32)
    stores[0] = np.float32(0.0)
    energy = _energy_for_orientation(cfg, Z_CUES[0], 0)
    candidate = _candidate(target_row)
    runtime = _ResidualRuntime(cfg, candidate)
    simulation = SimpleNamespace(
        subject_vm=runtime,
        entities=SimpleNamespace(
            entity_id=ENTITY_IDS.copy(),
            primary_subject_id=SUBJECT_IDS.copy(),
            alive=np.ones(5, dtype=bool),
            energy=energy.copy(),
            resource_store=stores.copy(),
            genotype=genotype.copy(),
        ),
        cfg=cfg,
        tick=1,
    )
    evaluated = _stage_pre_mask_candidate_residuals(
        simulation,
        active_rows=np.arange(5, dtype=np.int32),
        energy=energy,
        candidates=candidate,
        operation=None,
    )
    if evaluated is None:
        raise RuntimeError("v0.828 capacity twin produced no pre-mask residual")
    return bool(evaluated.feasible[0]), float(evaluated.residuals[0])


def _intent(target_row: int) -> ActionIntentBatch:
    return ActionIntentBatch(
        intent_id=np.asarray([1], dtype=np.uint64),
        carrier_index=np.asarray([0], dtype=np.int32),
        carrier_id=np.asarray([ENTITY_IDS[0]], dtype=np.uint64),
        action=np.asarray([int(Action.SHARE)], dtype=np.int16),
        target_index=np.asarray([target_row], dtype=np.int32),
        direction_x=np.zeros(1, dtype=np.float32),
        direction_y=np.zeros(1, dtype=np.float32),
        sampled_probability=np.ones(1, dtype=np.float32),
        submit_tick=1,
        argument_coordinates=np.asarray([[1 + FIXED_X]], dtype=np.int16),
        argument_values=np.asarray([[REQUEST]], dtype=np.float32),
    )


def _settled_progress(cfg, genotype: np.ndarray, capacities: np.ndarray, target_row: int) -> float:
    stores = np.full((5, 4), STORE, dtype=np.float32)
    stores[0] = np.float32(0.0)
    energy = _energy_for_orientation(cfg, Z_CUES[0], 0)
    entities = SimpleNamespace(
        alive=np.ones(5, dtype=bool),
        energy=energy.copy(),
        shared_energy_received_total=np.zeros(5, dtype=np.float32),
        resource_store=stores.copy(),
        genotype=genotype.copy(),
    )
    snapshot = ActionResolutionSnapshot(
        active=np.arange(5, dtype=np.int32),
        cells=np.zeros(5, dtype=np.int32),
        entity_id=ENTITY_IDS.copy(),
        alive=np.ones(5, dtype=bool),
        energy=energy.copy(),
        fertility=np.ones(5, dtype=np.float32),
        primary_subject_id=SUBJECT_IDS.copy(),
        free_slot_count=0,
        resource_store=stores.copy(),
        resource_store_capacity=np.asarray(capacities, dtype=np.float32),
    )
    intents = _intent(target_row)
    resolutions = empty_resolutions(intents)
    share = DeterministicActionConflictResolver(cfg)._resolve_shares(snapshot, intents, resolutions)
    final = finalize_share_capacity(
        cfg=cfg,
        entities=entities,
        physiology_gene_start=ParametricPolicy.physiology_gene_start(cfg),
        neutralize_store_allocation=False,
        tick=1,
        share=share,
        resolutions=resolutions,
    )
    _, raw = commit_shares(entities=entities, social=None, social_connections_enabled=False, share=final)
    return float(np.asarray(raw, dtype=np.float64).sum())


def hidden_capacity_nonleakage_audit() -> dict[str, Any]:
    cfg = compose_v11_u0_config()
    hidden_row = 1
    neutral, hidden, neutral_capacity, hidden_capacity = _v11_capacity_genotypes(cfg, hidden_row)
    residual_neutral = _residual_for_genotype(cfg, neutral, hidden_row)
    residual_hidden = _residual_for_genotype(cfg, hidden, hidden_row)

    # Same ordinary observed surface into two independent working-set owners.
    ids = np.asarray([[ENTITY_IDS[1], ENTITY_IDS[2], ENTITY_IDS[3], ENTITY_IDS[4]]], dtype=np.uint64)
    ratios = np.asarray([[0.8, 0.8, 0.2, 0.2]], dtype=np.float32)
    mask = np.ones((1, 4), dtype=bool)
    views = []
    for _ in range(2):
        runtime = SubjectVMRuntime.initialize(
            cfg.subject_vm,
            entity_capacity=5,
            active_rows=np.asarray([0], dtype=np.int32),
            entity_ids=ENTITY_IDS,
            subject_ids=SUBJECT_IDS,
        )
        view = runtime.refresh_entity_relation_working_set(
            rows=np.asarray([0], dtype=np.int32),
            owner_entity_ids=np.asarray([ENTITY_IDS[0]], dtype=np.uint64),
            owner_subject_ids=np.asarray([SUBJECT_IDS[0]], dtype=np.uint64),
            owner_energy_ratio=np.asarray([0.9], dtype=np.float32),
            observed_entity_ids=ids,
            observed_energy_ratio=ratios,
            observed_mask=mask,
            alive=np.ones(5, dtype=bool),
            world_entity_ids=ENTITY_IDS,
            world_subject_ids=SUBJECT_IDS,
            tick=1,
        )
        views.append(view)
    working_set_exact = all(
        np.array_equal(getattr(views[0], name), getattr(views[1], name))
        for name in vars(views[0])
        if isinstance(getattr(views[0], name), np.ndarray)
    )
    neutral_progress = _settled_progress(cfg, neutral, neutral_capacity, hidden_row)
    hidden_progress = _settled_progress(cfg, hidden, hidden_capacity, hidden_row)
    return {
        "hidden_target_row": hidden_row,
        "hidden_raw_coordinate": FIXED_X,
        "common_store": STORE,
        "request": REQUEST,
        "neutral_target_capacity": neutral_capacity[hidden_row].tolist(),
        "hidden_target_capacity": hidden_capacity[hidden_row].tolist(),
        "total_capacity_budget_exact": abs(float(neutral_capacity[hidden_row].sum() - hidden_capacity[hidden_row].sum())) < 1e-12,
        "pre_mask_residual_neutral": [bool(residual_neutral[0]), float(residual_neutral[1])],
        "pre_mask_residual_hidden": [bool(residual_hidden[0]), float(residual_hidden[1])],
        "pre_mask_residual_exact_alias": residual_neutral == residual_hidden,
        "working_set_capacity_only_twin_exact": working_set_exact,
        "neutral_world_progress": neutral_progress,
        "hidden_world_progress": hidden_progress,
        "private_capacity_changes_settlement_only": neutral_progress == 0.0 and hidden_progress > 0.0,
    }


def build_preflight() -> dict[str, Any]:
    review = build_v0827()
    support = actual_common_mask_audit()
    nonleak = hidden_capacity_nonleakage_audit()
    selected = review["selected_contract"]
    facts = {
        "v0827_selected_balanced_2x2_paired_swap": review["selected_route"] == "FOUR_TARGET_BALANCED_2X2_CUE_CLASS_PAIRED_SWAP",
        "four_new_identities_preserved": selected["heldout_identity_count"] == 4 and selected["all_heldout_entity_and_subject_ids_new_vs_training"],
        "all_three_nonY_contrasts_preserved": selected["pair_families_per_hidden_Y"] == 3 and selected["all_three_nonY_pair_families_required_for_F_competence"],
        "both_swap_orientations_preserved": selected["arms_per_pair_family"] == 2,
        "one_world_action_per_arm_preserved": selected["max_world_actions_per_arm"] == 1,
        "ordinary_observation_only_preserved": selected["ordinary_partner_observation_only"],
        "actual_support_grid_is_nonfresh_development": support["development_contexts"] == DEV_CONTEXTS,
        "orientation_identity_mask_exact": support["orientation_identity_mask_exact_all_contexts"],
        "three_contrasts_identity_mask_exact": support["three_contrasts_identity_mask_exact_all_contexts"],
        "reference_quality_actual_common_mask_support_over_20_percent": support["empirical_detection_adjusted_common_mask_percent"] > 20.0,
        "reference_quality_actual_common_mask_support_under_sampling_only_upper_bound": support["empirical_detection_adjusted_common_mask_percent"] < review["support_comparison"]["four_target_balanced_2x2"]["best_percent_before_detection"],
        "production_rng_matches_analytic_reference_within_4_points": support["empirical_vs_analytic_absolute_error"] < 0.04,
        "quality_curve_monotone": support["quality_curve_is_monotone"],
        "quality_curve_not_formal_selector": support["quality_curve_is_observer_only_not_formal_gate"] and support["formal_source_must_use_its_actual_sensor_quality_and_D0R"],
        "capacity_twin_total_budget_exact": nonleak["total_capacity_budget_exact"],
        "capacity_twin_pre_mask_residual_exact": nonleak["pre_mask_residual_exact_alias"],
        "capacity_twin_working_set_exact": nonleak["working_set_capacity_only_twin_exact"],
        "private_capacity_changes_only_world_settlement": nonleak["private_capacity_changes_settlement_only"],
        "fresh_formal_target_unfrozen": True,
        "shared_runtime_change_zero": True,
    }
    value: dict[str, Any] = {
        "schema": SCHEMA,
        "status": "F_BALANCED_2X2_PAIRED_SWAP_READOUT_MECHANICALLY_QUALIFIED_REVIEW_NEXT",
        "source_facts": facts,
        "source_fact_passed": sum(bool(v) for v in facts.values()),
        "source_fact_total": len(facts),
        "actual_common_mask_audit": support,
        "hidden_capacity_nonleakage_audit": nonleak,
        "selected_route": "ACCEPT_BALANCED_2X2_PAIRED_SWAP_READOUT_MECHANICS_REVIEW_FORMAL_D_READINESS_NEXT",
        "development_only": True,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "formal_target_frozen": False,
        "training_horizon_selected": False,
        "formal_support_floor_selected": False,
        "shared_runtime_change": False,
        "claim_boundary": (
            "Nonfresh mechanical paired-swap readout evidence only. It establishes that ordinary production partner sampling plus "
            "detection yields nontrivial common A/B mask support at a neutral reference sensor quality, that the same identity/mask "
            "surface is exact across all cue/capacity swap orientations and non-Y contrasts, and that private target storage capacity "
            "remains aliased through working-set and pre-mask candidate residuals while changing only world settlement. It does not "
            "freeze a formal support floor, qualify donor Learning/competence/carrier formation, transfer, G composition, fitness, "
            "Selection/V7, or admit a new mechanism."
        ),
        "next_component": NEXT,
    }
    value = json.loads(json.dumps(value, ensure_ascii=False, default=_json_default))
    value["canonical_sha256"] = canonical_sha256(value)
    return value


def validate_preflight(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        failed = [k for k, v in value["source_facts"].items() if not v]
        raise ValueError(f"v0.828 preflight source facts failed: {failed}")
    if value["source_fact_total"] != 20:
        raise ValueError("v0.828 preflight source fact count drifted")
    if value["fresh_scientific_runs"] != 0 or value["formal_target_frozen"]:
        raise ValueError("v0.828 must remain nonfresh and pre-formal")
    if value["shared_runtime_change"]:
        raise ValueError("v0.828 is study-local only")


def main() -> None:
    value = build_preflight()
    validate_preflight(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "reference_common_mask_percent": value["actual_common_mask_audit"]["empirical_detection_adjusted_common_mask_percent"],
        "analytic_reference_percent": value["actual_common_mask_audit"]["analytic_reference_percent"],
        "capacity_residual_alias": value["hidden_capacity_nonleakage_audit"]["pre_mask_residual_exact_alias"],
        "neutral_progress": value["hidden_capacity_nonleakage_audit"]["neutral_world_progress"],
        "hidden_progress": value["hidden_capacity_nonleakage_audit"]["hidden_world_progress"],
        "canonical_sha256": value["canonical_sha256"],
        "next": value["next_component"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
