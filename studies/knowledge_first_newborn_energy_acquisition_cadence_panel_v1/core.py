from __future__ import annotations

from pathlib import Path
from typing import Any

from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from studies.knowledge_first_newborn_energy_acquisition_cadence_observer_preflight_v1 import (
    preflight as v0712,
)
from studies.knowledge_first_newborn_energy_reserve_time_profile_observer_preflight_v1 import (
    preflight as v0701,
)
from studies.knowledge_first_newborn_energy_reserve_time_profile_panel_v1.core import (
    derive_estimands as derive_reserve_estimands,
    source_absent_payload as reserve_source_absent_payload,
)

HORIZON = 192
TOL = 4.0e-6


def _acquisition_estimands(raw: dict[str, Any]) -> dict[str, Any]:
    records = raw.get('records')
    if records is None:
        return {
            'channel0_harvest_store_ingress_total': None,
            'channel0_harvest_store_ingress_positive_tick_count': None,
            'channel0_harvest_store_ingress_positive_tick_density': None,
            'channel0_object_store_signed_delta_total': None,
            'channel0_object_store_positive_ingress_total': None,
            'channel0_object_store_negative_outflow_total': None,
            'channel0_object_store_ingress_positive_tick_count': None,
            'channel0_object_store_ingress_positive_tick_density': None,
            'resource_affinity0': None,
            'resource_store_capacity0': None,
            'resource_conversion_capacity0': None,
            'channel0_pre_metabolism_store_positive_tick_count': None,
            'channel0_pre_metabolism_store_positive_tick_density': None,
            'channel0_conversion_saturated_tick_count': None,
            'channel0_conversion_saturated_tick_density': None,
            'channel0_store_backlog_area': None,
            'realized_resource_energy_total': None,
            'realized_resource_energy_positive_tick_count': None,
            'realized_resource_energy_positive_tick_density': None,
            'raw_share_store_delta_exact_zero': None,
        }
    count = len(records)
    if count <= 0:
        raise RuntimeError('source-present acquisition raw requires per-tick records')
    harvest = [float(row['harvest_store_delta'][0]) for row in records]
    object_delta = [float(row['object_store_delta'][0]) for row in records]
    pre_store = [float(row['store_pre_metabolism'][0]) for row in records]
    realized = [float(row['realized_resource_energy']) for row in records]
    raw_share_abs = [abs(float(x)) for row in records for x in row['raw_share_store_delta']]
    static = raw['static_source']
    cap0 = float(static['resource_conversion_capacity'][0])
    saturated = sum(value > cap0 + TOL for value in pre_store)
    return {
        'channel0_harvest_store_ingress_total': float(sum(harvest)),
        'channel0_harvest_store_ingress_positive_tick_count': sum(value > TOL for value in harvest),
        'channel0_harvest_store_ingress_positive_tick_density': sum(value > TOL for value in harvest) / count,
        'channel0_object_store_signed_delta_total': float(sum(object_delta)),
        'channel0_object_store_positive_ingress_total': float(sum(max(value, 0.0) for value in object_delta)),
        'channel0_object_store_negative_outflow_total': float(sum(max(-value, 0.0) for value in object_delta)),
        'channel0_object_store_ingress_positive_tick_count': sum(value > TOL for value in object_delta),
        'channel0_object_store_ingress_positive_tick_density': sum(value > TOL for value in object_delta) / count,
        'resource_affinity0': float(static['resource_affinity'][0]),
        'resource_store_capacity0': float(static['resource_store_capacity'][0]),
        'resource_conversion_capacity0': cap0,
        'channel0_pre_metabolism_store_positive_tick_count': sum(value > TOL for value in pre_store),
        'channel0_pre_metabolism_store_positive_tick_density': sum(value > TOL for value in pre_store) / count,
        'channel0_conversion_saturated_tick_count': int(saturated),
        'channel0_conversion_saturated_tick_density': saturated / count,
        'channel0_store_backlog_area': float(sum(pre_store)),
        'realized_resource_energy_total': float(sum(realized)),
        'realized_resource_energy_positive_tick_count': sum(value > TOL for value in realized),
        'realized_resource_energy_positive_tick_density': sum(value > TOL for value in realized) / count,
        'raw_share_store_delta_exact_zero': max(raw_share_abs or [0.0]) <= TOL,
    }


def source_absent_payload(*, seed: int, world_ticks: int, ordinary_birth_count: int) -> dict[str, Any]:
    reserve = reserve_source_absent_payload(
        seed=int(seed), world_ticks=int(world_ticks), ordinary_birth_count=int(ordinary_birth_count)
    )
    acquisition = {
        'seed': int(seed),
        'phase_step_calls': int(world_ticks),
        'source_available': False,
        'source_entity_id': None,
        'source_phase': None,
        'ordinary_birth_count': int(ordinary_birth_count),
        'source_policy_tick_count': 0,
        'death_phase': None,
        'death_cause': None,
        'static_source': None,
        'harvest_attempt_count': None,
        'harvest_success_count': None,
        'harvest_raw_resource_delta_sum': None,
        'realized_resource_energy': None,
        'direct_energy_share_received': None,
        'max_resource_store': None,
        'positive_resource_energy_tick_count': None,
        'channel0_conversion_saturated_tick_count': None,
        'positive_harvest_store0_tick_count': None,
        'positive_raw_share_store0_tick_count': None,
        'positive_object_store0_tick_count': None,
        'max_metabolism_store_abs_error': None,
        'max_whole_tick_store_abs_error': None,
        'max_realized_vs_converted0_abs_error': None,
        'max_converted0_rule_abs_error': None,
        'max_harvest_assimilation_abs_error': None,
        'max_store_continuity_abs_error': None,
        'records': None,
        'observer_only': True,
        'shared_runtime_change': False,
    }
    return {
        'seed': int(seed),
        'phase_step_calls': int(world_ticks),
        'source_available': False,
        'source_entity_id': None,
        'source_phase': None,
        'ordinary_birth_count': int(ordinary_birth_count),
        'source_ledger_tick_count': 0,
        'reserve': reserve,
        'acquisition': acquisition,
        'acquisition_estimands': _acquisition_estimands(acquisition),
        'same_source_same_run_join': True,
        'arm_invocation_count': 1,
        'observer_only': True,
        'shared_runtime_change': False,
    }


def execute_seed(seed: int, output_root: Path) -> dict[str, Any]:
    """Execute one F1 world while stacking v0.701 reserve and v0.712 acquisition observers."""
    original_run_arm = f1._run_arm
    arm_report: dict[str, Any] | None = None
    reserve_raw: dict[str, Any] | None = None
    reserve_source_absent = False
    arm_invocations = 0

    def composed_run_arm(*args, **kwargs):
        nonlocal arm_report, reserve_raw, reserve_source_absent, arm_invocations
        outer_hook = f1._run_arm

        def capture_original(*inner_args, **inner_kwargs):
            nonlocal arm_report, arm_invocations
            arm_invocations += 1
            if arm_invocations != 1:
                raise RuntimeError('combined observer attempted multiple F1 arm invocations')
            arm_report = original_run_arm(*inner_args, **inner_kwargs)
            return arm_report

        f1._run_arm = capture_original
        try:
            try:
                # v0.701 sees the already-installed v0.712 wrappers as its original
                # boundaries, so its observer stacks around the same one F1 run.
                reserve_raw = v0701.execute(int(seed), Path(output_root) / 'combined_f1')
            except RuntimeError as exc:
                if str(exc) != 'development source/horizon missing':
                    raise
                reserve_source_absent = True
        finally:
            f1._run_arm = outer_hook
        if arm_report is None:
            raise RuntimeError('combined observer did not receive F1 arm report')
        return arm_report

    f1._run_arm = composed_run_arm
    acquisition_raw: dict[str, Any] | None = None
    acquisition_source_absent = False
    try:
        try:
            acquisition_raw = v0712.execute(int(seed), Path(output_root) / 'acquisition_overlay')
        except RuntimeError as exc:
            if str(exc) != 'development acquisition observer incomplete':
                raise
            acquisition_source_absent = True
    finally:
        f1._run_arm = original_run_arm

    if arm_invocations != 1 or arm_report is None:
        raise RuntimeError('combined observer did not execute exactly one F1 arm')
    world_ticks = int(arm_report.get('world_ticks', -1))
    births = int(arm_report.get('births', -1))
    if world_ticks != HORIZON:
        raise RuntimeError(f'combined observer horizon drift: {world_ticks} != {HORIZON}')

    if reserve_source_absent or acquisition_source_absent:
        if not (reserve_source_absent and acquisition_source_absent):
            raise RuntimeError('reserve/acquisition source-absence disagreement')
        if births != 0:
            raise RuntimeError('combined source absence requires exact zero ordinary births')
        return source_absent_payload(seed=int(seed), world_ticks=world_ticks, ordinary_birth_count=births)

    if reserve_raw is None or acquisition_raw is None:
        raise RuntimeError('combined source-present observer missing one projection')
    reserve = derive_reserve_estimands({**reserve_raw, 'source_available': True})
    acquisition = {**acquisition_raw, 'source_available': True}
    common = (
        int(reserve['source_entity_id']) == int(acquisition['source_entity_id'])
        and int(reserve['source_phase']) == int(acquisition['source_phase'])
        and int(reserve['source_ledger_tick_count']) == int(acquisition['source_policy_tick_count'])
        and int(reserve['ordinary_birth_count']) == int(acquisition['ordinary_birth_count'])
    )
    if not common:
        raise RuntimeError('combined reserve/acquisition source identity or tick join drift')
    reserve_steps = [int(row['phase_step']) for row in reserve['records']]
    acquisition_steps = [int(row['phase_step']) for row in acquisition['records']]
    if reserve_steps != acquisition_steps:
        raise RuntimeError('combined reserve/acquisition per-tick phase join drift')
    return {
        'seed': int(seed),
        'phase_step_calls': world_ticks,
        'source_available': True,
        'source_entity_id': int(reserve['source_entity_id']),
        'source_phase': int(reserve['source_phase']),
        'ordinary_birth_count': int(reserve['ordinary_birth_count']),
        'source_ledger_tick_count': int(reserve['source_ledger_tick_count']),
        'reserve': reserve,
        'acquisition': acquisition,
        'acquisition_estimands': _acquisition_estimands(acquisition),
        'same_source_same_run_join': True,
        'arm_invocation_count': arm_invocations,
        'observer_only': True,
        'shared_runtime_change': False,
    }


__all__ = ['HORIZON', 'TOL', 'execute_seed', 'source_absent_payload']
