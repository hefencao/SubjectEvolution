from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from se.subject_vm.config import SUBJECT_VM_EPISTEMIC_INGRESS_WIDTH
from se.subject_vm.ports import SUBJECT_VM_EPISTEMIC_INPUT_PORT_NAMES

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
NEXT = "PREFLIGHT_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_TOKEN_CONTENT_EFFECT_REPLAY"
CLASSIFICATION = (
    "ALL_INGRESS_FRESH_EFFECT_DEFERRED_NATURAL_TOKEN_CONTENT_CAUSAL_ESTIMAND_"
    "SELECTED_NONFRESH_REPLAY_PREFLIGHT_NEXT"
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def load(path: str) -> dict[str, Any]:
    return json.loads((ROOT / path).read_text())


def evidence(evidence_id: str) -> dict[str, Any]:
    ledger = load("state/evidence_ledger.json")
    matches = [item for item in ledger["evidence"] if item["id"] == evidence_id]
    if len(matches) != 1:
        raise RuntimeError(f"expected exactly one evidence entry for {evidence_id}")
    return matches[0]


def build_review() -> dict[str, Any]:
    controlled = evidence(
        "EVID-SUBJECT-KNOWLEDGE-POST-86D-IMMEDIATE-PACKET-CAUSAL-PANEL-ASSESSMENT"
    )["findings"]
    natural = evidence(
        "EVID-SUBJECT-KNOWLEDGE-NATURAL-HORIZONTAL-EXPOSURE-PANEL-ASSESSMENT"
    )["findings"]
    replay = load(
        "studies/knowledge_natural_horizontal_effect_trace_replay_preflight_v1/preflight.json"
    )
    replay_source = (
        ROOT
        / "studies/knowledge_natural_horizontal_effect_trace_replay_preflight_v1/preflight.py"
    ).read_text()
    ports_source = (ROOT / "src/se/subject_vm/ports.py").read_text()
    activation_source = (ROOT / "src/se/runtime/subject_vm_activation.py").read_text()
    policy_source = (ROOT / "src/se/policy.py").read_text()
    f1_source = (
        ROOT / "src/se/experiments/catalytic_feedback_network_incubation_f1.py"
    ).read_text()

    port_names = tuple(SUBJECT_VM_EPISTEMIC_INPUT_PORT_NAMES)
    source_facts = {
        "epistemic_ingress_is_one_presence_plus24_content_coordinates": (
            SUBJECT_VM_EPISTEMIC_INGRESS_WIDTH == 25
            and len(port_names) == 25
            and port_names[0] == "epistemic-packet-present"
            and port_names[1:] == tuple(
                f"epistemic-thought-token-{index}" for index in range(24)
            )
        ),
        "production_builder_separates_presence_from_token_content": (
            'result[:, 0] = mask.astype(np.float32)' in ports_source
            and 'result[mask, 1:] = tokens[mask]' in ports_source
        ),
        "v0764_cut_currently_conflates_presence_and_content": (
            "EPISTEMIC_PORT_START = 86" in replay_source
            and "EPISTEMIC_PORT_STOP = 111" in replay_source
            and "if cut_epistemic and _is_epistemic_port(input_port):" in replay_source
        ),
        "controlled_token_graph_penetration_is_16_of16": (
            controlled["classification"] == "ROBUST"
            and controlled["token_support"] == 16
        ),
        "controlled_token_content_sign_opposition_is_16_of16": (
            controlled["token_content_support"] == 16
        ),
        "natural_union_l7_is_broad": (
            natural["l7_source_support"] == 30
            and natural["l7_classification"] == "BROAD"
        ),
        "natural_token_address_coexposure_is_already_broad_enough_for_followup": (
            natural["token_coexposure_source_support"] == 23
            and natural["token_coexposure_events"] == 37
        ),
        "natural_presence_and_token_are_not_the_same_stratum": (
            natural["presence_coexposure_source_support"] == 26
            and natural["token_coexposure_source_support"] == 23
            and natural["presence_coexposure_events"] == 55
            and natural["token_coexposure_events"] == 37
        ),
        "v0764_selective_replay_apparatus_is_exact": (
            replay["mechanical_contract_passed"]
            == replay["mechanical_contract_total"]
            == 26
            and replay["baseline_record_sha256"] == replay["observed_record_sha256"]
        ),
        "v0764_development_did_not_exercise_token_address_sources": all(
            not bool(row["token_address"]) for row in replay["source_results"]
        ),
        "subject_vm_potentials_feed_ordinary_policy_before_sampling": (
            "logits = logits + subject_vm_logits" in policy_source
            and "categorical_from_logits_with_trace(" in policy_source
        ),
        "f1_removes_inherited_linear_action_shortcut": (
            "any systematic Action preference must" in f1_source
            and "come from SubjectVM potentials" in f1_source
        ),
        "ordered_internal_cognition_reuses_world_input_values": (
            "next_input_values = np.asarray(inputs, dtype=np.float32)" in activation_source
            and "internal_microstep=True" in activation_source
        ),
        "consumed_760_reruns_remain_zero": natural["fresh_scientific_reruns"] == 0,
    }

    candidates = {
        "fresh_union_l7_all_ingress_cut": {
            "decision": "DEFER_AS_PRIMARY",
            "information_value": "LOWER_THAN_TOKEN_CONTENT",
            "reason": (
                "Zeroing ports86..110 removes both packet-presence and the 24D sender token. "
                "A positive result cannot distinguish presence-fact propagation from structured-content use."
            ),
        },
        "natural_token_content_only_cut": {
            "decision": "SELECT",
            "information_value": "HIGHEST_CURRENT",
            "reason": (
                "Keep real packet receipt/presence and all physical/storage costs fixed, remove only "
                "ports87..110 at natural token-address coexposure, and ask whether sender content itself "
                "changes downstream receiver computation."
            ),
        },
        "direct_action_divergence_primary": {
            "decision": "KEEP_AS_SUPPORT",
            "information_value": "HIGH_SUPPORT_LOW_PRIMARY_SENSITIVITY",
            "reason": (
                "Action is downstream of SubjectVM logits, ordinary masks and categorical sampling. "
                "No Action flip can coexist with genuine retained/internal content penetration, so Action "
                "is too strict for the next primary but useful as a support endpoint."
            ),
        },
        "direct_utility_or_fitness_panel": {
            "decision": "REJECT_NOW",
            "information_value": "PREMATURE",
            "reason": (
                "Utility adds task relevance, policy manifestation, world consequence and lifecycle noise "
                "before natural sender-content penetration itself is qualified."
            ),
        },
    }

    design = {
        "scientific_question": (
            "Does the actual 24D ThoughtToken content carried by a naturally received same-generation packet, "
            "rather than packet presence alone, causally alter the ordinary receiver Subject Graph?"
        ),
        "independent_source_unit_future": (
            "full frozen world-seed trajectory; no fresh family is selected in this review"
        ),
        "source_event": (
            "before effect observation: immediate epistemic ingress present and the same active receiver has "
            "at least one expressed nonzero-gated token-coordinate input address at ports87..110"
        ),
        "source_admission_excludes": (
            "future node/action/fitness effect and does not require the addressed token coordinate value to be nonzero"
        ),
        "content_activity_diagnostic": (
            "separately report whether any directly addressed token coordinate has actual nonzero content; "
            "zero-content events remain in the token-coexposure denominator"
        ),
        "live": "retain the exact actual 25D ingress and all recorded context",
        "token_content_cut": (
            "preserve port86 packet-present exactly; set only ports87..110 input values to zero at the source "
            "world activation and its same-boundary internal cognitive microsteps"
        ),
        "physical_common_state": (
            "packet delivery, receiver admission/storage/energy, provenance, graph parameters, recall, feedback, "
            "world state and RNG remain the single actual production trajectory"
        ),
        "followup": (
            "carry the token-cut graph state to the same stable entity's immediate next world activation; "
            "do not cut any newly arriving followup ingress and use actual followup exogenous/parameter context"
        ),
        "primary": (
            "exact nonzero next-world node-state delta after excluding every node directly addressed to token "
            "ports87..110; packet-presence nodes are not excluded because their direct input is identical LIVE/CUT"
        ),
        "support": (
            "same-world non-direct state delta, Action-potential delta, same-random-draw Action counterfactual "
            "when mechanically reconstructible, direct token input contribution and content-active status"
        ),
        "censoring": (
            "no next world activation inside the frozen horizon is right-censored, never effect-negative, "
            "replacement or horizon-extension authority"
        ),
    }

    contracts = {
        "re_review_precedes_new_fresh_consumption": True,
        "all_ingress_effect_is_not_promoted_to_content_effect": True,
        "presence_and_content_estimands_are_separated": True,
        "selected_cut_preserves_packet_presence": True,
        "selected_cut_changes_only_ports87_to110": True,
        "physical_transport_storage_and_cost_remain_actual": True,
        "source_is_defined_before_effect": True,
        "source_requires_token_address_not_presence_only": True,
        "zero_addressed_content_does_not_remove_source_from_denominator": True,
        "content_activity_is_reported_as_diagnostic_not_admission": True,
        "same_boundary_internal_microsteps_propagate_the_same_content_cut": True,
        "followup_uses_actual_new_exogenous_context": True,
        "primary_excludes_all_direct_token_input_nodes": True,
        "presence_nodes_may_count_as_downstream_when_only_indirectly_changed": True,
        "action_endpoint_is_support_not_primary": True,
        "utility_fitness_are_not_the_next_primary": True,
        "v0764_capture_replay_apparatus_is_reused_not_reimplemented": True,
        "next_step_is_nonfresh_mechanical_replay_extension": True,
        "no_fresh_identity_selected": True,
        "simulation_runs_zero": True,
        "fresh_scientific_runs_zero": True,
        "consumed_760_reruns_zero": True,
        "shared_runtime_change_false": True,
        "new_mechanism_admitted_false": True,
        "selection_v7_hold": True,
    }

    out = {
        "schema": "se-knowledge-natural-horizontal-token-content-effect-review-v1",
        "source_facts": source_facts,
        "source_fact_passed": sum(map(bool, source_facts.values())),
        "source_fact_total": len(source_facts),
        "candidate_routes": candidates,
        "selected_estimand": "NATURAL_TOKEN_CONTENT_ONLY_CAUSAL_PENETRATION",
        "design": design,
        "contracts": contracts,
        "contract_passed": sum(map(bool, contracts.values())),
        "contract_total": len(contracts),
        "classification": CLASSIFICATION,
        "next_component": NEXT,
        "simulation_runs": 0,
        "fresh_scientific_runs": 0,
        "consumed_760_reruns": 0,
        "shared_runtime_change": False,
        "new_mechanism_admitted": False,
        "natural_exposure_qualified": True,
        "natural_union_ingress_effect_qualified": False,
        "natural_token_content_effect_qualified": False,
        "utility_qualified": False,
        "fitness_effect_qualified": False,
        "selection_v7_authorized": False,
    }
    out["canonical_sha256"] = canon(out)
    return out


def main() -> None:
    value = build_review()
    (HERE / "review.json").write_text(
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    print(
        json.dumps(
            {
                "source_facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
                "contracts": f"{value['contract_passed']}/{value['contract_total']}",
                "selected_estimand": value["selected_estimand"],
                "classification": value["classification"],
                "next_component": value["next_component"],
                "canonical_sha256": value["canonical_sha256"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
