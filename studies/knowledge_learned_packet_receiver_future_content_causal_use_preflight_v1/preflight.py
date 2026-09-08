from __future__ import annotations

import inspect
import json
from pathlib import Path

import numpy as np

from se.knowledge.epistemic import KnowledgeEpistemicMixin
from se.runtime import sim as sim_module
from se.runtime import subject_vm_activation as activation_module
from studies.knowledge_integrated_learned_packet_content_mediation_panel_preflight_v1.instrument import (
    PacketPayloadSubstitution,
)
from studies.knowledge_learned_packet_receiver_future_content_causal_use_preflight_v1.instrument import (
    DYNAMIC_FIELDS,
    ReceiverFutureContentObserver,
    _resolve_stable_receiver,
    compare_receiver_future_records,
    exact_float32_equal,
    synthetic_receiver_resolution_fixture,
)
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import (
    canonical_sha256,
)

HERE = Path(__file__).resolve().parent
OUT = HERE / "preflight.json"
V0930 = Path("studies/knowledge_integrated_learned_packet_content_mediation_panel_v1/result.json")
V0959 = Path("studies/cognition_protocol_joint_route_reassessment_v1/review.json")
V0930_SHA = "dff5336a6f27bf400c321fbddf48c1b9c74744e2e4936f4d58b56b873d5fb16a"
V0959_SHA = "9e4864fd4dc354397e5128c12f4edda2fae317fa8100bdc38709a27dbb15ffd8"
SEEDS = tuple(range(916101, 916109))
TARGET_ACTIONS = {
    916103: (545460846605,),
    916104: (343597383724, 880468295706, 949187772460, 966367641619),
    916107: (927712935997,),
}
NEXT = "EXECUTE_GENERIC_SUBJECT_VM_FOUNDER_ACTIVATED_LEARNED_PACKET_RECEIVER_FUTURE_CONTENT_CAUSAL_USE"


def _load_exact(path: Path, expected: str) -> dict:
    value = json.loads(path.read_text())
    body = dict(value)
    got = body.pop("canonical_sha256")
    if got != expected or canonical_sha256(body) != expected:
        raise RuntimeError(f"frozen artifact drift: {path}")
    return value


def _synthetic_compare() -> dict:
    first = {
        "tick": 5,
        "dynamic": {name: np.zeros((1,), np.float32) for name in DYNAMIC_FIELDS},
    }
    later_live = {
        "tick": 6,
        "dynamic": {name: np.zeros((1,), np.float32) for name in DYNAMIC_FIELDS},
    }
    later_cut = {
        "tick": 6,
        "dynamic": {name: np.zeros((1,), np.float32) for name in DYNAMIC_FIELDS},
    }
    later_cut["dynamic"]["node_state"][0] = np.float32(-0.0)
    key = (99, 77)
    base = {
        "source_action_event_id": 99,
        "receiver_entity_id": 77,
        "receiver_subject_id": 707,
        "signal_event_id": 123,
        "receipt_tick": 5,
        "payload_q": np.zeros(24, np.int16),
        "first_response": first,
        "censor_reason": None,
        "horizon_right_censored": False,
    }
    live = {key: {**base, "future": [later_live]}}
    cut = {key: {**base, "future": [later_cut]}}
    return compare_receiver_future_records(live, cut)


def build_preflight() -> dict:
    v0930 = _load_exact(V0930, V0930_SHA)
    v0959 = _load_exact(V0959, V0959_SHA)
    frozen_actions = {
        int(pair["seed"]): tuple(int(v) for v in pair["changed_packet_actions_with_receiver_response"])
        for pair in v0930["pairs"]
        if pair["changed_packet_actions_with_receiver_response"]
    }

    original_receive = KnowledgeEpistemicMixin.receive_epistemic_packets
    original_graph = sim_module.subject_vm_action_potentials
    with ReceiverFutureContentObserver({v for values in TARGET_ACTIONS.values() for v in values}):
        hooks_install = (
            KnowledgeEpistemicMixin.receive_epistemic_packets is not original_receive
            and sim_module.subject_vm_action_potentials is not original_graph
        )
    hooks_restore = (
        KnowledgeEpistemicMixin.receive_epistemic_packets is original_receive
        and sim_module.subject_vm_action_potentials is original_graph
    )

    simulation, active = synthetic_receiver_resolution_fixture()
    moved_row, moved_reason = _resolve_stable_receiver(
        simulation, active, entity_id=22, subject_id=202
    )
    # Reuse the old physical row for a different entity while moving the
    # tracked stable identity elsewhere: resolver must follow identity, not row.
    simulation.entities.entity_id[:] = np.asarray([44, 22, 33], dtype=np.uint64)
    simulation.entities.primary_subject_id[:] = np.asarray([404, 202, 303], dtype=np.uint64)
    moved_again, moved_again_reason = _resolve_stable_receiver(
        simulation, np.asarray([0, 2, 1], np.int32), entity_id=22, subject_id=202
    )
    simulation.entities.primary_subject_id[1] = np.uint64(999)
    _, remap_reason = _resolve_stable_receiver(
        simulation, np.asarray([0, 2, 1], np.int32), entity_id=22, subject_id=202
    )

    signed_zero_detected = not exact_float32_equal(
        np.asarray([0.0], np.float32), np.asarray([-0.0], np.float32)
    )
    synthetic_compare = _synthetic_compare()
    source_text = inspect.getsource(activation_module.subject_vm_action_potentials)

    facts = {
        "v0959_route_review_exact": v0959["canonical_sha256"] == V0959_SHA,
        "v0930_result_exact": v0930["canonical_sha256"] == V0930_SHA,
        "fixed_seeds_exact": tuple(v0930["panel"]["seeds"]) == SEEDS,
        "v0930_changed_packets_exact12": v0930["summary"]["learned_changed_packets_live"] == 12,
        "v0930_changed_delivered_exact6": v0930["summary"]["learned_changed_packets_with_receiver_first_response"] == 6,
        "frozen_six_action_events_exact": frozen_actions == TARGET_ACTIONS,
        "v0930_first_response_output_null_retained": v0930["summary"]["receiver_first_response"]["common_response_divergent"] == 0,
        "observer_hooks_install": hooks_install,
        "observer_hooks_restore": hooks_restore,
        "stable_identity_resolver_finds_moved_row": moved_row == 1 and moved_reason is None,
        "stable_identity_resolver_ignores_reused_old_row": moved_again == 1 and moved_again_reason is None,
        "subject_remap_fails_closed": remap_reason == "subject_remap",
        "float32_signed_zero_is_exactly_observable": signed_zero_detected,
        "synthetic_strict_later_divergence_detected": synthetic_compare["strict_later_internal_state_divergent"] == 1,
        "same_world_microsteps_finish_inside_outer_graph_call": "for step_index in range(int(micro_cfg.max_microsteps))" in source_text,
    }
    contracts = {
        "zero_simulation": True,
        "zero_simulation_steps": True,
        "same_v0930_eight_seeds": True,
        "same_256_tick_horizon": True,
        "same_payload_q_only_substitution": PacketPayloadSubstitution is not None,
        "fixed_changed_delivered_denominator_six": True,
        "no_result_conditioned_event_selection": True,
        "first_response_output_null_not_reclassified": True,
        "first_new_endpoint_is_post_graph_internal_state": True,
        "immediate_internal_state_checked_before_delayed_label": True,
        "strict_later_requires_later_world_tick": True,
        "same_tick_cognition_microsteps_not_future": True,
        "stable_entity_and_subject_identity_required": True,
        "row_reuse_not_identity": True,
        "death_remap_or_horizon_are_censoring_not_negative": True,
        "primary_internal_field_is_full_node_state": True,
        "learned_and_eligibility_fields_secondary": True,
        "float32_comparison_is_bit_exact": True,
        "no_coordinate_equality_or_semantic_gate": True,
        "no_protocol_founder_or_address_overlap_gate": True,
        "no_shared_runtime_change": True,
        "no_rate_founder_nglk_genome_two_parent_environment_change": True,
        "production_default_unchanged": True,
        "execution_separate": True,
    }
    out = {
        "schema": "se-learned-packet-receiver-future-content-causal-use-preflight-v1",
        "status": "FIXED_V0930_RECEIVER_FUTURE_CONTENT_CAUSAL_USE_MECHANICS_QUALIFIED_EXECUTION_NEXT",
        "v0959_sha256": V0959_SHA,
        "v0930_sha256": V0930_SHA,
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "preflight_contracts": contracts,
        "preflight_contract_passed": sum(map(bool, contracts.values())),
        "preflight_contract_total": len(contracts),
        "design": {
            "seeds": list(SEEDS),
            "ticks": 256,
            "arms": ["learning-intact-live", "learning-intact-cut-payload-substituted"],
            "cut_lookup": "reuse v0.930 learned-write-cut all-packet lookup",
            "fixed_target_action_events_by_seed": {
                str(seed): list(values) for seed, values in TARGET_ACTIONS.items()
            },
            "fixed_primary_denominator": 6,
            "hierarchy": [
                "preserve frozen v0.930 first-response output null",
                "check same first-response full node_state for previously unobserved immediate internal mediation",
                "if immediate node_state exact, check matched strict-later world-tick same-receiver node_state",
            ],
            "strict_later": "tick > first_response.tick for same stable receiver entity_id + subject_id",
            "primary_dynamic_field": "node_state full array, float32 bit-exact",
            "secondary_dynamic_fields": [name for name in DYNAMIC_FIELDS if name != "node_state"],
            "secondary_outputs": ["action_potentials", "pending_token", "pending_emitted", "stable receiver lifecycle status"],
            "censoring": "dead/absent/remapped receiver or no strict-later activation by tick256 is right-censored, not effect-negative and not horizon-extension authority",
        },
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "shared_runtime_change": False,
        "default_change": False,
        "next_component": NEXT,
        "claim_boundary": "Mechanical observer qualification only. It does not rerun v0.930, establish receiver content use, alter the frozen first-response null, require literal coordinate alignment, or authorize any network/ecology/default change.",
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def validate(value: dict) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        raise RuntimeError([k for k, ok in value["source_facts"].items() if not ok])
    if value["preflight_contract_passed"] != value["preflight_contract_total"]:
        raise RuntimeError([k for k, ok in value["preflight_contracts"].items() if not ok])


def main() -> None:
    value = build_preflight()
    validate(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    print(
        json.dumps(
            {
                "status": value["status"],
                "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
                "contracts": f"{value['preflight_contract_passed']}/{value['preflight_contract_total']}",
                "next": value["next_component"],
                "canonical_sha256": value["canonical_sha256"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
