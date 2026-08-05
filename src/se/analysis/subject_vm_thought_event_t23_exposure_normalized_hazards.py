"""Assessment for T23 exposure-normalized demographic hazards."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json
from ..experiments.subject_vm_thought_event_t19_lineage_frequency import ARMS, PHENOTYPES, SAFE_SCALE
from ..experiments.subject_vm_thought_event_t20_temporal_stability import OBSERVATION_TICKS
from ..experiments.subject_vm_thought_event_t23_exposure_normalized_hazards import (
    T21_PANEL,
    T22_PANEL,
    T23_RECORD_SCHEMA,
    T23_STUDY_SCHEMA,
)
from .subject_vm_thought_event_t14_turnover import _health
from .subject_vm_thought_event_t21_demographic_contributions import (
    HIGH,
    LOW,
    _controls,
    _dominant,
    _q,
)

T23_ASSESSMENT_SCHEMA = "se-subject-vm-thought-event-t23-exposure-normalized-hazards-assessment-v1"
_EXPECTED_RAW_EQUALIZED = {
    13801: "low_birth_advantage",
    13802: "low_survival_advantage",
    13803: "low_survival_advantage",
    13901: "high_birth_suppression",
    13902: "high_birth_suppression",
    13903: "high_birth_suppression",
}
_BIRTH_CLASSES = {"low_birth_advantage", "high_birth_suppression"}
_SURVIVAL_CLASSES = {"low_survival_advantage", "high_mortality_excess"}


def _sum(values: dict[str, int], names: tuple[str, ...]) -> int:
    return sum(int(values[name]) for name in names)


def _rate(numerator: int, denominator: int) -> float:
    if int(denominator) <= 0:
        raise ValueError("T23 formal hazard denominator must be positive")
    return float(int(numerator) / int(denominator))


def _group_rate(
    exposure: dict[str, dict[str, int]],
    numerator: str,
    denominator: str,
    names: tuple[str, ...],
) -> float:
    return _rate(_sum(exposure[numerator], names), _sum(exposure[denominator], names))


def _raw_effects(
    physical: dict[str, Any],
    control: dict[str, Any],
) -> dict[str, int]:
    p = physical["cumulative_demographic_flow"]
    c = control["cumulative_demographic_flow"]
    return {
        "low_birth_advantage": _sum(p["births"], LOW) - _sum(c["births"], LOW),
        "low_survival_advantage": _sum(c["deaths"], LOW) - _sum(p["deaths"], LOW),
        "high_birth_suppression": _sum(c["births"], HIGH) - _sum(p["births"], HIGH),
        "high_mortality_excess": _sum(p["deaths"], HIGH) - _sum(c["deaths"], HIGH),
    }


def _hazard_summary(record: dict[str, Any]) -> dict[str, Any]:
    exposure = record["cumulative_exposure"]
    result: dict[str, Any] = {}
    for label, names in (("low", LOW), ("high", HIGH)):
        entity_ticks = _sum(exposure["entity_ticks"], names)
        eligible_ticks = _sum(exposure["eligible_reproduction_entity_ticks"], names)
        intents = _sum(exposure["reproduction_intents"], names)
        qualified = _sum(exposure["resource_qualified_reproduction_intents"], names)
        births = _sum(exposure["committed_births"], names)
        death_risk = _sum(exposure["death_risk_entity_ticks"], names)
        deaths = _sum(exposure["committed_deaths"], names)
        founder_risk = _sum(exposure["founder_death_risk_ticks"], names)
        founder_deaths = _sum(exposure["founder_deaths"], names)
        descendant_risk = _sum(exposure["descendant_death_risk_ticks"], names)
        descendant_deaths = _sum(exposure["descendant_deaths"], names)
        lineage_ticks = _sum(exposure["lineage_ticks"], names)
        extinctions = _sum(exposure["lineage_extinctions"], names)
        result[label] = {
            "entity_ticks": entity_ticks,
            "eligible_reproduction_entity_ticks": eligible_ticks,
            "reproduction_intents": intents,
            "resource_qualified_reproduction_intents": qualified,
            "committed_births": births,
            "death_risk_entity_ticks": death_risk,
            "committed_deaths": deaths,
            "birth_per_entity_tick": _rate(births, entity_ticks),
            "eligibility_fraction": _rate(eligible_ticks, entity_ticks),
            "reproduction_intent_per_entity_tick": _rate(intents, entity_ticks),
            "reproduction_intent_per_eligible_entity_tick": _rate(intents, eligible_ticks),
            "resource_qualification_per_intent": _rate(qualified, intents),
            "birth_per_eligible_entity_tick": _rate(births, eligible_ticks),
            "birth_per_reproduction_intent": _rate(births, intents),
            "birth_per_resource_qualified_intent": _rate(births, qualified),
            "death_per_at_risk_entity_tick": _rate(deaths, death_risk),
            "founder_death_per_founder_tick": _rate(founder_deaths, founder_risk),
            "descendant_death_per_descendant_at_risk_tick": _rate(
                descendant_deaths, descendant_risk
            ),
            "lineage_extinction_per_lineage_tick": _rate(extinctions, lineage_ticks),
        }
    return result


def _hazard_effects(
    physical: dict[str, Any],
    control: dict[str, Any],
) -> dict[str, float]:
    p = _hazard_summary(physical)
    c = _hazard_summary(control)
    return {
        "low_birth_advantage": (
            p["low"]["birth_per_eligible_entity_tick"]
            - c["low"]["birth_per_eligible_entity_tick"]
        ),
        "low_survival_advantage": (
            c["low"]["death_per_at_risk_entity_tick"]
            - p["low"]["death_per_at_risk_entity_tick"]
        ),
        "high_birth_suppression": (
            c["high"]["birth_per_eligible_entity_tick"]
            - p["high"]["birth_per_eligible_entity_tick"]
        ),
        "high_mortality_excess": (
            p["high"]["death_per_at_risk_entity_tick"]
            - c["high"]["death_per_at_risk_entity_tick"]
        ),
    }


def _hazard_dominant(effects: dict[str, float]) -> str:
    # T21/T22 registered a demographic mechanism *component* by absolute
    # contribution magnitude; the signed value separately records whether the
    # physical arm has an advantage or deficit.  Hazard classification must
    # preserve that registry rather than silently discard negative effects.
    magnitude = {key: abs(float(value)) for key, value in effects.items()}
    if max(magnitude.values(), default=0.0) <= 1e-15:
        return "none"
    return max(magnitude, key=lambda key: (magnitude[key], key))


def _opportunity_effects(
    physical: dict[str, Any],
    control: dict[str, Any],
) -> dict[str, dict[str, float]]:
    p = _hazard_summary(physical)
    c = _hazard_summary(control)
    result: dict[str, dict[str, float]] = {}
    for label in ("low", "high"):
        result[label] = {
            key: float(p[label][key] - c[label][key])
            for key in (
                "eligibility_fraction",
                "reproduction_intent_per_entity_tick",
                "reproduction_intent_per_eligible_entity_tick",
                "resource_qualification_per_intent",
                "birth_per_reproduction_intent",
                "birth_per_resource_qualified_intent",
            )
        }
    return result


def _seed(record: dict[str, Any]) -> dict[str, Any]:
    if record.get("schema") != T23_RECORD_SCHEMA:
        raise ValueError("unsupported T23 seed record schema")
    unsigned = dict(record)
    expected = unsigned.pop("record_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("T23 seed record checksum mismatch")
    arms = record["arms"]
    if set(arms) != set(ARMS):
        raise ValueError("T23 arm set mismatch")
    health = {arm: _health(value)[0] for arm, value in arms.items()}
    content_exact, equal_total_exact = _controls(arms)
    exposure_exact = all(
        value.get("exposure_accounting_exact") is True
        and value.get("lifecycle_identity_reconstruction_exact") is True
        and all(
            all(item["cumulative_population_reconstruction_exact"].values())
            and all(item["interval_population_reconstruction_exact"].values())
            and all(item["cumulative_exposure_bounds_exact"].values())
            for item in value["observation_records"]
        )
        for value in arms.values()
    )
    schedules_exact = all(
        tuple(int(item["branch_tick"]) for item in value["observation_records"])
        == OBSERVATION_TICKS
        for value in arms.values()
    )
    physical = arms["physical-heterogeneous"]["final_metrics"]
    accounting = arms["accounting-only"]["final_metrics"]
    equalized = arms["physical-equalized-total-cost-control"]["final_metrics"]
    raw_a = _raw_effects(physical, accounting)
    raw_e = _raw_effects(physical, equalized)
    hazard_a = _hazard_effects(physical, accounting)
    hazard_e = _hazard_effects(physical, equalized)
    raw_class_a = _dominant(raw_a)
    raw_class_e = _dominant(raw_e)
    hazard_class_a = _hazard_dominant(hazard_a)
    hazard_class_e = _hazard_dominant(hazard_e)
    seed = int(record["seed"])
    return {
        "seed": seed,
        "source_panel": record["source_panel"],
        "shared_checkpoint_sha256": record["shared_checkpoint_sha256"],
        "all_arms_turnover_ready": all(health.values()),
        "health_ready_by_arm": health,
        "content_and_no_recall_controls_exact": content_exact,
        "equal_total_cost_control_exact": equal_total_exact,
        "exposure_accounting_exact": exposure_exact,
        "observation_schedules_exact": schedules_exact,
        "raw_effects_vs_accounting": raw_a,
        "raw_effects_vs_equalized": raw_e,
        "raw_dominant_vs_accounting": raw_class_a,
        "raw_dominant_vs_equalized": raw_class_e,
        "expected_prior_raw_dominant_vs_equalized": _EXPECTED_RAW_EQUALIZED[seed],
        "prior_raw_class_reproduced": raw_class_e == _EXPECTED_RAW_EQUALIZED[seed],
        "hazard_effects_vs_accounting": hazard_a,
        "hazard_effects_vs_equalized": hazard_e,
        "hazard_dominant_vs_accounting": hazard_class_a,
        "hazard_dominant_vs_equalized": hazard_class_e,
        "raw_and_hazard_class_agree_vs_accounting": raw_class_a == hazard_class_a,
        "raw_and_hazard_class_agree_vs_equalized": raw_class_e == hazard_class_e,
        "physical_hazards": _hazard_summary(physical),
        "accounting_hazards": _hazard_summary(accounting),
        "equalized_hazards": _hazard_summary(equalized),
        "opportunity_stage_effects_vs_accounting": _opportunity_effects(
            physical, accounting
        ),
        "opportunity_stage_effects_vs_equalized": _opportunity_effects(
            physical, equalized
        ),
    }


def assess(
    study_report: str | Path,
    *,
    output: str | Path,
    summary_output: str | Path | None = None,
) -> dict[str, Any]:
    path = Path(study_report).expanduser().resolve()
    report = json.loads(path.read_text(encoding="utf-8"))
    if report.get("schema") != T23_STUDY_SCHEMA:
        raise ValueError("unsupported T23 study schema")
    unsigned = dict(report)
    expected = unsigned.pop("study_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("T23 study checksum mismatch")
    per_seed = [_seed(record) for record in report["seed_records"]]

    turnover_ready = all(item["all_arms_turnover_ready"] for item in per_seed)
    controls_exact = all(
        item["content_and_no_recall_controls_exact"]
        and item["equal_total_cost_control_exact"]
        for item in per_seed
    )
    exposure_exact = all(item["exposure_accounting_exact"] for item in per_seed)
    schedules_exact = all(item["observation_schedules_exact"] for item in per_seed)
    raw_reproduced = all(item["prior_raw_class_reproduced"] for item in per_seed)
    passed = bool(
        turnover_ready
        and controls_exact
        and exposure_exact
        and schedules_exact
        and raw_reproduced
    )

    old_survival = [
        item for item in per_seed
        if item["seed"] in (13802, 13803)
    ]
    old_survival_hazard_support = sum(
        item["hazard_dominant_vs_equalized"] in _SURVIVAL_CLASSES
        for item in old_survival
    )
    new_birth = [item for item in per_seed if item["seed"] in T22_PANEL]
    new_birth_hazard_support = sum(
        item["hazard_dominant_vs_equalized"] in _BIRTH_CLASSES
        for item in new_birth
    )
    agreement_e = sum(
        item["raw_and_hazard_class_agree_vs_equalized"] for item in per_seed
    )
    agreement_a = sum(
        item["raw_and_hazard_class_agree_vs_accounting"] for item in per_seed
    )
    class_and_direction_agreement_e = sum(
        item["raw_and_hazard_class_agree_vs_equalized"]
        and float(item["raw_effects_vs_equalized"][item["raw_dominant_vs_equalized"]])
        * float(item["hazard_effects_vs_equalized"][item["hazard_dominant_vs_equalized"]])
        > 0.0
        for item in per_seed
    )
    same_class_direction_reversal_e = sum(
        item["raw_and_hazard_class_agree_vs_equalized"]
        and float(item["raw_effects_vs_equalized"][item["raw_dominant_vs_equalized"]])
        * float(item["hazard_effects_vs_equalized"][item["hazard_dominant_vs_equalized"]])
        < 0.0
        for item in per_seed
    )
    conversion_stages_equal = all(
        abs(float(item["opportunity_stage_effects_vs_equalized"][label][key])) <= 1e-15
        for item in per_seed
        for label in ("low", "high")
        for key in (
            "resource_qualification_per_intent",
            "birth_per_reproduction_intent",
            "birth_per_resource_qualified_intent",
        )
    )
    birth_hazard_localized_to_intent_per_eligible = all(
        abs(
            float(item["hazard_effects_vs_equalized"]["low_birth_advantage"])
            - float(item["opportunity_stage_effects_vs_equalized"]["low"]["reproduction_intent_per_eligible_entity_tick"])
        ) <= 1e-12
        and abs(
            float(item["hazard_effects_vs_equalized"]["high_birth_suppression"])
            + float(item["opportunity_stage_effects_vs_equalized"]["high"]["reproduction_intent_per_eligible_entity_tick"])
        ) <= 1e-12
        for item in per_seed
    )

    if passed and old_survival_hazard_support == len(old_survival):
        status = "qualified-exposure-normalized-hazard-decomposition-survival-class-persists"
        survival_interpretation = "both T21 survival-driven raw classes remain survival-hazard dominant after exposure normalization"
    elif passed and old_survival_hazard_support == 0:
        status = "qualified-exposure-normalized-hazard-decomposition-survival-class-exposure-confounded"
        survival_interpretation = "neither T21 survival-driven raw class remains survival-hazard dominant after exposure normalization"
    elif passed:
        status = "qualified-exposure-normalized-hazard-decomposition-survival-class-partial"
        survival_interpretation = "only part of the T21 survival-driven raw class survives exposure normalization"
    else:
        status = "t23-exposure-normalized-hazard-decomposition-not-qualified"
        survival_interpretation = "hazard decomposition contract failed"

    assessment: dict[str, Any] = {
        "schema": T23_ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "study_report": path.name,
        "study_sha256": expected,
        "seed_count": len(per_seed),
        "seeds": [item["seed"] for item in per_seed],
        "source_panels": report["source_panels"],
        "passed": passed,
        "status": status,
        "turnover_and_control_contract": {
            "all_arms_ready_in_all_sources": turnover_ready,
            "content_and_no_recall_controls_exact": all(
                item["content_and_no_recall_controls_exact"] for item in per_seed
            ),
            "equal_total_cost_control_exact": all(
                item["equal_total_cost_control_exact"] for item in per_seed
            ),
            "replicated_safe_scale": SAFE_SCALE,
            "branch_mutation_enabled": False,
        },
        "hazard_accounting_contract": {
            "entity_tick_definition": report["entity_tick_definition"],
            "death_risk_tick_definition": report["death_risk_tick_definition"],
            "reproduction_opportunity_definition": report["reproduction_opportunity_definition"],
            "reproduction_intent_definition": report["reproduction_intent_definition"],
            "resource_qualified_intent_definition": report["resource_qualified_intent_definition"],
            "exposure_accounting_exact_in_all_arms": exposure_exact,
            "observation_schedules_exact": schedules_exact,
            "prior_raw_demographic_classes_reproduced": raw_reproduced,
            "hazard_observer_is_read_only": report["hazard_observer_is_read_only"],
        },
        "cross_panel_hazard_result": {
            "old_survival_raw_seed_count": len(old_survival),
            "old_survival_class_remaining_hazard_dominant_count": old_survival_hazard_support,
            "new_birth_raw_seed_count": len(new_birth),
            "new_birth_class_remaining_hazard_dominant_count": new_birth_hazard_support,
            "raw_hazard_agreement_vs_equalized_count": agreement_e,
            "raw_hazard_agreement_vs_accounting_count": agreement_a,
            "raw_hazard_class_and_direction_agreement_vs_equalized_count": class_and_direction_agreement_e,
            "same_class_direction_reversal_vs_equalized_count": same_class_direction_reversal_e,
            "survival_class_interpretation": survival_interpretation,
            "exposure_normalization_changes_at_least_one_equalized_class": agreement_e < len(per_seed),
        },
        "reproduction_opportunity_chain_result": {
            "resource_qualification_and_birth_conversion_equal_across_physical_equalized": conversion_stages_equal,
            "birth_hazard_difference_localized_to_intent_per_eligible_opportunity": birth_hazard_localized_to_intent_per_eligible,
            "capacity_or_commit_conversion_explains_birth_hazard_difference": not conversion_stages_equal,
        },
        "per_seed": per_seed,
        "authorized_claims": [
            "birth, death, founder/descendant and lineage-extinction hazards are normalized by exact runtime exposure denominators across both frozen source panels",
            "policy-level reproduction eligibility, chosen intents, resource qualification and committed births are separated without changing simulation behaviour",
            "raw demographic mechanism classes may be compared with exposure-normalized hazard classes under accounting and equal-total controls",
        ],
        "forbidden_claims": [
            "hazard differences establish natural selection or universal ecological fitness",
            "exposure-normalized birth or death rates establish cognitive value, reasoning or language",
            "raw count classes may be retained when their hazard-normalized counterpart changes without reporting exposure confounding",
            "source panels, safe scale, controls or horizon may be changed after inspecting hazard results",
        ],
        "next_stage": (
            "T24 replicate the exposure-normalized hazard classes on a new independent source panel and separate eligibility, intent and conversion stages"
            if passed
            else
            "T24 repair exposure accounting without changing source panels, scale, controls, horizon or raw-class registry"
        ),
    }
    assessment["assessment_sha256"] = _canonical_sha256(assessment)
    _write_json(Path(output), assessment)
    if summary_output is not None:
        lines = [
            "# ThoughtEvent T23 暴露归一化人口 hazard 审计",
            "",
            f"- 状态：`{status}`",
            f"- 暴露计数精确：`{exposure_exact}`",
            f"- 旧 survival raw class 保留 hazard 主导：`{old_survival_hazard_support}/{len(old_survival)}`",
            f"- 新 birth raw class 保留 hazard 主导：`{new_birth_hazard_support}/{len(new_birth)}`",
            f"- raw/hazard 等成本分类一致：`{agreement_e}/{len(per_seed)}`",
            "",
            "该结果只审计暴露归一化 hazard 与繁殖机会链，不授权自然选择、适应度或认知价值解释。",
            "",
        ]
        Path(summary_output).write_text("\n".join(lines), encoding="utf-8")
    return assessment


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--study-report", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--summary-output")
    args = parser.parse_args()
    result = assess(
        args.study_report,
        output=args.output,
        summary_output=args.summary_output,
    )
    print(json.dumps({"passed": result["passed"], "status": result["status"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
