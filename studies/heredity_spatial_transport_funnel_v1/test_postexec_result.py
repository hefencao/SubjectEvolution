from __future__ import annotations
import hashlib, json
from pathlib import Path
from studies.heredity_spatial_transport_funnel_v1.contract import canonical_sha256, verify_target

ROOT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
RAW = Path('/home/unkloser/projects/SubjectEvolution-results/heredity_spatial_transport_funnel_v1')
SUMMARY = STUDY / 'result_summary.json'
EXPECTED_EXECUTION_FILE_SHA256 = '6a38e1b3822fb77f0bc861ac0c8c79a9263f3e196c0264972b444b1f7136f52f'
EXPECTED_ASSESSMENT_CANONICAL_SHA256 = 'fee884828b70ac37686e285e46d368863b359f8d98f2a5958f48d7d863938c95'
EXPECTED_ASSESSMENT_FILE_SHA256 = '780b747b802ecb52649a5f94f8e6214928a7bae93c2f6de67bd4c81df634ba7f'


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _summary() -> dict:
    payload = json.loads(SUMMARY.read_text())
    expected = payload.pop('summary_sha256')
    assert canonical_sha256(payload) == expected
    payload['summary_sha256'] = expected
    return payload


def test_frozen_target_and_external_result_identity():
    info = verify_target(STUDY / 'target.json', ROOT)
    s = _summary()
    assert s['target_canonical_sha256'] == info['target_sha256']
    assert _sha(RAW / 'execution.json') == EXPECTED_EXECUTION_FILE_SHA256
    assert _sha(RAW / 'assessment.json') == EXPECTED_ASSESSMENT_FILE_SHA256
    assessment = json.loads((RAW / 'assessment.json').read_text())
    assert assessment['assessment_sha256'] == EXPECTED_ASSESSMENT_CANONICAL_SHA256
    assert len(list(RAW.glob('seed_*/seed_result.json'))) == 32
    assert not list(RAW.glob('_partial_seed_*'))


def test_result_localizes_funnel_after_cross_lineage_contact_before_accepted_edge():
    s = _summary()
    assert s['classification'] == 'CROSS_LINEAGE_RADIUS1_CONTACT_PRESENT_NO_ACCEPTED_REPRODUCER_EDGE'
    assert s['radius1_living_cross_lineage_count_descriptive'] == 97530
    assert s['local_accepted_reproducer_edge_count'] == 14
    assert s['local_accepted_reproducer_same_lineage_edge_count_descriptive'] == 14
    assert s['local_accepted_reproducer_cross_lineage_edge_count_descriptive'] == 0
    assert s['canonical_pair_event_count'] == 14
    assert s['canonical_same_lineage_pair_count_descriptive'] == 14
    assert s['canonical_cross_lineage_pair_count_descriptive'] == 0
    assert s['adequacy_threshold'] is None and s['adequacy_claim'] is False
    assert s['fitness_effect_claim'] is False
    assert s['automatic_mechanism_change'] is False
    assert s['selection_qualification'] is False and s['V7_authorized'] is False


def test_transport_stages_are_observed_without_claiming_adequacy():
    s = _summary()
    assert s['realized_existing_entity_movement_count'] == 777252
    assert s['movement_cell_transition_count'] == 89795
    assert s['birth_event_count'] == 1719
    assert s['birth_cell_offset_chebyshev_distribution']['max'] == 1
    assert s['radius1_living_contact_count'] == 870844
    assert s['accepted_reproduction_actor_ticks'] == 1719
    assert s['formal_execution_invocations'] == 1
    assert s['world_steps_observed'] == 32768 == s['maximum_world_steps']
    assert s['next_p0'] == 'REVIEW_FRESH_HERITABLE_SPATIAL_TRANSPORT_FUNNEL_RESULT'
