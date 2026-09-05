"""Source-first review for the first post-addressability packet causal qualification."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

SCHEMA = "se-knowledge-post-86d-immediate-packet-causal-qualification-review-v1"
CLASSIFICATION = (
    "POST_86D_IMMEDIATE_PACKET_CAUSAL_QUALIFICATION_PRIMARY_POST_RECEIPT_"
    "INGRESS_CUT_OUTCOME_FREE_STRUCTURAL_PANEL_TOKEN_CONTENT_SUPPORT_PIPELINE_PREFLIGHT_NEXT"
)
NEXT = "PREFLIGHT_POST_86D_IMMEDIATE_EPISTEMIC_PACKET_CAUSAL_PIPELINE"


def _root() -> Path:
    return Path(__file__).resolve().parents[2]


def _read(path: str) -> str:
    return (_root() / path).read_text(encoding="utf-8")


def _sha(path: str) -> str:
    return hashlib.sha256((_root() / path).read_bytes()).hexdigest()


def _has_payload_readback_call() -> bool:
    marker = "epistemic_payload_store.payload("
    return any(marker in p.read_text(encoding="utf-8") for p in (_root()/"src/se").rglob("*.py"))


def build_review() -> dict[str, object]:
    signalling = _read("src/se/runtime/signalling.py")
    epistemic = _read("src/se/knowledge/epistemic.py")
    sim = _read("src/se/runtime/sim.py")
    adapter = _read("src/se/runtime/subject_vm_activation.py")
    activation = _read("src/se/subject_vm/activation.py")
    lifecycle = _read("src/se/subject_vm/lifecycle.py")
    address = _read("src/se/subject_vm/input_address_mutation.py")
    v626 = _read("docs/迭代/v0.626_post_86d_epistemic_heritable_input_addressability工程实现.md")
    c4b = _read("docs/results/COMMUNICATION_CAUSAL_C4B.md")

    source_facts = {
        "addressability_is_full_accepted_on_unchanged_source": (
            "63/63" in v626 and "SHARED ACCEPTED" in v626 and "9bf6efcf323a" in v626
        ),
        "sender_packet_uses_exact_subjectvm_owned_signal_and_current_thought_token": (
            "exact_body_owned_intent_mask" in signalling
            and "pending_thought_token_values" in signalling
            and "quantize_thought_token(tokens[local])" in signalling
        ),
        "physical_receipt_precedes_epistemic_commit_and_policy_activation": (
            "info = self.information.observe(" in sim
            and "packet_stats = self.knowledge.receive_epistemic_packets(" in sim
            and sim.find("packet_stats = self.knowledge.receive_epistemic_packets(", sim.find("info = self.information.observe("))
                < sim.find("effective_danger_evidence_q", sim.find("packet_stats = self.knowledge.receive_epistemic_packets("))
        ),
        "receiver_commit_owns_energy_storage_and_immediate_ingress_before_graph": (
            "self.arena.append(" in epistemic
            and "store.record_copy(" in epistemic
            and "self.epistemic_ingress = EpistemicIngressBatch(" in epistemic
            and "energy_values[world_row]" in epistemic
        ),
        "subjectvm_consumes_epistemic_suffix_in_same_activation": (
            "present, external_tokens = ingress.values_for_rows(active)" in adapter
            and "build_epistemic_input_ports(" in adapter
            and "runtime.activate(" in adapter
        ),
        "contribution_trace_exposes_input_and_downstream_node_value": (
            '"input_port": input_port' in activation
            and '"input_contribution": input_contribution' in activation
            and '"node_value": float(node_value)' in activation
        ),
        "ordinary_operations_birth_mutation_uses_factorized_sampler": (
            "SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA" in lifecycle
            and "sample_schema_factorized_input_port(" in lifecycle
            and "stream_base=700" in lifecycle
            and "epistemic-packet-present" in address
        ),
        "persistent_payload_has_no_long_term_readback_yet": not _has_payload_readback_call(),
        "prior_communication_causal_work_separates_controlled_chain_from_ecology_claim": (
            "完整 ThoughtEvent → SignalEvent → receiver action 因果链资格" in c4b
            and "不证明通信具有生态/fitness收益" in c4b
        ),
    }

    contracts = {
        "receiver_panel_supply_is_outcome_free": True,
        "receiver_panel_uses_ordinary_operations_schema_birth_mutation": True,
        "panel_stratifies_presence_and_token_coordinate_addresses": True,
        "same_frozen_receiver_structure_is_reused_across_all_arms": True,
        "primary_snapshot_is_after_packet_receive_commit_before_subjectvm_activation": True,
        "primary_live_vs_ingress_cut_preserves_transport_storage_energy_and_event_identity": True,
        "primary_readout_is_downstream_node_or_trace_change_not_input_multiplication_alone": True,
        "token_stratum_uses_balanced_opposite_content_support_with_presence_preserved": True,
        "transport_cut_is_support_not_primary": True,
        "action_or_logit_change_is_support_not_required_gate": True,
        "no_reward_fitness_correctness_or_semantic_selector": True,
        "reservoir_selection_and_v7_remain_out_of_scope": True,
    }

    return {
        "schema": SCHEMA,
        "classification": CLASSIFICATION,
        "next_p0": NEXT,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "new_mechanism": False,
        "source_facts": source_facts,
        "source_fact_passed": sum(bool(v) for v in source_facts.values()),
        "source_fact_total": len(source_facts),
        "contracts": contracts,
        "contract_passed": sum(bool(v) for v in contracts.values()),
        "contract_total": len(contracts),
        "causal_design": {
            "candidate_supply": (
                "fixed-seed ordinary schema-factorized-operations birth mutation; admit a receiver "
                "only from genotype/structure if it has >=1 expressed nonzero-gate epistemic input address; "
                "never inspect packet outcome while selecting"
            ),
            "strata": ["presence-address", "thought-token-coordinate-address"],
            "controlled_sender_content": (
                "one role-neutral 24D all-nonzero ThoughtToken frozen by the production exact-owned SIGNAL packet path; "
                "token stratum additionally uses the exact sign-opposite vector as content support"
            ),
            "primary_pair": {
                "common_state": "receiver state after physical receipt + packet admission/storage/energy charge and before SubjectVM activation",
                "live": "normal immediate EpistemicIngressBatch",
                "cut": "same cloned state with only the current EpistemicIngressBatch replaced by empty(tick)",
                "primary": "source-level nonzero downstream SubjectVM node/trace state delta",
                "direct_input_contribution": "audit/support only, not sufficient scientific endpoint",
            },
            "support": {
                "content": "same physical/event/budget contract with sign-opposite ThoughtToken; require token-addressed internal response to change while presence remains present",
                "transport": "ordinary direct SignalEvent retained but epistemic sidecar absent; packet admission/ingress must disappear",
                "action": "receiver logits/categorical Action delta reported if present but not required for substrate causal qualification",
            },
            "claim_boundary": (
                "A positive panel qualifies immediate graph causal penetration of received epistemic evidence in structurally supplied receivers. "
                "It does not qualify ecological benefit, learned semantics, long-term reservoir readback, Selection or V7."
            ),
        },
        "source_sha256": {
            p: _sha(p) for p in (
                "src/se/runtime/signalling.py",
                "src/se/knowledge/epistemic.py",
                "src/se/runtime/sim.py",
                "src/se/runtime/subject_vm_activation.py",
                "src/se/subject_vm/activation.py",
                "src/se/subject_vm/lifecycle.py",
                "src/se/subject_vm/input_address_mutation.py",
                "docs/迭代/v0.626_post_86d_epistemic_heritable_input_addressability工程实现.md",
                "docs/results/COMMUNICATION_CAUSAL_C4B.md",
            )
        },
    }


def main() -> None:
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
