from __future__ import annotations

from pathlib import Path
from typing import Any

from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from studies.knowledge_first_newborn_energy_reserve_time_profile_observer_preflight_v1 import (
    preflight as v0701,
)

HORIZON = 192
REQUIREMENT = 1.8
TOL = 4.0e-6
OWNER_KEYS = tuple(v0701.OWNER_KEYS)
OWNER_ANY_FIELDS = tuple(f"{key}_any" for key in OWNER_KEYS)
TIMING_FIELDS = (
    "gross_income_reaches_birth_to_requirement_gap_any",
    "transient_requirement_crossing_any",
    "policy_requirement_crossing_any",
    "transient_ready_not_policy_ready_any",
    "prepolicy_packet_readiness_loss_any",
    "postincome_transient_ready_lost_before_next_policy_any",
)


def source_absent_payload(*, seed: int, world_ticks: int, ordinary_birth_count: int) -> dict[str, Any]:
    if world_ticks != HORIZON:
        raise RuntimeError(f"source-absent world horizon drift: {world_ticks} != {HORIZON}")
    if ordinary_birth_count != 0:
        raise RuntimeError("source absence is incompatible with positive ordinary birth count")
    payload: dict[str, Any] = {
        "seed": int(seed),
        "phase_step_calls": int(world_ticks),
        "source_available": False,
        "source_entity_id": None,
        "source_phase": None,
        "ordinary_birth_count": int(ordinary_birth_count),
        "source_ledger_tick_count": 0,
        "birth_energy": None,
        "death_phase": None,
        "death_cause": None,
        "max_policy_visible_energy": None,
        "max_any_stage_energy": None,
        "positive_income_tick_count": None,
        "positive_income_tick_max_policy_visible_energy": None,
        "all_policy_capture_once": None,
        "all_stage_energy_nonnegative": None,
        "all_effective_outflow_nonnegative": None,
        "all_residual_float_scale": None,
        "max_abs_closure_error": None,
        "sums": None,
        "telescoping_outflow": None,
        "records": None,
        "observer_only": True,
        "shared_runtime_change": False,
    }
    return derive_estimands(payload)


def _postpolicy_income(record: dict[str, Any]) -> float:
    stage = record["stage_income"]
    return float(stage["harvest_commit_income"]) + float(stage["share_income"])


def _postpolicy_peak(record: dict[str, Any]) -> float:
    checkpoints = record["checkpoints"]
    names = (
        "post_harvest_commit",
        "post_share",
        "post_signal",
        "pre_central",
        "post_central",
        "post_physiology",
        "post_association",
        "step_end",
    )
    return max(float(checkpoints[name]) for name in names)


def derive_estimands(raw: dict[str, Any]) -> dict[str, Any]:
    if not raw.get("source_available", True):
        return {
            **raw,
            "reproduction_energy_requirement": REQUIREMENT,
            "birth_to_requirement_gap": None,
            "primary_reserve_class": None,
            **{name: None for name in TIMING_FIELDS},
            **{name: None for name in OWNER_ANY_FIELDS},
            "tracked_positive_energy_income": None,
            "lifetime_effective_total_outflow": None,
            "max_stage_minus_policy_visible_energy": None,
            "maximum_postincome_peak_to_next_policy_loss": None,
            "source_absent_not_negative": True,
            "formal_timing_owner_authority": True,
        }

    records = raw["records"]
    if not records:
        raise RuntimeError("source-present raw requires per-tick records")
    sums = raw["sums"]
    birth = float(raw["birth_energy"])
    gap = REQUIREMENT - birth
    income = float(sums["delta_harvest_income"]) + float(sums["delta_share_income"])
    max_policy = float(raw["max_policy_visible_energy"])
    max_stage = float(raw["max_any_stage_energy"])
    gross_sufficient = income + TOL >= gap
    transient_ready = max_stage + TOL >= REQUIREMENT
    policy_ready = max_policy + TOL >= REQUIREMENT
    if policy_ready:
        reserve_class = "POLICY_READY"
    elif transient_ready:
        reserve_class = "TRANSIENT_READY_NOT_POLICY_READY"
    elif gross_sufficient:
        reserve_class = "GROSS_SUFFICIENT_NEVER_TRANSIENT_READY"
    else:
        reserve_class = "GROSS_INCOME_INSUFFICIENT"

    prepolicy_packet_loss = any(
        float(record["checkpoints"]["post_metabolism"]) + TOL >= REQUIREMENT
        and float(record["checkpoints"]["policy_visible"]) < REQUIREMENT - TOL
        and float(record["owners"]["packet_receive_effective"]) > TOL
        for record in records
    )
    postincome_lost = False
    postincome_losses: list[float] = []
    for index, record in enumerate(records[:-1]):
        if _postpolicy_income(record) <= TOL:
            continue
        peak = _postpolicy_peak(record)
        next_policy = float(records[index + 1]["checkpoints"]["policy_visible"])
        postincome_losses.append(max(0.0, peak - next_policy))
        if peak + TOL >= REQUIREMENT and next_policy < REQUIREMENT - TOL:
            postincome_lost = True

    return {
        **raw,
        "source_available": True,
        "reproduction_energy_requirement": REQUIREMENT,
        "birth_to_requirement_gap": float(gap),
        "primary_reserve_class": reserve_class,
        "gross_income_reaches_birth_to_requirement_gap_any": bool(gross_sufficient),
        "transient_requirement_crossing_any": bool(transient_ready),
        "policy_requirement_crossing_any": bool(policy_ready),
        "transient_ready_not_policy_ready_any": bool(transient_ready and not policy_ready),
        "prepolicy_packet_readiness_loss_any": bool(prepolicy_packet_loss),
        "postincome_transient_ready_lost_before_next_policy_any": bool(postincome_lost),
        **{f"{key}_any": float(sums[key]) > TOL for key in OWNER_KEYS},
        "tracked_positive_energy_income": float(income),
        "lifetime_effective_total_outflow": float(sums["effective_total_outflow"]),
        "max_stage_minus_policy_visible_energy": float(max_stage - max_policy),
        "maximum_postincome_peak_to_next_policy_loss": (
            max(postincome_losses) if postincome_losses else None
        ),
        "source_absent_not_negative": True,
        "formal_timing_owner_authority": True,
    }


def execute_seed(seed: int, output_root: Path) -> dict[str, Any]:
    """Run the canonical v0.701 observer and add formal typed/derived semantics."""
    original_run_arm = f1._run_arm
    arm_report: dict[str, Any] | None = None

    def capture_run_arm(*args, **kwargs):
        nonlocal arm_report
        arm_report = original_run_arm(*args, **kwargs)
        return arm_report

    f1._run_arm = capture_run_arm
    try:
        try:
            raw = v0701.execute(int(seed), Path(output_root))
        except RuntimeError as exc:
            if str(exc) != "development source/horizon missing":
                raise
            if arm_report is None:
                raise RuntimeError("source-absence candidate has no F1 arm report") from exc
            world_ticks = int(arm_report.get("world_ticks", -1))
            births = int(arm_report.get("births", -1))
            if world_ticks != HORIZON or births != 0:
                raise RuntimeError(
                    "v0.701 missing-source signal did not prove exact192 zero-birth source absence"
                ) from exc
            return source_absent_payload(
                seed=int(seed), world_ticks=world_ticks, ordinary_birth_count=births
            )
    finally:
        f1._run_arm = original_run_arm

    if arm_report is None or int(arm_report.get("world_ticks", -1)) != HORIZON:
        raise RuntimeError("source-present F1 arm report did not preserve exact192 horizon")
    if int(raw["phase_step_calls"]) != HORIZON:
        raise RuntimeError("source-present observer horizon drift")
    return derive_estimands({**raw, "source_available": True})


__all__ = [
    "HORIZON",
    "OWNER_ANY_FIELDS",
    "OWNER_KEYS",
    "REQUIREMENT",
    "TIMING_FIELDS",
    "derive_estimands",
    "execute_seed",
    "source_absent_payload",
]
