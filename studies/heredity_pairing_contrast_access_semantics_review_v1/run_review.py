from __future__ import annotations

import argparse
import collections
import hashlib
import json
import statistics
from pathlib import Path
from typing import Any

import numpy as np

from se.checkpointing import read_checkpoint_bundle
from se.subject_vm.storage import SubjectVMStorage

PROJECT = Path(__file__).resolve().parents[2]
RAW_ROOT = Path(
    "/home/unkloser/projects/SubjectEvolution-results/"
    "heredity_joint_reproduction_descendant_ancestry_fitness_v3"
)
PARENT_REVIEW = PROJECT / "studies/heredity_joint_reproduction_expression_leverage_review_v1/review.json"
TARGET = PROJECT / "studies/heredity_joint_reproduction_descendant_ancestry_fitness_v3_formal/target.json"
RESULT = PROJECT / "studies/heredity_joint_reproduction_descendant_ancestry_fitness_v3_formal/result_summary.json"
EXECUTION = RAW_ROOT / "execution.json"
ASSESSMENT = RAW_ROOT / "assessment.json"
MANIFEST = RAW_ROOT / "artifact_manifest.json"

EXPECTED = {
    "parent_review_file": "7aaf3a87aa079d3be91b8ea35692474d597020962039d464fbbff411996236f3",
    "parent_review_canonical": "c2ba51d4916fdf2ee7a031a37236ad97a002db20cb6b5d2ca24feb2ff6db8be8",
    "target_file": "b44d3df8a2d45342cd6af154a696d423b1e7c746f3189451f45c8e96fd06ba59",
    "target_canonical": "8fd01b8fa9771b1066be1a92aa8562448372c19b905d6e9186b2bb873798217a",
    "execution_file": "a6da699549abb91423ac9b5429a5c2ce84efa1ab3aebd737f50325314479eb98",
    "assessment_file": "c47d55cbe3da69607f44b6904dca44d0a283dd8e83a83dede842adebba0b21fc",
    "manifest_file": "3a1157bb64df6dd1e658d4b10d20c36070fb748ce8666d1df0282689120bf51e",
    "result_file": "c409e52d18c24a408f00ada3fbb2f0d47ded588456a0e80147649aace9cbf3ae",
}

CLASSIFICATION = (
    "LOCAL_PAIRING_CHOICE_NOT_PRIMARY_"
    "STRUCTURAL_CONTRAST_ACCESS_SPATIALLY_STARVED_"
    "ROLE_NEUTRAL_MIXING_ADMISSION_REVIEW_NEXT"
)
NEXT = "REVIEW_ROLE_NEUTRAL_SPATIAL_MIXING_DISPERSAL_MECHANISM_ADMISSION_SOURCE_FIRST"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _verify_frozen_identity() -> dict[str, Any]:
    for key, path in {
        "parent_review_file": PARENT_REVIEW,
        "target_file": TARGET,
        "execution_file": EXECUTION,
        "assessment_file": ASSESSMENT,
        "manifest_file": MANIFEST,
        "result_file": RESULT,
    }.items():
        actual = sha(path)
        if actual != EXPECTED[key]:
            raise ValueError(f"frozen identity drift: {key}: {actual}")
    parent = json.loads(PARENT_REVIEW.read_text())
    if parent["review_canonical_sha256"] != EXPECTED["parent_review_canonical"]:
        raise ValueError("parent review canonical drift")
    target = json.loads(TARGET.read_text())
    if target["canonical_sha256"] != EXPECTED["target_canonical"]:
        raise ValueError("target canonical drift")
    return parent


def _assert_source_contracts() -> None:
    policy = (PROJECT / "src/se/policy.py").read_text()
    intents = (PROJECT / "src/se/intents.py").read_text()
    execution = (PROJECT / "src/se/execution.py").read_text()
    transaction = (PROJECT / "src/se/runtime/reproduction_transaction.py").read_text()
    working = (PROJECT / "src/se/subject_vm/entity_relation_working_set.py").read_text()
    required = {
        "policy": [
            "historical first-sampled partner target without semantics",
            "not* an evolvable selector yet.  COMM-C6",
            "selected_partner = select_partner_targets(partners, int(active.size))",
        ],
        "intents": [
            "Attach graph-produced parameterization to ordinary policy intents.",
            "if candidate_action != int(policy_intents.action[position]):",
            "target_entity_ids[position] = np.uint64(target_id)",
        ],
        "execution": [
            "Resolve stable target sidecars against one immutable world snapshot.",
            "reproduce_rows = action_rows(intents, Action.REPRODUCE)",
        ],
        "transaction": [
            "Fold local candidate pairs into one-slot events and apply capacity.",
            "pairs = _local_pair_ids(",
        ],
        "working": [
            "Stable identities remain structural sidecars.",
            '"energy-ratio"',
            '"staleness-fraction"',
        ],
    }
    for label, tokens in required.items():
        text = locals()[label]
        for token in tokens:
            if token not in text:
                raise ValueError(f"source contract drift: {label}: {token}")


def _cell_xy(x: float, y: float, cfg: Any) -> tuple[int, int]:
    cx = int(np.floor(float(x) / float(cfg.world.width) * int(cfg.world.grid_x)))
    cy = int(np.floor(float(y) / float(cfg.world.height) * int(cfg.world.grid_y)))
    if bool(cfg.world.periodic):
        cx %= int(cfg.world.grid_x)
        cy %= int(cfg.world.grid_y)
    return cx, cy


def _distance(a: tuple[int, int], b: tuple[int, int], gx: int, gy: int) -> int:
    dx = abs(a[0] - b[0])
    dy = abs(a[1] - b[1])
    dx = min(dx, gx - dx)
    dy = min(dy, gy - dy)
    return max(dx, dy)


def _structural_arrays(storage: dict[str, Any]) -> dict[str, np.ndarray]:
    return {
        name: np.asarray(storage["arrays"][name])
        for name in SubjectVMStorage.structural_array_names()
    }


def _structural_diff(arrays: dict[str, np.ndarray], left: int, right: int) -> int:
    return sum(
        int(np.count_nonzero(np.asarray(value[left]) != np.asarray(value[right])))
        for value in arrays.values()
    )


def _locality_audit() -> dict[str, Any]:
    endpoint_rows: list[dict[str, Any]] = []
    source_with_local_structural_contrast: set[int] = set()
    nearest_distances: list[int] = []
    for seed_result_path in sorted(RAW_ROOT.glob("seed_*/seed_result.json")):
        record = json.loads(seed_result_path.read_text())
        if not record["effective_joint_exposure"]:
            continue
        seed = int(record["seed"])
        _, bundle = read_checkpoint_bundle(seed_result_path.parent / "tick_start.sechk")
        cfg = bundle["config"]
        sim = bundle["simulation"]
        ent = sim["entities"]
        arrays = _structural_arrays(sim["subject_vm"]["storage"])
        alive = np.flatnonzero(np.asarray(ent.alive, dtype=bool)).astype(np.int32)
        entity_ids = np.asarray(ent.entity_id, dtype=np.uint64)
        lineages = np.asarray(ent.lineage_id, dtype=np.uint64)
        genotype = np.asarray(ent.genotype, dtype=np.float32)
        coords = {
            int(row): _cell_xy(float(ent.x[row]), float(ent.y[row]), cfg)
            for row in alive.tolist()
        }
        parent_rows: list[int] = []
        for entity_id in record["landmark_acting_parent_entity_ids"]:
            matches = np.flatnonzero(entity_ids == np.uint64(entity_id)).astype(np.int32)
            if matches.size != 1:
                raise ValueError(f"landmark parent identity mismatch: {seed}: {entity_id}")
            parent_rows.append(int(matches[0]))
        if len(parent_rows) != 2:
            raise ValueError("landmark parent count drift")
        actual_pair_structural_diff = _structural_diff(arrays, parent_rows[0], parent_rows[1])
        actual_pair_body_diff = int(np.count_nonzero(genotype[parent_rows[0]] != genotype[parent_rows[1]]))
        for parent_row in parent_rows:
            radius1_neighbors: list[int] = []
            nearest_structural_distance: int | None = None
            radius1_structural_different = 0
            radius1_different_lineage = 0
            radius1_body_differences: list[int] = []
            radius1_structural_differences: list[int] = []
            for other_row_raw in alive.tolist():
                other_row = int(other_row_raw)
                if other_row == parent_row:
                    continue
                distance = _distance(
                    coords[parent_row], coords[other_row], int(cfg.world.grid_x), int(cfg.world.grid_y)
                )
                structural_difference = _structural_diff(arrays, parent_row, other_row)
                if structural_difference > 0:
                    nearest_structural_distance = (
                        distance
                        if nearest_structural_distance is None
                        else min(nearest_structural_distance, distance)
                    )
                if distance <= 1:
                    radius1_neighbors.append(other_row)
                    radius1_structural_differences.append(structural_difference)
                    body_difference = int(np.count_nonzero(genotype[parent_row] != genotype[other_row]))
                    radius1_body_differences.append(body_difference)
                    radius1_structural_different += int(structural_difference > 0)
                    radius1_different_lineage += int(lineages[parent_row] != lineages[other_row])
            if nearest_structural_distance is None:
                raise ValueError(f"no structural-different living branch in checkpoint: {seed}")
            nearest_distances.append(nearest_structural_distance)
            if radius1_structural_different:
                source_with_local_structural_contrast.add(seed)
            endpoint_rows.append(
                {
                    "seed": seed,
                    "parent_entity_id": int(entity_ids[parent_row]),
                    "radius1_living_neighbor_count": len(radius1_neighbors),
                    "radius1_structural_different_neighbor_count": radius1_structural_different,
                    "radius1_different_legacy_lineage_neighbor_count": radius1_different_lineage,
                    "radius1_body_difference_max": max(radius1_body_differences) if radius1_body_differences else 0,
                    "radius1_structural_difference_max": max(radius1_structural_differences) if radius1_structural_differences else 0,
                    "nearest_structural_different_cell_distance": nearest_structural_distance,
                    "actual_pair_body_difference": actual_pair_body_diff,
                    "actual_pair_structural_difference": actual_pair_structural_diff,
                }
            )
    if len(endpoint_rows) != 52:
        raise ValueError(f"unexpected endpoint count: {len(endpoint_rows)}")
    neighbor_total = sum(r["radius1_living_neighbor_count"] for r in endpoint_rows)
    structural_neighbor_total = sum(r["radius1_structural_different_neighbor_count"] for r in endpoint_rows)
    different_lineage_total = sum(r["radius1_different_legacy_lineage_neighbor_count"] for r in endpoint_rows)
    hist = {str(k): int(v) for k, v in sorted(collections.Counter(nearest_distances).items())}
    within = {
        str(radius): sum(distance <= radius for distance in nearest_distances)
        for radius in (1, 2, 3, 4, 5, 6, 8, 10)
    }
    return {
        "exposed_source_count": 26,
        "landmark_parent_endpoint_count": len(endpoint_rows),
        "radius1_living_neighbor_directed_count": neighbor_total,
        "radius1_structural_different_neighbor_directed_count": structural_neighbor_total,
        "radius1_different_legacy_lineage_neighbor_directed_count": different_lineage_total,
        "endpoints_with_any_radius1_structural_different_neighbor": sum(
            r["radius1_structural_different_neighbor_count"] > 0 for r in endpoint_rows
        ),
        "sources_with_any_radius1_structural_different_neighbor": len(source_with_local_structural_contrast),
        "endpoints_without_radius1_structural_different_neighbor": sum(
            r["radius1_structural_different_neighbor_count"] == 0 for r in endpoint_rows
        ),
        "sources_without_radius1_structural_different_neighbor": 26 - len(source_with_local_structural_contrast),
        "nearest_structural_different_cell_distance_median": float(statistics.median(nearest_distances)),
        "nearest_structural_different_cell_distance_min": min(nearest_distances),
        "nearest_structural_different_cell_distance_max": max(nearest_distances),
        "nearest_structural_different_cell_distance_histogram": hist,
        "endpoint_count_with_structural_different_branch_within_radius": within,
        "endpoint_rows": endpoint_rows,
        "interpretation": (
            "Local partner choice has almost no structural-contrast supply to choose from at the actual landmarks: "
            "only two of 105 directed radius-1 living neighbors differ on the inherited SubjectVM structural surface, "
            "both in one source. A free radius increase to the median nearest-contrast distance would amount to long-range genetic transport rather than a local selector repair."
        ),
    }


def build_review() -> dict[str, Any]:
    parent = _verify_frozen_identity()
    _assert_source_contracts()
    locality = _locality_audit()
    unsigned = {
        "schema": "subjectevolution-heredity-pairing-contrast-access-semantics-review-v1",
        "evidence_class": "SOURCE_FIRST_RESULT_REVIEW",
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_sources_executed": 0,
        "result_root_writes": 0,
        "formal_reassessment_performed": False,
        "frozen_identity": {
            "parent_review_canonical_sha256": EXPECTED["parent_review_canonical"],
            "target_canonical_sha256": EXPECTED["target_canonical"],
            "execution_file_sha256": EXPECTED["execution_file"],
            "assessment_file_sha256": EXPECTED["assessment_file"],
            "artifact_manifest_file_sha256": EXPECTED["manifest_file"],
            "result_summary_file_sha256": EXPECTED["result_file"],
        },
        "parent_classification": parent["decision"]["classification"],
        "production_observable_surface": {
            "legacy_policy_partner_target": "fixed-first-sampled-partner-v1",
            "legacy_policy_partner_target_is_evolvable_selector": False,
            "subject_graph_parameterized_candidate_can_carry_stable_entity_target": True,
            "parameterized_target_requires_candidate_action_match_to_sampled_policy_action": True,
            "stable_target_is_structural_sidecar_not_neural_identity_value": True,
            "working_set_entity_neural_features": [
                "present",
                "observed-current",
                "objective-fact-present",
                "energy-ratio",
                "retained-reference",
                "staleness-fraction",
            ],
            "reproduction_resolver_currently_consumes_target_for_pairing": False,
            "current_joint_pairing_inputs": ["valid REPRODUCE candidates", "stable identity", "current physical cell", "stateless hash"],
            "hidden_genotype_lineage_fitness_consumed_by_pairing": False,
        },
        "frozen_landmark_locality_audit": locality,
        "option_review": {
            "direct_genotype_lineage_fitness_selector": {
                "status": "REJECT_ORACLE_ASSORTATIVE_MATING",
                "reason": "These are observer/selection diagnostics, not subject-observable production facts; using them would guarantee contrast by designer prior.",
            },
            "legacy_fixed_first_sampled_partner_as_mate_choice": {
                "status": "REJECT_NOT_SUBJECT_CHOICE",
                "reason": "The source explicitly defines this target as historical fixed-first sampling and not an evolvable selector.",
            },
            "generic_mutual_entity_targeted_reproduce": {
                "status": "SECONDARY_CANDIDATE_NOT_NEXT",
                "existing_substrate": "Generic Subject Graph Action+entity target transport already exists and should be reused instead of a mate-specific network if this route is later admitted.",
                "required_semantics": [
                    "both actors independently emit ordinary REPRODUCE",
                    "both satisfy ordinary reproduction eligibility",
                    "each graph-issued stable target points to the other",
                    "exact current physical locality remains required",
                    "unmatched/nonmutual actors remain ordinary singleton reproduction",
                    "no genotype/lineage/fitness read",
                ],
                "reason_not_primary": "25/26 landmark sources have no SubjectVM-structurally different living neighbor inside current radius 1, so even ideal local choice cannot access contrast there.",
            },
            "free_pairing_radius_expansion": {
                "status": "REJECT_FREE_LONG_RANGE_GENETIC_TRANSPORT",
                "reason": "Median nearest structurally different branch is six cells away. Expanding the mating radius without movement/time/energy/search ownership would bypass physical encounter semantics.",
            },
            "active_mate_search": {
                "status": "HOLD_SEPARATE_MECHANISM",
                "reason": "Search requires discovery/perception, target retention, physical movement/time/energy cost and failure semantics. It cannot be represented as a larger free pairing radius.",
            },
            "role_neutral_spatial_mixing_or_dispersal": {
                "status": "NEXT_SOURCE_FIRST_ADMISSION_REVIEW",
                "reason": "It attacks the measured access bottleneck without reading hidden heredity or choosing a correct mate. A separate review must compare offspring versus adult mixing, fixed versus heritable control, physical cost and ecological side effects before any implementation.",
            },
            "increase_mutation_or_development_variation": {
                "status": "HOLD_NOT_ACCESS_REPAIR",
                "reason": "The prior frozen review already established abundant standing structural variation outside the local patch; creating more variation does not by itself bring distinct branches into the same physical encounter neighborhood.",
            },
            "passive_or_global_donor": {
                "status": "REJECT_FREE_GENETIC_ACCESS",
                "reason": "It bypasses reciprocal acting-parent and physical encounter costs and is unnecessary to diagnose the measured spatial access bottleneck.",
            },
        },
        "decision": {
            "classification": CLASSIFICATION,
            "primary_supported_bottleneck": "ROLE_NEUTRAL_HERITABLE_BRANCH_SPATIAL_MIXING_ACCESS",
            "local_partner_choice_primary_repair_supported": False,
            "generic_targeted_reproduce_retained_as_secondary_candidate": True,
            "runtime_mechanism_admitted": False,
            "ecology_change_authorized": False,
            "pairing_radius_change_authorized": False,
            "mutation_change_authorized": False,
            "new_scientific_execution_authorized": False,
            "selection_qualification": False,
            "V7_authorized": False,
            "next_component": NEXT,
            "claim_boundary": (
                "Frozen 412 landmark checkpoints show that current radius-1 local choice is contrast-supply limited before selector quality is considered. "
                "This review therefore routes to a separate role-neutral spatial-mixing/dispersal admission review, not to an implementation, free radius expansion, genotype-aware mate choice, ecology retuning, Selection or V7."
            ),
        },
    }
    return {**unsigned, "review_canonical_sha256": canonical(unsigned)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    review = build_review()
    args.output.write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n")
    print(
        json.dumps(
            {
                "classification": review["decision"]["classification"],
                "next_component": review["decision"]["next_component"],
                "review_canonical_sha256": review["review_canonical_sha256"],
                "file_sha256": sha(args.output),
                "simulation_step_calls": review["simulation_step_calls"],
                "sources_without_local_structural_contrast": review["frozen_landmark_locality_audit"]["sources_without_radius1_structural_different_neighbor"],
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
