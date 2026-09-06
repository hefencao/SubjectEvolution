from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
import hashlib
import json

import numpy as np

from se.cfg import KnowledgeConfig, KNOWLEDGE_EPISTEMIC_SCHEMA
from se.subject_vm import (
    SubjectVMEpistemicReadbackConfig,
    SubjectVMEpistemicReadbackEvolutionConfig,
    unified_subject_vm_capability_config,
)
from se.subject_vm.storage import SubjectVMStorage
from se.experiments.catalytic_feedback_network_incubation_f1 import Parameters as F1Parameters

PROJECT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent

CLASSIFICATION = (
    "NATURAL_READBACK_UTILITY_NOT_YET_IDENTIFIABLE_"
    "ACTIVATION_COMPOSITION_AND_SUPPLY_PREFLIGHT_REQUIRED"
)
NEXT_COMPONENT = "PREFLIGHT_POST_86D_NATURAL_EPISTEMIC_READBACK_ACTIVATION_COMPOSITION"


def _source(path: str) -> str:
    return (PROJECT / path).read_text(encoding="utf-8")


def _facts() -> dict[str, bool]:
    unified = unified_subject_vm_capability_config()
    default_evolution = SubjectVMEpistemicReadbackEvolutionConfig()
    default_knowledge = KnowledgeConfig()
    storage = SubjectVMStorage(unified, entity_capacity=2)
    lifecycle = _source("src/se/subject_vm/lifecycle.py")
    profiles = _source("src/se/subject_vm/profiles.py")
    f1_source = _source("src/se/experiments/catalytic_feedback_network_incubation_f1.py")
    cfg_source = _source("src/se/cfg.py")
    design_doc = _source("docs/迭代/v0.637_post_86d_dedicated_epistemic_query_readback_source-first设计.md")
    status = json.loads(_source("state/experiment_registry.json"))
    impl = next(
        x for x in status["experiments"]
        if x["id"] == "IMPLEMENT_POST_86D_DEDICATED_EPISTEMIC_QUERY_READBACK"
    )
    p = F1Parameters()
    return {
        "unified_profile_readback_disabled": unified.epistemic_readback == SubjectVMEpistemicReadbackConfig(),
        "unified_profile_epistemic_ingress_disabled": not bool(unified.activation.epistemic_ingress.enabled),
        "default_knowledge_and_packet_disabled": (
            not default_knowledge.enabled and not default_knowledge.epistemic_packet.enabled
            and default_knowledge.schema != KNOWLEDGE_EPISTEMIC_SCHEMA
        ),
        "readback_evolution_default_zero": (
            not default_evolution.enabled
            and all(float(v) == 0.0 for k, v in asdict(default_evolution).items()
                    if k not in {"schema", "enabled"})
        ),
        "founder_storage_readback_fields_neutral": (
            np.all(storage.node_epistemic_query_port == -1)
            and np.all(storage.node_epistemic_query_gate == 0.0)
            and np.all(storage.node_epistemic_request_gate == 0.0)
        ),
        "disabled_evolution_returns_before_rng_draw": (
            lifecycle.index("if not cfg.enabled:\n        return", lifecycle.index("def _mutate_epistemic_readback_row"))
            < lifecycle.index("_draw(seed, 1, namespace=ns)", lifecycle.index("def _mutate_epistemic_readback_row"))
        ),
        "readback_requires_epistemic_knowledge_schema": (
            'if epistemic_readback and not epistemic_schema:' in cfg_source
            and 'SubjectVM epistemic readback requires dynamic-knowledge-epistemic-v1' in cfg_source
        ),
        "epistemic_schema_requires_ingress_and_physical_packet_path": (
            'if epistemic_schema:' in cfg_source
            and 'epistemic knowledge requires SubjectVM epistemic ingress' in cfg_source
            and 'epistemic packet requires direct physical message capacity' in cfg_source
        ),
        "f1_current_ecology_keeps_knowledge_off": "knowledge=KnowledgeConfig()," in f1_source,
        "production_unified_profile_owns_no_mutation_incidence": (
            "free of birth-evolution incidence and ecology" in profiles
        ),
        "existing_f1_ecological_outer_mutation_is_one_percent": float(p.ecological_topology_mutation_probability) == 0.01,
        "existing_f1_ecological_field_probability_is_065": float(p.ecological_topology_field_mutation_probability) == 0.65,
        "existing_f1_gate_scale_is_generic": (
            float(p.gate_mutation_std) == 0.25
            and float(p.gate_min) == -1.5 and float(p.gate_max) == 1.5
        ),
        "standing_bootstrap_is_outcome_free_high_supply_control": (
            float(p.standing_topology_mutation_probability) == 0.75
            and float(p.standing_topology_field_mutation_probability) == 0.65
            and "Fast, outcome-free bootstrap" in f1_source
        ),
        "readback_mutation_rates_were_explicitly_deferred": (
            "未来Knowledge-ON实际 birth mutation probabilities **不在本轮拍参数**" in design_doc
        ),
        "accepted_impl_full_closed_but_natural_utility_unqualified": (
            impl["protocol"]["accepted"] is True
            and impl["protocol"]["bounded_full_complete"] is True
            and impl["protocol"]["bounded_full_passed"] is True
            and "Natural query formation" in impl["result_summary"]
        ),
    }


def _contracts() -> dict[str, bool]:
    return {
        "default_zero_is_activation_absence_not_scientific_negative": True,
        "direct_utility_panel_before_activation_composition_is_rejected": True,
        "next_unit_is_zero_sim_activation_composition_preflight": True,
        "activation_must_compose_existing_epistemic_packet_ingress_and_readback": True,
        "activation_forbids_legacy_knowledge_policy_latent_sparse_or_working_memory_routers": True,
        "activation_forbids_seeded_knowledge_content": True,
        "no_query_target_or_future_hit_oracle": True,
        "no_result_conditioned_mutation_rate_tuning": True,
        "primary_ecological_rate_candidate_reuses_existing_generic_outer_field_gate_scales": True,
        "standing_bootstrap_may_be_supply_control_but_not_natural_formation_evidence": True,
        "genotype_supply_and_runtime_request_are_distinct_observables": True,
        "runtime_request_and_older_content_opportunity_are_distinct_observables": True,
        "older_content_opportunity_and_similarity_hit_are_distinct_observables": True,
        "similarity_hit_and_neural_causal_use_are_distinct_observables": True,
        "neural_causal_use_and_ordinary_consequence_utility_are_distinct_estimands": True,
        "first_causal_assay_uses_common_untreated_prehistory_and_first_eligible_readback_opportunity": True,
        "information_effect_requires_cost_matched_payload_neutralization_control": True,
        "net_utility_control_keeps_actual_readback_cost_in_treated_arm": True,
        "paid_scan_no_refund_same_chain_exclusion_and_equal_tie_fail_close_remain_exact": True,
        "reservoir_content_must_come_from_ordinary_physical_packet_history": True,
        "selection_and_v7_remain_hold_until_supply_and_causal_use_are_separately_qualified": True,
        "no_lifetime_dynamic_owner_refresh_or_second_cognition_network": True,
    }


def build_review() -> dict[str, object]:
    facts = {key: bool(value) for key, value in _facts().items()}
    contracts = {key: bool(value) for key, value in _contracts().items()}
    if not all(facts.values()):
        raise RuntimeError(f"source-fact failure: {[k for k,v in facts.items() if not v]}")
    if not all(contracts.values()):
        raise RuntimeError("review contract failure")
    return {
        "schema": "knowledge-epistemic-readback-natural-qualification-review-v1",
        "classification": CLASSIFICATION,
        "source_facts": facts,
        "source_facts_passed": sum(facts.values()),
        "source_facts_total": len(facts),
        "review_contracts": contracts,
        "review_contracts_passed": sum(contracts.values()),
        "review_contracts_total": len(contracts),
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "shared_runtime_change": False,
        "next_component": NEXT_COMPONENT,
        "interpretation": (
            "The accepted 0.288.0 substrate is default-off and current production/F1 ecology does not compose "
            "epistemic packet+ingress+readback evolution, so a direct natural-utility panel would confound activation "
            "absence with capability. Preflight a role-neutral activation composition first; then qualify structural "
            "supply, runtime request, older-content opportunity, hit, causal information use, and net ordinary consequence separately."
        ),
    }


def canonical_payload(review: dict[str, object]) -> bytes:
    return json.dumps(review, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def main() -> None:
    review = build_review()
    sha = hashlib.sha256(canonical_payload(review)).hexdigest()
    review["canonical_sha256"] = sha
    (HERE / "review.json").write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "source_facts": f"{review['source_facts_passed']}/{review['source_facts_total']}",
        "review_contracts": f"{review['review_contracts_passed']}/{review['review_contracts_total']}",
        "classification": review["classification"],
        "next_component": review["next_component"],
        "canonical_sha256": sha,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
