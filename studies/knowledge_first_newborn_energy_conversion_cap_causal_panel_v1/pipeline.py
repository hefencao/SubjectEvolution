from __future__ import annotations

from pathlib import Path
from typing import Any

from se.runtime.sim import Simulation
from studies.knowledge_first_newborn_energy_conversion_cap_causal_panel_pipeline_preflight_v1 import core

PRE_SOURCE_SEARCH = 64
POST_BIRTH_EXPOSURE_SEARCH = 64
FOLLOWUP = 24
RAW_SOURCE_SCHEMA = 'se-first-newborn-energy-conversion-cap-causal-raw-source-v1'
ZERO_SEMANTICS = 'MECHANISM_EXACT_PRE_EXPOSURE_INERT'


def _zero_result(
    *, seed: int, panel: str, source: dict[str, Any], category: str,
    exposure_steps: int, death: dict[str, Any] | None, common_step_calls: int,
) -> dict[str, Any]:
    return {
        'schema': RAW_SOURCE_SCHEMA,
        'panel': str(panel),
        'seed': int(seed),
        'source': source,
        'category': str(category),
        'source_available': bool(source.get('found')),
        'exposure_found': False,
        'exposure_search_steps': int(exposure_steps),
        'death_before_exposure': death,
        'all_source_delta_max_policy_visible_energy': 0.0,
        'all_source_delta_policy_requirement_crossing': 0,
        'zero_semantics': ZERO_SEMANTICS,
        'branch_invoked': False,
        'common_step_calls': int(common_step_calls),
        'paired_step_calls': 0,
        'seed_replacement': False,
        'window_extension': False,
        'scientific_assessment_performed': False,
    }


def execute_seed(
    seed: int,
    panel: str,
    output_root: Path,
    *,
    controlled_fixture_offset: int | None = None,
) -> dict[str, Any]:
    """Run one dynamic-regime source through the exact future formal orchestration.

    ``controlled_fixture_offset`` is development-only mechanical coverage. Future
    formal workers must pass ``None``. The fixture never reads readiness/outcome.
    """
    sim, driver, p = core.initialize_world(int(seed), Path(output_root) / 'common')
    common_steps = 0
    fixture_metadata: dict[str, Any] | None = None
    try:
        source: dict[str, Any] | None = None
        for source_search_step in range(1, PRE_SOURCE_SEARCH + 1):
            driver.stage(sim, seed=int(seed), p=p)
            before_ids = core.alive_ids(sim)
            before_births = int(sim.total_births)
            Simulation.step(sim)
            common_steps += 1
            source_id, _ = core.detect_newborn(
                sim, before_ids=before_ids, before_births=before_births
            )
            if source_id is not None:
                row = core.row_for_source(sim, source_id)
                if row is None:
                    raise RuntimeError('newborn source absent immediately after birth')
                source = {
                    'found': True,
                    'source_entity_id': int(source_id),
                    'source_phase': int(sim.tick),
                    'source_search_steps': int(source_search_step),
                    'source_static': core.static_source(sim, row),
                    'driver_sidecar_after_birth': driver.snapshot(),
                }
                break
        if source is None:
            source = {
                'found': False,
                'source_entity_id': None,
                'source_phase': None,
                'source_search_steps': PRE_SOURCE_SEARCH,
                'source_static': None,
                'driver_sidecar_after_birth': driver.snapshot(),
            }
            return _zero_result(
                seed=seed, panel=panel, source=source,
                category='NO_SOURCE_WITHIN_FIXED64', exposure_steps=0,
                death=None, common_step_calls=common_steps,
            )

        source_id = int(source['source_entity_id'])
        exposure_checkpoint = Path(output_root) / 'exposure.sechk'
        for offset in range(1, POST_BIRTH_EXPOSURE_SEARCH + 1):
            driver.stage(sim, seed=int(seed), p=p)
            if controlled_fixture_offset is not None and offset == int(controlled_fixture_offset):
                if fixture_metadata is not None:
                    raise RuntimeError('controlled fixture applied more than once')
                fixture_metadata = core.fixture_store_to_capacity(sim, source_id)
            exposure = core.exposure_fact(sim, source_id)
            if exposure['saturated']:
                sim.save_full_checkpoint(exposure_checkpoint)
                sidecar = driver.snapshot()
                paired = core.paired_followup(
                    exposure_checkpoint,
                    root=Path(output_root) / 'paired',
                    seed=int(seed),
                    source_entity_id=source_id,
                    driver_sidecar=sidecar,
                )
                crossing_delta = (
                    int(bool(paired['T']['policy_requirement_crossing_any']))
                    - int(bool(paired['C']['policy_requirement_crossing_any']))
                )
                return {
                    'schema': RAW_SOURCE_SCHEMA,
                    'panel': str(panel),
                    'seed': int(seed),
                    'source': source,
                    'category': 'NATURAL_FIRST_SATURATION_EXPOSED' if controlled_fixture_offset is None else 'CONTROLLED_FIRST_SATURATION_EXPOSURE_MECHANICAL_ONLY',
                    'source_available': True,
                    'exposure_found': True,
                    'exposure_offset': int(offset),
                    'exposure_tick': int(sim.tick),
                    'exposure_fact': exposure,
                    'driver_sidecar': sidecar,
                    'paired': paired,
                    'all_source_delta_max_policy_visible_energy': float(paired['delta_max_policy_visible_energy']),
                    'all_source_delta_policy_requirement_crossing': int(crossing_delta),
                    'branch_invoked': True,
                    'common_step_calls': int(common_steps),
                    'paired_step_calls': 2 * FOLLOWUP,
                    'controlled_fixture': fixture_metadata,
                    'controlled_fixture_natural_support_claim': False if controlled_fixture_offset is not None else None,
                    'seed_replacement': False,
                    'window_extension': False,
                    'scientific_assessment_performed': False,
                }
            Simulation.step(sim)
            common_steps += 1
            death = core.death_event_for_source(sim, source_id)
            if death is not None:
                if controlled_fixture_offset is not None:
                    raise RuntimeError('controlled development source died before fixture exposure')
                return _zero_result(
                    seed=seed, panel=panel, source=source,
                    category='SOURCE_DIED_BEFORE_EXPOSURE', exposure_steps=offset,
                    death=death, common_step_calls=common_steps,
                )

        if controlled_fixture_offset is not None:
            raise RuntimeError('controlled fixture failed to produce exposure within fixed64')
        if core.row_for_source(sim, source_id) is None:
            raise RuntimeError('source disappeared at fixed exposure boundary without death')
        return _zero_result(
            seed=seed, panel=panel, source=source,
            category='NO_SATURATION_WITHIN_FIXED64',
            exposure_steps=POST_BIRTH_EXPOSURE_SEARCH,
            death=None, common_step_calls=common_steps,
        )
    finally:
        core.close_sim(sim)


__all__ = ['FOLLOWUP', 'POST_BIRTH_EXPOSURE_SEARCH', 'PRE_SOURCE_SEARCH', 'RAW_SOURCE_SCHEMA', 'execute_seed']
