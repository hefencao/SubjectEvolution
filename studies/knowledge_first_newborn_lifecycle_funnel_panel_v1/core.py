from __future__ import annotations
from pathlib import Path
from typing import Any
from studies.knowledge_first_newborn_lifecycle_funnel_observer_preflight_v1.preflight import execute as execute_observer

def execute_seed(seed:int, output_root:Path)->dict[str,Any]:
    raw=execute_observer(int(seed),Path(output_root))
    records=raw.pop('records')
    energy_any=bool(raw['energy_ready_tick_count'])
    fertility_any=bool(raw['fertility_ready_tick_count'])
    eligible_any=bool(raw['eligible_tick_count'])
    attempt_any=bool(raw['reproduce_attempt_count'])
    success_any=bool(raw['reproduce_success_count'])
    direct_any=bool(raw['direct_birth_count'])
    max_energy=max((float(r['energy_at_policy']) for r in records),default=None)
    max_fertility=max((float(r['fertility_at_policy_feature']) for r in records),default=None)
    return {
        **raw,
        'energy_ready_any':energy_any,
        'fertility_ready_any':fertility_any,
        'eligible_any':eligible_any,
        'energy_and_fertility_each_any_without_overlap':bool(energy_any and fertility_any and not eligible_any),
        'attempt_any':attempt_any,
        'success_any':success_any,
        'direct_birth_any':direct_any,
        'max_energy_at_policy':max_energy,
        'max_fertility_at_policy_feature':max_fertility,
        'single_category_secondary_only':True,
        'formal_authority_nonexclusive_stages':True,
    }
