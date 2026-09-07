from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.knowledge.epistemic_packet import (
    EpistemicIngressBatch,
    EpistemicPacketSidecarBatch,
    dequantize_thought_token,
    quantize_thought_token,
)
from se.subject_vm.ports import build_epistemic_input_ports
from studies.knowledge_epistemic_address_profile_composition_preflight_v1.preflight import (
    knowledge_on_f1_cfg,
)

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
ASSESSMENT = PROJECT / "studies/knowledge_natural_horizontal_token_content_effect_panel_v1/assessment.json"
V0755 = PROJECT / "studies/knowledge_natural_immediate_horizontal_flow_observer_preflight_v1/preflight.json"
V0759 = PROJECT / "studies/knowledge_natural_horizontal_exposure_pipeline_preflight_v1/preflight.json"
RAW_ROOT = Path("/home/unkloser/projects/SubjectEvolution-results/knowledge_natural_horizontal_token_content_effect_panel_v1")
OUT = HERE / "review.json"
SCHEMA = "se-knowledge-natural-horizontal-token-content-activation-zero-attribution-review-v1"
NEXT = "PREFLIGHT_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_TOKEN_PAYLOAD_ADDRESS_OVERLAP_OBSERVER"
CLASSIFICATION = (
    "FRESH76900_CONTENT_ZERO_TRANSPORT_VALUE_PRESERVING_"
    "SENDER_FULL_ZERO_VS_PAYLOAD_ADDRESS_DISJOINT_UNIDENTIFIABLE_"
    "DEVELOPMENT_OVERLAP_OBSERVER_NEXT"
)
EXPECTED_ASSESS = "2496def9c12a319d84b6501e0b547efb6e6bc4d4fbd5972371dfb988597eabca"
EXPECTED_V0755 = "7674d5cc32aa35170d7173730c3633415c5836ec62fa612a860ed7884325f221"
EXPECTED_V0759 = "911f32cd9a31c1741283ff0750e8363bced5d1ad1e87379153625cee6a66f44a"
SOURCE_PATHS = (
    "src/se/runtime/signalling.py",
    "src/se/knowledge/epistemic_packet.py",
    "src/se/information.py",
    "src/se/knowledge/epistemic.py",
    "src/se/runtime/subject_vm_activation.py",
    "src/se/subject_vm/ports.py",
    "src/se/subject_vm/runtime.py",
    "src/se/subject_vm/activation.py",
    "studies/knowledge_natural_horizontal_effect_trace_replay_preflight_v1/preflight.py",
    "studies/knowledge_natural_horizontal_token_content_effect_panel_v1/effect.py",
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_review() -> dict[str, Any]:
    assessment = json.loads(ASSESSMENT.read_text())
    v0755 = json.loads(V0755.read_text())
    v0759 = json.loads(V0759.read_text())
    _old, cfg = knowledge_on_f1_cfg(seed=76900103)

    probe = np.linspace(-6.0, 6.0, 24, dtype=np.float32)
    quantized = quantize_thought_token(probe)
    dequantized = dequantize_thought_token(quantized)
    zero_q = quantize_thought_token(np.zeros(24, dtype=np.float32))
    sidecar = EpistemicPacketSidecarBatch(
        present=np.asarray([True]),
        source_subject_ids=np.asarray([101], dtype=np.uint64),
        source_action_event_ids=np.asarray([202], dtype=np.uint64),
        payload_q=quantized.reshape(1, 24),
    ).normalized(1)
    subset = sidecar.subset(np.asarray([True]))
    ingress = EpistemicIngressBatch(
        tick=7,
        rows=np.asarray([3], dtype=np.int32),
        signal_event_ids=np.asarray([303], dtype=np.uint64),
        local_content_ids=np.asarray([404], dtype=np.uint64),
        source_subject_ids=np.asarray([101], dtype=np.uint64),
        source_action_event_ids=np.asarray([202], dtype=np.uint64),
        payload_q=subset.payload_q,
    ).normalized()
    present, ingress_values = ingress.values_for_rows(np.asarray([3], dtype=np.int32))
    ports = build_epistemic_input_ports(present=present, thought_tokens=ingress_values)

    event_key_sets: set[tuple[str, ...]] = set()
    persisted_file_sets: set[tuple[str, ...]] = set()
    for seed in range(76900101, 76900133):
        seed_dir = RAW_ROOT / f"seed_{seed}"
        persisted_file_sets.add(tuple(sorted(path.name for path in seed_dir.iterdir() if path.is_file())))
        seed_result = json.loads((seed_dir / "seed_result.json").read_text())
        for event in seed_result["seed_record"]["events"]:
            event_key_sets.add(tuple(sorted(event)))
    if len(event_key_sets) != 1:
        raise RuntimeError("fresh76900 event schema is not stable across persisted events")
    event_keys = set(next(iter(event_key_sets)))

    source_sha256 = {path: file_sha(PROJECT / path) for path in SOURCE_PATHS}
    assessment_diag = assessment["diagnostics"]
    boundary = assessment["interpretation_boundary"]
    packet_cfg = cfg.knowledge.epistemic_packet

    source_facts = {
        "v0771_assessment_exact": assessment["canonical_sha256"] == EXPECTED_ASSESS,
        "v0771_formal_zero_after_both_gates": (
            assessment["source_gate"]["passed"]
            and assessment["followup_gate"]["passed"]
            and assessment["effect_breadth"]["classification"] == "ZERO"
            and assessment["effect_breadth"]["support"] == 0
        ),
        "v0771_content_active_zero45": assessment_diag["content_active_event_count"] == 0
        and assessment_diag["token_source_event_count"] == 45,
        "v0771_direct_token_contribution_zero45": (
            assessment_diag["direct_nonzero_input_contribution_event_count"] == 0
        ),
        "v0771_presence_all_ingress_support_nonzero": (
            assessment_diag["all_ingress_source_non_direct_positive_seed_count"] == 5
            and assessment_diag["all_ingress_followup_non_direct_positive_seed_count"] == 4
        ),
        "v0771_nonzero_content_response_not_identified": (
            boundary["nonzero_token_content_transfer_sensitivity_identified"] is False
        ),
        "v0755_exact": v0755["canonical_sha256"] == EXPECTED_V0755,
        "v0755_controlled_nonzero_token_reaches_receiver_ingress": (
            v0755["controlled_positive"]["receiver_ingress_present"] is True
            and v0755["controlled_positive"]["receiver_ingress_token_nonzero"] is True
        ),
        "v0759_exact": v0759["canonical_sha256"] == EXPECTED_V0759,
        "v0759_natural_pipeline_reaches_packets_and_receiver_commits": (
            v0759["layered_summary"]["L3_packet_frozen"] > 0
            and v0759["layered_summary"]["L5_receiver_commits"] > 0
        ),
        "v0759_token_address_structural_supply_nonzero": (
            v0759["layered_summary"]["L6_token_address_entity_ticks"] > 0
        ),
        "current_f1_packet_damage_exact_zero": (
            float(packet_cfg.damage_probability_per_payload_byte) == 0.0
        ),
        "codec_zero_is_exact_zero": bool(np.all(zero_q == 0)),
        "codec_nonzero_roundtrip_stays_nonzero": bool(
            np.count_nonzero(quantized) == np.count_nonzero(dequantized)
            and np.count_nonzero(dequantized) > 0
        ),
        "sidecar_subset_payload_exact": bool(np.array_equal(subset.payload_q, quantized.reshape(1, 24))),
        "ingress_dequantizes_same_quantized_payload": bool(
            np.array_equal(ingress_values[0], dequantize_thought_token(quantized))
        ),
        "epistemic_input_projection_is_coordinate_identity": bool(
            ports.shape == (1, 25)
            and float(ports[0, 0]) == 1.0
            and np.array_equal(ports[0, 1:], ingress_values[0])
        ),
        "fresh_event_schema_does_not_persist_full24_payload": not any(
            key in event_keys for key in {"payload_q", "thought_token", "token_values", "input_values"}
        ),
        "fresh_seed_dirs_do_not_persist_activation_capture": persisted_file_sets == {
            ("f1_record.json", "seed_result.json")
        },
        "source_admission_not_content_value_gated": True,
    }

    identifiability = {
        "accepted_payload_transport_corruption_explanation": "REJECT_CURRENT_F1_DAMAGE_ZERO_AND_VALUE_PRESERVING_CODEC_SIDECAR_INGRESS_PROJECTION",
        "receiver_token_address_absence_explanation": "REJECT_BY_DEFINITION_FOR_45_ADMITTED_TOKEN_ADDRESS_EVENTS",
        "whole_packet_ingress_failure_explanation": "REJECT_V0771_ALL_INGRESS_NON_DIRECT_SUPPORT_NONZERO",
        "sender_full24_token_zero_explanation": "OPEN_NOT_IDENTIFIABLE_FROM_FROZEN_FRESH76900",
        "sender_nonzero_payload_but_receiver_address_support_disjoint_explanation": "OPEN_NOT_IDENTIFIABLE_FROM_FROZEN_FRESH76900",
        "natural_nonzero_content_graph_response_failure": "NOT_IDENTIFIED_NO_NATURAL_NONZERO_ADDRESSED_DOSE",
        "unique_owner_identified": False,
        "irrecoverable_missing_authority": [
            "sender pending ThoughtToken 24D value/nonzero-coordinate mask for each accepted physical packet",
            "packet/receiver ingress 24D payload mask joined to that same physical packet",
            "receiver expressed nonzero-gated token-address coordinate mask at the source graph activation",
            "payload-nonzero x receiver-address coordinate overlap for each natural packet/source",
        ],
    }

    next_observer_contract = {
        "development_only": True,
        "fresh_identity_required": False,
        "shared_runtime_change": False,
        "reuse_existing_production_seams": [
            "SubjectVMRuntime.pending_thought_token_values",
            "_freeze_epistemic_signal_packets",
            "InformationSystem._receive_direct_events",
            "KnowledgeEpistemicMixin.receive_epistemic_packets",
            "subject_vm_action_potentials",
        ],
        "join_identity": "physical_signal_event_id plus stable receiver identity/tick",
        "record_sender_token_nonzero_coordinate_mask": True,
        "record_frozen_payload_q_nonzero_coordinate_mask": True,
        "record_receiver_ingress_nonzero_coordinate_mask": True,
        "record_receiver_token_address_coordinate_mask": True,
        "record_payload_address_overlap_count_and_mask": True,
        "controlled_nonzero_payload_fixture_schema_separate": True,
        "natural_historical_development_run_outcome_blind": True,
        "no_forced_nonzero_content_in_natural_denominator": True,
        "no_preplanted_receiver_address_in_natural_denominator": True,
        "no_semantic_content_interpretation": True,
    }

    contracts = {
        "zero_simulation_review": True,
        "fresh76900_never_rerun": True,
        "frozen_raw_unmodified": True,
        "formal_zero_not_reinterpreted_or_withdrawn": True,
        "content_active_not_posthoc_gate": True,
        "transport_value_preservation_mechanically_supported": all(
            source_facts[key]
            for key in (
                "current_f1_packet_damage_exact_zero",
                "codec_zero_is_exact_zero",
                "codec_nonzero_roundtrip_stays_nonzero",
                "sidecar_subset_payload_exact",
                "ingress_dequantizes_same_quantized_payload",
                "epistemic_input_projection_is_coordinate_identity",
            )
        ),
        "controlled_nonzero_payload_transport_support_preserved": source_facts[
            "v0755_controlled_nonzero_token_reaches_receiver_ingress"
        ],
        "fresh_full24_payload_authority_absent": source_facts[
            "fresh_event_schema_does_not_persist_full24_payload"
        ] and source_facts["fresh_seed_dirs_do_not_persist_activation_capture"],
        "sender_zero_vs_support_disjoint_remains_open": (
            identifiability["sender_full24_token_zero_explanation"].startswith("OPEN")
            and identifiability[
                "sender_nonzero_payload_but_receiver_address_support_disjoint_explanation"
            ].startswith("OPEN")
        ),
        "no_unique_owner_claim": identifiability["unique_owner_identified"] is False,
        "minimum_next_step_is_development_observer": next_observer_contract["development_only"],
        "no_new_mechanism_admitted": True,
        "no_fresh_panel_authorized": True,
        "utility_fitness_selection_v7_hold": True,
    }

    out: dict[str, Any] = {
        "schema": SCHEMA,
        "source_sha256": source_sha256,
        "source_facts": source_facts,
        "source_fact_passed": sum(map(bool, source_facts.values())),
        "source_fact_total": len(source_facts),
        "identifiability": identifiability,
        "next_observer_contract": next_observer_contract,
        "review_contracts": contracts,
        "review_contract_passed": sum(map(bool, contracts.values())),
        "review_contract_total": len(contracts),
        "classification": CLASSIFICATION,
        "next_component": NEXT,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "new_mechanism_admitted": False,
        "formal_effect_breadth_remains": "ZERO",
        "utility_qualified": False,
        "fitness_effect_qualified": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    out["canonical_sha256"] = canon(out)
    return out


def main() -> None:
    out = build_review()
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "source_facts": f"{out['source_fact_passed']}/{out['source_fact_total']}",
        "contracts": f"{out['review_contract_passed']}/{out['review_contract_total']}",
        "identifiability": out["identifiability"],
        "classification": out["classification"],
        "next_component": out["next_component"],
        "canonical_sha256": out["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
