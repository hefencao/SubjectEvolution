from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "review.json"
V0909 = ROOT / "studies/knowledge_integrated_natural_sender_content_development_observer_v1/preflight.json"
V0860 = ROOT / "studies/knowledge_compositional_donor_current_full_support_learning_substrate_composition_v1/preflight.json"
OLD_U0 = ROOT / "studies/knowledge_natural_horizontal_u0_source_health_formal_panel_assessment_v1/assessment.json"
EXPECTED_V0909 = "4a27d9d43d1a15d18b2c80e592b5e3137ad0bf3348643f157afc2d85889dc2f8"
EXPECTED_V0860 = "dbab66d704cfb759ce4bd087040954562e7373d5b36e413eb86c5427a745f948"
NEXT = "DESIGN_GENERIC_SUBJECT_VM_NATURAL_DEPTH_SOURCE_SUPPLY_CALIBRATION"


def _load_exact(path: Path, expected: str | None = None) -> dict[str, Any]:
    value = json.loads(path.read_text())
    if expected is not None:
        body = dict(value)
        got = body.pop("canonical_sha256", None)
        if got != expected or canonical_sha256(body) != expected:
            raise RuntimeError(f"canonical drift: {path}")
    return value


def _hist(value: dict[str, Any], name: str) -> dict[int, int]:
    return {int(k): int(v) for k, v in value["joint_supply"][name].items()}


def _cumulative(hist: dict[int, int], generation: int) -> int:
    return sum(count for g, count in hist.items() if g <= generation)


def build_review() -> dict[str, Any]:
    v909 = _load_exact(V0909, EXPECTED_V0909)
    v860 = _load_exact(V0860, EXPECTED_V0860)
    old = _load_exact(OLD_U0)
    natural = v909["development_pair"]["observed"]
    accounting = v860["candidate_accounting"]
    ingress = accounting["feedback_ingress"]
    plasticity = accounting["feedback_plasticity"]
    ingress_rate = float(ingress["mutated_births"]) / float(ingress["inherited_births"])
    plasticity_rate = float(plasticity["mutated_births"]) / float(plasticity["inherited_births"])
    births = int(natural["total_births"])
    p0_ingress = (1.0 - ingress_rate) ** births
    p0_plasticity = (1.0 - plasticity_rate) ** births
    fact_hist = _hist(v860, "first_fact_joint_generation_histogram")
    any_hist = _hist(v860, "first_joint_generation_histogram")
    earliest_fact = min(fact_hist)
    earliest_any = min(any_hist)
    natural_depth = int(natural["living_max_generation"])
    old_births = old["demographics"]["accepted_births"]

    facts = {
        "v0909_exact": v909["canonical_sha256"] == EXPECTED_V0909,
        "v0860_exact": v860["canonical_sha256"] == EXPECTED_V0860,
        "natural_development_births44": births == 44,
        "natural_development_max_generation2": natural_depth == 2,
        "natural_feedback_ingress_mutations_zero": int(natural["feedback_ingress_mutated_births"]) == 0,
        "natural_feedback_plasticity_mutations_zero": int(natural["feedback_plasticity_mutated_births"]) == 0,
        "natural_signal_pending_cooccurrence_positive": int(v909["development_stage_counts"]["FINAL_SIGNAL_PENDING"]) == 23,
        "natural_pending_content_zero": int(v909["development_stage_counts"]["PENDING_FLOAT_NONZERO"]) == 0,
        "v0860_earliest_any_joint_generation28": earliest_any == 28,
        "v0860_earliest_fact_joint_generation28": earliest_fact == 28,
        "v0860_fact_joint_zero_through_generation24": _cumulative(fact_hist, 24) == 0,
        "v0860_fact_joint_only3of1024_by_generation44": _cumulative(fact_hist, 44) == 3,
        "v0860_fact_joint241of1024_by_generation256": _cumulative(fact_hist, 256) == 241,
        "effective_ingress_mutation_rate_below_half_percent": ingress_rate < 0.005,
        "effective_plasticity_mutation_rate_below_half_percent": plasticity_rate < 0.005,
        "zero_ingress_in44_births_is_high_probability": p0_ingress > 0.8,
        "zero_plasticity_in44_births_is_high_probability": p0_plasticity > 0.8,
        "old_u0_1000tick_births_median50": float(old_births["event_count_median"]) == 50.0,
        "old_u0_1000tick_births_range46_62": int(old_births["event_count_min"]) == 46 and int(old_births["event_count_max"]) == 62,
        "old_u0_1000tick_sender_content_zero": int(old["content_assessment"]["W5F_sender_float_nonzero_freeze"]["event_count_total"]) == 0,
    }
    contracts = {
        "zero_simulation": True,
        "no_new_births": True,
        "no_tick_extension": True,
        "no_seed_replacement": True,
        "do_not_promote_a1_bootstrap_to_u0": True,
        "do_not_tune_rates_from_share_packet_receiver_outcomes": True,
        "do_not_enable_nglk_as_shortcut": True,
        "do_not_enable_genome_organization_as_shortcut": True,
        "do_not_enable_two_parent_as_shortcut": True,
        "separate_de_novo_supply_from_recombination_of_existing_variation": True,
        "natural_generation_depth_is_primary_scale_for_next_calibration": True,
        "next_calibration_is_task_neutral": True,
        "next_calibration_no_world_fitness_selection": True,
        "extreme_calibration_result_requires_architecture_review_not_auto_promotion": True,
    }
    options = {
        "EXTEND_CURRENT_WORLD_TICKS": {
            "decision": "REJECT_AS_IMMEDIATE_NEXT",
            "reason": "The bottleneck is birth/generation-mediated structural supply. Historical 1000-tick U0 worlds still produced only 46-62 births/world and zero sender content; current evidence does not show that tick extension yields the 28+ sequential generations where generic joint Learning supply first appeared mechanically.",
        },
        "INCREASE_ONLY_KNOWLEDGE_LEARNING_OWNER_RATES": {
            "decision": "REJECT_AS_DIRECT_REPAIR",
            "reason": "The same sparse de-novo search geometry also governs generic graph morphology and operation/address structures. Choosing rates from SHARE/packet outcomes would be task-local tuning. Rates may only be explored in a task-neutral natural-depth supply calibration.",
        },
        "ENABLE_NGLK": {
            "decision": "REJECT",
            "reason": "NGLK correlates node-local mutation hosts but does not establish a need to correlate independent outer owner hits; current U0 authority keeps it off and no hard generic need has been shown.",
        },
        "ENABLE_TWO_PARENT_RECOMBINATION": {
            "decision": "DEFER",
            "reason": "Two-parent heredity can recombine existing heritable variation, but v0.909 has zero feedback/plasticity mutations to recombine and prior natural pairing work found useful heritable contrast sparse. It does not solve de-novo provisioning first.",
        },
        "ENABLE_GENOME_ORGANIZATION": {
            "decision": "DEFER",
            "reason": "GenomeOrganization is a broad default-off organization substrate and may matter once co-adapted variation exists. The current earliest failure is de-novo owner supply at generation2, so turning it on now would conflate provisioning with organization.",
        },
        "A1_STANDING_OR_RANDOM_FOUNDER_BOOTSTRAP": {
            "decision": "CONTROL_ONLY",
            "reason": "Useful for assisted reachability/source-health controls but explicitly forbidden from silently replacing the U0 empty-founder authority or becoming a production initializer claim.",
        },
        "GENERIC_NATURAL_DEPTH_SOURCE_SUPPLY_CALIBRATION": {
            "decision": "SELECT",
            "reason": "Measure task-neutral graph/trace/input/output/feedback/eligibility supply at generation depths 2/4/8 across generic mutation/search profiles. This directly tests whether parameter scale can plausibly match the small-world evolutionary budget before admitting founder/development/organization changes.",
        },
    }
    metrics = {
        "v0909": {
            "births": births,
            "living_max_generation": natural_depth,
            "topology_mutated_births": int(natural["topology_mutated_births"]),
            "feedback_ingress_mutated_births": int(natural["feedback_ingress_mutated_births"]),
            "feedback_plasticity_mutated_births": int(natural["feedback_plasticity_mutated_births"]),
            "signal_pending_events": int(v909["development_stage_counts"]["FINAL_SIGNAL_PENDING"]),
            "pending_nonzero_events": int(v909["development_stage_counts"]["PENDING_FLOAT_NONZERO"]),
        },
        "v0860_generic_supply": {
            "lineages": 1024,
            "generations": 256,
            "earliest_any_joint_generation": earliest_any,
            "earliest_fact_joint_generation": earliest_fact,
            "fact_joint_by_generation": {str(g): _cumulative(fact_hist, g) for g in (2, 4, 8, 16, 24, 28, 32, 44, 64, 128, 256)},
            "effective_ingress_mutation_rate_per_birth": ingress_rate,
            "effective_plasticity_mutation_rate_per_birth": plasticity_rate,
            "expected_ingress_mutations_in44_births": ingress_rate * births,
            "expected_plasticity_mutations_in44_births": plasticity_rate * births,
            "probability_zero_ingress_in44_births": p0_ingress,
            "probability_zero_plasticity_in44_births": p0_plasticity,
        },
        "historical_1000tick_u0": {
            "worlds": int(old["source_count"]),
            "ticks_per_world": int(old["ticks_per_source"]),
            "births_min": int(old_births["event_count_min"]),
            "births_median": float(old_births["event_count_median"]),
            "births_max": int(old_births["event_count_max"]),
            "sender_float_nonzero_events": int(old["content_assessment"]["W5F_sender_float_nonzero_freeze"]["event_count_total"]),
        },
        "depth_ratio_earliest_fact_joint_to_natural_living_max": earliest_fact / max(natural_depth, 1),
    }
    out = {
        "schema": "se-subjectvm-natural-depth-source-supply-mismatch-review-v1",
        "status": "GENERIC_EVOLUTIONARY_DEPTH_MISMATCH_IDENTIFIED_TASK_NEUTRAL_SUPPLY_CALIBRATION_NEXT",
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "review_contracts": contracts,
        "review_contract_passed": sum(map(bool, contracts.values())),
        "review_contract_total": len(contracts),
        "metrics": metrics,
        "route_options": options,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "new_mechanism": False,
        "next_component": NEXT,
        "claim_boundary": "Source-first architecture/supply review only. Current evidence identifies a mismatch between U0 small-world generational depth and generic independent birth-mutation supply; it does not establish which parameter or architecture should change. The next step is task-neutral natural-depth supply calibration, not a Knowledge-specific repair.",
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def validate_review(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        raise RuntimeError([k for k, v in value["source_facts"].items() if not v])
    if value["review_contract_passed"] != value["review_contract_total"]:
        raise RuntimeError([k for k, v in value["review_contracts"].items() if not v])
    if value["route_options"]["GENERIC_NATURAL_DEPTH_SOURCE_SUPPLY_CALIBRATION"]["decision"] != "SELECT":
        raise RuntimeError("natural-depth supply calibration route drift")


def main() -> None:
    value = build_review()
    validate_review(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "status": value["status"],
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "contracts": f"{value['review_contract_passed']}/{value['review_contract_total']}",
        "metrics": value["metrics"],
        "routes": value["route_options"],
        "next": value["next_component"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
