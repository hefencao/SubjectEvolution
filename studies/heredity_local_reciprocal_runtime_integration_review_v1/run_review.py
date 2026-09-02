from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
RESULT_SUMMARY = ROOT / "studies/heredity_local_reciprocal_reproduction_opportunity_v1/result_summary.json"
E3_DOC = ROOT / "docs/迭代/v0.473_sparse_mixed_genetic_parentage_birth_abi_ancestry_event工程实现.md"
PAIRING_SCHEMA = "local-reciprocal-accepted-reproduce-hash-greedy-v1"
E3_COMMIT = "2af33e74330d8f3c21ee497f29d525bd0a9658ef"
RESULT_SUMMARY_FILE_SHA256 = "f5c14cb30692dcbfc64498fc8b2a2fb58b82beb19505303026fa2ac1a1e87b3e"
RESULT_SUMMARY_CANONICAL_SHA256 = "4b3c9a96cfe272e4176c4ef926919ef32b00bba9724dec105b4ef80f8422e8b5"
E3_DOC_FILE_SHA256 = "a3c6636aceaa4f87d8c1e20c6b60b3972de8d53f3ff848301fa7a3007f7ae4d9"

SOURCES: dict[str, tuple[str, ...]] = {
    "src/se/execution.py": (
        "accepted_reproduce_rows = candidates[: snapshot.free_slot_count]",
        "resolutions.energy_cost[accepted_reproduce_rows] = accepted_cost",
        "birth_requests = BirthRequestPlan(",
    ),
    "src/se/runtime/sim.py": (
        "birth_requests = resolution_plan.birth_requests",
        "birth_allocation = plan_birth_allocations(",
        "self.last_birth_allocation = birth_allocation",
        "inherit_subject_vm_births_from_allocation(self, birth_allocation, accepted_parents, newborns)",
    ),
    "src/se/cfg.py": (
        "class EntityConfig:",
        'reproduction_capacity_arbitration: str = "stable-id-v1"',
    ),
    "src/se/config_identity.py": (
        'entities = result.get("entities", {})',
        "strip_checkpoint_inactive_extensions",
    ),
    "src/se/evolution/lifecycle.py": (
        "genetic_parentage: GeneticParentagePlan | None = None",
        "birth_request_indices: np.ndarray | None = None",
        "genetic_parentage_request_indices(",
    ),
    "src/se/runtime/birth_ancestry.py": (
        "class BirthAncestryEventBatch:",
        "def materialize_birth_ancestry_events(",
        "physical_parent_entities",
    ),
    "studies/heredity_local_reciprocal_reproduction_opportunity_v1/contract.py": (
        f'PAIRING_SCHEMA = "{PAIRING_SCHEMA}"',
        '"no_posthoc_threshold": True',
    ),
    "studies/heredity_local_reciprocal_reproduction_opportunity_v1/run_audit.py": (
        "def _is_local(",
        "def _edge_key(",
        "for key,a,b in sorted(edges):",
        '"runtime_pairing_authorized":False',
    ),
}


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def source_token_audit() -> dict[str, Any]:
    rows: dict[str, Any] = {}
    for relative, tokens in SOURCES.items():
        path = ROOT / relative
        text = path.read_text(encoding="utf-8")
        missing = [token for token in tokens if token not in text]
        if missing:
            raise AssertionError(f"{relative} missing review source tokens: {missing}")
        rows[relative] = {
            "sha256": _sha256(path),
            "required_token_count": len(tokens),
            "missing_tokens": missing,
        }
    return rows


def frozen_dependencies() -> dict[str, Any]:
    if _sha256(RESULT_SUMMARY) != RESULT_SUMMARY_FILE_SHA256:
        raise AssertionError("v0.471 result summary file identity drifted")
    result = json.loads(RESULT_SUMMARY.read_text(encoding="utf-8"))
    stored = result.pop("summary_sha256")
    if stored != RESULT_SUMMARY_CANONICAL_SHA256 or _canonical_sha256(result) != stored:
        raise AssertionError("v0.471 result summary canonical identity drifted")
    if _sha256(E3_DOC) != E3_DOC_FILE_SHA256:
        raise AssertionError("E3 implementation owner identity drifted")
    primary = result["contexts"]["natural-subjectvm-inheritance-baseline"]
    return {
        "e3_commit": E3_COMMIT,
        "e3_doc_file_sha256": E3_DOC_FILE_SHA256,
        "result_summary_file_sha256": RESULT_SUMMARY_FILE_SHA256,
        "result_summary_canonical_sha256": RESULT_SUMMARY_CANONICAL_SHA256,
        "primary_classification": result["primary_classification"],
        "primary_accepted_actor_ticks": primary["accepted_reproduction_actor_ticks"],
        "primary_pairable_actor_ticks": primary["pairable_accepted_actor_ticks"],
        "primary_canonical_pairs": primary["canonical_one_to_one_pair_count"],
        "primary_pair_ticks": primary["ticks_with_at_least_one_canonical_pair"],
        "primary_positive_seeds": primary["seeds_with_at_least_one_pair"],
        "posthoc_adequacy_threshold": False,
    }


def build_review() -> dict[str, Any]:
    review: dict[str, Any] = {
        "schema": "subjectevolution-local-reciprocal-runtime-integration-review-v1",
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_supply_runs": 0,
        "runtime_changes": 0,
        "source_audit": source_token_audit(),
        "frozen_dependencies": frozen_dependencies(),
        "insertion_candidates": [
            {
                "id": "inside-action-conflict-resolver-before-or-during-capacity-arbitration",
                "decision": "REJECT",
                "reason": "Would couple genetic pairing to ordinary eligibility/capacity/cost arbitration and duplicate CPU/GPU conflict-resolver semantics.",
            },
            {
                "id": "post-resolver-pre-birth-allocation-pure-request-transformer",
                "decision": "ADMIT_ENGINEERING",
                "reason": "Accepted births, physical parents, capacity provenance and ordinary cost are already frozen while sparse genetic parentage can still be attached before lifecycle allocation/commit validation.",
            },
            {
                "id": "post-birth-allocation-parentage-rewrite",
                "decision": "REJECT",
                "reason": "BirthAllocationPlan should remain a deterministic allocation of already-final BirthRequest semantics rather than become a second parentage arbitration surface.",
            },
            {
                "id": "post-commit-genetic-parentage-rewrite",
                "decision": "REJECT",
                "reason": "Entity genotype and SubjectVM inheritance have already committed; post-commit pairing cannot be transactional.",
            },
        ],
        "admitted_producer_contract": {
            "component": "pure post-resolver/pre-allocation BirthRequestPlan transformer",
            "config_owner": "entities.reproduction_genetic_exchange_schema",
            "config_default": "disabled",
            "enabled_schema": PAIRING_SCHEMA,
            "additional_radius_parameter": False,
            "pair_probability_parameter": False,
            "mate_preference_parameter": False,
            "disabled_config_identity_stripped": True,
            "enabled_requires_periodic_world": True,
            "input_births": "only already accepted ordinary REPRODUCE requests",
            "input_cells": "authoritative active/cell snapshot used by the same conflict-resolution tick",
            "output": "new BirthRequestPlan with the same physical request arrays/capacity provenance and a sparse GeneticParentagePlan override for paired request rows only",
            "existing_genetic_parentage_when_enabled": "fail closed; do not overwrite or merge implicit precedence",
            "no_pair": "valid unchanged all-single-parent request plan",
            "disabled": "return the ordinary request plan without genetic parentage changes",
        },
        "pairing_contract": {
            "schema": PAIRING_SCHEMA,
            "locality": "periodic wrapped Chebyshev cell distance <= 1 (fixed 3x3 neighborhood)",
            "candidate_actor_set": "distinct physical parents of already accepted REPRODUCE birth requests",
            "edge_key": "sha256(f'{schema}:{run_seed}:{tick}:{min_entity_id}:{max_entity_id}')",
            "matching": "sort every unordered local edge by edge-key hex digest and greedily accept disjoint edges",
            "role_neutral": True,
            "lineage_filter": False,
            "genotype_filter": False,
            "fitness_filter": False,
            "social_filter": False,
            "knowledge_filter": False,
            "goal_or_query_filter": False,
            "policy_partner_samples_used": False,
            "stable_id_used_as_preference": False,
            "stable_id_role": "edge identity only; hash key fixes a stateless total order rather than preferring low/high IDs",
            "runtime_enumeration": "spatial-cell buckets enumerate the same local edge set in O(n+E) expected work; global hash sort + greedy matching preserves the frozen output",
            "reference_parity": "tests must exact-match the frozen exhaustive all-unordered-pairs reference across periodic wrap, collisions, input permutations and multi-edge conflict cases",
            "worst_case": "E may still be quadratic when many accepted actors occupy the same/neighboring cells; this is real mechanism density cost, not hidden by changing the schema",
        },
        "birth_and_cost_contract": {
            "birth_count_changed": False,
            "accepted_request_rows_changed": False,
            "physical_parent_rows_changed": False,
            "physical_parent_position_endowment_owner_changed": False,
            "capacity_arbitration_changed": False,
            "resolution_energy_cost_changed": False,
            "ordinary_parent_energy_debit_changed": False,
            "ordinary_parent_fertility_debit_changed": False,
            "passive_donor": False,
            "paired_actor_existing_births_preserved": True,
            "paired_children_genetic_parent_set": "same canonical pair for both accepted birth requests",
            "unpaired_births": "remain exact single-parent",
            "additional_mate_search_energy": 0.0,
            "additional_second_parent_surcharge": 0.0,
        },
        "failure_contract": {
            "duplicate_accepted_parent_identity": "fail closed before BirthAllocation/world mutation",
            "accepted_parent_missing_from_active_cell_snapshot": "fail closed before BirthAllocation/world mutation",
            "invalid_or_nonperiodic_enabled_geometry": "config/producer validation failure",
            "preexisting_genetic_parentage_when_natural_producer_enabled": "fail closed rather than overwrite",
            "zero_births": "valid unchanged plan",
            "zero_local_pairs": "valid unchanged plan",
            "pairing_output_invalid_sparse_indices_or_parent_ids": "existing BirthRequest/BirthAllocation validation fails before world mutation",
        },
        "ancestry_observer_contract": {
            "materializer": "materialize_birth_ancestry_events",
            "event_fact_source": "committed BirthAllocationPlan plus registered child subject IDs",
            "simulation_endpoint": "last_birth_ancestry_events",
            "materialization_order": "after child BODY subject registration and successful explicit heredity dispatch, before later end-of-tick consumers can reclaim child slots",
            "reset_on_no_birth": True,
            "checkpoint_clone_semantics": "preserve like last_birth_allocation; older checkpoints restore an empty event batch at the checkpoint tick",
            "legacy_lineage_id_used": False,
            "selection_progress_consumes_event": False,
            "persistent_unbounded_ancestry_dag": False,
        },
        "admission": {
            "producer_engineering_admitted": True,
            "next_engineering": "ENGINEER_DEFAULT_OFF_LOCAL_RECIPROCAL_ACCEPTED_REPRODUCTION_PAIRING_PRODUCER",
            "planned_engineering_version": "0.276.0",
            "new_mechanism": True,
            "shared_runtime_and_config_change": True,
            "bounded_full_required": True,
            "scientific_runtime_activation_authorized": False,
            "reason": "The frozen ordinary-world panel establishes nonzero primary opportunity without an adequacy threshold, and E3 FULL closes the mixed-parentage/provenance prerequisites. A default-off exact producer can therefore be engineered and validated independently of any fitness claim; activation and scientific interpretation remain a later preregistered unit.",
        },
        "boundaries": {
            "posthoc_supply_threshold": False,
            "pairing_radius_changed": False,
            "population_density_changed": False,
            "world_geometry_changed": False,
            "passive_or_global_donor": False,
            "active_mate_search_or_preference": False,
            "semantic_social_knowledge_fitness_goal_pairing": False,
            "selection_qualification": False,
            "V7_authorized": False,
            "recombination_fitness_claim": False,
            "knowledge_propagation_changed": False,
        },
    }
    review["canonical_sha256"] = _canonical_sha256(review)
    return review


def main() -> None:
    review = build_review()
    output = STUDY / "review.json"
    output.write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "schema": review["schema"],
        "canonical_sha256": review["canonical_sha256"],
        "insertion": next(x["id"] for x in review["insertion_candidates"] if x["decision"] == "ADMIT_ENGINEERING"),
        "pairing_schema": review["pairing_contract"]["schema"],
        "next_engineering": review["admission"]["next_engineering"],
        "scientific_runtime_activation_authorized": review["admission"]["scientific_runtime_activation_authorized"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
