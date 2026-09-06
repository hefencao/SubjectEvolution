from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from studies.knowledge_epistemic_readback_activation_composition_preflight_v1.preflight import (
    compose_f1_epistemic,
)
from se.experiments.catalytic_feedback_network_incubation_f1 import Parameters

ROOT = Path(__file__).resolve().parents[2]
NEXT = "PREFLIGHT_UNIFIED_SUBJECT_GRAPH_NATURAL_IMMEDIATE_HORIZONTAL_EPISTEMIC_FLOW_OBSERVER"
CLASSIFICATION = (
    "SAME_GENERATION_NATURAL_IMMEDIATE_EPISTEMIC_FLOW_SELECTED_"
    "INHERITED_READBACK_MATURATION_PARKED_PASSIVE_FUNNEL_PREFLIGHT_NEXT"
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _load(path: str) -> dict[str, Any]:
    return json.loads((ROOT / path).read_text())


def build_review() -> dict[str, Any]:
    evidence = _load("state/evidence_ledger.json")
    hard_stop = _load(
        "studies/generic_first_newborn_channel0_route_hard_stop_review_v1/review.json"
    )
    route_split = _load(
        "studies/knowledge_natural_readback_generational_depth_route_alignment_review_v1/review.json"
    )
    immediate = next(
        item
        for item in evidence["evidence"]
        if item["id"]
        == "EVID-SUBJECT-KNOWLEDGE-POST-86D-IMMEDIATE-PACKET-CAUSAL-PANEL-ASSESSMENT"
    )

    signalling = (ROOT / "src/se/runtime/signalling.py").read_text()
    sim_source = (ROOT / "src/se/runtime/sim.py").read_text()
    architecture = (ROOT / "docs/ARCHITECTURE.md").read_text()
    unified_alignment = (
        ROOT / "docs/alignment/SUBJECT_GRAPH_UNIFIED_CAPABILITY_AUTHORITY.md"
    ).read_text()
    v0632 = (
        ROOT / "docs/迭代/v0.632_post_86d_immediate_epistemic_packet_causal_panel正式评估.md"
    ).read_text()
    v0672 = (
        ROOT
        / "docs/迭代/v0.672_post_repair_natural_epistemic_readback_runtime_request_host_drive_coexpression_architecture_source-first审查.md"
    ).read_text()
    v0753 = (
        ROOT / "docs/迭代/v0.753_generic_first_newborn_channel0_route_hard_stop_source-first审查.md"
    ).read_text()

    composed = compose_f1_epistemic(
        outer_mutation_probability=float(Parameters().ecological_topology_mutation_probability)
    )
    baseline = __import__(
        "se.experiments.catalytic_feedback_network_incubation_f1",
        fromlist=["_formal_cfg"],
    )._formal_cfg(seed=1, p=Parameters())

    source_facts = {
        "v0753_hard_stop_exact": hard_stop.get("canonical_sha256")
        == "fded8ab0da6b7d8cc31810bdf0c0381e6b7313de5ba7dd1b8e14be8a051bbdc5",
        "generic_lifecycle_parked": hard_stop["review_contracts"]["generic_lifecycle_paused"] is True,
        "broader_unified_knowledge_reentry_allowed": hard_stop["review_contracts"][
            "broader_unified_cognition_knowledge_reentry_allowed"
        ] is True,
        "v0746_route_split_exact": route_split.get("canonical_sha256")
        == "c25eb5dbfa6f2eb0447d0462941819cc4296abb399527907c9291d543c36f1cc",
        "natural_maturation_still_parked": route_split["decisions"]["knowledge_natural_maturation"].startswith("PARK_"),
        "immediate_causal_assessment_robust": immediate["findings"]["classification"] == "ROBUST"
        and immediate["findings"]["validity"] is True,
        "immediate_presence_support_15_of16": immediate["findings"]["presence_support"] == 15,
        "immediate_token_support_16_of16": immediate["findings"]["token_support"] == 16,
        "immediate_content_support_16_of16": immediate["findings"]["token_content_support"] == 16,
        "packet_freezes_current_pending_thought_token": "pending_thought_token_values(actors)" in signalling
        and "quantize_thought_token(tokens[local])" in signalling,
        "packet_requires_body_owned_signal": "exact_body_owned_intent_mask" in signalling
        and "final_actions[positions] == int(Action.SIGNAL)" in signalling,
        "physical_delivery_owner_precedes_receiver_commit": sim_source.index("self.information.observe(")
        < sim_source.index("receive_epistemic_packets(")
        < sim_source.index("subject_vm_potentials = subject_vm_action_potentials("),
        "knowledge_on_composition_preserves_f1_information_physics": composed.information
        == baseline.information,
        "knowledge_on_composition_disables_legacy_learning_policy_routes": (
            composed.knowledge.enabled
            and composed.knowledge.learning_enabled is False
            and composed.knowledge.policy_influence_enabled is False
            and composed.knowledge.latent_policy_enabled is False
            and composed.knowledge.working_memory_enabled is False
            and composed.knowledge.sparse_selection_enabled is False
            and float(composed.knowledge.transfer_probability) == 0.0
        ),
        "authority_requires_one_physical_transport_and_one_graph_cognition_owner": (
            "一个 physical information transport owner" in unified_alignment
            and "一个 Subject Graph cognition owner" in unified_alignment
        ),
        "architecture_says_unified_structured_lifecycle_not_yet_natural_qualified": (
            "尚未组成一个已资格化的、可演化的统一 structured-knowledge lifecycle" in architecture
        ),
        "v0632_explicitly_did_not_qualify_ecology": "packet提高fitness或生态存活" in v0632,
        "v0672_blocks_readback_architecture_intervention": "ARCHITECTURE INTERVENTION PREMATURE" in v0672,
        "v0753_explicitly_returns_broader_unified_knowledge": "broader unified cognition / Knowledge" in v0753,
    }

    candidates = {
        "same_generation_natural_immediate_epistemic_flow": {
            "decision": "SELECT_NEXT",
            "reason": (
                "All production owners already exist and controlled immediate content penetration is ROBUST. "
                "Natural formation/exposure remains unqualified and does not require a source to reproduce again."
            ),
        },
        "inherited_reservoir_readback_maturation": {
            "decision": "PARK",
            "reason": (
                "The specific natural readback route remains blocked by generic generational-depth opportunity; "
                "v0.753 deliberately did not reopen it."
            ),
        },
        "readback_host_genomeorganization_or_nglk_binding": {
            "decision": "REJECT_NOW",
            "reason": (
                "v0.672 found intervention premature, and accepted authority forbids silently granting the "
                "specialized readback mutator generic NGLK host authority."
            ),
        },
        "direct_knowledge_utility_or_fitness_panel": {
            "decision": "PREMATURE",
            "reason": (
                "Natural horizontal exposure/use has not been qualified; utility would confound carrier formation, "
                "receiver address coexposure, information effect and real physical cost."
            ),
        },
        "legacy_knowledge_copy_transfer_or_policy_router": {
            "decision": "CONTROL_ONLY",
            "reason": "It is a parallel legacy authority and cannot become the natural unified route.",
        },
        "knowledge_off_genetic_baseline": {
            "decision": "PARALLEL_NOT_BLOCKING",
            "reason": (
                "Knowledge-OFF remains useful for long-horizon genetic selection, but it is not a prerequisite "
                "for qualifying Knowledge-ON horizontal propagation."
            ),
        },
        "owner_execute_write_semantics_or_dynamic_ownership": {
            "decision": "HOLD",
            "reason": (
                "Birth-compiled organization substrate is accepted; no observation here requires owner behavior "
                "semantics or lifetime owner refresh."
            ),
        },
    }

    next_contract = {
        "mechanical_preflight_before_fresh_science": True,
        "study_local_observer_only": True,
        "same_generation_only_no_descendant_requirement": True,
        "preserve_ordinary_f1_signal_physics": True,
        "preserve_body_owned_signal_and_current_thought_token_packet_source": True,
        "preserve_physical_delivery_attention_byte_storage_energy_costs": True,
        "observe_sender_signal_token_packet_freeze_layers_separately": True,
        "observe_delivery_receiver_commit_ingress_layers_separately": True,
        "observe_receiver_epistemic_address_coexposure_without_selecting_positive_receivers": True,
        "do_not_call_readback_or_require_older_content": True,
        "do_not_measure_fitness_or_selection": True,
        "do_not_use_semantic_correctness_truth_reputation_or_designer_reward": True,
        "no_shared_runtime_change_expected": True,
        "no_fresh_target_or_formal_panel_in_preflight": True,
        "if_observer_seam_is_insufficient_return_to_source_review_not_instrument_subject": True,
    }

    out = {
        "schema": "se-unified-subject-graph-knowledge-reentry-review-v1",
        "source_facts": source_facts,
        "source_fact_passed": sum(map(bool, source_facts.values())),
        "source_fact_total": len(source_facts),
        "candidate_disposition": candidates,
        "next_preflight_contract": next_contract,
        "next_contract_passed": sum(map(bool, next_contract.values())),
        "next_contract_total": len(next_contract),
        "classification": CLASSIFICATION,
        "next_component": NEXT,
        "simulation_runs": 0,
        "new_mechanism_admitted": False,
        "shared_runtime_change": False,
        "selection_v7_authorized": False,
    }
    out["canonical_sha256"] = canon(out)
    return out


def main() -> None:
    review = build_review()
    Path(__file__).with_name("review.json").write_text(
        json.dumps(review, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    print(
        json.dumps(
            {
                key: review[key]
                for key in (
                    "source_fact_passed",
                    "source_fact_total",
                    "candidate_disposition",
                    "next_contract_passed",
                    "next_contract_total",
                    "classification",
                    "next_component",
                    "canonical_sha256",
                )
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
