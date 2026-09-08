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
V0842 = ROOT / "studies/cognition_subject_vm_post86d_parameterized_operation_role_drive_cohistory_attribution_v1/preflight.json"
EXPECTED_V0838 = "4453184394bcb6e197c43e3ac6ac4195f24e46a0c5c4d133abe1130f28b7db7d"
EXPECTED_V0842 = "9c9f2cd1c6191cbd27d9190f64c812ff2b6199072af9ebcaa93cf29c8e433e57"
SCHEMA = "se-post86d-parameterized-operation-post-triple-opportunity-review-v1"
NEXT = "PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_PARAMETERIZED_OPERATION_POST_TRIPLE_OWNER_OPPORTUNITY_GRID"
LINEAGES = 1024
GENERATIONS = 256
BIRTHS = LINEAGES * GENERATIONS
OWNER_P = 0.01
ENTITY_BASE = 8_440_000_000
SUBJECT_BASE = 18_440_000_000


def _load_exact(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    unsigned = dict(value)
    got = unsigned.pop("canonical_sha256", None)
    if got != expected or canonical_sha256(unsigned) != expected:
        raise RuntimeError(f"canonical drift: {path}")
    return value


def _expected_ge(n: int, minimum: int) -> float:
    return LINEAGES * sum(
        math.comb(n, k) * OWNER_P**k * (1.0 - OWNER_P) ** (n - k)
        for k in range(minimum, n + 1)
    )


def build_review() -> dict[str, Any]:
    v838 = _load_exact(V0838, EXPECTED_V0838)
    v842 = _load_exact(V0842, EXPECTED_V0842)
    pair_post_hit_maturation = sum(
        int(summary["additional_owner_hits_before_first_functional_hist"].get("1", 0))
        for family, summary in v842["family_summary"].items()
        if family != "triple"
    )
    triple = v842["family_summary"]["triple"]
    owner_hist = v838["variation"]["owner_hit_histogram"]
    actual_ge6_128 = sum(int(count) for key, count in owner_hist.items() if int(key) >= 6)

    planning = {
        "prior_generations": 128,
        "new_generations": GENERATIONS,
        "prior_births": 1024 * 128,
        "new_births": BIRTHS,
        "expected_ge5_128": _expected_ge(128, 5),
        "expected_ge6_128": _expected_ge(128, 6),
        "expected_ge5_192": _expected_ge(192, 5),
        "expected_ge6_192": _expected_ge(192, 6),
        "expected_ge5_256": _expected_ge(256, 5),
        "expected_ge6_256": _expected_ge(256, 6),
        "expected_ge7_256": _expected_ge(256, 7),
        "fixed_before_new_outcome": True,
        "no_success_gate": True,
    }

    facts = {
        "v0838_exact": v838["canonical_sha256"] == EXPECTED_V0838,
        "v0842_exact": v842["canonical_sha256"] == EXPECTED_V0842,
        "pairwise_post_hit_functional_maturation_observed": pair_post_hit_maturation == 2,
        "triple_ever_structural_one": triple["lineages_ever_structural"] == 1,
        "triple_ever_functional_zero": triple["lineages_ever_functional"] == 0,
        "triple_first_structural_hit5": triple["first_structural_owner_hits_hist"] == {"5": 1},
        "triple_post_structural_owner_hit_zero": triple["lineages_with_post_structural_owner_hit"] == 0,
        "prior_exact128_actual_ge6_hits_zero": actual_ge6_128 == 0,
        "new256_expected_ge6_hits_materially_above_prior": planning["expected_ge6_256"] > 20.0 * planning["expected_ge6_128"],
        "new_identity_not_v0838_continuation": ENTITY_BASE != 8_380_000_000 and SUBJECT_BASE != 18_380_000_000,
        "new_grid_births_fixed262144": BIRTHS == 262_144,
        "production_owner_probability_unchanged": OWNER_P == 0.01,
        "no_mechanism_admitted": True,
    }

    options = {
        "extend_v0838_generation129_to256": {
            "decision": "REJECT_RESULT_RESCUE",
            "reason": "The exact v0.838 family was prospectively fixed at128 and already consumed as its estimand. Continuing its known triple witness would condition future mutation opportunity on the observed result.",
        },
        "standing_triple_local_mutation_assay": {
            "decision": "DEFER_AS_CONTROL",
            "reason": "Cloning lineage94's selected standing structure can answer local post-triple evolvability cheaply, but it changes the estimand from de-novo U0 cohistory to assisted standing variation. Pairwise post-hit maturation already proves generic later mutation can add drive, so this control is not the next primary.",
        },
        "new_identity_1024x256_post_triple_opportunity_grid": {
            "decision": "SELECT",
            "reason": "A new identity family preserves de-novo U0 evolution while doubling the prospectively fixed depth. The specific missing exposure is >=6 owner hits: one structural triple appeared on hit5 and had no later hit; the new fixed window raises expected >=6-hit lineages from about1.97 to46.37 without changing p=.01 or adding assistance.",
        },
        "binder_NGLK_GenomeOrganization_or_ABI_change": {
            "decision": "REJECT_NOT_ADMITTED",
            "reason": "All single roles and all pair families are already mechanically functional, and the only triple has not yet received any post-formation owner opportunity. No hard mechanism gap is identified.",
        },
        "binding_or_formal_D_reentry": {
            "decision": "DEFER",
            "reason": "A full generic parameterized token remains upstream of reference binding and task experience. Re-entering D now would repeat the same zero-attempt ambiguity.",
        },
    }

    contracts = {
        "new_identity_namespace": True,
        "entity_base_8440000000": ENTITY_BASE == 8_440_000_000,
        "subject_base_18440000000": SUBJECT_BASE == 18_440_000_000,
        "lineages_1024": LINEAGES == 1024,
        "generations_256": GENERATIONS == 256,
        "births_262144": BIRTHS == 262_144,
        "production_p001": OWNER_P == 0.01,
        "ordinary86d_legacy_flat_U0": True,
        "NGLK_off": True,
        "GenomeOrganization_off": True,
        "p0_exact_control": True,
        "same_identity_repeatability": True,
        "record_all_owner_hits_and_structural_role_history": True,
        "primary_post_triple_funnel": True,
        "record_first_structural_triple_generation_and_hits": True,
        "record_post_triple_owner_hit_opportunity": True,
        "record_triple_retention_loss_after_post_hit": True,
        "fresh_zero_functional_replay_for_contemporaneous_triple_states": True,
        "zero_plus_all_active_fixed8_full24d": True,
        "record_functional_triple_before_and_after_post_hit": True,
        "all_pairwise_static_counts_context_only": True,
        "zero_triple_or_zero_post_hit_valid": True,
        "no_result_based_extension": True,
        "no_reference_binding": True,
        "no_task_or_learning": True,
        "no_new_mechanism": True,
        "zero_Simulation": True,
        "zero_fresh_world": True,
        "no_shared_runtime_change": True,
        "D_transfer_G_selection_hold": True,
    }

    value: dict[str, Any] = {
        "schema": SCHEMA,
        "status": "POST_TRIPLE_OWNER_OPPORTUNITY_UNDEREXPOSED_NEW_IDENTITY_1024X256_GRID_SELECTED",
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "planning": planning,
        "identity_contract": {
            "entity_base": ENTITY_BASE,
            "subject_base": SUBJECT_BASE,
            "pre_freeze_history_collision_audit": False,
        },
        "options": options,
        "review_contracts": contracts,
        "review_contract_passed": sum(map(bool, contracts.values())),
        "review_contract_total": len(contracts),
        "decision": {
            "next_p0": NEXT,
            "primary_estimand": "de-novo U0 structural triple -> subsequent topology-owner hit opportunity -> retained/lost triple -> fresh-zero same-tick functional triple",
            "new_grid_authorized": True,
            "old_grid_extension_authorized": False,
            "standing_triple_assay_primary": False,
            "new_mechanism_admitted": False,
            "formal_D_reentry": False,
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
        raise RuntimeError("v0.843 must remain zero Simulation/fresh")


def main() -> None:
    value = build_review()
    validate_review(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": value["status"],
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "contracts": f"{value['review_contract_passed']}/{value['review_contract_total']}",
        "planning": value["planning"],
        "identity": value["identity_contract"],
        "selected": value["options"]["new_identity_1024x256_post_triple_opportunity_grid"],
        "next": value["next_component"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
