from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent

SOURCES: dict[str, tuple[str, ...]] = {
    "src/se/execution.py": (
        "accepted_reproduce_rows = candidates[: snapshot.free_slot_count]",
        "accepted_parents = intents.carrier_index[accepted_reproduce_rows]",
        "birth_requests = BirthRequestPlan(",
    ),
    "src/se/env/spatial.py": (
        "def sample_partners(",
        "[(-1, -1), (0, -1), (1, -1), (-1, 0), (0, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]",
        "stream=Stream.NEIGHBOR_SAMPLE",
    ),
    "src/se/information.py": (
        "partner_mask = partners >= 0",
        "partner_mask[:, draw] &= received",
    ),
    "src/se/runtime/reproduction.py": (
        "return investment + float(cfg.entities.reproduction_cost)",
        "return cost + float(cfg.entities.reproduction_parent_reserve)",
    ),
    "src/se/evolution/lifecycle.py": (
        'GENETIC_PARENTAGE_SCHEMA = "canonical-two-parent-genetic-parentage-v1"',
        "genetic_parentage: GeneticParentagePlan | None = None",
        "genetic parentage size must match birth requests",
    ),
    "src/se/runtime/state.py": (
        "self.genetic_parent_count = np.zeros(cap, dtype=np.uint8)",
        "self.genetic_parent_entity_ids = np.zeros((cap, 2), dtype=np.uint64)",
    ),
    "src/se/evolution/progress.py": (
        "lineage_ids: np.ndarray",
        "accepted_parent_indices: np.ndarray",
    ),
}

DENSITY_EXAMPLES = (
    {"label": "mvp-short-replay-like", "entities": 256, "grid_x": 32, "grid_y": 32},
    {"label": "subject-vm-sparse-40", "entities": 40, "grid_x": 64, "grid_y": 64},
    {"label": "subject-vm-sparse-64", "entities": 64, "grid_x": 64, "grid_y": 64},
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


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


def _density_examples() -> list[dict[str, Any]]:
    result = []
    for item in DENSITY_EXAMPLES:
        entities = int(item["entities"])
        cells = int(item["grid_x"]) * int(item["grid_y"])
        expected_other_entities = (entities - 1) * 9.0 / cells
        result.append(
            {
                **item,
                "neighborhood_cells": 9,
                "uniform_random_expected_other_entities_in_3x3": expected_other_entities,
                "interpretation": "all-entity density upper context only; accepted REPRODUCE actors are a stricter subset",
            }
        )
    return result


def build_review() -> dict[str, Any]:
    review: dict[str, Any] = {
        "schema": "subjectevolution-natural-coparent-admission-review-v1",
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_supply_runs": 0,
        "source_audit": _source_audit(),
        "density_context": _density_examples(),
        "current_boundary": {
            "production_birth_default": "single-parent",
            "explicit_two_parent_birth_abi": True,
            "production_genetic_parentage_producer": False,
            "legacy_lineage_id_valid_for_recombinant_ancestry_claim": False,
        },
        "candidate_ranking": [
            {
                "id": "reciprocal-accepted-reproduce-local-pairing",
                "decision": "ADMIT_FOR_OPPORTUNITY_AUDIT_BEFORE_RUNTIME_INTEGRATION",
                "reason": "Pairs only actors already paying ordinary reproduction cost for their own accepted births; preserves birth count and per-request cost while opening horizontal allele composition without a free genetic donor or semantic mate selector.",
            },
            {
                "id": "passive-local-eligible-donor",
                "decision": "HOLD",
                "reason": "Raises supply but gives a non-acting donor genetic credit unless a new asymmetric cost/arbitration contract is invented; risks selection toward waiting to be sampled rather than emitting REPRODUCE.",
            },
            {
                "id": "explicit-mutual-mate-target-or-consent",
                "decision": "HOLD_LATER",
                "reason": "Adds a new coordination/action/target-selection problem before basic horizontal composition is qualified and may square the behavioral opportunity requirement.",
            },
            {
                "id": "social-relation-or-knowledge-selected-mate",
                "decision": "HOLD_LATER",
                "reason": "Would couple heredity to social/knowledge semantics and contaminate the separate structured-knowledge emergence line.",
            },
            {
                "id": "global-random-or-semantic-genetic-distance-mate",
                "decision": "REJECT_FIRST_IMPLEMENTATION",
                "reason": "Either removes physical locality or introduces designer similarity/fitness semantics directly into genetic exchange.",
            },
        ],
        "admitted_reciprocal_contract": {
            "name": "role-neutral local reciprocal accepted-reproduction pairing",
            "pairing_stage": "after ordinary reproduction eligibility and capacity acceptance, before genetic parentage materialization",
            "physical_locality": "periodic 3x3 spatial-cell neighborhood (wrapped Chebyshev cell distance <= 1), reusing geometry but not policy.partner_samples or information detection",
            "pair_members": "distinct accepted REPRODUCE actors only",
            "one_to_one_per_tick": True,
            "lineage_filter": False,
            "genotype_similarity_filter": False,
            "fitness_filter": False,
            "query_goal_probe_filter": False,
            "paired_birth_count_change": 0,
            "paired_request_cost_change": 0,
            "unpaired_birth_semantics": "remain ordinary single-parent births",
            "pair_children": "each accepted request still produces its own child; paired requests share the same two genetic parents but child-specific recombination identity remains independent",
            "selection_interpretation": "facultative local reciprocal recombination, not obligate sexual reproduction and not mate preference",
            "runtime_integration_authorized_now": False,
        },
        "cost_review": {
            "ordinary_primary_energy_fertility_cost": "unchanged per accepted REPRODUCE request",
            "new_second_parent_energy_cost": "none because the second genetic parent is itself an independently accepted REPRODUCE actor paying its own ordinary birth cost",
            "new_second_parent_fertility_cost": "none beyond that actor's own existing 0.5 fertility debit",
            "search_energy_cost": "not introduced for passive local encounter; no active search/radius capability is admitted",
            "compute_cost": "world bookkeeping only in the first pairing planner; do not invent metabolic compute cost without a separate physical-compute contract",
            "recombination_load": "retain E1 mechanical compatibility/nonviable load exactly; no retry-until-valid or semantic repair",
            "warning": "If future active mate search, extended radius, preference or passive donors are admitted, their additional physical/resource costs require a separate mechanism review.",
        },
        "abi_gap": {
            "mixed_single_and_two_parent_births_required": True,
            "current_v1_plan_supports_mixed_batch": False,
            "required_future_change": "add backward-compatible mixed 1/2-parent parentage representation before natural pairing integration; do not force unpaired births into artificial two-parent pairs",
        },
        "ancestry_measurement": {
            "legacy_lineage_id": "compatibility-only; forbidden as recombinant heredity/Selection estimator",
            "immediate_parentage_sidecar": "sufficient for per-birth parent identity but not long-horizon ancestry after parent death",
            "per_birth_genetic_credit": "clonal parent=1.0; recombinant parents=0.5 each",
            "reciprocal_pair_credit_conservation": "two paired births give each of the two parents total expected genetic-parent credit 1.0, matching one clonal birth per actor",
            "long_horizon_requirement": "use an observer/event lineage or tracked-founder ancestry coefficients; do not infer recombinant descent from legacy lineage_id",
        },
        "opportunity_gate": {
            "required_before_runtime_pairing": True,
            "next_action": "preregister ordinary-world local reciprocal accepted-REPRODUCE opportunity audit with recombination OFF",
            "read_only_observation": "snapshot stable entity cell identities before each Simulation.step, then read last_birth_allocation accepted parent identities after the step",
            "primary_metrics": [
                "accepted_reproduction_actor_ticks",
                "local_accepted_reproduction_pair_edges",
                "pairable_accepted_actor_ticks",
                "canonical_one_to_one_pair_count",
                "pairable_fraction_of_accepted_births",
                "ticks_with_at_least_one_pair",
                "same_vs_different legacy-lineage pair counts as descriptive sidecar only",
            ],
            "interpretation": "If opportunity is negligible, do not widen mate radius or admit passive donors result-first; review population density/spatial scale/environment first, then active search only if independently justified.",
        },
        "selection_and_knowledge_boundary": {
            "selection_qualification": False,
            "V7_authorized": False,
            "knowledge_propagation_changed": False,
            "source_recall_exact_match_changed": False,
        },
    }
    canonical = json.dumps(review, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    review["canonical_sha256"] = hashlib.sha256(canonical).hexdigest()
    return review


def main() -> None:
    review = build_review()
    path = STUDY / "review.json"
    path.write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "schema": review["schema"],
        "canonical_sha256": review["canonical_sha256"],
        "candidate_decisions": {row["id"]: row["decision"] for row in review["candidate_ranking"]},
        "density_context": review["density_context"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
