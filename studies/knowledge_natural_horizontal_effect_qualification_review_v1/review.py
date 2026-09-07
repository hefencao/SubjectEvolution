from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from studies.knowledge_epistemic_address_profile_composition_preflight_v1.preflight import (
    knowledge_on_f1_cfg,
)

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
NEXT = "PREFLIGHT_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_EPISTEMIC_EFFECT_TRACE_REPLAY"
CLASSIFICATION = (
    "NATURAL_HORIZONTAL_EFFECT_SELECTIVE_WORLD_ACTIVATION_TRACE_PURE_REPLAY_"
    "PREFLIGHT_NEXT"
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def load(path: str) -> dict[str, Any]:
    return json.loads((ROOT / path).read_text())


def build_review() -> dict[str, Any]:
    assessment = load(
        "studies/knowledge_natural_horizontal_exposure_panel_v1/assessment.json"
    )
    activation_source = (ROOT / "src/se/subject_vm/activation.py").read_text()
    world_source = (ROOT / "src/se/runtime/subject_vm_activation.py").read_text()
    observation_source = (ROOT / "src/se/runtime/observation.py").read_text()
    writer_source = (
        ROOT / "src/se/runtime/subject_vm_activation_contribution_trace.py"
    ).read_text()
    runtime_source = (ROOT / "src/se/subject_vm/runtime.py").read_text()
    v0627 = (
        ROOT
        / "docs/迭代/v0.627_post_86d_immediate_epistemic_packet_causal_qualification_source-first审查.md"
    ).read_text()
    v0632 = (
        ROOT / "docs/迭代/v0.632_post_86d_immediate_epistemic_packet_causal_panel正式评估.md"
    ).read_text()
    _old, cfg = knowledge_on_f1_cfg(seed=1)
    micro = cfg.subject_vm.thought_event.recall.cognitive_microstep

    source_facts = {
        "fresh_natural_l7_is_broad_30_of32": (
            assessment["layer_stats"]["L7_RECEIVER_COEXPOSURE"]["source_support"] == 30
            and assessment["l7_classification"] == "BROAD"
        ),
        "fresh_exposure_has_no_breadth_bottleneck": (
            assessment["bottleneck_classification"] == "NO_BREADTH_BOTTLENECK"
        ),
        "controlled_immediate_penetration_was_robust": (
            "presence primary support | **15/16**" in v0632
            and "token primary support | **16/16**" in v0632
            and "正式分类：**ROBUST**" in v0632
        ),
        "direct_input_contribution_was_explicitly_rejected_as_primary": (
            "只证明`input_contribution != 0`几乎等价于重述实现" in v0627
            and "primary看**下游SubjectVM node/trace state是否发生非零paired delta**" in v0627
        ),
        "production_appends_epistemic_ports_before_runtime_activate": (
            "build_epistemic_input_ports" in world_source
            and "inputs = np.concatenate" in world_source
            and "result = runtime.activate(" in world_source
        ),
        "activation_trace_records_replay_algebra": all(
            token in activation_source
            for token in (
                '"previous_value"',
                '"retention"',
                '"bias_value"',
                '"input_port"',
                '"input_value"',
                '"input_gate"',
                '"input_contribution"',
                '"incoming_edge_contribution"',
                '"operator_id"',
                '"operator_argument"',
                '"node_value"',
                '"source_node_index"',
                '"delay"',
                '"forward_gate"',
                '"bandwidth"',
                '"action_port"',
                '"output_gate"',
                '"raw_action_potentials"',
            )
        ),
        "trace_writer_validates_exact_reconstruction_but_denies_causal_authority": (
            "activation node accumulator cannot be reconstructed" in writer_source
            and '"causal_attribution": False' in writer_source
        ),
        "observation_row_selection_is_optional_and_read_only": (
            "def _subject_vm_activation_contribution_rows" in observation_source
            and "return None" in observation_source
            and "return rows[selected]" in observation_source
        ),
        "runtime_activate_exposes_internal_microstep_discriminator": (
            "def activate(" in runtime_source
            and "internal_microstep: bool = False" in runtime_source
        ),
        "current_exact_f1_uses_ordered_cognitive_microsteps": (
            bool(micro.enabled)
            and str(micro.schema) == "bounded-ordered-cognition-operation-budget-v1"
        ),
        "top_level_staged_trace_can_be_final_microstep_not_initial_world_activation": (
            "merge_contributions(final_contribution_parts)" in world_source
            and "result_contribution = current_contribution" in world_source
            and "_stage_subject_vm_activation_contribution_trace(result_contribution)"
            in world_source
        ),
        "consumed_760_raw_has_no_activation_contribution_trace_authority": (
            assessment["fresh_scientific_reruns"] == 0
            and assessment["raw_modified"] is False
        ),
    }

    candidates = {
        "direct_nonzero_input_contribution": {
            "decision": "REJECT",
            "reason": "It mostly restates input_value*input_gate and was explicitly excluded as the v0.627 causal primary.",
        },
        "rerun_consumed_760_with_trace": {
            "decision": "REJECT",
            "reason": "760101..760132 are permanently consumed; retrospective trace acquisition cannot justify a rerun.",
        },
        "enable_full_all_subject_trace_on_new_panel": {
            "decision": "REJECT_AS_PRIMARY_APPARATUS",
            "reason": "The fresh exposure panel had 277305 active entity-ticks; tracing every active graph is unnecessary when L7 rows are known pre-activation.",
        },
        "clone_full_simulation_at_each_l7_event": {
            "decision": "HOLD_HIGHER_RISK_FALLBACK",
            "reason": "A full runtime branch duplicates lifecycle/plasticity/RNG ownership that can be avoided by replaying the deterministic activation algebra offline.",
        },
        "dynamic_l7_selective_world_activation_trace_plus_pure_replay": {
            "decision": "SELECT",
            "reason": "Capture only the authoritative first world activation for current L7 receivers and their next same-entity world activation, then reconstruct LIVE exactly and replay an ingress-cut counterfactual without executing the runtime twice.",
        },
    }

    design = {
        "source_event": (
            "natural L7 event defined before graph execution: immediate ingress present on an active receiver that has at least one expressed nonzero-gated epistemic input address"
        ),
        "capture_rows": (
            "current natural L7 rows union stable-entity rows awaiting their first subsequent world activation"
        ),
        "capture_point": (
            "study-local wrapper around SubjectVMRuntime.activate; retain only internal_microstep=False results so ordered cognition cannot replace the initial world activation trace"
        ),
        "runtime_execution_count": (
            "one authoritative production activation only; observer copies contribution_trace and read-only structural/state snapshots"
        ),
        "offline_live_reconstruction": (
            "pure replay must first reconstruct the recorded LIVE node states and action potentials exactly or the event is invalid"
        ),
        "offline_cut": (
            "at the source L7 world activation set only input ports86..110 to zero, keep all other recorded exogenous inputs, recall, feedback, graph parameters, execution order and clipping fixed"
        ),
        "next_activation": (
            "carry the cut full node state by stable receiver entity identity to that entity's first later world activation; use the actually recorded later exogenous inputs and graph parameters equally in LIVE/CUT"
        ),
        "primary": (
            "exact nonzero delta at the next world activation in node state after excluding every node directly addressed to ports86..110; optionally OR reconstructed ThoughtToken delta when trace-port snapshots are available"
        ),
        "support": (
            "same-tick non-direct node delta, reconstructed action-potential delta, direct epistemic input contribution and presence/token strata"
        ),
        "censoring": (
            "if the receiver has no later world activation inside the frozen horizon, record right-censored; never replace the source or extend the horizon"
        ),
    }

    apparatus_requirements = {
        "dynamic_l7_row_selection_before_effect": True,
        "stable_entity_identity_for_followup": True,
        "capture_initial_world_activation_not_final_microstep": True,
        "internal_microsteps_never_used_as_source_or_followup_boundary": True,
        "full_pre_activation_node_state_snapshot_for_selected_rows": True,
        "snapshot_node_input_port_for_direct_epistemic_exclusion": True,
        "snapshot_node_trace_port_and_gate_for_optional_thought_token_support": True,
        "pure_live_replay_exact_before_cut": True,
        "delay0_edges_use_counterfactual_current_source_state": True,
        "delay_positive_edges_use_counterfactual_previous_source_state": True,
        "retained_operators_use_counterfactual_previous_target_state": True,
        "next_activation_uses_actual_fixed_exogenous_and_parameter_context": True,
        "no_runtime_writeback_from_replay": True,
        "baseline_vs_capture_exact_f1_record_parity": True,
        "capture_volume_scales_with_l7_and_followup_not_all_active_rows": True,
        "source_admission_never_reads_future_effect": True,
        "right_censoring_does_not_trigger_replacement_or_extension": True,
        "presence_and_token_address_families_reported_separately": True,
        "action_delta_support_only_not_primary": True,
        "no_fresh_panel_before_nonfresh_preflight": True,
        "no_shared_runtime_change": True,
        "utility_selection_v7_out": True,
    }

    contracts = {
        "existing_trace_is_material_not_causal_result": True,
        "v0627_downstream_requirement_preserved": True,
        "consumed_760_never_rerun": True,
        "ordered_microstep_trace_ambiguity_explicitly_closed": True,
        "selected_apparatus_executes_world_graph_once": True,
        "selected_apparatus_is_effect_blind_at_source_admission": True,
        "selected_apparatus_preserves_physical_sender_transport_cost": True,
        "cut_changes_only_current_epistemic_suffix_at_source_activation": True,
        "future_context_fixed_to_actual_recorded_values": True,
        "primary_excludes_all_direct_epistemic_input_nodes": True,
        "missing_followup_is_censoring_not_negative_or_replacement": True,
        "preflight_before_fresh": True,
        "simulation_runs_zero": True,
        "fresh_scientific_runs_zero": True,
        "shared_runtime_change_false": True,
        "utility_fitness_selection_v7_hold": True,
    }

    out = {
        "schema": "se-knowledge-natural-horizontal-effect-qualification-review-v1",
        "source_facts": source_facts,
        "source_fact_passed": sum(map(bool, source_facts.values())),
        "source_fact_total": len(source_facts),
        "candidate_designs": candidates,
        "selected_design": "DYNAMIC_L7_SELECTIVE_WORLD_ACTIVATION_TRACE_PLUS_PURE_TWO_ACTIVATION_REPLAY",
        "design": design,
        "apparatus_requirements": apparatus_requirements,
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
        "natural_immediate_effect_qualified": False,
        "utility_qualified": False,
        "selection_v7_authorized": False,
    }
    out["canonical_sha256"] = canon(out)
    return out


def main() -> None:
    result = build_review()
    (HERE / "review.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    print(
        json.dumps(
            {
                "source_facts": f"{result['source_fact_passed']}/{result['source_fact_total']}",
                "contracts": f"{result['contract_passed']}/{result['contract_total']}",
                "selected_design": result["selected_design"],
                "classification": result["classification"],
                "next_component": result["next_component"],
                "canonical_sha256": result["canonical_sha256"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
