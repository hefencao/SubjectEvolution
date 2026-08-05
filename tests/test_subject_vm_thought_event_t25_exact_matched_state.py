from pathlib import Path
import json

from se.experiments.subject_vm_exact_registered_state import (
    EXACT_CELL_SCHEMA,
    read_exact_cells,
    write_exact_cells,
)
from se.experiments.subject_vm_thought_event_t23_exposure_normalized_hazards import (
    T21_PANEL,
    T22_PANEL,
)
from se.experiments.subject_vm_thought_event_t25_exact_matched_state import (
    ThoughtEventT25Parameters,
)


def test_t25_freezes_panels_scale_horizon_and_controls() -> None:
    p = ThoughtEventT25Parameters()
    p.validate()
    assert p.seeds == T21_PANEL + T22_PANEL
    assert p.branch_ticks == 480
    assert p.health_checkpoints == (120, 240, 360, 480)
    assert p.energy_per_cost_unit == 0.0000078125


def test_t25_definition_forbids_relaxed_matching_and_extrapolation() -> None:
    authorization = json.loads(Path(
        'studies/d1z_subject_vm_thought_event_t25_exact_matched_state_v1/study.json'
    ).read_text())['authorization']
    assert authorization['exact_policy_features_registered'] is True
    assert authorization['exact_inherited_strategy_registered'] is True
    assert authorization['lineage_identity_registered_separately'] is True
    assert authorization['minimum_matched_exposure_per_seed_group'] == 1
    assert authorization['exclusive_support_extrapolation'] is False
    assert authorization['float_quantization_or_nearest_neighbor_matching'] is False
    assert authorization['natural_selection_claim'] is False


def test_t25_exact_cell_sidecar_is_deterministic_and_checked(tmp_path: Path) -> None:
    records = [{
        'phenotype': 'low',
        'lineage_id': 7,
        'registered_state_sha256': 'a' * 64,
        'count': 2,
        'reproduction_probability_sum': 0.5,
    }]
    first = tmp_path / 'first.json.gz'
    second = tmp_path / 'second.json.gz'
    a = write_exact_cells(first, records)
    b = write_exact_cells(second, records)
    assert a['schema'] == EXACT_CELL_SCHEMA
    assert a['sha256'] == b['sha256']
    assert first.read_bytes() == second.read_bytes()
    assert read_exact_cells(first, expected_sha256=a['sha256']) == records


def test_t25_formal_fixture_freezes_exact_overlap_failure() -> None:
    fixture = json.loads(Path(
        'tests/fixtures/thought_event_t25_exact_matched_state.json'
    ).read_text())
    assert fixture['project_version'] == '0.188.0'
    assert fixture['passed'] is False
    assert fixture['status'] == 't25-exact-registered-state-overlap-failed'
    assert fixture['turnover_and_control_contract']['all_arms_ready_in_all_sources'] is True
    assert fixture['exact_registered_state_contract']['observer_exact_in_all_arms'] is True
    assert fixture['exact_registered_state_contract']['exclusive_support_extrapolation_authorized'] is False
    replay = fixture['matched_replay_contract']
    assert replay['minimum_matched_exposure_count_per_seed_group'] == 0
    assert replay['minimum_physical_matched_support_fraction'] == 0.0
    assert replay['minimum_equalized_matched_support_fraction'] == 0.0
    assert fixture['cross_panel_exact_result']['dominant_component_counts'] == {
        'exclusive_exact_support': 12,
    }
    assert fixture['cross_panel_exact_result']['within_exact_propensity_nonzero_group_count'] == 0
    assert fixture['next_stage'].startswith('T26 ')
