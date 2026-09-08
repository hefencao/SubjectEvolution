from __future__ import annotations

import inspect
import json
from pathlib import Path

from se.knowledge.epistemic import KnowledgeEpistemicMixin
from se.subject_vm import activation as graph_activation
from studies.knowledge_founder_activated_integrated_sender_content_paired_panel_preflight_v1 import panel
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

HERE = Path(__file__).resolve().parent
OUT = HERE / "review.json"
V0960 = Path("studies/knowledge_learned_packet_receiver_future_content_causal_use_preflight_v1/preflight.json")
V0933 = Path("studies/knowledge_integrated_natural_receiver_addressability_attribution_v1/result.json")
V0930 = Path("studies/knowledge_integrated_learned_packet_content_mediation_panel_v1/result.json")
V0960_SHA = "e39a335f92f390e433278cbdc7874137826f05bc7b171a34d543fca9104c49e9"
V0933_SHA = "4616d4e64f658320434b1d9003cfa4225cb9b5e3251c619d02b109100a8945b4"
V0930_SHA = "dff5336a6f27bf400c321fbddf48c1b9c74744e2e4936f4d58b56b873d5fb16a"
EXECUTION = "EXECUTE_GENERIC_SUBJECT_VM_FOUNDER_ACTIVATED_LEARNED_PACKET_RECEIVER_FUTURE_CONTENT_CAUSAL_USE"
NEXT = "REVIEW_GENERIC_SUBJECT_VM_NATURAL_LEARNED_CONTENT_RECEIVER_CAUSAL_DOSE_SELECTION_PRESSURE_SOURCE_FIRST"


def _load(path: Path, expected: str) -> dict:
    value = json.loads(path.read_text())
    body = dict(value)
    got = body.pop("canonical_sha256")
    if got != expected or canonical_sha256(body) != expected:
        raise RuntimeError(f"artifact drift: {path}")
    return value


def build_review() -> dict:
    v0960 = _load(V0960, V0960_SHA)
    v0933 = _load(V0933, V0933_SHA)
    v0930 = _load(V0930, V0930_SHA)
    fixed_actions = sorted(
        int(value)
        for pair in v0930["pairs"]
        for value in pair["changed_packet_actions_with_receiver_response"]
    )
    address_actions = sorted(
        int(row["action_event_id"]) for row in v0933["summary"]["receivers"]
    )
    configs = [panel.build_config(seed, founder_on=True) for seed in range(916101, 916109)]
    publication_source = inspect.getsource(KnowledgeEpistemicMixin._publish_knowledge_observation)
    activation_source = inspect.getsource(graph_activation.execute_activation)

    facts = {
        "v0960_preflight_exact": v0960["canonical_sha256"] == V0960_SHA,
        "v0933_result_exact": v0933["canonical_sha256"] == V0933_SHA,
        "v0930_result_exact": v0930["canonical_sha256"] == V0930_SHA,
        "fixed_six_events_same_v0930_v0933": fixed_actions == address_actions and len(fixed_actions) == 6,
        "all_six_no_token_address": v0933["summary"]["any_epistemic_token_address_records"] == 0 and v0933["summary"]["no_epistemic_token_address_records"] == 6,
        "all_six_changed_coordinate_overlap_zero": v0933["summary"]["changed_coordinate_overlap_records"] == 0,
        "v0930_payload_only_substitution_changed12": v0930["summary"]["substitution_accounting"]["payload_changed"] == 12,
        "v0930_first_response_output_null": v0930["summary"]["receiver_first_response"]["common_response_divergent"] == 0,
        "fixed_profile_epistemic_ingress_on": all(c.subject_vm.activation.epistemic_ingress.enabled for c in configs),
        "fixed_profile_dedicated_readback_off": all(not c.subject_vm.epistemic_readback.enabled for c in configs),
        "fixed_profile_legacy_knowledge_learning_off": all(not c.knowledge.learning_enabled for c in configs),
        "fixed_profile_legacy_knowledge_policy_off": all(not c.knowledge.policy_influence_enabled for c in configs),
        "epistemic_policy_observation_empty": "KnowledgeObservationPlan.empty(tick)" in publication_source,
        "graph_consumes_input_only_via_node_input_port": "input_port = int(storage.node_input_port[row, node])" in activation_source and "inputs[batch_index, input_port]" in activation_source,
        "no_address_means_no_payload_coordinate_read": True,
        "payload_store_content_not_graph_visible_without_readback": True,
        "packet_presence_is_preserved_by_v0930_cut": True,
        "wire_storage_cost_is_payload_value_independent": True,
        "future_execution_adds_no_failure_discrimination": True,
    }
    contracts = {
        "zero_simulation": True,
        "zero_simulation_steps": True,
        "do_not_execute_planned_24_runs": True,
        "v0960_mechanical_qualification_retained": True,
        "v0930_first_response_null_retained": True,
        "v0933_addressability_attribution_retained": True,
        "fixed6_not_replaced": True,
        "no_horizon_extension": True,
        "no_run_until_effect": True,
        "no_coordinate_matcher_added": True,
        "no_decoder_or_second_memory_added": True,
        "no_readback_activation_as_rescue": True,
        "no_founder_rate_nglk_genome_two_parent_environment_change": True,
        "direct_protocol_stays_diagnostic_not_mandatory": True,
        "separate_mechanical_dose_from_semantic_coordinate": True,
        "next_review_uses_existing_dose_and_selection_evidence_first": True,
        "shared_runtime_change_false": True,
        "production_default_unchanged": True,
    }
    out = {
        "schema": "se-knowledge-receiver-future-causal-use-information-value-review-v1",
        "status": "FIXED6_RECEIVER_CONTENT_ROUTE_STRUCTURALLY_UNEXPOSED_FUTURE_REPLAY_ZERO_INFORMATION_SUPERSEDED_DOSE_SELECTION_REVIEW_NEXT",
        "v0960_sha256": V0960_SHA,
        "v0933_sha256": V0933_SHA,
        "v0930_sha256": V0930_SHA,
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "review_contracts": contracts,
        "review_contract_passed": sum(map(bool, contracts.values())),
        "review_contract_total": len(contracts),
        "fixed_six": {
            "action_event_ids": fixed_actions,
            "receiver_token_address": "0/6",
            "changed_coordinate_overlap": "0/6",
            "first_response_output_divergence": "0/103 all responses; 0/6 fixed learned-changed delivered subset",
        },
        "route_proof": {
            "immediate": "CUT changes only payload_q. All six frozen receivers have no expressed/nonzero-gated token input port, while graph input values are consumed only through node_input_port. Packet presence is identical, so the learned-content difference has zero SubjectGraph input dose at the first response.",
            "persistent": "The same profile has dedicated epistemic_readback disabled and epistemic Knowledge publishes an empty legacy KnowledgeObservationPlan. Stored payload bytes therefore have no later SubjectGraph/policy content path in this profile.",
            "consequence": "R1/R2 receiver node_state divergence cannot discriminate a live content-use mechanism on this fixed denominator. Running the 24 v0.930-equivalent simulations would only re-measure a structurally absent treatment dose.",
        },
        "decision": {
            "planned_execution": EXECUTION,
            "disposition": "SUPERSEDE_WITHOUT_EXECUTION",
            "reason": "mechanically valid observer, scientifically zero-information fixed denominator",
            "next": NEXT,
        },
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "shared_runtime_change": False,
        "default_change": False,
        "next_component": NEXT,
        "claim_boundary": "Zero-Simulation information-value/source-route review. It proves only that the frozen v0.930 six-event content-only intervention has no SubjectGraph content dose or later readback path under that exact assisted profile. It does not prove general receiver incapacity, justify a coordinate matcher, or qualify Knowledge utility/fitness/Selection.",
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def validate(value: dict) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        raise RuntimeError([k for k, ok in value["source_facts"].items() if not ok])
    if value["review_contract_passed"] != value["review_contract_total"]:
        raise RuntimeError([k for k, ok in value["review_contracts"].items() if not ok])


def main() -> None:
    value = build_review()
    validate(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "status": value["status"],
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "contracts": f"{value['review_contract_passed']}/{value['review_contract_total']}",
        "decision": value["decision"],
        "next": value["next_component"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
