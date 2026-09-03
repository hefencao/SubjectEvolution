from __future__ import annotations

import argparse
import copy
import hashlib
import json
from dataclasses import replace
from pathlib import Path
import tempfile
from typing import Any

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]

from se.analysis.parity import _semantic_leaves
from se.cfg import load_config, validate_config
from se.checkpointing import read_checkpoint_bundle, write_checkpoint_bundle
from se.evolution.lifecycle import (
    BirthRequestPlan,
    canonical_genetic_parentage_plan,
    empty_birth_allocation_plan,
    plan_birth_allocations,
)
from se.evolution.recombination import (
    FIXED_LOCUS_RECOMBINATION_SCHEMA,
    FixedLocusRecombinationConfig,
    recombine_entity_scalar_loci,
)
from se.policy import ParametricPolicy
from se.random_api import RandomContext, Stream, normal
from se.runtime.birth_ancestry import materialize_birth_ancestry_events
from se.runtime.natal_dispersal import settle_natal_dispersal
import se.runtime.natal_dispersal as natal_module
from se.runtime.reproduction import offspring_energy_endowment
from se.runtime.reproduction_transaction import settle_reproduction_parent_debits
from se.runtime.state import EntityState, _wrap_periodic_float32

from cut import natal_dispersal_expression_cut, prospective_first_accepted_birth_tick

STUDY = Path(__file__).resolve().parent
OUTPUT = STUDY / "report.json"
ENABLED_SCHEMA = "inherited-energy-costed-isotropic-natal-dispersal-v1"
MAX_DISTANCE = 4.0
ENERGY_PER_DISTANCE = 0.01 / 0.35
ANCHOR_TICK = 17

SOURCE_PATHS = [
    "configs/mvp_small.json",
    "src/se/runtime/state.py",
    "src/se/runtime/natal_dispersal.py",
    "src/se/runtime/reproduction.py",
    "src/se/runtime/reproduction_transaction.py",
    "src/se/runtime/birth_ancestry.py",
    "src/se/evolution/lifecycle.py",
    "src/se/evolution/recombination.py",
    "src/se/checkpointing.py",
    "docs/迭代/v0.512_inherited_natal_dispersal_scientific_activation_estimand_source-first审查.md",
    "studies/heredity_natal_dispersal_scientific_activation_estimand_review_v1/review.json",
    "studies/heredity_natal_dispersal_expression_cut_common_prehistory_preflight_v1/cut.py",
    "studies/heredity_natal_dispersal_expression_cut_common_prehistory_preflight_v1/run_preflight.py",
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _enabled_cfg():
    base = load_config(PROJECT / "configs/mvp_small.json")
    cfg = replace(
        base,
        world=replace(base.world, initial_entities=4, max_entities=8),
        entities=replace(
            base.entities,
            natal_dispersal_schema=ENABLED_SCHEMA,
            natal_dispersal_max_distance=MAX_DISTANCE,
            natal_dispersal_energy_per_distance=ENERGY_PER_DISTANCE,
        ),
        policy=replace(base.policy, mutation_probability=1.0, mutation_std=0.20),
    )
    validate_config(cfg)
    return cfg


def _initial_state(cfg) -> EntityState:
    state = EntityState(cfg)
    state.primary_subject_id[:2] = np.asarray([1001, 1002], dtype=np.uint64)
    state.x[:2] = np.asarray([100.0, 101.0], dtype=np.float32)
    state.y[:2] = np.asarray([110.0, 111.0], dtype=np.float32)
    state.energy[:2] = np.asarray([4.0, 4.0], dtype=np.float32)
    state.fertility[:2] = np.asarray([1.0, 1.0], dtype=np.float32)
    gene = ParametricPolicy.natal_dispersal_gene_index(cfg)
    if gene is None:
        raise RuntimeError("enabled mechanical fixture lacks natal-dispersal locus")
    state.genotype[0, gene] = np.float32(-0.5)
    state.genotype[1, gene] = np.float32(1.0)
    return state


def _allocation(state: EntityState, *, tick: int):
    parentage = canonical_genetic_parentage_plan(
        parent_a_indices=np.asarray([0], dtype=np.int32),
        parent_b_indices=np.asarray([1], dtype=np.int32),
        parent_a_entity_ids=state.entity_id[[0]],
        parent_a_subject_ids=state.primary_subject_id[[0]],
        parent_b_entity_ids=state.entity_id[[1]],
        parent_b_subject_ids=state.primary_subject_id[[1]],
        birth_request_indices=np.asarray([0], dtype=np.int32),
    )
    request = BirthRequestPlan(
        source_rows=np.asarray([0], dtype=np.int32),
        parent_indices=np.asarray([0], dtype=np.int32),
        parent_entity_ids=state.entity_id[[0]].copy(),
        parent_subject_ids=state.primary_subject_id[[0]].copy(),
        tick=int(tick),
        genetic_parentage=parentage,
        capacity_arbitration=str(state.cfg.entities.reproduction_capacity_arbitration),
        capacity_candidate_count=1,
        capacity_available_slots=len(state.free_slots),
    )
    return plan_birth_allocations(
        request,
        state.free_slots,
        int(state.next_entity_id),
        state.free_slot_version,
    )


def _leaves_exact(left: Any, right: Any) -> tuple[bool, int, str | None]:
    a = _semantic_leaves(left, prefix="state")
    b = _semantic_leaves(right, prefix="state")
    if [x[0] for x in a] != [x[0] for x in b]:
        return False, min(len(a), len(b)), "leaf-path-mismatch"
    for (name, av), (_, bv) in zip(a, b, strict=True):
        if isinstance(av, np.ndarray) or isinstance(bv, np.ndarray):
            if not np.array_equal(np.asarray(av), np.asarray(bv)):
                return False, len(a), name
        elif av != bv:
            return False, len(a), name
    return True, len(a), None


def _masked_noncut_exact(production: EntityState, control: EntityState, child: int) -> tuple[bool, int, str | None]:
    left = copy.deepcopy(production)
    for name in ("x", "y", "energy"):
        getattr(left, name)[child] = getattr(control, name)[child]
    return _leaves_exact(left, control)


def _checkpoint_restore(cfg, state: EntityState, *, tick: int) -> tuple[EntityState, str, int]:
    with tempfile.TemporaryDirectory(prefix="se-natal-expression-cut-") as td:
        path = Path(td) / "anchor.sechk"
        write_checkpoint_bundle(
            path,
            config=cfg,
            tick=int(tick),
            state={"config": cfg, "simulation": {"tick": int(tick), "entities": state}},
            execution_backend="cpu",
            requested_backend="cpu",
        )
        metadata, payload = read_checkpoint_bundle(path)
        restored = payload["simulation"]["entities"]
        exact, leaves, first = _leaves_exact(state, restored)
        if not exact:
            raise AssertionError(f"checkpoint entity-state mismatch: {first}")
        return restored, str(metadata["state_sha256"]), leaves


def _expected_production(state: EntityState, allocation):
    cfg = state.cfg
    ids = np.asarray(allocation.offspring_entity_ids, dtype=np.uint64)
    child_id = int(ids[0])
    parentage = allocation.requests.genetic_parentage
    assert parentage is not None
    recombinant = recombine_entity_scalar_loci(
        cfg=FixedLocusRecombinationConfig(schema=FIXED_LOCUS_RECOMBINATION_SCHEMA, enabled=True),
        parent_a_alleles=state.genotype[0],
        parent_b_alleles=state.genotype[1],
        parent_a_entity_id=int(parentage.parent_a_entity_ids[0]),
        parent_a_subject_id=int(parentage.parent_a_subject_ids[0]),
        parent_b_entity_id=int(parentage.parent_b_entity_ids[0]),
        parent_b_subject_id=int(parentage.parent_b_subject_ids[0]),
        run_seed=int(cfg.run.seed),
        child_entity_id=child_id,
    ).child_alleles
    gene = ParametricPolicy.natal_dispersal_gene_index(cfg)
    assert gene is not None
    ctx = RandomContext(cfg.run.seed, int(allocation.requests.tick), phase=70, stream=Stream.REPRODUCTION)
    parent = int(allocation.requests.parent_indices[0])
    base_x = state.x[[parent]] + normal(ctx, ids, 0.0, 0.35, 0).astype(np.float32)
    base_y = state.y[[parent]] + normal(ctx, ids, 0.0, 0.35, 2).astype(np.float32)
    base_x = _wrap_periodic_float32(base_x.astype(np.float32), cfg.world.width)
    base_y = _wrap_periodic_float32(base_y.astype(np.float32), cfg.world.height)
    endowment = np.asarray(offspring_energy_endowment(state.genotype[[parent]], cfg), dtype=np.float32)
    settlement = settle_natal_dispersal(
        cfg=cfg,
        child_entity_ids=ids,
        base_x=base_x,
        base_y=base_y,
        transmitted_allele=np.asarray([recombinant[gene]], dtype=np.float32),
        offspring_energy=endowment,
        tick=int(allocation.requests.tick),
    )
    return recombinant, base_x, base_y, endowment, settlement


def build_report() -> dict[str, Any]:
    cfg = _enabled_cfg()
    initial = _initial_state(cfg)
    empty = empty_birth_allocation_plan(ANCHOR_TICK - 1, free_pool_version=initial.free_slot_version)
    allocation = _allocation(initial, tick=ANCHOR_TICK)
    anchor = prospective_first_accepted_birth_tick([empty, allocation])
    if anchor != ANCHOR_TICK:
        raise AssertionError("prospective accepted-birth anchor drift")

    # Freeze a tick-start common-prehistory payload and restore it twice.  This
    # is a mechanical checkpoint bundle, not a scientific world run.
    restored_a, checkpoint_state_sha, checkpoint_leaves = _checkpoint_restore(cfg, initial, tick=ANCHOR_TICK)
    restored_b, checkpoint_state_sha_b, checkpoint_leaves_b = _checkpoint_restore(cfg, initial, tick=ANCHOR_TICK)
    if checkpoint_state_sha != checkpoint_state_sha_b or checkpoint_leaves != checkpoint_leaves_b:
        raise AssertionError("duplicate common-prehistory checkpoint identity drift")
    exact_restore, duplicate_leaves, first = _leaves_exact(restored_a, restored_b)
    if not exact_restore:
        raise AssertionError(f"duplicate restored prehistory drift: {first}")

    production = restored_a
    control = restored_b
    production_allocation = _allocation(production, tick=ANCHOR_TICK)
    control_allocation = _allocation(control, tick=ANCHOR_TICK)
    plans_exact, plan_leaves, first_plan = _leaves_exact(production_allocation, control_allocation)
    if not plans_exact:
        raise AssertionError(f"branch allocation drift: {first_plan}")

    recombinant, base_x, base_y, endowment, expected = _expected_production(production, production_allocation)

    prod_parents, prod_newborns = production.commit_births(production_allocation)

    uniform_calls = 0
    original_uniform = natal_module.uniform01
    def _forbidden_uniform(*args, **kwargs):
        nonlocal uniform_calls
        uniform_calls += 1
        raise AssertionError("expression cut touched natal phase72 direction RNG")
    natal_module.uniform01 = _forbidden_uniform
    try:
        with natal_dispersal_expression_cut() as audit:
            ctl_parents, ctl_newborns = control.commit_births(control_allocation)
    finally:
        natal_module.uniform01 = original_uniform

    if uniform_calls != 0:
        raise AssertionError("cut consumed natal RNG")
    np.testing.assert_array_equal(prod_parents, ctl_parents)
    np.testing.assert_array_equal(prod_newborns, ctl_newborns)
    child = int(prod_newborns[0])

    # The control child is the exact phase70 compatibility placement and full
    # pre-dispersal endowment.  The production child is exactly the production
    # settlement computed from the transmitted/recombined pre-mutation allele.
    if control.x[child].tobytes() != base_x[0].tobytes() or control.y[child].tobytes() != base_y[0].tobytes():
        raise AssertionError("expression cut changed compatibility placement")
    if control.energy[child].tobytes() != endowment[0].tobytes():
        raise AssertionError("expression cut changed newborn endowment")
    if production.x[child].tobytes() != np.asarray(expected.final_x[0], dtype=np.float32).tobytes():
        raise AssertionError("production x differs from natal settlement")
    if production.y[child].tobytes() != np.asarray(expected.final_y[0], dtype=np.float32).tobytes():
        raise AssertionError("production y differs from natal settlement")
    if production.energy[child].tobytes() != np.asarray(expected.energy_after[0], dtype=np.float32).tobytes():
        raise AssertionError("production energy differs from natal settlement")

    genotype_exact = np.array_equal(production.genotype, control.genotype)
    if not genotype_exact:
        raise AssertionError("cut changed hereditary/mutation state")
    gene = ParametricPolicy.natal_dispersal_gene_index(cfg)
    assert gene is not None
    tail_mutated_same = production.genotype[child, gene].tobytes() == control.genotype[child, gene].tobytes()
    transmitted_tail = float(recombinant[gene])
    post_mutation_tail = float(production.genotype[child, gene])

    noncut_exact, noncut_leaves, first_noncut = _masked_noncut_exact(production, control, child)
    if not noncut_exact:
        raise AssertionError(f"noncut entity state diverged: {first_noncut}")

    # Parent economics are production-owned and must remain exact.
    settle_reproduction_parent_debits(production, production_allocation, prod_parents, cfg)
    settle_reproduction_parent_debits(control, control_allocation, ctl_parents, cfg)
    parent_settlement_exact = bool(
        np.array_equal(production.energy[prod_parents], control.energy[ctl_parents])
        and np.array_equal(production.fertility[prod_parents], control.fertility[ctl_parents])
    )
    if not parent_settlement_exact:
        raise AssertionError("parent settlement diverged under expression cut")

    # Immediate genetic provenance uses the same allocation and is exact.
    production.primary_subject_id[child] = np.uint64(9001)
    control.primary_subject_id[child] = np.uint64(9001)
    prod_ancestry = materialize_birth_ancestry_events(production_allocation, production.primary_subject_id[prod_newborns])
    ctl_ancestry = materialize_birth_ancestry_events(control_allocation, control.primary_subject_id[ctl_newborns])
    ancestry_exact, ancestry_leaves, first_ancestry = _leaves_exact(prod_ancestry, ctl_ancestry)
    if not ancestry_exact:
        raise AssertionError(f"ancestry drift: {first_ancestry}")

    # After ordinary parent settlement and child subject registration, the
    # only remaining branch differences are still child x/y/energy.
    final_noncut_exact, final_noncut_leaves, first_final = _masked_noncut_exact(production, control, child)
    if not final_noncut_exact:
        raise AssertionError(f"post-settlement noncut state diverged: {first_final}")

    source_contract = [{"path": rel, "sha256": sha256(PROJECT / rel)} for rel in SOURCE_PATHS]
    report: dict[str, Any] = {
        "schema": "subjectevolution-natal-dispersal-expression-cut-common-prehistory-preflight-v1",
        "classification": "SAME_ENABLED_CONFIG_EXPRESSION_CUT_MECHANICALLY_EXACT_OUTSIDE_NEWBORN_POSITION_ENERGY_PREREGISTRATION_NEXT",
        "execution_boundary": {
            "fresh_scientific_runs": 0,
            "fresh_scientific_step_calls": 0,
            "fresh_seed_reads": 0,
            "formal_source_reruns": 0,
            "simulation_world_steps": 0,
            "shared_runtime_changes": 0,
            "parameter_changes": 0,
            "selection_qualification": False,
            "V7_authorized": False,
        },
        "common_config": {
            "schema": ENABLED_SCHEMA,
            "genome_size": ParametricPolicy.genome_size_for_config(cfg),
            "natal_locus_index": gene,
            "max_distance_world_units_mechanical_candidate": MAX_DISTANCE,
            "energy_per_distance_mechanical_candidate": ENERGY_PER_DISTANCE,
            "same_config_both_arms": True,
        },
        "prospective_anchor": {
            "definition": "first BirthAllocationPlan with size > 0 under common prehistory",
            "anchor_tick": anchor,
            "inputs": ["BirthAllocationPlan.size", "BirthRequestPlan.tick"],
            "tail_magnitude_used": False,
            "structural_class_used": False,
            "lineage_used": False,
            "ancestry_used": False,
            "fitness_or_future_outcome_used": False,
        },
        "checkpoint": {
            "duplicate_state_sha256_exact": True,
            "state_sha256": checkpoint_state_sha,
            "entity_semantic_leaf_count": checkpoint_leaves,
            "duplicate_restore_semantic_exact": exact_restore,
            "duplicate_restore_leaf_count": duplicate_leaves,
        },
        "birth_semantics": {
            "allocation_exact": plans_exact,
            "allocation_semantic_leaf_count": plan_leaves,
            "same_child_ids": bool(np.array_equal(prod_newborns, ctl_newborns)),
            "same_parent_rows": bool(np.array_equal(prod_parents, ctl_parents)),
            "cut_calls": audit.calls,
            "cut_rows": audit.rows,
            "phase72_direction_rng_calls_under_cut": uniform_calls,
            "control_base_phase70_x_byte_exact": True,
            "control_base_phase70_y_byte_exact": True,
            "control_newborn_endowment_byte_exact": True,
            "production_settlement_x_byte_exact": True,
            "production_settlement_y_byte_exact": True,
            "production_settlement_energy_byte_exact": True,
            "production_realized_distance": float(expected.realized_distance[0]),
            "production_energy_debit": float(expected.energy_debit[0]),
        },
        "heredity_semantics": {
            "two_parent_recombination_used": True,
            "genotype_all_rows_exact_between_arms": genotype_exact,
            "tail_post_mutation_exact_between_arms": tail_mutated_same,
            "transmitted_pre_mutation_tail": transmitted_tail,
            "post_mutation_tail": post_mutation_tail,
            "same_birth_mutation_executed": True,
            "noncut_entity_state_exact": noncut_exact,
            "noncut_semantic_leaf_count": noncut_leaves,
        },
        "downstream_semantics": {
            "parent_energy_fertility_settlement_exact": parent_settlement_exact,
            "ancestry_event_exact": ancestry_exact,
            "ancestry_semantic_leaf_count": ancestry_leaves,
            "genetic_parent_count": int(prod_ancestry.genetic_parent_count[0]),
            "post_settlement_noncut_entity_state_exact": final_noncut_exact,
            "post_settlement_noncut_semantic_leaf_count": final_noncut_leaves,
        },
        "difference_boundary": {
            "allowed": ["newborn.x", "newborn.y", "newborn.energy"],
            "reason": "production natal physical displacement and realized-distance debit only",
            "all_other_entity_state_exact": final_noncut_exact,
        },
        "next_component": "PREREGISTER_INHERITED_NATAL_DISPERSAL_COMMON_PREHISTORY_CAUSAL_PANEL",
        "claim_boundary": "Mechanical qualification only. The same-enabled-config expression cut is exact outside newborn physical displacement/energy and supports a separate preregistration design. No fresh panel, ecological benefit, heredity benefit, Selection or V7 is qualified.",
        "source_contract": source_contract,
    }
    canonical = hashlib.sha256(json.dumps(report, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
    report["canonical_sha256"] = canonical
    return report


def write_report(path: Path) -> dict[str, Any]:
    report = build_report()
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    report = write_report(args.output)
    print(json.dumps({
        "classification": report["classification"],
        "canonical_sha256": report["canonical_sha256"],
        "file_sha256": sha256(args.output),
        "fresh_scientific_runs": report["execution_boundary"]["fresh_scientific_runs"],
        "world_steps": report["execution_boundary"]["simulation_world_steps"],
        "next_component": report["next_component"],
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
