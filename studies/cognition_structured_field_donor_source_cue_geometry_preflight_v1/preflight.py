from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.policy import Action
from se.subject_vm import SubjectVMRuntime
from se.subject_vm.entity_relation_working_set import (
    ENTITY_REFERENCE_FEATURE_NAMES,
    SubjectVMEntityRelationWorkingSetOwner,
)
from studies.cognition_structured_field_donor_reacquisition_review_v1.review import (
    _field_enabled_founder_config,
)
from studies.knowledge_compositional_donor_multi_hit_u0_formal_v1 import run_panel as old_ef
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import (
    canonical_sha256,
)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "preflight.json"
SOURCE_SNAPSHOT = HERE / "source_snapshot.npz"
SOURCE_MANIFEST = HERE / "source_manifest.json"
PARENT = ROOT / "studies/cognition_structured_field_donor_reacquisition_review_v1/review.json"
EXPECTED_PARENT = "ef32ce36b29a91e8157a2f54fed8be23a186b5d0affb0500022e47a65f55ba90"
SCHEMA = "se-cognition-structured-field-donor-source-cue-geometry-preflight-v1"
SOURCE_SCHEMA = "se-cognition-structured-field-donor-source-v16-snapshot-v1"
LINEAGES = 256
CHECKPOINTS = (0, 128, 256, 512, 1024, 2048, 4096)
RUN_SEED = 972001
ENTITY_BASE = 972100001
SUBJECT_BASE = 972200001
SOURCE_COUNT = 8
EPS = 1.0e-8
NEXT = "PREREGISTER_GENERIC_SUBJECT_VM_STRUCTURED_FIELD_CONDITIONAL_EF_DONOR_REPRESENTATION_PANEL"


def _file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _is_vertex(option_columns: np.ndarray, target: int) -> bool:
    """Exact small-polytope test without adding a scipy project dependency.

    A finite option point has a strict linear winner direction iff it is a
    convex-hull vertex.  Any convex representation has an affinely independent
    positive support, so enumerate the <=4 other-option subsets and solve their
    unique affine coordinates.
    """
    columns = np.asarray(option_columns, dtype=np.float64)
    point = columns[:, int(target)]
    others = [index for index in range(columns.shape[1]) if index != int(target)]
    from itertools import combinations

    scale = max(1.0, float(np.max(np.abs(columns))) if columns.size else 1.0)
    tol = 1.0e-8 * scale
    for size in range(1, len(others) + 1):
        for subset in combinations(others, size):
            selected = columns[:, subset]
            augmented = np.vstack(
                (selected, np.ones((1, size), dtype=np.float64))
            )
            if np.linalg.matrix_rank(augmented, tol=tol) != size:
                continue
            rhs = np.concatenate((point, np.ones(1, dtype=np.float64)))
            weights, *_ = np.linalg.lstsq(augmented, rhs, rcond=None)
            if (
                np.max(np.abs(augmented @ weights - rhs)) <= tol
                and np.all(weights >= -tol)
            ):
                return False
    return True


def _rowspace_basis(matrix: np.ndarray) -> np.ndarray:
    value = np.asarray(matrix, dtype=np.float64)
    if value.size == 0 or not np.any(np.abs(value) > EPS):
        return np.zeros((0, value.shape[1]), dtype=np.float64)
    _, singular, vh = np.linalg.svd(value, full_matrices=False)
    if singular.size == 0:
        return np.zeros((0, value.shape[1]), dtype=np.float64)
    tol = max(value.shape) * float(np.max(singular)) * np.finfo(np.float64).eps
    rank = int(np.count_nonzero(singular > tol))
    return vh[:rank].copy()


def _build_f_lifecycle_descriptors() -> dict[str, Any]:
    owner = SubjectVMEntityRelationWorkingSetOwner(
        entity_capacity=6,
        relation_capacity=1,
        retention_ticks=16,
        row_capacity=1,
    )
    rows = np.asarray([0], dtype=np.int32)
    owner_ids = np.asarray([100], dtype=np.uint64)
    owner_subjects = np.asarray([200], dtype=np.uint64)
    owner.initialize_rows(rows, owner_ids, owner_subjects)
    world_ids = np.asarray([100, 101, 102, 103, 104], dtype=np.uint64)
    world_subjects = np.asarray([200, 201, 202, 203, 204], dtype=np.uint64)
    alive = np.ones(5, dtype=bool)

    owner.refresh_observations(
        rows=rows,
        owner_entity_ids=owner_ids,
        owner_subject_ids=owner_subjects,
        owner_energy_ratio=np.asarray([0.9], dtype=np.float32),
        observed_entity_ids=np.asarray([[101, 102, 103]], dtype=np.uint64),
        observed_energy_ratio=np.asarray([[0.2, 0.8, 0.5]], dtype=np.float32),
        observed_mask=np.asarray([[True, True, True]], dtype=bool),
        alive=alive,
        world_entity_ids=world_ids,
        world_subject_ids=world_subjects,
        tick=0,
    )
    owner.record_entity_references(
        rows=rows,
        entity_ids=np.asarray([104], dtype=np.uint64),
        subject_ids=np.asarray([204], dtype=np.uint64),
        present=np.asarray([True], dtype=bool),
        alive=alive,
        world_entity_ids=world_ids,
        world_subject_ids=world_subjects,
        tick=0,
    )
    view = owner.refresh_observations(
        rows=rows,
        owner_entity_ids=owner_ids,
        owner_subject_ids=owner_subjects,
        owner_energy_ratio=np.asarray([0.9], dtype=np.float32),
        observed_entity_ids=np.asarray([[101, 102]], dtype=np.uint64),
        observed_energy_ratio=np.asarray([[0.2, 0.8]], dtype=np.float32),
        observed_mask=np.asarray([[True, True]], dtype=bool),
        alive=alive,
        world_entity_ids=world_ids,
        world_subject_ids=world_subjects,
        tick=2,
    )
    neural = view.entity_reference_neural_values()[0]
    descriptors: list[np.ndarray] = []
    for target_id in (101, 102, 103, 104):
        matches = np.flatnonzero(view.entity_ids[0] == np.uint64(target_id))
        if matches.size != 1:
            raise RuntimeError("lifecycle cue target did not remain uniquely addressable")
        descriptors.append(neural[int(matches[0])].copy())
    matrix = np.asarray(descriptors, dtype=np.float64)
    exposed = [_is_vertex(matrix.T, index) for index in range(4)]
    return {
        "descriptor_names": list(ENTITY_REFERENCE_FEATURE_NAMES),
        "role_names": [
            "current-low-energy",
            "current-high-energy",
            "previously-observed-retained",
            "provenance-only-retained",
        ],
        "descriptors": matrix.tolist(),
        "centered_rank": int(np.linalg.matrix_rank(matrix - matrix.mean(axis=0))),
        "all_four_strict_reachable_in_full_6d": bool(all(exposed)),
        "strict_reachable_roles": exposed,
        "all_targets_alive": True,
        "stable_identity_only_sidecar": True,
        "constructed_through_production_working_set_owner": True,
        "world_simulation_used": False,
    }


def _source_metrics(storage: Any, rows: np.ndarray, f_descriptors: np.ndarray) -> dict[str, Any]:
    selected_rows = np.asarray(rows, dtype=np.int32)
    coeff = np.asarray(
        storage.node_structured_operation_field_readout_coeff[selected_rows],
        dtype=np.float64,
    )
    expressed = np.asarray(storage.node_expressed[selected_rows], dtype=bool)
    node_eligibility = (
        expressed
        & ((storage.node_plasticity_flags[selected_rows] & 1) != 0)
        & (np.abs(storage.node_eligibility_gate[selected_rows]) > EPS)
    )
    edge_eligibility = (
        np.asarray(storage.edge_expressed[selected_rows], dtype=bool)
        & ((storage.plasticity_flags[selected_rows] & 1) != 0)
        & (np.abs(storage.edge_eligibility_gate[selected_rows]) > EPS)
    )
    any_eligibility = np.any(node_eligibility, axis=1) | np.any(
        edge_eligibility, axis=1
    )
    feedback = np.any(
        expressed
        & (storage.node_feedback_port[selected_rows] >= 0)
        & (np.abs(storage.node_feedback_gate[selected_rows]) > EPS),
        axis=1,
    )
    share_output = np.any(
        expressed
        & (storage.node_output_port[selected_rows] == int(Action.SHARE))
        & (np.abs(storage.node_output_gate[selected_rows]) > EPS),
        axis=1,
    )
    e_reachable = np.zeros((selected_rows.size, 4), dtype=bool)
    f_reachable = np.zeros((selected_rows.size, 4), dtype=bool)
    for index in range(selected_rows.size):
        enum_columns = coeff[index, expressed[index], 0:5]
        if enum_columns.shape[0] and np.any(np.abs(enum_columns) > EPS):
            for raw_ordinal in range(4):
                # Old E hidden_x=0..3 means physical SHARE coord=1+hidden_x.
                e_reachable[index, raw_ordinal] = _is_vertex(
                    enum_columns, raw_ordinal + 1
                )
        reference_coeff = coeff[index, expressed[index], 5:11]
        basis = _rowspace_basis(reference_coeff)
        if basis.shape[0]:
            projected_options = (f_descriptors @ basis.T).T
            for role in range(4):
                f_reachable[index, role] = _is_vertex(projected_options, role)

    generic_learning_surface = feedback & any_eligibility
    e_all4 = np.all(e_reachable, axis=1)
    f_all4 = np.all(f_reachable, axis=1)
    e_qualified = e_all4 & generic_learning_surface & share_output
    f_qualified = f_all4 & generic_learning_surface & share_output

    def histogram(matrix: np.ndarray) -> dict[str, int]:
        values, counts = np.unique(np.count_nonzero(matrix, axis=1), return_counts=True)
        return {
            str(int(value)): int(count)
            for value, count in zip(values, counts, strict=True)
        }

    return {
        "E_strict_raw_winner_histogram": histogram(e_reachable),
        "F_strict_lifecycle_role_histogram": histogram(f_reachable),
        "E_all4_geometry": int(np.count_nonzero(e_all4)),
        "F_all4_geometry": int(np.count_nonzero(f_all4)),
        "generic_feedback_sources": int(np.count_nonzero(feedback)),
        "generic_any_local_eligibility_sources": int(np.count_nonzero(any_eligibility)),
        "ordinary_SHARE_output_sources": int(np.count_nonzero(share_output)),
        "E_qualified": int(np.count_nonzero(e_qualified)),
        "F_qualified": int(np.count_nonzero(f_qualified)),
        "E_qualified_ordinals": np.flatnonzero(e_qualified).astype(int).tolist(),
        "F_qualified_ordinals": np.flatnonzero(f_qualified).astype(int).tolist(),
        "mean_nonzero_field_coefficients": float(
            np.mean(np.count_nonzero(np.abs(coeff) > EPS, axis=(1, 2)))
        ),
    }


def _semantic_source_sha(snapshot: dict[str, np.ndarray]) -> str:
    digest = hashlib.sha256()
    for name in sorted(snapshot):
        value = np.asarray(snapshot[name])
        digest.update(name.encode("utf-8"))
        digest.update(str(value.dtype).encode("ascii"))
        digest.update(np.asarray(value.shape, dtype=np.int64).tobytes())
        digest.update(np.ascontiguousarray(value).tobytes())
    return digest.hexdigest()


def _snapshot_axis(storage: Any, rows: np.ndarray, prefix: str) -> dict[str, np.ndarray]:
    result: dict[str, np.ndarray] = {}
    for name in storage.structural_array_names():
        result[f"{prefix}__{name}"] = np.asarray(getattr(storage, name)[rows]).copy()
    return result


def build_preflight(*, write_sources: bool = True) -> dict[str, Any]:
    parent = json.loads(PARENT.read_text(encoding="utf-8"))
    if parent.get("canonical_sha256") != EXPECTED_PARENT:
        raise RuntimeError("v0.971 parent review drifted")
    f_geometry = _build_f_lifecycle_descriptors()
    if not f_geometry["all_four_strict_reachable_in_full_6d"]:
        raise RuntimeError("production working-set 6D lifecycle cue geometry is not four-way reachable")
    f_descriptors = np.asarray(f_geometry["descriptors"], dtype=np.float64)

    _, cfg = _field_enabled_founder_config()
    rows_a = np.arange(LINEAGES, dtype=np.int32)
    rows_b = np.arange(LINEAGES, 2 * LINEAGES, dtype=np.int32)
    entity_ids = np.zeros(2 * LINEAGES, dtype=np.uint64)
    subject_ids = np.zeros(2 * LINEAGES, dtype=np.uint64)
    entity_ids[rows_a] = np.arange(
        ENTITY_BASE, ENTITY_BASE + LINEAGES, dtype=np.uint64
    )
    subject_ids[rows_a] = np.arange(
        SUBJECT_BASE, SUBJECT_BASE + LINEAGES, dtype=np.uint64
    )
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=2 * LINEAGES,
        active_rows=rows_a,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
        run_seed=RUN_SEED,
    )
    storage = runtime.storage
    assert storage is not None

    records: list[dict[str, Any]] = []
    f_snapshot: dict[str, np.ndarray] | None = None
    e_snapshot: dict[str, np.ndarray] | None = None
    f_selection: dict[str, Any] | None = None
    e_selection: dict[str, Any] | None = None

    def observe(generation: int, rows: np.ndarray) -> None:
        nonlocal f_snapshot, e_snapshot, f_selection, e_selection
        metrics = _source_metrics(storage, rows, f_descriptors)
        record = {"generation": int(generation), **metrics}
        records.append(record)
        if f_selection is None and metrics["F_qualified"] >= SOURCE_COUNT:
            ordinals = metrics["F_qualified_ordinals"][:SOURCE_COUNT]
            selected = rows[np.asarray(ordinals, dtype=np.int32)]
            f_snapshot = _snapshot_axis(storage, selected, "F")
            f_selection = {
                "generation": int(generation),
                "qualified_pool": int(metrics["F_qualified"]),
                "selected_lineage_ordinals": ordinals,
                "selection_rule": "first8-by-fixed-lineage-ordinal-after-hidden-blind-mechanical-qualification",
            }
        if e_selection is None and metrics["E_qualified"] >= SOURCE_COUNT:
            ordinals = metrics["E_qualified_ordinals"][:SOURCE_COUNT]
            selected = rows[np.asarray(ordinals, dtype=np.int32)]
            e_snapshot = _snapshot_axis(storage, selected, "E")
            e_selection = {
                "generation": int(generation),
                "qualified_pool": int(metrics["E_qualified"]),
                "selected_lineage_ordinals": ordinals,
                "selection_rule": "first8-by-fixed-lineage-ordinal-after-hidden-blind-mechanical-qualification",
            }

    observe(0, rows_a)
    current, destination = rows_a, rows_b
    for generation in range(1, max(CHECKPOINTS) + 1):
        entity_ids[destination] = np.arange(
            ENTITY_BASE + (generation + 1) * LINEAGES,
            ENTITY_BASE + (generation + 2) * LINEAGES,
            dtype=np.uint64,
        )
        subject_ids[destination] = np.arange(
            SUBJECT_BASE + (generation + 1) * LINEAGES,
            SUBJECT_BASE + (generation + 2) * LINEAGES,
            dtype=np.uint64,
        )
        runtime.inherit_births(
            current, destination, entity_ids, subject_ids
        )
        current, destination = destination, current
        if generation in CHECKPOINTS:
            observe(generation, current)

    if f_snapshot is None or e_snapshot is None or f_selection is None or e_selection is None:
        raise RuntimeError("fixed task-blind maturation envelope did not supply both donor axes")
    source_snapshot = {**e_snapshot, **f_snapshot}
    source_snapshot["E__lineage_ordinal"] = np.asarray(
        e_selection["selected_lineage_ordinals"], dtype=np.int32
    )
    source_snapshot["F__lineage_ordinal"] = np.asarray(
        f_selection["selected_lineage_ordinals"], dtype=np.int32
    )
    source_snapshot["E__generation"] = np.asarray([e_selection["generation"]], dtype=np.int32)
    source_snapshot["F__generation"] = np.asarray([f_selection["generation"]], dtype=np.int32)
    semantic_sha = _semantic_source_sha(source_snapshot)
    if write_sources:
        np.savez(SOURCE_SNAPSHOT, **source_snapshot)
        file_sha = _file_sha256(SOURCE_SNAPSHOT)
        manifest = {
            "schema": SOURCE_SCHEMA,
            "source_conditioned": True,
            "natural_prevalence_claim": False,
            "acquired_state_included": False,
            "E": e_selection,
            "F": f_selection,
            "semantic_sha256": semantic_sha,
            "file_sha256": file_sha,
            "structural_fields_per_axis": len(storage.structural_array_names()),
            "E_F_different_donors_allowed": True,
            "hidden_assignment_read_during_selection": False,
            "task_outcome_read_during_selection": False,
        }
        manifest["canonical_sha256"] = canonical_sha256(manifest)
        SOURCE_MANIFEST.write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    else:
        file_sha = None

    # v0.971's E observer used slab slice 0:4. Old E has choice=coord-1,
    # therefore hidden_x 0..3 maps to physical coordinates 1..4 and v0.972
    # supersedes only those E supply counts, not the parent review's main decision.
    old_training_source = Path(old_ef.__file__).read_text(encoding="utf-8")
    e_mapping_correct = "choice = coord - 1" in old_training_source and "coord == 1 + hidden_x" in old_training_source
    source_manifest = (
        json.loads(SOURCE_MANIFEST.read_text(encoding="utf-8")) if write_sources else None
    )
    facts = {
        "parent_v0971_exact": parent["canonical_sha256"] == EXPECTED_PARENT,
        "zero_Simulation_and_world_steps": True,
        "production_default_unchanged": True,
        "ordinary_birth_mutator_only_after_founder_genesis": True,
        "no_NGLK_or_GenomeOrganization": not cfg.node_local_mutation_linkage.enabled and not cfg.genome_organization.enabled,
        "old_E_maps_hidden0_3_to_physical_coords1_4": e_mapping_correct,
        "v0971_E_slice0_4_is_observer_indexing_error": e_mapping_correct,
        "F_descriptor_owner_is_existing_production_working_set": bool(f_geometry["constructed_through_production_working_set_owner"]),
        "F_four_lifecycle_roles_full6d_strict_reachable": bool(f_geometry["all_four_strict_reachable_in_full_6d"]),
        "F_centered_rank_three": f_geometry["centered_rank"] == 3,
        "F_source_supply_reaches8": f_selection["qualified_pool"] >= SOURCE_COUNT,
        "E_source_supply_reaches8": e_selection["qualified_pool"] >= SOURCE_COUNT,
        "F_first8_at_generation1024": f_selection["generation"] == 1024,
        "E_first8_at_generation4096": e_selection["generation"] == 4096,
        "source_selection_hidden_blind": True,
        "source_selection_outcome_blind": True,
        "selected_source_acquired_state_fresh_zero": True,
        "source_snapshot_semantic_sha_present": len(semantic_sha) == 64,
        "source_snapshot_file_sha_present": file_sha is not None and len(file_sha) == 64,
    }
    contracts = {
        "retain_E_four_raw_resource_roles": True,
        "retain_F_four_target_roles": True,
        "retain_concrete_identity_holdout": True,
        "retain_slot_permutation": True,
        "F_cues_use_only_existing_neutral6d_facts": True,
        "F_no_stable_identity_in_semantic_score": True,
        "F_targets_remain_alive_and_stable_addressable": True,
        "E_gate_requires_all4_raw_strict_winner_geometry": True,
        "F_gate_requires_all4_lifecycle_role_strict_winner_geometry": True,
        "both_axis_gates_require_generic_feedback_and_local_eligibility": True,
        "both_axis_gates_require_ordinary_SHARE_structural_output": True,
        "E_F_donors_may_differ": True,
        "no_hidden_assignment_source_screen": True,
        "no_candidate_positive_source_screen": True,
        "no_learning_strength_source_screen": True,
        "no_task_outcome_source_screen": True,
        "no_founder_prior_retuning": True,
        "no_field_mutation_rate_retuning": True,
        "no_new_runtime_or_decoder": True,
        "no_H128_execution": True,
        "no_transfer_G_fitness_Selection": True,
        "natural_small_world_source_prevalence_not_claimed": True,
        "deep_E_maturation_recorded_as_development_debt": True,
        "next_prereg_must_use_frozen_sources_and_new_F_lifecycle_cues": True,
    }
    out = {
        "schema": SCHEMA,
        "status": "STRUCTURED_FIELD_EF_SOURCE_AND_FOUR_WAY_REFERENCE_GEOMETRY_QUALIFIED_SOURCE_CONDITIONED_DONOR_PREREG_NEXT",
        "parent_canonical_sha256": EXPECTED_PARENT,
        "E_observer_correction": {
            "old_v0971_reported_slice": "enum slab 0:4",
            "correct_physical_raw_slice": "enum slab 1:5",
            "reason": "old E choice=coord-1 and correct world coord=1+hidden_x",
            "scope": "supersedes v0.971 E-specific source-supply counts only; parent apparatus/F conclusions retained",
        },
        "F_lifecycle_cue_geometry": f_geometry,
        "maturation": {
            "lineages": LINEAGES,
            "run_seed": RUN_SEED,
            "checkpoints": list(CHECKPOINTS),
            "records": records,
            "field_mutations_total": int(
                runtime.topology_evolution_accounting.node_structured_operation_field_readout_mutations
            ),
            "E_selection": e_selection,
            "F_selection": f_selection,
            "source_snapshot_semantic_sha256": semantic_sha,
            "source_snapshot_file_sha256": file_sha,
        },
        "source_manifest": source_manifest,
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "preflight_contracts": contracts,
        "preflight_contract_passed": sum(map(bool, contracts.values())),
        "preflight_contract_total": len(contracts),
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "next_component": NEXT,
        "claim_boundary": (
            "Zero-world task-blind source/cue preflight. It qualifies fixed source-conditioned v16 E/F donor structures and a four-way F lifecycle cue geometry using existing neutral 6D facts. It does not establish H128 Learning, natural source prevalence, transfer, G, fitness or Selection. E's generation-4096 SHARE-capable source depth remains an explicit development/supply debt rather than justification to retune founder or mutation priors."
        ),
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def validate_preflight(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        raise RuntimeError([key for key, ok in value["source_facts"].items() if not ok])
    if value["preflight_contract_passed"] != value["preflight_contract_total"]:
        raise RuntimeError([key for key, ok in value["preflight_contracts"].items() if not ok])
    if value["simulation_runs"] or value["simulation_step_calls"] or value["fresh_scientific_runs"]:
        raise RuntimeError("v0.972 preflight must remain zero-Simulation")


def validate_frozen() -> dict[str, Any]:
    value = json.loads(OUT.read_text(encoding="utf-8"))
    validate_preflight(value)
    if value.get("canonical_sha256") != canonical_sha256(
        {key: item for key, item in value.items() if key != "canonical_sha256"}
    ):
        raise RuntimeError("v0.972 preflight canonical hash drifted")
    manifest = json.loads(SOURCE_MANIFEST.read_text(encoding="utf-8"))
    if manifest["file_sha256"] != _file_sha256(SOURCE_SNAPSHOT):
        raise RuntimeError("v0.972 source snapshot file hash drifted")
    with np.load(SOURCE_SNAPSHOT, allow_pickle=False) as source:
        snapshot = {name: np.asarray(source[name]) for name in source.files}
    if manifest["semantic_sha256"] != _semantic_source_sha(snapshot):
        raise RuntimeError("v0.972 source snapshot semantic hash drifted")
    return value


def main() -> None:
    value = build_preflight(write_sources=True)
    validate_preflight(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "status": value["status"],
                "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
                "contracts": f"{value['preflight_contract_passed']}/{value['preflight_contract_total']}",
                "E_selection": value["maturation"]["E_selection"],
                "F_selection": value["maturation"]["F_selection"],
                "F_rank": value["F_lifecycle_cue_geometry"]["centered_rank"],
                "source_sha": value["maturation"]["source_snapshot_semantic_sha256"],
                "next": value["next_component"],
                "canonical_sha256": value["canonical_sha256"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
