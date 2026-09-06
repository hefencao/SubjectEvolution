from __future__ import annotations

import json
from pathlib import Path

from studies.knowledge_first_newborn_energy_conversion_cap_expression_cut_common_prehistory_preflight_v1.preflight import (
    CLASSIFICATION,
    NEXT,
    build_preflight,
)

HERE = Path(__file__).resolve().parent


def frozen() -> dict:
    return json.loads((HERE / 'preflight.json').read_text())


def test_rebuild_exact() -> None:
    assert frozen() == build_preflight()


def test_facts_and_mechanical_contracts_complete() -> None:
    result = frozen()
    assert result['source_fact_passed'] == result['source_fact_total']
    assert result['mechanical_contract_passed'] == result['mechanical_contract_total']


def test_natural_development_does_not_claim_saturation_support() -> None:
    result = frozen()
    assert result['source_facts']['v0712_natural_saturation_zero_preserved'] is True
    for row in result['development_results']:
        assert row['controlled_fixture_used_for_cut_exercise'] is True
        assert row['controlled_fixture_natural_support_claim'] is False
        assert row['branch']['fixture']['fixture_reads_outcome_or_threshold'] is False


def test_control_replay_and_common_prehistory() -> None:
    for row in frozen()['development_results']:
        branch = row['branch']
        assert branch['common_to_P_prestate_exact'] is True
        assert branch['production_replay_poststep_exact'] is True
        assert branch['FC_FT_prestate_exact_before_fixture'] is True
        assert branch['FC_FT_prestate_exact_after_fixture'] is True
        assert branch['checkpoint_tick'] == row['source_phase']


def test_cut_is_source_local_at_metabolism_boundary() -> None:
    for row in frozen()['development_results']:
        audit = row['branch']['FT_cut_audit']
        locality = row['branch']['metabolism_locality']
        assert audit['source_match_count'] == 1
        assert audit['changed_capacity_coordinates'][0][1] == 0
        assert len(audit['changed_capacity_coordinates']) == 1
        assert audit['treatment_conversion_capacity0'] == audit['source_store_capacity0']
        assert locality['genotype_full_exact'] is True
        assert locality['non_source_energy_exact_post_metabolism'] is True
        assert locality['non_source_store_exact_post_metabolism'] is True
        assert locality['non_source_converted_exact'] is True
        assert locality['non_source_decayed_exact'] is True
        assert locality['source_other_channels_converted_exact'] is True
        assert locality['source_other_channels_store_exact'] is True
        assert locality['source_converted0_gain'] > 0.5
        assert locality['source_energy_gain_post_metabolism'] > 0.5


def test_no_formal_or_intervention_authority() -> None:
    result = frozen()
    assert result['fresh_scientific_runs'] == 0
    assert result['formal_panel_authorized'] is False
    assert result['intervention_authorized'] is False
    assert result['shared_runtime_change'] is False
    assert result['classification'] == CLASSIFICATION
    assert result['next_component'] == NEXT
