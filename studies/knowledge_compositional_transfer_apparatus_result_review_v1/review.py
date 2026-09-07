from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "review.json"
NEXT = "DESIGN_UNIFIED_SUBJECT_GRAPH_COMPOSITIONAL_KNOWLEDGE_DONOR_SOURCE_HEALTH"

EVIDENCE_IDS = {
    "learning": "EVID-SUBJECT-NN-GENERAL-LIFETIME-LEARNING-QUALIFICATION-PANEL",
    "immediate": "EVID-SUBJECT-KNOWLEDGE-POST-86D-IMMEDIATE-PACKET-CAUSAL-PANEL-ASSESSMENT",
    "readback": "EVID-SUBJECT-KNOWLEDGE-POST-86D-DEDICATED-EPISTEMIC-QUERY-READBACK-ENGINEERING",
    "apparatus": "EVID-SUBJECT-KNOWLEDGE-COMPOSITIONAL-TRANSFER-APPARATUS-PREFLIGHT",
}


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _evidence() -> dict[str, dict[str, Any]]:
    ledger = json.loads((ROOT / "state/evidence_ledger.json").read_text())["evidence"]
    by_id = {row["id"]: row for row in ledger}
    return {name: by_id[eid] for name, eid in EVIDENCE_IDS.items()}


def _design() -> dict[str, Any]:
    return json.loads(
        (ROOT / "studies/knowledge_compositional_transfer_qualification_design_v1/design.json").read_text()
    )


def build_review() -> dict[str, Any]:
    evidence = _evidence()
    design = _design()
    learning = evidence["learning"]
    immediate = evidence["immediate"]
    readback = evidence["readback"]
    apparatus = evidence["apparatus"]

    apparatus_findings = apparatus["findings"]
    immediate_findings = immediate["findings"]
    learning_result = str(learning["result"])
    readback_findings = readback["findings"]
    donor_contract = design["donor_source_qualification"]
    candidate_panel = design["experimental_unit"]["prospective_panel_shape_candidate"]

    facts = {
        "v0821_apparatus_facts_all_pass": apparatus_findings["source_facts"] == "19/19",
        "v0821_apparatus_contracts_all_pass": apparatus_findings["mechanical_contracts"] == "16/16",
        "v0821_world_steps_zero": int(apparatus_findings["simulation_step_calls"]) == 0,
        "general_lifetime_learning_is_development_qualified": learning["status"] == "GENERAL_ORDINARY_LIFETIME_LEARNING_DEVELOPMENT_QUALIFIED_REPEATABLE_ACROSS_FRESH_COHORTS",
        "general_learning_not_universal_source_supply": "evaluable=14/16; identified=5/14" in learning_result,
        "general_learning_claim_not_EF_specific": "general ordinary lifetime Learning" in learning["claim_boundary"],
        "immediate_received_content_penetration_robust": immediate_findings["classification"] == "ROBUST" and int(immediate_findings["token_content_support"]) == 16,
        "immediate_panel_does_not_qualify_semantic_reuse": "semantic correctness" in immediate["claim_boundary"],
        "readback_substrate_engineering_accepted": bool(readback_findings["accepted"]),
        "readback_natural_opportunity_not_qualified": "does not qualify natural query formation" in readback["claim_boundary"],
        "donor_source_qualification_is_required_by_design": bool(donor_contract["required"]),
        "donor_source_absence_is_valid_outcome": bool(donor_contract["source_absent_is_valid_outcome"]),
        "donor_training_horizon_must_be_fixed": bool(donor_contract["fixed_training_horizon"]),
        "donor_heldout_readout_required": bool(donor_contract["held_out_one_shot_readout"]),
        "donor_learning_cut_required": bool(donor_contract["pretraining_or_learning_cut_control_required"]),
        "candidate_full_capstone_has_32_worlds": int(candidate_panel["world_replicates"]) == 32,
        "candidate_full_capstone_has_eight_posttraining_arms_per_world": int(design["branching_authority"]["transfer_arm_count_per_world"]) == 8,
    }

    routes = {
        "FULL_CAPSTONE_NOW": {
            "decision": "REJECT_NOW",
            "information_value": "LOW_BEFORE_D",
            "reason": (
                "D is a mandatory upstream stage and current evidence proves only generic Learning capability, not E/F-specific "
                "held-out donor competence or transferable-content formation. A 32-world × 8-arm downstream design would mix "
                "source-health failure with T/P/R/C before the earliest uncertain stage is localized."
            ),
        },
        "D_FIRST_DONOR_SOURCE_HEALTH": {
            "decision": "SELECT",
            "information_value": "HIGHEST",
            "reason": (
                "It tests the earliest unqualified capability surface using the exact E/F responsibilities while reusing already "
                "qualified generic Learning. It can distinguish no learning opportunity, learning without held-out competence, "
                "competence without a nonzero transferable ThoughtToken, and transferable-content readiness without paying the "
                "eight-arm receiver/composition cost."
            ),
        },
        "FORCED_TOKEN_OR_T_ONLY": {
            "decision": "REJECT_AS_NEXT",
            "information_value": "REDUNDANT_WITH_V0632",
            "reason": (
                "Controlled received-token causal penetration is already ROBUST. Forcing X/Y content would bypass the open donor "
                "formation question and could only re-prove downstream sufficiency."
            ),
        },
        "P_OR_R_ONLY": {
            "decision": "REJECT_AS_NEXT",
            "information_value": "PREMATURE",
            "reason": (
                "v0.821 closes dual-copy persistence mechanically and v0.640 supplies a default-off generic readback substrate, but "
                "natural retrieval/use cannot be interpreted until real donor-origin useful content exists in A."
            ),
        },
        "RETURN_GENERIC_COGNITION": {
            "decision": "REJECT_AS_NEXT",
            "information_value": "LOW",
            "reason": (
                "v0.819 already hard-stopped further generic cognition diagnostics as the current Knowledge prerequisite; v0.821 "
                "did not reopen a structural/activation apparatus gap."
            ),
        },
    }

    next_contract = {
        "scope": "D donor source-health only; no A transfer/reuse/composition science",
        "must_reuse_existing_lifetime_learning": True,
        "E_and_F_both_required": True,
        "hidden_choice_axes": {"E_raw_resource_choices": 4, "F_target_role_choices": 4},
        "heldout_one_shot_before_and_after_training": True,
        "heldout_identity_reassignment": True,
        "learning_write_or_learned_state_cut": True,
        "fixed_training_horizon_before_outcomes": True,
        "no_run_until_success": True,
        "source_absent_valid": True,
        "no_seed_replacement": True,
        "must_separate": [
            "D0_NO_LEARNING_OR_HELDOUT_COMPETENCE",
            "D1_COMPETENCE_WITHOUT_TRANSFERABLE_THOUGHT_TOKEN",
            "D2_TRANSFERABLE_CONTENT_READY_FOR_T",
        ],
        "transferable_content_ready_requires": [
            "held-out donor competence attributable to ordinary lifetime Learning",
            "nonzero pending ordinary graph-produced 24D ThoughtToken on a bounded donor emission opportunity",
            "no X/Y semantic label, correct-answer input or task-specific decoder",
        ],
        "not_yet_freezing": [
            "fresh formal seed family",
            "formal support floor",
            "32-world capstone",
            "eight receiver transfer arms",
            "Selection/V7",
        ],
    }

    out: dict[str, Any] = {
        "schema": "se-knowledge-compositional-transfer-apparatus-result-review-v1",
        "status": "SOURCE_REVIEW_COMPLETE_DONOR_SOURCE_HEALTH_DESIGN_NEXT",
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "route_review": routes,
        "selected_route": "D_FIRST_DONOR_SOURCE_HEALTH",
        "next_contract": next_contract,
        "claim_boundary": (
            "Zero-Simulation information-value review only. It selects E/F donor source-health as the next scientific layer because "
            "generic Learning and downstream packet/readback substrates do not establish task-responsibility-specific donor competence "
            "or transferable content. It does not qualify D, T, P, R, C, choose fresh identities, or alter any mechanism."
        ),
        "evidence_ids": list(EVIDENCE_IDS.values()),
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "next_component": NEXT,
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def validate_review(value: dict[str, Any]) -> None:
    assert value["source_fact_passed"] == value["source_fact_total"]
    assert value["selected_route"] == "D_FIRST_DONOR_SOURCE_HEALTH"
    assert value["route_review"]["FULL_CAPSTONE_NOW"]["decision"] == "REJECT_NOW"
    assert value["route_review"]["FORCED_TOKEN_OR_T_ONLY"]["decision"] == "REJECT_AS_NEXT"
    assert value["next_contract"]["source_absent_valid"] is True
    assert value["next_contract"]["no_seed_replacement"] is True
    assert value["next_contract"]["fixed_training_horizon_before_outcomes"] is True
    assert value["next_contract"]["must_reuse_existing_lifetime_learning"] is True
    assert value["simulation_step_calls"] == 0
    assert value["fresh_scientific_runs"] == 0
    assert value["shared_runtime_change"] is False


def main() -> None:
    value = build_review()
    validate_review(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "selected": value["selected_route"],
        "next": value["next_component"],
        "canonical": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
