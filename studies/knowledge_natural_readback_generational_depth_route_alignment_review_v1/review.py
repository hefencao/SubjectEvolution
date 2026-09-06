from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

SOURCES = {
    "v0663": "docs/迭代/v0.663_post_repair_natural_epistemic_readback_runtime_request_replacement_panel正式评估.md",
    "v0671": "docs/迭代/v0.671_post_repair_natural_epistemic_readback_runtime_request_attribution_panel正式评估.md",
    "v0672": "docs/迭代/v0.672_post_repair_natural_epistemic_readback_runtime_request_host_drive_coexpression_architecture_source-first审查.md",
    "v0674": "docs/迭代/v0.674_post_repair_natural_epistemic_readback_inherited_lineage_maturation_information_value_source-first审查.md",
    "v0679": "docs/迭代/v0.679_post_repair_natural_epistemic_readback_source_conditioned_descendant_opportunity_panel正式评估.md",
    "v0687": "docs/迭代/v0.687_post_repair_natural_epistemic_readback_first_newborn_lifecycle_funnel_panel正式评估.md",
    "v0717": "docs/迭代/v0.717_post_repair_natural_epistemic_readback_first_newborn_energy_acquisition_cadence_panel正式评估.md",
    "v0727": "docs/迭代/v0.727_post_repair_natural_epistemic_readback_first_newborn_energy_conversion_cap_causal_panel正式评估.md",
    "v0737": "docs/迭代/v0.737_post_repair_natural_epistemic_readback_first_newborn_packet_sender_cost_mediation_retention_panel正式评估.md",
    "v0745": "docs/迭代/v0.745_post_repair_natural_epistemic_readback_first_newborn_post_conversion_channel0_harvest_allocation_opportunity_identifiability_source-first审查.md",
    "charter": "docs/PROJECT_CHARTER.md",
    "alignment": "docs/alignment/SUBJECT_GRAPH_UNIFIED_CAPABILITY_AUTHORITY.md",
}

ANCHORS = {
    "v0663": ["conditional request = **0/4**", "SOURCE_AVAILABILITY_BREADTH"],
    "v0671": ["ordinary graph drive × readback host coexpression / reachability", "4/5：没有实际graph drive"],
    "v0672": ["inherited-lineage maturation assay：SELECT", "既有whole-node遗传后的后续结构积累还没有被这个assay给予时间尺度"],
    "v0674": ["natural maturation panel low information", "source-conditioned descendant-opportunity control"],
    "v0679": ["aggregate：**0/64**", "generic newborn generational-depth bottleneck", "暂停继续fresh readback panel"],
    "v0687": ["energy_ready_any：**0/64**", "首个可观测必要stage断点位于energy readiness"],
    "v0717": ["87/128", "41/41", "per-tick throughput"],
    "v0727": ["conversion cap 本身确实在压低 reserve peak", "仍没有一个 source形成reproduction energy readiness"],
    "v0737": ["29/29 exact zero", "resource acquisition是否本身不足"],
    "v0745": ["86/122", "passive resolver observer", "NO FRESH / NO INTERVENTION"],
    "charter": ["健康周转与能力可负担性", "载体坍塌时于因果或演化解释前停止"],
    "alignment": ["Genetic selection 与 horizontal knowledge 的理论分离", "observer 字段只能改善可识别性和审计"],
}

NEXT = "PREFLIGHT_GENERIC_FIRST_NEWBORN_CHANNEL0_HARVEST_ALLOCATION_OPPORTUNITY_OBSERVER"
SUPERSEDED = "PREFLIGHT_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_POST_CONVERSION_CHANNEL0_HARVEST_ALLOCATION_OPPORTUNITY_OBSERVER"


def _texts() -> dict[str, str]:
    return {key: (ROOT / rel).read_text() for key, rel in SOURCES.items()}


def build_review() -> dict:
    texts = _texts()
    source_contracts = {
        key: all(anchor.lower() in texts[key].lower() for anchor in anchors)
        for key, anchors in ANCHORS.items()
    }
    facts = {
        "runtime_request_was_direct_knowledge_question_through_v0671": source_contracts["v0663"] and source_contracts["v0671"],
        "v0672_maturation_was_selected_as_existing_mechanism_identifiability_test": source_contracts["v0672"],
        "v0674_explicitly_recognized_compound_supply_and_switched_to_generic_control": source_contracts["v0674"],
        "v0679_formally_localized_generic_descendant_opportunity_zero_and_paused_readback_maturation": source_contracts["v0679"],
        "post_v0679_energy_chain_is_generic_carrier_viability_not_direct_readback_measurement": source_contracts["v0687"] and source_contracts["v0717"] and source_contracts["v0727"] and source_contracts["v0737"],
        "v0745_observer_remains_mechanically_useful_but_not_knowledge_specific": source_contracts["v0745"],
        "charter_requires_carrier_collapse_to_stop_capability_interpretation": source_contracts["charter"],
        "alignment_separates_horizontal_knowledge_from_selection_and_forbids_observer_driven_runtime_rescue": source_contracts["alignment"],
    }
    decisions = {
        "knowledge_natural_maturation": "PARK_UNTIL_GENERIC_GENERATIONAL_DEPTH_IDENTIFIABLE_OR_REPAIRED_BY_INDEPENDENT_AUTHORITY",
        "v0680_v0745_evidence": "RETAIN_AS_GENERIC_FIRST_NEWBORN_CARRIER_VIABILITY_EVIDENCE",
        "old_knowledge_named_channel0_preflight": "SUPERSEDE_BY_GENERIC_LIFECYCLE_REHOME",
        "generic_channel0_observer": "ALLOW_ONE_MECHANICAL_PREFLIGHT_AS_BOUNDED_CLOSEOUT",
        "automatic_all32_scientific_replay": "BLOCK_PENDING_POST_PREFLIGHT_INFORMATION_VALUE_REVIEW",
        "environment_or_policy_tuning": "BLOCK",
    }
    contracts = {
        "all_source_anchors_present": all(source_contracts.values()),
        "route_split_fixed_at_v0679": facts["v0679_formally_localized_generic_descendant_opportunity_zero_and_paused_readback_maturation"],
        "knowledge_failure_not_inferred_from_generic_energy_chain": decisions["knowledge_natural_maturation"].startswith("PARK"),
        "generic_lifecycle_evidence_preserved": decisions["v0680_v0745_evidence"].startswith("RETAIN"),
        "stale_knowledge_named_preflight_superseded": decisions["old_knowledge_named_channel0_preflight"].startswith("SUPERSEDE"),
        "bounded_mechanical_preflight_only": decisions["generic_channel0_observer"].startswith("ALLOW_ONE_MECHANICAL"),
        "scientific_replay_not_automatic": decisions["automatic_all32_scientific_replay"].startswith("BLOCK"),
        "no_runtime_intervention": decisions["environment_or_policy_tuning"] == "BLOCK",
        "fresh_runs_zero": True,
        "simulation_runs_zero": True,
    }
    review = {
        "schema": "se-natural-readback-generational-depth-route-alignment-review-v1",
        "source_contracts": source_contracts,
        "facts": facts,
        "decisions": decisions,
        "contracts": contracts,
        "classification": "ROUTE_SCOPE_DRIFT_CONFIRMED_AFTER_V0679_GENERIC_GENERATIONAL_DEPTH_SPLIT_KNOWLEDGE_MATURATION_PARKED_GENERIC_LIFECYCLE_REHOMED_BOUNDED_OBSERVER_PREFLIGHT_NEXT",
        "superseded_component": SUPERSEDED,
        "next_component": NEXT,
        "simulation_runs": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "intervention_authorized": False,
    }
    canonical = json.dumps(review, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    review["canonical_sha256"] = hashlib.sha256(canonical).hexdigest()
    return review


if __name__ == "__main__":
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))
