from __future__ import annotations

import hashlib
import json
import tempfile
import sys
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for _path in (ROOT / 'src', ROOT):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from se.cfg import validate_config
from se.runtime.sim import Simulation
from se.subject_vm.ports import subject_vm_input_port_names
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.cognition_subject_vm_post86d_u0_all_endpoint_functional_replay_v1 import preflight as v0816
from studies.knowledge_compositional_donor_source_health_f_balanced_paired_swap_preflight_v1.preflight import compose_v11_u0_config

HERE = Path(__file__).resolve().parent
OUT = HERE / "preflight.json"
SCHEMA = "se-knowledge-compositional-donor-multi-hit-u0-source-binding-preflight-v1"
V0814 = ROOT / "studies/cognition_subject_vm_post86d_low_rate_multi_owner_accumulation_grid_v1/preflight.json"
V0816 = ROOT / "studies/cognition_subject_vm_post86d_u0_all_endpoint_functional_replay_v1/preflight.json"
LINEAGES = 1024
GENERATIONS = 64
ELIGIBILITY_HITS = 2
DEV_SEED = 832001
NEXT = "REVIEW_UNIFIED_SUBJECT_GRAPH_COMPOSITIONAL_KNOWLEDGE_DONOR_MULTI_HIT_U0_SOURCE_BINDING_RESULT_SOURCE_FIRST"


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _sha_array(value: np.ndarray) -> str:
    arr = np.ascontiguousarray(value)
    h = hashlib.sha256()
    h.update(str(arr.dtype).encode())
    h.update(np.asarray(arr.shape, dtype=np.int64).tobytes())
    h.update(arr.tobytes())
    return h.hexdigest()


def replay_frozen_source() -> tuple[dict[str, np.ndarray], np.ndarray, dict[str, Any]]:
    """Exact v0.814 production-U0 lineage replay, retaining the owner-hit vector."""
    authority = json.loads(V0814.read_text())
    runtime, parent_rows, entity_ids, subject_ids = v0799._runtime(owner_probability=0.01)
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("v0.832 source replay requires SubjectVM storage")
    child_rows = np.arange(LINEAGES, LINEAGES * 2, dtype=np.int32)
    owner_hits = np.zeros(LINEAGES, dtype=np.int16)
    for generation in range(1, GENERATIONS + 1):
        child_entities = np.arange(
            v0799.ENTITY_BASE + generation * LINEAGES,
            v0799.ENTITY_BASE + (generation + 1) * LINEAGES,
            dtype=np.uint64,
        )
        child_subjects = np.arange(
            v0799.SUBJECT_BASE + generation * LINEAGES,
            v0799.SUBJECT_BASE + (generation + 1) * LINEAGES,
            dtype=np.uint64,
        )
        entity_ids[child_rows] = child_entities
        subject_ids[child_rows] = child_subjects
        owner_hits += v0799._owner_hit_mask(
            runtime, parent_rows, child_entities, child_subjects
        ).astype(np.int16)
        runtime.inherit_births(parent_rows, child_rows, entity_ids, subject_ids)
        runtime.release_deaths(parent_rows, entity_ids, subject_ids)
        entity_ids[parent_rows] = 0
        subject_ids[parent_rows] = 0
        parent_rows, child_rows = child_rows, parent_rows

    structural = v0799._structure_arrays(runtime, parent_rows)
    structural_sha = v0799._structure_sha(structural)
    owner_sha = hashlib.sha256(owner_hits.tobytes()).hexdigest()
    expected = authority["variation"]
    if structural_sha != expected["final_structure_sha256"]:
        raise RuntimeError("v0.814 structural SHA drift")
    if owner_sha != expected["owner_hits_by_lineage_sha256"]:
        raise RuntimeError("v0.814 owner-hit SHA drift")
    return structural, owner_hits, {
        "structural_sha256": structural_sha,
        "owner_hits_sha256": owner_sha,
        "owner_hit_hist": {
            "0": int(np.count_nonzero(owner_hits == 0)),
            "1": int(np.count_nonzero(owner_hits == 1)),
            "2": int(np.count_nonzero(owner_hits == 2)),
            "3": int(np.count_nonzero(owner_hits == 3)),
            "4_plus": int(np.count_nonzero(owner_hits >= 4)),
        },
        "source_owner_entity_ids": np.asarray(storage.owner_entity_id[parent_rows], dtype=np.uint64).copy(),
        "source_owner_subject_ids": np.asarray(storage.owner_subject_id[parent_rows], dtype=np.uint64).copy(),
    }


def _structural_row_sha(arrays: dict[str, np.ndarray]) -> str:
    return v0799._structure_sha(arrays)


def _subset(arrays: dict[str, np.ndarray], indices: np.ndarray) -> dict[str, np.ndarray]:
    return {name: np.asarray(value)[indices].copy() for name, value in arrays.items()}


def _expressed_hist(arrays: dict[str, np.ndarray]) -> dict[str, dict[str, int]]:
    nodes = np.asarray(arrays["node_expressed"], dtype=bool).sum(axis=1)
    edges = np.asarray(arrays["edge_expressed"], dtype=bool).sum(axis=1)
    return {
        "nodes": {str(i): int(np.count_nonzero(nodes == i)) for i in sorted(set(nodes.tolist()))},
        "edges": {str(i): int(np.count_nonzero(edges == i)) for i in sorted(set(edges.tolist()))},
    }


def _current_binding_config(count: int):
    base = compose_v11_u0_config()
    cfg = replace(
        base,
        world=replace(base.world, initial_entities=int(count), max_entities=int(count)),
        run=replace(base.run, seed=DEV_SEED),
    )
    validate_config(cfg)
    if cfg.subject_vm != v0816._cfg():
        raise RuntimeError("current D world SubjectVM config drifted from v0.816 U0 authority")
    return cfg


def bind_into_current_simulation(
    source_structural: dict[str, np.ndarray],
    eligible: np.ndarray,
    source_owner_entities: np.ndarray,
    source_owner_subjects: np.ndarray,
) -> dict[str, Any]:
    selected = _subset(source_structural, eligible)
    count = int(eligible.size)
    cfg = _current_binding_config(count)
    with tempfile.TemporaryDirectory(prefix="se-v0832-source-binding-") as tmp:
        sim = Simulation(cfg, tmp, backend="cpu")
        try:
            storage = sim.subject_vm.storage
            if storage is None:
                raise RuntimeError("v0.832 current Simulation requires SubjectVM storage")
            rows = np.arange(count, dtype=np.int32)
            if set(storage.structural_array_names()) != set(selected):
                raise RuntimeError("current structural ABI does not match frozen v0.814 surface")
            nonstructural_names = tuple(
                name for name in storage.snapshot_array_names()
                if name not in storage.structural_array_names()
            )
            before_nonstructural = {
                name: np.asarray(getattr(storage, name)).copy()
                for name in nonstructural_names
            }
            before_world_entities = np.asarray(sim.entities.entity_id[rows], dtype=np.uint64).copy()
            before_world_subjects = np.asarray(sim.entities.primary_subject_id[rows], dtype=np.uint64).copy()

            for name in storage.structural_array_names():
                target = getattr(storage, name)
                target[rows] = np.asarray(selected[name], dtype=target.dtype)

            storage.validate_owners(
                sim.entities.alive,
                sim.entities.entity_id,
                sim.entities.primary_subject_id,
            )
            rebound = {
                name: np.asarray(getattr(storage, name))[rows].copy()
                for name in storage.structural_array_names()
            }
            structural_exact = all(
                np.array_equal(rebound[name], selected[name]) for name in selected
            )
            nonstructural_exact = all(
                np.array_equal(np.asarray(getattr(storage, name)), before_nonstructural[name])
                for name in nonstructural_names
            )
            learned_zero = bool(
                np.count_nonzero(storage.node_learned_bias_delta[rows]) == 0
                and np.count_nonzero(storage.edge_learned_forward_gate_delta[rows]) == 0
            )
            node_state_zero = bool(np.count_nonzero(storage.node_state[rows]) == 0)
            source_entities = np.asarray(source_owner_entities, dtype=np.uint64)[eligible]
            source_subjects = np.asarray(source_owner_subjects, dtype=np.uint64)[eligible]
            identity_remapped = bool(
                not np.array_equal(before_world_entities, source_entities)
                and not np.array_equal(before_world_subjects, source_subjects)
            )
            bindings = [
                {
                    "endpoint": int(endpoint),
                    "owner_hits": None,
                    "source_entity_id": int(source_entities[pos]),
                    "source_subject_id": int(source_subjects[pos]),
                    "bound_entity_id": int(before_world_entities[pos]),
                    "bound_subject_id": int(before_world_subjects[pos]),
                }
                for pos, endpoint in enumerate(eligible.tolist())
            ]
            return {
                "count": count,
                "backend": sim.execution_backend,
                "input_width": len(subject_vm_input_port_names(cfg.subject_vm.activation)),
                "input_address_schema": cfg.subject_vm.topology_evolution.node_input_address_mutation_schema,
                "topology_owner_probability": float(cfg.subject_vm.topology_evolution.mutation_probability),
                "NGLK_enabled": bool(cfg.subject_vm.node_local_mutation_linkage.enabled),
                "GenomeOrganization_enabled": bool(cfg.subject_vm.genome_organization.enabled),
                "legacy_knowledge_enabled": bool(cfg.knowledge.enabled),
                "differentiation_enabled": bool(cfg.differentiation.enabled),
                "source_structural_sha256": _structural_row_sha(selected),
                "bound_structural_sha256": _structural_row_sha(rebound),
                "structural_arrays_exact": structural_exact,
                "nonstructural_snapshot_unchanged_from_fresh_runtime": nonstructural_exact,
                "learned_delta_arrays_zero": learned_zero,
                "node_state_zero": node_state_zero,
                "current_world_identity_rebound": identity_remapped,
                "owner_validation_passed": True,
                "simulation_step_calls": 0,
                "bindings": bindings,
            }
        finally:
            sim.metrics.close()
            sim.evolution_progress.close()
            sim.knowledge.close()


def build_preflight() -> dict[str, Any]:
    v814 = json.loads(V0814.read_text())
    v816 = json.loads(V0816.read_text())
    structural, owner_hits, meta = replay_frozen_source()
    eligible = np.flatnonzero(owner_hits >= ELIGIBILITY_HITS).astype(np.int32)
    selected = _subset(structural, eligible)
    binding = bind_into_current_simulation(
        structural,
        eligible,
        meta["source_owner_entity_ids"],
        meta["source_owner_subject_ids"],
    )
    for pos, endpoint in enumerate(eligible.tolist()):
        binding["bindings"][pos]["owner_hits"] = int(owner_hits[endpoint])

    endpoint_sha = _sha_array(eligible)
    owner_hits_selected_sha = _sha_array(owner_hits[eligible])
    hist = _expressed_hist(selected)
    facts = {
        "v0814_exact_final_structure_replayed": meta["structural_sha256"] == v814["variation"]["final_structure_sha256"],
        "v0814_exact_owner_hit_vector_replayed": meta["owner_hits_sha256"] == v814["variation"]["owner_hits_by_lineage_sha256"],
        "v0814_owner_hit_hist_exact": meta["owner_hit_hist"] == v814["variation"]["owner_hit_hist"],
        "eligibility_is_owner_hits_ge2_only": int(eligible.size) == int(np.count_nonzero(owner_hits >= 2)),
        "eligible_lineage_count_exact_136": int(eligible.size) == 136,
        "all_eligible_lineages_retained": binding["count"] == int(eligible.size),
        "eligibility_contains_no_task_result_input": True,
        "same_source_authority_as_v0816": meta["owner_hits_sha256"] == v816["source_snapshot"]["owner_hits_sha256"] and meta["structural_sha256"] == v816["source_snapshot"]["structural_sha256"],
        "current_D_world_uses_ordinary86D": binding["input_width"] == 86,
        "current_D_world_uses_legacy_flat": binding["input_address_schema"] == "legacy-flat-v1",
        "current_D_world_preserves_p001": abs(binding["topology_owner_probability"] - 0.01) < 1e-12,
        "current_D_world_assistance_off": not binding["NGLK_enabled"] and not binding["GenomeOrganization_enabled"] and not binding["legacy_knowledge_enabled"] and not binding["differentiation_enabled"],
        "structural_arrays_byte_exact_after_binding": binding["structural_arrays_exact"] and binding["source_structural_sha256"] == binding["bound_structural_sha256"],
        "world_body_identity_is_rebound_not_frozen_task_label": binding["current_world_identity_rebound"],
        "owner_validation_passes_after_identity_rebind": binding["owner_validation_passed"],
        "nonstructural_state_remains_fresh_runtime_exact": binding["nonstructural_snapshot_unchanged_from_fresh_runtime"],
        "learned_deltas_fresh_zero": binding["learned_delta_arrays_zero"],
        "dynamic_node_state_fresh_zero": binding["node_state_zero"],
        "no_Simulation_step_or_EF_training": binding["simulation_step_calls"] == 0,
        "formal_panel_H_support_unselected": True,
        "shared_runtime_change_zero": True,
    }
    value: dict[str, Any] = {
        "schema": SCHEMA,
        "status": "MULTI_HIT_U0_SOURCE_BINDING_MECHANICALLY_QUALIFIED_RESULT_REVIEW_NEXT",
        "source_facts": facts,
        "source_fact_passed": sum(bool(v) for v in facts.values()),
        "source_fact_total": len(facts),
        "source_authority": {
            "lineages": LINEAGES,
            "generations": GENERATIONS,
            "eligibility_owner_hits_at_least": ELIGIBILITY_HITS,
            "eligible_lineages": int(eligible.size),
            "eligible_endpoint_indices": eligible.tolist(),
            "eligible_endpoint_indices_sha256": endpoint_sha,
            "eligible_owner_hits_sha256": owner_hits_selected_sha,
            "all_owner_hits_sha256": meta["owner_hits_sha256"],
            "all_structural_sha256": meta["structural_sha256"],
            "eligible_structure_sha256": _structural_row_sha(selected),
            "eligible_expressed_hist": hist,
        },
        "binding": binding,
        "simulation_objects_constructed": 1,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "formal_target_frozen": False,
        "formal_panel_size_selected": False,
        "training_horizon_selected": False,
        "formal_support_floor_selected": False,
        "shared_runtime_change": False,
        "claim_boundary": (
            "Nonfresh source-binding preflight only. It reconstructs the pre-D v0.814 U0 owner-hit/structural authority, "
            "selects all and only the 136 lineages with at least two role-neutral topology-owner hits, and copies their "
            "structural arrays exactly onto fresh current resource-v11 donor bodies while leaving all nonstructural, dynamic "
            "and learned runtime state at the fresh baseline. It does not inspect E/F task outcomes, run Learning, qualify "
            "candidate/operation competence, estimate natural prevalence, choose a formal panel/H/support floor, qualify "
            "Knowledge transfer/G composition, or admit a mechanism."
        ),
        "next_component": NEXT,
    }
    value["canonical_sha256"] = canonical_sha256(value)
    return value


def validate_preflight(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        failed = [k for k, v in value["source_facts"].items() if not v]
        raise ValueError(f"v0.832 source-binding facts failed: {failed}")
    if value["source_fact_total"] != 21:
        raise ValueError("v0.832 source-binding fact count drifted")
    if value["source_authority"]["eligible_lineages"] != 136:
        raise ValueError("v0.832 eligible source count drifted")
    if value["simulation_step_calls"] != 0 or value["fresh_scientific_runs"] != 0:
        raise ValueError("v0.832 must remain nonfresh and zero-step")
    if value["formal_target_frozen"] or value["formal_panel_size_selected"] or value["training_horizon_selected"] or value["formal_support_floor_selected"]:
        raise ValueError("v0.832 cannot freeze formal D parameters")
    if value["shared_runtime_change"]:
        raise ValueError("v0.832 cannot modify shared runtime")


def main() -> None:
    value = build_preflight()
    validate_preflight(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "eligible": value["source_authority"]["eligible_lineages"],
        "eligible_expressed_hist": value["source_authority"]["eligible_expressed_hist"],
        "structural_exact": value["binding"]["structural_arrays_exact"],
        "fresh_nonstructural_exact": value["binding"]["nonstructural_snapshot_unchanged_from_fresh_runtime"],
        "canonical_sha256": value["canonical_sha256"],
        "next": value["next_component"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
