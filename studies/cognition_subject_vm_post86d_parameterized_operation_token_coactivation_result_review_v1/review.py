from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "review.json"
V0838 = ROOT / "studies/cognition_subject_vm_post86d_parameterized_operation_role_cohistory_grid_v1/preflight.json"
V0840 = ROOT / "studies/cognition_subject_vm_post86d_parameterized_operation_token_coactivation_replay_v1/preflight.json"
EXPECTED_V0838 = "4453184394bcb6e197c43e3ac6ac4195f24e46a0c5c4d133abe1130f28b7db7d"
EXPECTED_V0840 = "8b70a5059b0e87e328c9cac02949cab7a665a405ebfd4216a0bf2d124d21c534"
SCHEMA = "se-post86d-parameterized-operation-token-coactivation-result-review-v1"
NEXT = "PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_PARAMETERIZED_OPERATION_ROLE_DRIVE_COHISTORY_ATTRIBUTION"

PAIR_STATIC_KEYS = {
    "action_target": "action_target_pair_sources",
    "action_argument": "action_argument_pair_sources",
    "target_argument": "target_argument_pair_sources",
}
PAIR_FUNCTIONAL_KEYS = {
    "action_target": "action_target_pair",
    "action_argument": "action_argument_pair",
    "target_argument": "target_argument_pair",
}


def _load_exact(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    unsigned = dict(value)
    got = unsigned.pop("canonical_sha256", None)
    if got != expected or canonical_sha256(unsigned) != expected:
        raise RuntimeError(f"canonical drift: {path}")
    return value


def _first_nonzero(records: list[dict[str, Any]], key: str) -> int | None:
    for record in records:
        if int(record["role_profile"][key]) > 0:
            return int(record["generation"])
    return None


def _binomial_expected(n: int, minimum: int) -> float:
    p = 0.01
    tail = sum(
        math.comb(n, k) * p**k * (1.0 - p) ** (n - k)
        for k in range(minimum, n + 1)
    )
    return 1024.0 * tail


def build_review() -> dict[str, Any]:
    v838 = _load_exact(V0838, EXPECTED_V0838)
    v840 = _load_exact(V0840, EXPECTED_V0840)
    records = v838["variation"]["generation_records"]
    final_roles = v838["variation"]["final_role_profile"]
    replay_counts = v840["replay"]["condition_endpoint_counts"]["any_mechanical"]

    static_first = {
        family: _first_nonzero(records, key)
        for family, key in PAIR_STATIC_KEYS.items()
    }
    static_first["triple"] = _first_nonzero(records, "action_argument_target_triple_sources")
    static_drop_counts = {
        family: sum(
            int(records[i + 1]["role_profile"][key]) < int(records[i]["role_profile"][key])
            for i in range(len(records) - 1)
        )
        for family, key in {**PAIR_STATIC_KEYS, "triple": "action_argument_target_triple_sources"}.items()
    }

    functional_endpoints: dict[str, list[dict[str, Any]]] = {}
    for family, key in PAIR_FUNCTIONAL_KEYS.items():
        functional_endpoints[family] = [
            {
                "endpoint": int(record["endpoint"]),
                "owner_hits": int(record["owner_hits"]),
                "active_input_ports": list(map(int, record["active_input_ports"])),
                "single_any": bool(record["single_any"][key]),
                "all_active": bool(record["all_active"][key]),
            }
            for record in v840["replay"]["endpoint_records"]
            if bool(record["any_mechanical"][key])
        ]
    endpoint_sets = {family: {x["endpoint"] for x in rows} for family, rows in functional_endpoints.items()}
    disjoint = not (
        endpoint_sets["action_target"] & endpoint_sets["action_argument"]
        or endpoint_sets["action_target"] & endpoint_sets["target_argument"]
        or endpoint_sets["action_argument"] & endpoint_sets["target_argument"]
    )

    facts = {
        "v0838_exact": v838["canonical_sha256"] == EXPECTED_V0838,
        "v0840_exact": v840["canonical_sha256"] == EXPECTED_V0840,
        "single_role_action_positive": replay_counts["action_positive"] == 77,
        "single_role_argument_positive": replay_counts["argument_positive"] == 43,
        "single_role_target_positive": replay_counts["target_positive"] == 85,
        "all_three_pair_families_functional_positive": all(replay_counts[key] > 0 for key in PAIR_FUNCTIONAL_KEYS.values()),
        "strict_triple_zero": replay_counts["strict_triple"] == 0,
        "functional_pair_endpoint_sets_disjoint": disjoint,
        "static_action_target_first17": static_first["action_target"] == 17,
        "static_action_argument_first34": static_first["action_argument"] == 34,
        "static_target_argument_first55": static_first["target_argument"] == 55,
        "static_triple_first108": static_first["triple"] == 108,
        "structural_action_target_population_count_has_two_losses": static_drop_counts["action_target"] == 2,
        "other_pair_and_triple_population_counts_have_no_drops": all(static_drop_counts[k] == 0 for k in ("action_argument", "target_argument", "triple")),
        "functional_pair_owner_hits_span2_to5": min(x["owner_hits"] for rows in functional_endpoints.values() for x in rows) == 2 and max(x["owner_hits"] for rows in functional_endpoints.values() for x in rows) == 5,
        "v0838_ge5_owner_hits_nonzero_but_sparse": int(v838["variation"]["owner_hit_histogram"].get("5", 0)) == 12,
        "known_fixture_can_observe_strict_triple": all(v840["known_fixture"].values()),
        "no_mechanism_admitted": True,
    }

    planning = {
        "current128_expected_ge5_owner_hits": _binomial_expected(128, 5),
        "current128_actual_exact5_owner_hits": int(v838["variation"]["owner_hit_histogram"].get("5", 0)),
        "candidate192_expected_ge5_owner_hits": _binomial_expected(192, 5),
        "candidate256_expected_ge5_owner_hits": _binomial_expected(256, 5),
        "planning_only_not_authorized_extension": True,
        "reason_not_to_select_length_yet": "functional pair witnesses span2-5 owner hits, so a fixed owner-hit threshold for three-way coactivation is not identified by final-state counts alone",
    }

    options = {
        "new_longer_generic_grid_now": {
            "decision": "DEFER",
            "reason": "A longer new-identity grid could increase sparse opportunity, but v0.840 does not identify how structural pair formation matures into functional coactivation or what owner-hit scale is relevant. Choosing192/256 now would be weakly calibrated after observing triple zero.",
        },
        "select_five_pair_positive_endpoints_for_D_or_binding": {
            "decision": "REJECT_AS_PRIMARY",
            "reason": "The five pair-positive endpoints are diagnostic witnesses from three disjoint pair families, not a D-ready denominator and none has a full token triple.",
        },
        "force_connect_or_drive_missing_third_role": {
            "decision": "REJECT_MECHANISM_ASSISTANCE",
            "reason": "All three single roles and all three pair families already have generic functional supply; forcing the third leg would answer an assisted construction question rather than explain natural cohistory.",
        },
        "exact128_generation_role_drive_cohistory_attribution": {
            "decision": "SELECT",
            "reason": "Replay the already-frozen v0.838 history without extending it. At each generation retain all1024 structural denominator, and functionally replay only contemporaneously pair/triple-eligible structures under fresh-zero all-active mechanical drive. This measures static formation, functional maturation, first-positive generation and owner-hit count without new science/freshness.",
        },
        "natural_world_or_formal_D_reentry": {
            "decision": "DEFER",
            "reason": "Reference binding, task opportunity and natural context remain downstream of a full generic parameterized token; re-entering them now would conflate the current three-way cohistory cutoff.",
        },
    }

    contracts = {
        "replay_exact_v0838_128_generation_family_only": True,
        "no_generation_extension": True,
        "all1024_structural_denominator_each_generation": True,
        "functional_replay_conditioned_only_on_contemporaneous_structural_pair_or_triple_eligibility": True,
        "conditioning_is_attribution_not_prevalence_primary": True,
        "fresh_zero_dynamic_restore_each_functional_replay": True,
        "all_active_input_positive_unit_impulse": True,
        "zero_control": True,
        "fixed8_ticks": True,
        "same_tick_pair_and_triple_typing": True,
        "record_first_static_generation_and_owner_hits": True,
        "record_first_functional_generation_and_owner_hits": True,
        "record_retention_or_loss_across_generations": True,
        "no_reference_binding": True,
        "no_task_or_Learning": True,
        "zero_functional_triple_valid": True,
        "no_NGLK_or_GenomeOrganization": True,
        "no_operation_ABI_change": True,
        "zero_Simulation": True,
        "zero_fresh": True,
        "no_shared_runtime_change": True,
        "D_transfer_G_selection_hold": True,
    }

    value: dict[str, Any] = {
        "schema": SCHEMA,
        "status": "PAIRWISE_FUNCTIONAL_SUPPLY_POSITIVE_TRIPLE_ZERO_EXACT_COHISTORY_ATTRIBUTION_NEXT",
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "static_history": {
            "first_nonzero_generation": static_first,
            "population_count_drop_transitions": static_drop_counts,
            "final_counts": {family: int(final_roles[key]) for family, key in {**PAIR_STATIC_KEYS, "triple": "action_argument_target_triple_sources"}.items()},
        },
        "functional_pair_witnesses": functional_endpoints,
        "planning": planning,
        "options": options,
        "review_contracts": contracts,
        "review_contract_passed": sum(map(bool, contracts.values())),
        "review_contract_total": len(contracts),
        "decision": {
            "next_p0": NEXT,
            "scientific_question": "Across the already-fixed v0.838 128-generation U0 history, how often does contemporaneous structural pair/triple eligibility mature into same-tick functional coactivation, after how many owner hits, and is additional mutation after structural formation associated with functional maturation?",
            "new_grid_authorized": False,
            "new_mechanism_admitted": False,
            "formal_D_reentry": False,
            "shared_runtime_change": False,
        },
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "next_component": NEXT,
    }
    value["canonical_sha256"] = canonical_sha256(value)
    return value


def validate_review(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        raise RuntimeError(f"facts failed: {[k for k,v in value['source_facts'].items() if not v]}")
    if value["review_contract_passed"] != value["review_contract_total"]:
        raise RuntimeError("review contracts incomplete")
    if value["simulation_runs"] or value["simulation_step_calls"] or value["fresh_scientific_runs"]:
        raise RuntimeError("v0.841 must remain zero Simulation/fresh")


def main() -> None:
    value = build_review()
    validate_review(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": value["status"],
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "contracts": f"{value['review_contract_passed']}/{value['review_contract_total']}",
        "static": value["static_history"],
        "functional_pair_witnesses": value["functional_pair_witnesses"],
        "planning": value["planning"],
        "next": value["next_component"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
