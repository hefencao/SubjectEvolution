from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from studies.knowledge_first_newborn_energy_conversion_cap_causal_panel_pipeline_preflight_v1.preflight import build_preflight, canon

HERE = Path(__file__).resolve().parent


@lru_cache(maxsize=1)
def frozen():
    return build_preflight()


def test_source_facts_complete() -> None:
    result = frozen()
    assert result['source_fact_passed'] == result['source_fact_total']
    assert result['source_fact_total'] >= 15


def test_mechanical_contracts_complete() -> None:
    result = frozen()
    assert result['mechanical_contract_passed'] == result['mechanical_contract_total']
    assert result['mechanical_contract_total'] >= 30


def test_dynamic_regime_zero_cases_are_typed_not_missing() -> None:
    result = frozen()
    rows = result['natural_zero_cases']
    assert rows['5204']['category'] == 'SOURCE_DIED_BEFORE_EXPOSURE'
    assert rows['5205']['category'] == 'NO_SATURATION_WITHIN_FIXED64'
    for row in rows.values():
        assert row['all_source_delta_max_policy_visible_energy'] == 0.0
        assert row['zero_semantics'] == 'MECHANISM_EXACT_PRE_EXPOSURE_INERT'
        assert row['branch_invoked'] is False


def test_controlled_pipeline_exercises_only_mechanical_fixture() -> None:
    result = frozen()['controlled_exposure_pipeline']
    assert result['fixture_offset'] == 4
    assert result['fixture_natural_support_claim'] is False
    assert result['branch_prestate_exact'] is True
    assert result['paired_followup_exact24'] is True
    assert result['shadow_inert_prefix']['all_poststep_exact'] is True


def test_no_fresh_or_shared_runtime_claim() -> None:
    result = frozen()
    assert result['fresh_scientific_runs'] == 0
    assert result['fresh_family_allocated'] is False
    assert result['formal_panel_authorized'] is False
    assert result['intervention_authorized'] is False
    assert result['shared_runtime_change'] is False
    assert result['selection_qualified'] is False
    assert result['V7_authorized'] is False


def test_canonical_rebuild_matches_file_when_present() -> None:
    result = frozen()
    unsigned = dict(result)
    recorded = unsigned.pop('canonical_sha256')
    assert recorded == canon(unsigned)
    path = HERE / 'preflight.json'
    if path.exists():
        disk = json.loads(path.read_text())
        assert disk == result
