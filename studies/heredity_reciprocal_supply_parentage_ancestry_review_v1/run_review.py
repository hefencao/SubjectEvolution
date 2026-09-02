from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
RESULT_SUMMARY = ROOT / "studies/heredity_local_reciprocal_reproduction_opportunity_v1/result_summary.json"

SOURCES: dict[str, tuple[str, ...]] = {
    "src/se/execution.py": (
        "accepted_reproduce_rows = candidates[: snapshot.free_slot_count]",
        "birth_requests = BirthRequestPlan(",
        "accepted_parents = intents.carrier_index[accepted_reproduce_rows]",
    ),
    "src/se/evolution/lifecycle.py": (
        'GENETIC_PARENTAGE_SCHEMA = "canonical-two-parent-genetic-parentage-v1"',
        "genetic_parentage: GeneticParentagePlan | None = None",
        "genetic parentage size must match birth requests",
    ),
    "src/se/runtime/state.py": (
        "self.genetic_parent_count = np.zeros(cap, dtype=np.uint8)",
        "self.genetic_parent_count[slots] = np.uint8(1 if genetic_parentage is None else 2)",
        "self.lineage_id[slots] = self.lineage_id[parents]",
    ),
    "src/se/runtime/birth_heredity.py": (
        "if genetic_parentage is None:",
        "inherit_recombined_births(",
        "allocation.requests.genetic_parentage",
    ),
    "src/se/runtime/sim.py": (
        "self.last_birth_allocation = birth_allocation",
        "self.subjects.register_bodies(",
        "self.evolution_progress.observe_reproduction_traits(",
    ),
    "src/se/evolution/progress.py": (
        "accepted_parent_indices: np.ndarray",
        "self.reproduction_parent_stable_id_counts",
        "lineage_ids: np.ndarray",
    ),
}

EXPECTED_RESULT_SUMMARY_FILE_SHA256 = "f5c14cb30692dcbfc64498fc8b2a2fb58b82beb19505303026fa2ac1a1e87b3e"
EXPECTED_RESULT_SUMMARY_CANONICAL_SHA256 = "4b3c9a96cfe272e4176c4ef926919ef32b00bba9724dec105b4ef80f8422e8b5"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()


def _source_audit() -> dict[str, Any]:
    rows: dict[str, Any] = {}
    for relative, tokens in SOURCES.items():
        path = ROOT / relative
        text = path.read_text(encoding="utf-8")
        missing = [token for token in tokens if token not in text]
        if missing:
            raise AssertionError(f"{relative} missing source tokens: {missing}")
        rows[relative] = {
            "sha256": _sha256(path),
            "required_token_count": len(tokens),
            "missing_tokens": missing,
        }
    return rows


def _result_facts() -> dict[str, Any]:
    if _sha256(RESULT_SUMMARY) != EXPECTED_RESULT_SUMMARY_FILE_SHA256:
        raise AssertionError("v0.471 tracked result summary file identity drifted")
    summary = json.loads(RESULT_SUMMARY.read_text(encoding="utf-8"))
    stored = summary.pop("summary_sha256")
    if stored != EXPECTED_RESULT_SUMMARY_CANONICAL_SHA256 or _canonical_sha256(summary) != stored:
        raise AssertionError("v0.471 tracked result summary canonical identity drifted")
    primary = summary["contexts"]["natural-subjectvm-inheritance-baseline"]
    auxiliary = summary["contexts"]["ordinary-dense-replay-encounter-scale"]
    return {
        "result_summary_file_sha256": EXPECTED_RESULT_SUMMARY_FILE_SHA256,
        "result_summary_canonical_sha256": EXPECTED_RESULT_SUMMARY_CANONICAL_SHA256,
        "primary_classification": summary["primary_classification"],
        "primary_accepted_actor_ticks": primary["accepted_reproduction_actor_ticks"],
        "primary_canonical_pairs": primary["canonical_one_to_one_pair_count"],
        "primary_pairable_actor_ticks": primary["pairable_accepted_actor_ticks"],
        "primary_pairable_fraction": primary["pairable_fraction_of_accepted_births"],
        "primary_pair_ticks": primary["ticks_with_at_least_one_canonical_pair"],
        "primary_positive_seed_count": primary["seeds_with_at_least_one_pair"],
        "primary_total_ticks": 8 * 256,
        "auxiliary_accepted_actor_ticks": auxiliary["accepted_reproduction_actor_ticks"],
        "auxiliary_canonical_pairs": auxiliary["canonical_one_to_one_pair_count"],
        "auxiliary_pairable_fraction": auxiliary["pairable_fraction_of_accepted_births"],
        "auxiliary_pair_ticks": auxiliary["ticks_with_at_least_one_canonical_pair"],
        "auxiliary_positive_seed_count": auxiliary["seeds_with_at_least_one_pair"],
        "no_posthoc_adequacy_threshold": True,
    }


def build_review() -> dict[str, Any]:
    facts = _result_facts()
    review: dict[str, Any] = {
        "schema": "subjectevolution-reciprocal-supply-mixed-parentage-ancestry-review-v1",
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_supply_runs": 0,
        "runtime_changes": 0,
        "source_audit": _source_audit(),
        "frozen_result_facts": facts,
        "supply_scale_interpretation": {
            "primary_zero_explanation_closed": True,
            "primary_nonzero_is_not_adequacy_qualification": True,
            "primary_sparse_is_descriptive_only": True,
            "posthoc_pair_frequency_threshold_allowed": False,
            "radius_expansion_admitted": False,
            "passive_or_global_donor_admitted": False,
            "environment_retuning_admitted_from_this_result": False,
            "engineering_prerequisites_admitted": True,
            "reason": "The frozen primary classification is nonzero, while only 4/358 accepted actor-ticks are pairable and pair opportunity appears in 1/8 seeds and 2/2048 ticks. This scale motivates sparse representation and explicit measurement, but cannot be converted into a posthoc sufficiency threshold.",
        },
        "mixed_parentage_candidates": [
            {
                "id": "dense-parent-count-with-zero-or-sentinel-second-parent",
                "decision": "REJECT",
                "reason": "Touches every birth, expands the default path, and risks conflating absence with a fake parent identity.",
            },
            {
                "id": "python-optional-parent-object-per-birth",
                "decision": "REJECT_FIRST_IMPLEMENTATION",
                "reason": "Object-heavy variable per-row representation weakens vectorized deterministic data-plane semantics and future parallel compilation.",
            },
            {
                "id": "sparse-request-indexed-two-parent-override-sidecar",
                "decision": "ADMIT_ENGINEERING",
                "reason": "Only recombinant requests carry two-parent identities; all other accepted requests retain the exact ordinary single-parent contract without sentinels or forced mates.",
            },
        ],
        "admitted_mixed_parentage_contract": {
            "representation": "sparse request-indexed two-parent override sidecar",
            "sidecar_cardinality": "k recombinant requests out of N accepted birth requests",
            "request_indices": "unique in-range BirthRequestPlan row indices, canonical ascending order",
            "parent_pair_identity": "canonical complete (entity_id, subject_id, dense-row) parent pairs; no independent sorting of identity fields",
            "single_parent_rows": "complement of sparse request indices; exact existing physical/genetic-parent semantics",
            "default_none_semantics": "exact historical all-single-parent path",
            "full_two_parent_batch": "representable as request indices 0..N-1",
            "zero_identity_sentinel": False,
            "force_unpaired_second_parent": False,
            "physical_parent_cost_position_endowment_owner_changed": False,
            "natural_pairing_producer_added": False,
            "runtime_pairing_authorized": False,
        },
        "ancestry_candidates": [
            {
                "id": "reinterpret-legacy-lineage-id",
                "decision": "REJECT",
                "reason": "lineage_id follows the physical parent and cannot represent recombinant genetic contribution.",
            },
            {
                "id": "resident-unbounded-full-ancestry-dag",
                "decision": "REJECT_FIRST_IMPLEMENTATION",
                "reason": "Introduces unbounded historical memory and checkpoint growth when the committed birth event already contains sufficient immediate provenance.",
            },
            {
                "id": "bounded-per-birth-ancestry-event-from-committed-allocation",
                "decision": "ADMIT_ENGINEERING",
                "reason": "BirthAllocationPlan already carries committed child entity identities plus physical/genetic parentage; child subject identity becomes available after body registration, so an observer can materialize exact per-birth provenance without owning all history in runtime state.",
            },
        ],
        "admitted_ancestry_contract": {
            "event_source": "committed BirthAllocationPlan plus registered child subject ids",
            "event_fields": [
                "tick",
                "child_entity_id",
                "child_subject_id",
                "genetic_parent_count",
                "genetic_parent_entity_ids[2]",
                "genetic_parent_subject_ids[2]",
            ],
            "single_parent_credit": [1.0, 0.0],
            "two_parent_credit": [0.5, 0.5],
            "legacy_lineage_id_role": "compatibility cohort only",
            "live_entity_parentage_role": "bounded immediate-parent cache, not arbitrary-depth ancestry owner",
            "persistent_runtime_ancestry_dag": False,
            "long_horizon_use": "stream birth events or recursively maintain explicitly preregistered tracked-founder ancestry coefficients in observers/studies",
            "selection_metrics_reinterpreted_now": False,
        },
        "engineering_admission": {
            "admitted": True,
            "next_component": "ENGINEER_SPARSE_MIXED_GENETIC_PARENTAGE_BIRTH_ABI_AND_ANCESTRY_EVENT",
            "new_mechanism": False,
            "generalization_basis": "Current v1 Birth ABI cannot represent a mixed batch without forcing valid unpaired births into fake two-parent semantics. Sparse overrides are task-independent and preserve exact default behavior; birth-event provenance is likewise generic and avoids a second ancestry owner.",
            "required_tests": [
                "mixed single/recombinant/single entity birth batch preserves parent counts and genotypes by request row",
                "duplicate/out-of-range sparse request indices fail before world mutation",
                "default genetic_parentage=None remains exact single-parent",
                "full-batch sparse indices remain equivalent to the existing all-two-parent semantics",
                "SubjectVM dispatch maps single and recombinant subsets to the correct children without choosing mates",
                "birth ancestry event materializer reports 1-parent and 2-parent provenance without reading lineage_id",
                "checkpoint/clone existing immediate parentage semantics remain exact",
            ],
            "full_validation_required": True,
            "engineering_version_epoch_required": True,
        },
        "boundaries": {
            "natural_pairing_producer": False,
            "pairing_radius_changed": False,
            "population_density_changed": False,
            "world_geometry_changed": False,
            "passive_or_global_donor": False,
            "semantic_social_knowledge_mate_selection": False,
            "recombination_fitness_claim": False,
            "selection_qualification": False,
            "V7_authorized": False,
            "knowledge_propagation_changed": False,
        },
    }
    review["canonical_sha256"] = _canonical_sha256(review)
    return review


def main() -> None:
    review = build_review()
    out = STUDY / "review.json"
    out.write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "schema": review["schema"],
        "canonical_sha256": review["canonical_sha256"],
        "mixed_parentage_decision": next(row["decision"] for row in review["mixed_parentage_candidates"] if row["id"].startswith("sparse-request")),
        "ancestry_decision": next(row["decision"] for row in review["ancestry_candidates"] if row["id"].startswith("bounded-per-birth")),
        "next_component": review["engineering_admission"]["next_component"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
