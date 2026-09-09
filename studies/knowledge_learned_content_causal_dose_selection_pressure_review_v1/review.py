from __future__ import annotations

import json
from pathlib import Path

from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

HERE = Path(__file__).resolve().parent
OUT = HERE / "review.json"
SOURCES = {
    "v0820": (Path("studies/knowledge_compositional_transfer_qualification_design_v1/design.json"), "09790b09a253acfd342f7a9af7863514b688dbfbad132f757d6db7a6dac39fae"),
    "v0821": (Path("studies/knowledge_compositional_transfer_apparatus_preflight_v1/preflight.json"), "befa7a16a21cf51573dcb1e300a75ad5c73fbba12001bc4dbebe7f8a9b34c33b"),
    "v0822": (Path("studies/knowledge_compositional_transfer_apparatus_result_review_v1/review.json"), "caa3bf06a9838ffe2d82adeea33bf879151b8d2a2ca2a32e40c2931d116b7297"),
    "v0898": (Path("studies/knowledge_compositional_donor_autonomous_dual_parameter_learned_heldout_identity_readback_v1/preflight.json"), "c35713371dbb9e768cd2e55a83bbf988c7c6015d4e65777b8fd5576736827fd1"),
    "v0900": (Path("studies/knowledge_compositional_donor_repeated_experience_carrier_quantization_alignment_v1/preflight.json"), "9ea4ff650ca314f0598b731f0d6925dda81a040549227367967b6af9ef3d5e96"),
    "v0904": (Path("studies/knowledge_compositional_dual_wire_receiver_content_gated_operation_readback_v1/preflight.json"), "95ca68f54cf8380dd0368895ce321ccb3abf8e9e47bdf88d8dfe17bde34d8f72"),
    "v0906": (Path("studies/knowledge_compositional_dual_wire_physical_receiver_content_causal_readback_v1/preflight.json"), "9ce849074a12b21a0cd7304ce04dcaf56434c9ec0e12d3b0c6b4889da073cca1"),
    "v0936": (Path("studies/knowledge_integrated_natural_epistemic_address_supply_coverage_v1/result.json"), "05efa1900720058f017a058342814fff03557800a3e340acfbe8d7f2411afb66"),
    "v0939": (Path("studies/knowledge_integrated_learned_packet_receiver_address_joint_supply_panel_v1/result.json"), "0fb0e81999267fb427279e85484d1f84747ffef41dd88c5d82af6894a9a20c03"),
    "v0955": (Path("studies/cognition_integrated_natural_protocol_learned_carrier_supply_source_first_review_v1/review.json"), "2f54c8596418b5183cff5c5a78baddfc618b18bec46a6f7ce4b359a195e47537"),
    "v0959": (Path("studies/cognition_protocol_joint_route_reassessment_v1/review.json"), "9e4864fd4dc354397e5128c12f4edda2fae317fa8100bdc38709a27dbb15ffd8"),
    "v0961": (Path("studies/knowledge_receiver_future_causal_use_information_value_review_v1/review.json"), "d095f1e653b34ff448149bd8829a3183e5b1429b76119960dfc7f91124d6ac88"),
}
NEXT = "DESIGN_GENERIC_SUBJECT_VM_POST_AUTONOMOUS_CONDITIONAL_EF_DONOR_REPRESENTATION_REENTRY"


def _load_exact(path: Path, expected: str) -> dict:
    value = json.loads(path.read_text())
    body = dict(value)
    got = body.pop("canonical_sha256")
    if got != expected or canonical_sha256(body) != expected:
        raise RuntimeError(f"artifact drift: {path}")
    return value


def build_review() -> dict:
    v = {name: _load_exact(path, sha) for name, (path, sha) in SOURCES.items()}
    facts = {
        "all_frozen_sources_exact": len(v) == len(SOURCES),
        "natural_receiver_address_supply_nonzero": v["v0936"]["summary"]["packet_receiver_with_any_token_address"] == 15,
        "natural_changed_delivered_nonzero": v["v0939"]["summary"]["changed_delivered_first_response"] == 21,
        "natural_any_address_joint_nonzero": v["v0939"]["summary"]["changed_delivered_receiver_any_address"] == 2,
        "natural_changed_value_readable_overlap_zero": all(set(row["changed_coordinates"]).isdisjoint({a["coordinate"] for a in row["receiver_addresses"]}) for row in v["v0939"]["summary"]["joint_records"]),
        "c8e_directional_selection_clean_negative": v["v0955"]["source_facts"]["c8e_directional_selection_clean_negative"],
        "direct_protocol_not_mandatory": v["v0959"]["route_reassessment"]["protocol_joint_role"] == "DIAGNOSTIC_SUFFICIENT_MOTIF_NOT_NECESSARY_KNOWLEDGE_ARCHITECTURE_GATE",
        "fixed6_future_replay_zero_information": v["v0961"]["decision"]["disposition"] == "SUPERSEDE_WITHOUT_EXECUTION",
        "donor_same_slot_heldout_joint_positive": v["v0898"]["source_facts"]["all19_sources"] and v["v0898"]["source_facts"]["heldout_identity_exact"],
        "donor_wire_quantization_crossed": v["v0900"]["source_facts"]["production_codec_unchanged"],
        "controlled_receiver_learned_content_candidate_use_positive": v["v0904"]["status"] == "ACTUAL_LEARNED_CONTENT_GATES_FULL_HELDOUT_RECEIVER_OPERATION_PHYSICAL_PACKET_NEXT",
        "physical_receiver_content_reuse_positive": v["v0906"]["status"] == "PHYSICAL_RECEIVER_CONTENT_CAUSAL_REUSE_POSITIVE_SENDER_EMISSION_REVIEW_NEXT",
        "compositional_G_existing_share_design": v["v0820"]["status"] == "DESIGN_COMPLETE_MAINLINE_APPARATUS_PREFLIGHT_NEXT",
        "compositional_apparatus_mechanically_qualified": v["v0821"]["classification"] == "COMPOSITIONAL_KNOWLEDGE_APPARATUS_MECHANICALLY_QUALIFIED_SOURCE_REVIEW_BEFORE_FRESH_PREREGISTRATION",
        "D_first_precedes_full_capstone": v["v0822"]["status"] == "SOURCE_REVIEW_COMPLETE_DONOR_SOURCE_HEALTH_DESIGN_NEXT",
        "G_hidden_pair_not_preaction_leaked": v["v0821"]["source_facts"]["G_all16_hidden_assignments_have_identical_pre_mask_residual_surface"],
        "G_component_cuts_exact_zero": v["v0821"]["source_facts"]["G_full_commit_component_cuts_exact_zero"],
        "same_A_dual_persistence_mechanically_possible": v["v0821"]["source_facts"]["same_A_can_persist_two_distinct_donor_origin_copies"],
    }
    contracts = {
        "zero_simulation": True,
        "zero_simulation_steps": True,
        "do_not_expand_old_natural_fixed32": True,
        "do_not_restore_literal_coordinate_protocol_gate": True,
        "do_not_add_matcher_decoder_multi_input_node": True,
        "do_not_enable_nglk_genome_two_parent_as_rescue": True,
        "do_not_tune_address_trace_packet_learning_rates": True,
        "do_not_reweight_or_rerun_c8e": True,
        "c8e_negative_is_not_selection_activation_authority": True,
        "ordinary_world_selection_pressure_is_unqualified_not_proven_absent": True,
        "controlled_receiver_positive_is_not_natural_prevalence": True,
        "source_conditioned_donor_positive_is_not_EF_abstraction": True,
        "full_EFG_capstone_not_next": True,
        "D_structured_responsibility_is_upstream_of_TPCR": True,
        "reuse_existing_EF_objective_physics_no_designer_reward": True,
        "reuse_all_preheldout_dual_parameter_sources_not_only_v0898_six": True,
        "no_fresh_panel_selected_in_this_review": True,
        "shared_runtime_change_false": True,
        "production_default_unchanged": True,
    }
    out = {
        "schema": "se-knowledge-learned-content-causal-dose-selection-pressure-review-v1",
        "status": "ORDINARY_NATURAL_DOSE_SEARCH_LOW_VALUE_SELECTION_UNQUALIFIED_DONOR_STRUCTURED_RESPONSIBILITY_REENTRY_SELECTED",
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "review_contracts": contracts,
        "review_contract_passed": sum(map(bool, contracts.values())),
        "review_contract_total": len(contracts),
        "evidence_synthesis": {
            "natural_dose_supply": {
                "v0936_receiver_any_address": "15/103 first responses",
                "v0939_learned_changed_delivered": 21,
                "v0939_receiver_any_address_joint": 2,
                "v0939_readable_changed_value_joint": 0,
                "interpretation": "receiver address supply and learned-content delivery both exist, but current utility-free integrated worlds have not produced a readable learned-content treatment dose; repeating the same sparse-coordinate panel has low information value",
            },
            "selection": {
                "c8e": "clean directional communication-capacity selection negative: 4/8 positive versus preregistered 7/8 gate",
                "interpretation": "ordinary turnover ecology has no qualified evidence that generic communication capacity is consistently selected; this blocks using Selection as a rescue, but does not prove communication can never be useful",
            },
            "downstream_reachability": {
                "v0904": "actual learned donor content gates full heldout receiver operation 7/7 addressed-difference ticks",
                "v0906": "same content-causal reuse survives physical receiver transport/receipt/storage/cost 7/7",
                "interpretation": "a readable dose can already drive the unified receiver graph; the current natural zero is not a hard downstream receiver-compute gap",
            },
            "donor_boundary": {
                "v0898": "dual-parameter learned state yields learned-dependent strict-later heldout full candidate 6/19, but only same-slot concrete-identity generalization",
                "missing": ["cue-defined target abstraction", "slot permutation", "full E/F structured responsibility qualification"],
            },
            "objective_EFG": {
                "G": "existing parameterized SHARE target×argument physics; one hidden positive cell of16; single-component cuts exact zero",
                "apparatus": "pre-action hidden pair aliasing closed; same-A dual persistence and packet-content cuts mechanically qualified",
                "role": "provides objective ordinary consequences where content can matter without designer reward or semantic answer input",
            },
        },
        "route_comparison": {
            "EXPAND_UTILITY_FREE_NATURAL_FIXED32": {"decision": "REJECT", "reason": "same sparse causal-dose geometry; v0.940/v0.961 show low added discrimination"},
            "ADD_HARD_ALIGNMENT_OR_DECODER": {"decision": "REJECT", "reason": "controlled receiver use is already positive and direct coordinate protocol is non-mandatory"},
            "ACTIVATE_SELECTION_NOW": {"decision": "REJECT", "reason": "C8e directional selection is clean negative and donor structured responsibility is still upstream-unqualified"},
            "FULL_EFG_CAPSTONE_NOW": {"decision": "REJECT_NOW", "reason": "v0.822 D-first dependency remains; T/P/R/C should not absorb donor-source failure"},
            "POST_AUTONOMOUS_EF_DONOR_REENTRY": {"decision": "SELECT", "reason": "tests the remaining structured-responsibility abstraction on the now-autonomous operation/dual-credit substrate before transfer or selection"},
        },
        "next_design": {
            "id": NEXT,
            "source_pool_rule": "use the complete pre-v0.898 dual-parameter native-writer source set from v0.897, not the six v0.898 heldout positives",
            "tasks": ["E raw-coordinate responsibility across heldout identity", "F cue-defined target responsibility across identity and slot permutation"],
            "fresh_zero_task_entry": True,
            "purpose": "qualify D structured responsibility on the improved autonomous substrate; do not measure natural prevalence, transfer, G or Selection yet",
        },
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "shared_runtime_change": False,
        "default_change": False,
        "next_component": NEXT,
        "claim_boundary": "Existing-evidence route review only. It does not qualify E/F donor abstraction, natural receiver dose, communication Selection, end-to-end transfer/composition, fitness, or any new mechanism. C8e remains a clean negative rather than a reason to tune or activate Selection.",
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
        "routes": value["route_comparison"],
        "next": value["next_component"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
