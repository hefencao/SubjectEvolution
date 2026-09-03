from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT / "src"))
sys.path.insert(0, str(STUDY))

import prototype as P
from se.cfg import load_config
from se.policy import ParametricPolicy
from se.random_api import RandomContext, Stream, normal
from se.runtime.state import EntityState, _wrap_periodic_float32
from se.evolution.lifecycle import BirthRequestPlan, plan_birth_allocations

SCHEMA = "subjectevolution-inherited-energy-costed-natal-dispersal-mechanical-preflight-v1"
CLASSIFICATION = "INHERITED_ENERGY_COSTED_ISOTROPIC_NATAL_DISPERSAL_MECHANICALLY_CLEAN_ENGINEERING_IMPLEMENTATION_NEXT"
NEXT = "ENGINEER_DEFAULT_OFF_INHERITED_ENERGY_COSTED_NATAL_DISPERSAL_OWNER"
UPSTREAM = PROJECT / "studies/heredity_role_neutral_structural_mixing_owner_admission_v1/review.json"
UPSTREAM_CANONICAL = "a48e89684470a4513100bd6449c9fa388e6c87767c2f5320ad83c4a5d6a61598"
UPSTREAM_FILE_SHA = "d2d70784ca4cd5baa46aaaa27a0cadc47c04e6a1c06766e1e7b599d3ea9fb2b9"
SOURCE_PATHS = (
    "src/se/runtime/state.py",
    "src/se/random_api.py",
    "src/se/evolution/recombination.py",
    "src/se/policy.py",
    "src/se/runtime/checkpointing.py",
    "src/se/cfg.py",
    "configs/mvp_small.json",
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _verify_upstream() -> dict[str, Any]:
    if sha(UPSTREAM) != UPSTREAM_FILE_SHA:
        raise ValueError("v0.509 review file drift")
    payload = json.loads(UPSTREAM.read_text())
    unsigned = {k: v for k, v in payload.items() if k != "review_canonical_sha256"}
    if payload.get("review_canonical_sha256") != UPSTREAM_CANONICAL or canonical(unsigned) != UPSTREAM_CANONICAL:
        raise ValueError("v0.509 review canonical drift")
    return payload


def _source_contract() -> list[dict[str, str]]:
    texts = {path: (PROJECT / path).read_text() for path in SOURCE_PATHS if path.endswith(".py")}
    markers = {
        "src/se/runtime/state.py": (
            "ctx = RandomContext(self.cfg.run.seed, tick, phase=70, stream=Stream.REPRODUCTION)",
            "self.x[slots] = self.x[parents] + normal(ctx, ids, 0.0, 0.35, 0)",
            "self.y[slots] = self.y[parents] + normal(ctx, ids, 0.0, 0.35, 2)",
            "self.energy[slots] = child_endowment",
            "for trait in range(self.genotype_size):",
            "normal(init_ctx, ids, 0.0, 0.25, 10 + trait * 2)",
            "mut_ctx = RandomContext(self.cfg.run.seed, tick, phase=71, stream=Stream.MUTATION)",
            "self.genotype[slots, trait] = np.clip(",
        ),
        "src/se/random_api.py": (
            "REPRODUCTION = 50",
            "MUTATION = 51",
            "def uniform01",
            "def normal",
        ),
        "src/se/evolution/recombination.py": (
            "locus_count=int(parent_a.size)",
            "child = np.empty_like(parent_a)",
            "canonicalize_two_parentage",
        ),
        "src/se/policy.py": (
            "def genome_size_for_config",
            "def subject_object_movement_gene_start",
        ),
        "src/se/runtime/checkpointing.py": (
            '"entities": copy.deepcopy(self.entities)',
            'self.entities = copy.deepcopy(state["entities"])',
        ),
    }
    for path, needles in markers.items():
        missing = [needle for needle in needles if needle not in texts[path]]
        if missing:
            raise ValueError(f"source contract drift {path}: {missing}")
    return [{"path": path, "sha256": sha(PROJECT / path)} for path in SOURCE_PATHS]


def _current_direct_placement(
    *,
    seed: int,
    tick: int,
    ids: np.ndarray,
    px: np.ndarray,
    py: np.ndarray,
    width: float,
    height: float,
    periodic: bool,
) -> tuple[np.ndarray, np.ndarray]:
    ctx = RandomContext(seed, tick, phase=70, stream=Stream.REPRODUCTION)
    x = np.asarray(px, dtype=np.float32) + normal(ctx, ids, 0.0, 0.35, 0).astype(np.float32)
    y = np.asarray(py, dtype=np.float32) + normal(ctx, ids, 0.0, 0.35, 2).astype(np.float32)
    if periodic:
        return _wrap_periodic_float32(x, width), _wrap_periodic_float32(y, height)
    return (
        np.clip(x, 0.0, width).astype(np.float32),
        np.clip(y, 0.0, height).astype(np.float32),
    )


def _array_exact(left: np.ndarray, right: np.ndarray) -> bool:
    return bool(np.array_equal(np.asarray(left), np.asarray(right)))


def _disabled_exactness(cfg: Any) -> dict[str, Any]:
    disabled = P.NatalDispersalPrototypeConfig()
    base_size = ParametricPolicy.genome_size_for_config(cfg)
    ids = np.asarray([101, 202, 303, 404, 505, 606], dtype=np.uint64)
    px = np.asarray([0.01, 1.25, 63.5, 128.0, 255.75, 250.0], dtype=np.float32)
    py = np.asarray([255.99, 2.5, 64.0, 127.0, 0.03, 251.0], dtype=np.float32)
    direct_periodic = _current_direct_placement(
        seed=9173, tick=37, ids=ids, px=px, py=py,
        width=cfg.world.width, height=cfg.world.height, periodic=True,
    )
    proto_periodic = P.baseline_birth_positions(
        run_seed=9173, tick=37, child_entity_ids=ids, parent_x=px, parent_y=py,
        world_width=cfg.world.width, world_height=cfg.world.height, periodic=True,
    )
    direct_clipped = _current_direct_placement(
        seed=9173, tick=37, ids=ids, px=px, py=py,
        width=cfg.world.width, height=cfg.world.height, periodic=False,
    )
    proto_clipped = P.baseline_birth_positions(
        run_seed=9173, tick=37, child_entity_ids=ids, parent_x=px, parent_y=py,
        world_width=cfg.world.width, world_height=cfg.world.height, periodic=False,
    )
    # Fail if the disabled planner ever touches the enabled direction RNG seam.
    original_uniform = P.uniform01
    def _forbidden(*args: Any, **kwargs: Any) -> np.ndarray:
        raise AssertionError("disabled planner touched natal dispersal RNG")
    P.uniform01 = _forbidden
    try:
        plan = P.plan_natal_dispersal(
            cfg=disabled,
            run_seed=9173,
            tick=37,
            child_entity_ids=ids,
            base_x=proto_periodic[0],
            base_y=proto_periodic[1],
            transmitted_allele=np.zeros(ids.size, dtype=np.float32),
            offspring_energy=np.ones(ids.size, dtype=np.float64),
            world_width=cfg.world.width,
            world_height=cfg.world.height,
            periodic=True,
        )
    finally:
        P.uniform01 = original_uniform
    # Stronger production-path check without constructing Simulation: run the
    # real EntityState.commit_births() once on a local mechanical fixture and
    # compare the committed newborn coordinates to the disabled prototype.
    entities = EntityState(cfg)
    parent_row = 0
    entities.primary_subject_id[parent_row] = np.uint64(1001)
    actual_parent_x = np.asarray([entities.x[parent_row]], dtype=np.float32)
    actual_parent_y = np.asarray([entities.y[parent_row]], dtype=np.float32)
    actual_child_id = np.asarray([entities.next_entity_id], dtype=np.uint64)
    expected_actual_x, expected_actual_y = P.baseline_birth_positions(
        run_seed=int(cfg.run.seed),
        tick=37,
        child_entity_ids=actual_child_id,
        parent_x=actual_parent_x,
        parent_y=actual_parent_y,
        world_width=cfg.world.width,
        world_height=cfg.world.height,
        periodic=bool(cfg.world.periodic),
    )
    requests = BirthRequestPlan(
        source_rows=np.asarray([0], dtype=np.int32),
        parent_indices=np.asarray([parent_row], dtype=np.int32),
        parent_entity_ids=np.asarray([entities.entity_id[parent_row]], dtype=np.uint64),
        parent_subject_ids=np.asarray([entities.primary_subject_id[parent_row]], dtype=np.uint64),
        tick=37,
        capacity_arbitration=str(cfg.entities.reproduction_capacity_arbitration),
        capacity_candidate_count=1,
        capacity_available_slots=len(entities.free_slots),
    )
    allocation = plan_birth_allocations(
        requests, entities.free_slots, int(entities.next_entity_id), entities.free_slot_version
    )
    _, newborns = entities.commit_births(allocation, mutation_std=0.0)
    if newborns.size != 1:
        raise AssertionError("mechanical EntityState fixture did not commit exactly one birth")
    newborn = int(newborns[0])
    actual_commit_x_exact = bool(entities.x[newborn] == expected_actual_x[0])
    actual_commit_y_exact = bool(entities.y[newborn] == expected_actual_y[0])

    return {
        "base_genome_size": int(base_size),
        "disabled_genome_size": int(P.genome_size_with_candidate(base_size, disabled)),
        "disabled_gene_index": P.dispersal_gene_index(base_size, disabled),
        "periodic_x_byte_exact": _array_exact(direct_periodic[0], proto_periodic[0]),
        "periodic_y_byte_exact": _array_exact(direct_periodic[1], proto_periodic[1]),
        "nonperiodic_x_byte_exact": _array_exact(direct_clipped[0], proto_clipped[0]),
        "nonperiodic_y_byte_exact": _array_exact(direct_clipped[1], proto_clipped[1]),
        "disabled_final_x_exact_base": _array_exact(plan.final_x, proto_periodic[0]),
        "disabled_final_y_exact_base": _array_exact(plan.final_y, proto_periodic[1]),
        "disabled_energy_exact": _array_exact(plan.energy_after, np.ones(ids.size, dtype=np.float64)),
        "disabled_enabled_rng_calls": 0,
        "entity_state_commit_birth_count": 1,
        "entity_state_commit_x_byte_exact": actual_commit_x_exact,
        "entity_state_commit_y_byte_exact": actual_commit_y_exact,
    }


def _offset_contract(cfg: Any) -> dict[str, Any]:
    base = int(ParametricPolicy.genome_size_for_config(cfg))
    enabled = P.NatalDispersalPrototypeConfig(
        schema=P.ENABLED_SCHEMA, enabled=True, max_distance=8.0, energy_per_distance=0.05
    )
    offsets = {
        "base_genome_size": base,
        "capacity_gene_start": int(ParametricPolicy.capacity_gene_start(cfg)),
        "functional_module_gene_start": int(ParametricPolicy.functional_module_gene_start(cfg)),
        "physiology_gene_start": int(ParametricPolicy.physiology_gene_start(cfg)),
        "subject_object_intent_gene_start": int(ParametricPolicy.subject_object_intent_gene_start(cfg)),
        "subject_object_movement_gene_start": int(ParametricPolicy.subject_object_movement_gene_start(cfg)),
    }
    return {
        **offsets,
        "candidate_gene_index": int(P.dispersal_gene_index(base, enabled)),
        "enabled_genome_size": int(P.genome_size_with_candidate(base, enabled)),
        "existing_offsets_unchanged": all(value <= base for key, value in offsets.items() if key != "base_genome_size"),
        "candidate_is_append_only_tail": P.dispersal_gene_index(base, enabled) == base,
    }


def _inheritance_contract(cfg: Any) -> dict[str, Any]:
    base = int(ParametricPolicy.genome_size_for_config(cfg))
    width = base + 1
    a = np.linspace(-0.75, 0.65, width, dtype=np.float32)
    b = np.linspace(0.70, -0.60, width, dtype=np.float32)
    a[-1] = np.float32(-0.60)
    b[-1] = np.float32(0.80)
    single = P.transmitted_child_genotype(
        parent_a=a,
        parent_a_entity_id=11,
        parent_a_subject_id=1011,
        child_entity_id=9001,
        run_seed=12345,
    )
    ab = P.transmitted_child_genotype(
        parent_a=a,
        parent_a_entity_id=11,
        parent_a_subject_id=1011,
        parent_b=b,
        parent_b_entity_id=22,
        parent_b_subject_id=2022,
        child_entity_id=9002,
        run_seed=12345,
    )
    ba = P.transmitted_child_genotype(
        parent_a=b,
        parent_a_entity_id=22,
        parent_a_subject_id=2022,
        parent_b=a,
        parent_b_entity_id=11,
        parent_b_subject_id=1011,
        child_entity_id=9002,
        run_seed=12345,
    )
    allowed = np.logical_or(ab == a, ab == b)
    return {
        "extended_width": int(width),
        "single_parent_full_vector_exact": _array_exact(single, a),
        "single_parent_tail_exact": bool(single[-1] == a[-1]),
        "two_parent_caller_order_full_vector_exact": _array_exact(ab, ba),
        "two_parent_each_locus_from_one_parent": bool(np.all(allowed)),
        "two_parent_tail_from_one_parent": bool(ab[-1] == a[-1] or ab[-1] == b[-1]),
        "parent_a_tail": float(a[-1]),
        "parent_b_tail": float(b[-1]),
        "child_tail": float(ab[-1]),
    }


def _plan_payload(plan: P.NatalDispersalPlan) -> dict[str, np.ndarray]:
    return {
        name: np.asarray(getattr(plan, name))
        for name in (
            "base_x", "base_y", "requested_distance", "affordable_distance",
            "final_x", "final_y", "realized_distance", "energy_debit",
            "energy_after", "direction_x", "direction_y",
        )
    }


def _enabled_mechanics(cfg: Any) -> dict[str, Any]:
    mech = P.NatalDispersalPrototypeConfig(
        schema=P.ENABLED_SCHEMA,
        enabled=True,
        max_distance=8.0,          # mechanical fixture only; not a science activation value
        energy_per_distance=0.05,  # mechanical fixture only; not a science activation value
    )
    ids = np.asarray([7001, 7002, 7003, 7004, 7005], dtype=np.uint64)
    base_x = np.asarray([64.0, 80.0, 100.0, 120.0, 140.0], dtype=np.float32)
    base_y = np.asarray([64.0, 82.0, 104.0, 126.0, 148.0], dtype=np.float32)
    allele = np.asarray([-1.0, -0.5, 0.0, 0.5, 1.0], dtype=np.float32)
    energy = np.full(ids.size, 10.0, dtype=np.float64)
    plan = P.plan_natal_dispersal(
        cfg=mech,
        run_seed=8080,
        tick=91,
        child_entity_ids=ids,
        base_x=base_x,
        base_y=base_y,
        transmitted_allele=allele,
        offspring_energy=energy,
        world_width=cfg.world.width,
        world_height=cfg.world.height,
        periodic=True,
    )
    perm = np.asarray([2, 4, 0, 3, 1], dtype=np.int64)
    inv = np.argsort(perm)
    perm_plan = P.plan_natal_dispersal(
        cfg=mech,
        run_seed=8080,
        tick=91,
        child_entity_ids=ids[perm],
        base_x=base_x[perm],
        base_y=base_y[perm],
        transmitted_allele=allele[perm],
        offspring_energy=energy[perm],
        world_width=cfg.world.width,
        world_height=cfg.world.height,
        periodic=True,
    )
    base_payload = _plan_payload(plan)
    perm_payload = _plan_payload(perm_plan)
    batch_exact = all(_array_exact(base_payload[name], perm_payload[name][inv]) for name in base_payload)

    expected_requested = P.allele_to_fraction(allele) * mech.max_distance
    expected_debit = plan.realized_distance * mech.energy_per_distance
    monotonic_debit = bool(np.all(np.diff(plan.energy_debit) >= -1e-7))

    # Energy-limited case: high allele cannot spend more energy than exists.
    low_energy = np.asarray([0.10], dtype=np.float64)
    limited = P.plan_natal_dispersal(
        cfg=mech,
        run_seed=99,
        tick=7,
        child_entity_ids=np.asarray([9901], dtype=np.uint64),
        base_x=np.asarray([128.0], dtype=np.float32),
        base_y=np.asarray([128.0], dtype=np.float32),
        transmitted_allele=np.asarray([1.0], dtype=np.float32),
        offspring_energy=low_energy,
        world_width=cfg.world.width,
        world_height=cfg.world.height,
        periodic=True,
    )

    # Explicit boundary semantics on the same child-local direction.
    boundary_ids = np.asarray([8801], dtype=np.uint64)
    boundary_allele = np.asarray([1.0], dtype=np.float32)
    boundary_energy = np.asarray([10.0], dtype=np.float64)
    periodic_boundary = P.plan_natal_dispersal(
        cfg=mech,
        run_seed=123,
        tick=55,
        child_entity_ids=boundary_ids,
        base_x=np.asarray([255.8], dtype=np.float32),
        base_y=np.asarray([255.7], dtype=np.float32),
        transmitted_allele=boundary_allele,
        offspring_energy=boundary_energy,
        world_width=cfg.world.width,
        world_height=cfg.world.height,
        periodic=True,
    )
    clipped_boundary = P.plan_natal_dispersal(
        cfg=mech,
        run_seed=123,
        tick=55,
        child_entity_ids=boundary_ids,
        base_x=np.asarray([255.8], dtype=np.float32),
        base_y=np.asarray([255.7], dtype=np.float32),
        transmitted_allele=boundary_allele,
        offspring_energy=boundary_energy,
        world_width=cfg.world.width,
        world_height=cfg.world.height,
        periodic=False,
    )

    # Isotropy sanity from the exact declared U->angle transform, not a scientific panel.
    many_ids = np.arange(100_000, 108_192, dtype=np.uint64)
    many = P.plan_natal_dispersal(
        cfg=mech,
        run_seed=77,
        tick=11,
        child_entity_ids=many_ids,
        base_x=np.full(many_ids.size, 128.0, dtype=np.float32),
        base_y=np.full(many_ids.size, 128.0, dtype=np.float32),
        transmitted_allele=np.zeros(many_ids.size, dtype=np.float32),
        offspring_energy=np.full(many_ids.size, 10.0, dtype=np.float64),
        world_width=cfg.world.width,
        world_height=cfg.world.height,
        periodic=True,
    )
    return {
        "mechanical_fixture_max_distance": mech.max_distance,
        "mechanical_fixture_energy_per_distance": mech.energy_per_distance,
        "requested_distance_exact_mapping": bool(np.allclose(plan.requested_distance, expected_requested, rtol=0.0, atol=0.0)),
        "requested_distance_values": plan.requested_distance.tolist(),
        "energy_debit_non_decreasing_with_fixture_allele": monotonic_debit,
        "positive_distance_has_positive_debit": bool(np.all(plan.energy_debit[plan.realized_distance > 1e-7] > 0.0)),
        "debit_matches_realized_distance_cost": bool(np.allclose(plan.energy_debit, expected_debit, rtol=1e-6, atol=1e-7)),
        "energy_after_matches_debit": bool(np.allclose(plan.energy_after, energy - plan.energy_debit, rtol=0.0, atol=1e-12)),
        "batch_reorder_exact": batch_exact,
        "energy_limited_requested_distance": float(limited.requested_distance[0]),
        "energy_limited_affordable_distance": float(limited.affordable_distance[0]),
        "energy_limited_realized_distance": float(limited.realized_distance[0]),
        "energy_limited_debit": float(limited.energy_debit[0]),
        "energy_limited_energy_after": float(limited.energy_after[0]),
        "energy_limited_never_overspends": bool(limited.energy_debit[0] <= low_energy[0] + 1e-12 and limited.energy_after[0] >= -1e-12),
        "periodic_boundary_in_range": bool(0.0 <= periodic_boundary.final_x[0] < cfg.world.width and 0.0 <= periodic_boundary.final_y[0] < cfg.world.height),
        "periodic_realized_equals_affordable": bool(np.isclose(periodic_boundary.realized_distance[0], periodic_boundary.affordable_distance[0], rtol=1e-6, atol=2e-5)),
        "nonperiodic_boundary_in_range": bool(0.0 <= clipped_boundary.final_x[0] <= cfg.world.width and 0.0 <= clipped_boundary.final_y[0] <= cfg.world.height),
        "nonperiodic_realized_not_above_affordable": bool(clipped_boundary.realized_distance[0] <= clipped_boundary.affordable_distance[0] + 2e-5),
        "direction_mean_x_8192": float(np.mean(many.direction_x)),
        "direction_mean_y_8192": float(np.mean(many.direction_y)),
        "isotropy_sanity_abs_mean_below_0_03": bool(abs(np.mean(many.direction_x)) < 0.03 and abs(np.mean(many.direction_y)) < 0.03),
        "direction_namespace": {
            "stream": "REPRODUCTION",
            "stream_id": int(Stream.REPRODUCTION),
            "phase": int(P.NATAL_DISPERSAL_PHASE),
            "key_owner": "run_seed + tick + child_entity_id + fixed draw index",
        },
    }


def build() -> dict[str, Any]:
    upstream = _verify_upstream()
    sources = _source_contract()
    cfg = load_config(PROJECT / "configs/mvp_small.json")
    disabled = _disabled_exactness(cfg)
    offsets = _offset_contract(cfg)
    inheritance = _inheritance_contract(cfg)
    enabled = _enabled_mechanics(cfg)

    mechanical_pass = bool(
        all(disabled[key] for key in (
            "periodic_x_byte_exact", "periodic_y_byte_exact",
            "nonperiodic_x_byte_exact", "nonperiodic_y_byte_exact",
            "disabled_final_x_exact_base", "disabled_final_y_exact_base",
            "disabled_energy_exact",
            "entity_state_commit_x_byte_exact", "entity_state_commit_y_byte_exact",
        ))
        and disabled["disabled_genome_size"] == disabled["base_genome_size"]
        and disabled["disabled_gene_index"] is None
        and disabled["disabled_enabled_rng_calls"] == 0
        and offsets["candidate_is_append_only_tail"]
        and offsets["enabled_genome_size"] == offsets["base_genome_size"] + 1
        and all(inheritance[key] for key in (
            "single_parent_full_vector_exact", "single_parent_tail_exact",
            "two_parent_caller_order_full_vector_exact",
            "two_parent_each_locus_from_one_parent", "two_parent_tail_from_one_parent",
        ))
        and all(enabled[key] for key in (
            "requested_distance_exact_mapping",
            "energy_debit_non_decreasing_with_fixture_allele",
            "positive_distance_has_positive_debit",
            "debit_matches_realized_distance_cost",
            "energy_after_matches_debit",
            "batch_reorder_exact",
            "energy_limited_never_overspends",
            "periodic_boundary_in_range",
            "periodic_realized_equals_affordable",
            "nonperiodic_boundary_in_range",
            "nonperiodic_realized_not_above_affordable",
            "isotropy_sanity_abs_mean_below_0_03",
        ))
    )
    if not mechanical_pass:
        raise RuntimeError("natal dispersal mechanical preflight did not pass")

    unsigned = {
        "schema": SCHEMA,
        "classification": CLASSIFICATION,
        "execution_boundary": {
            "fresh_scientific_simulation_runs": 0,
            "fresh_scientific_simulation_step_calls": 0,
            "formal_source_reruns": 0,
            "shared_runtime_changes": 0,
            "shared_config_changes": 0,
            "study_local_pure_mechanics_only": True,
            "selection_qualification": False,
            "V7_authorized": False,
        },
        "upstream_review": {
            "canonical_sha256": UPSTREAM_CANONICAL,
            "file_sha256": UPSTREAM_FILE_SHA,
            "classification": upstream["classification"],
        },
        "source_contract": sources,
        "disabled_exactness": disabled,
        "append_only_offset_contract": offsets,
        "inheritance_contract": inheritance,
        "enabled_mechanical_contract": enabled,
        "generic_locus_lifecycle_contract": {
            "founder_initialization_owner": "existing EntityState generic genotype trait loop; enabled tail receives the ordinary trait-indexed founder normal draw",
            "birth_mutation_owner": "existing generic policy mutation probability/std path for scalar loci not owned by capacity/functional/physiology blocks",
            "dedicated_founder_bootstrap_required": False,
            "dedicated_mutation_rate_required": False,
            "new_mutable_rng_state_required": False,
            "reason": "The candidate is a generic scalar life-history locus, not a separate genome system. Reusing the ordinary tail-indexed initialization and mutation owner avoids a dispersal-specific genetic tuning channel.",
        },
        "birth_timing_contract": {
            "production_order_observed": [
                "compose inherited/recombined genotype",
                "commit identity and base parent-local placement",
                "compute offspring endowment",
                "apply post-composition birth mutation",
                "future lifecycle activation",
            ],
            "candidate_expression_owner": "transmitted/recombined appended allele before same-birth mutation",
            "same_birth_mutation_controls_current_natal_placement": False,
            "same_birth_mutation_controls_future_inheritance": True,
            "reason": "Preserves the existing birth transaction and RNG ordering. Natal placement is a birth-stage phenotype of the transmitted genotype; post-composition mutation is stored for subsequent phenotype/inheritance, rather than retroactively changing an already committed birth position.",
            "runtime_reorder_required": False,
        },
        "boundary_and_cost_contract": {
            "base_compatibility_jitter_preserved": "parent + Normal(0,0.35) per axis under existing phase70/REPRODUCTION bytes",
            "enabled_displacement": "additional isotropic radial displacement from base placement",
            "requested_distance": "monotone bounded map of transmitted allele; exact science max_distance remains unfrozen",
            "affordability": "distance is capped by offspring_endowment / energy_per_distance before boundary settlement",
            "periodic": "canonical half-open wrap; configured max distance must be <= half minimum world extent; physical realized distance uses shortest periodic delta",
            "nonperiodic": "clip to world bounds; realized physical distance may be below affordable request",
            "energy_debit": "energy_per_distance * realized physical distance, capped at available offspring endowment only for float-rounding safety",
            "energy_owner": "newborn endowment",
            "mechanical_fixture_values_are_science_parameters": False,
        },
        "parallel_checkpoint_contract": {
            "global_mutable_rng_state": False,
            "child_local_batch_order_invariance": enabled["batch_reorder_exact"],
            "new_dynamic_runtime_state_required": False,
            "checkpoint_source_owner": "Simulation checkpoint deep-copies/restores complete EntityState; an enabled implementation need only extend genotype width under matching config, with engineering roundtrip tests still required",
            "engineering_checkpoint_roundtrip_still_required": True,
        },
        "mechanical_pass": True,
        "engineering_implementation_authorized": True,
        "fresh_scientific_activation_authorized": False,
        "next_component": NEXT,
        "claim_boundary": "Study-local pure mechanical preflight only. It proves a default-off append-only transmitted-allele natal-dispersal owner can preserve disabled birth bytes, reuse generic caller-order-neutral two-parent recombination, use child-local isotropic RNG, settle deterministic boundary semantics and pay newborn energy without hidden branch inputs. It does not implement shared runtime/config, choose scientific max-distance/cost values, prove ecological or hereditary benefit, rerun 413xxx, or qualify Selection/V7.",
    }
    return {**unsigned, "report_canonical_sha256": canonical(unsigned)}


def main() -> None:
    result = build()
    out = STUDY / "report.json"
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "classification": result["classification"],
        "mechanical_pass": result["mechanical_pass"],
        "report_canonical_sha256": result["report_canonical_sha256"],
        "report_file_sha256": sha(out),
        "next_component": result["next_component"],
    }))


if __name__ == "__main__":
    main()
