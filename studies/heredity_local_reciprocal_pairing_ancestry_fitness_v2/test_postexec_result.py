from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = Path('/home/unkloser/projects/SubjectEvolution-results/heredity_local_reciprocal_pairing_ancestry_fitness_v2')
PREREG = '4e581cb1c555adda6ded8a5f23182b9f0d6c6112'


def _canonical_sha256(value):
    payload = json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()
    return hashlib.sha256(payload).hexdigest()


def test_raw_assessment_is_complete_supported_but_positive_effect_not_qualified():
    assessment = json.loads((RAW / 'assessment.json').read_text())
    expected = assessment.pop('assessment_sha256')
    assert _canonical_sha256(assessment) == expected == '307faa8cb9cf7697eed7af7517261615c3fbc23c791da863d17d66843496b55c'
    assert hashlib.sha256((RAW / 'assessment.json').read_bytes()).hexdigest() == '9addb3c0c925e628f9f2504f5986b8951390fa810865fc0c0fffc78a7269816b'
    assert assessment['panel_complete'] is True and assessment['source_count'] == 32
    assert assessment['world_steps_observed'] == 41653 and assessment['world_step_budget_respected'] is True
    assert assessment['common_exposure_source_count'] == 8
    assert assessment['common_exposure_seeds'] == [406102, 406112, 406114, 406116, 406117, 406121, 406122, 406123]
    direction = assessment['direction_assessment']
    assert direction['status'] == 'COMMON_EXPOSURE_SUPPORTED_POSITIVE_DESCENDANT_ANCESTRY_EFFECT_NOT_QUALIFIED'
    assert direction['direction_evaluated'] is True
    assert direction['positive_primary_delta_source_count'] == 0
    assert direction['required_positive_primary_delta_source_count'] == 6
    assert direction['primary_delta_median'] == 0.0
    assert assessment['primary_delta_values'] == [0.0, 0.0, 0.0, 0.0, -0.5, 0.0, 0.0, 0.0]
    assert assessment['secondary_mediation_delta_values'] == [0.0] * 8
    assert assessment['selection_qualification'] is assessment['V7_authorized'] is False


def test_execution_and_manifest_are_single_use_complete_and_checksum_bound():
    execution = json.loads((RAW / 'execution.json').read_text())
    assert hashlib.sha256((RAW / 'execution.json').read_bytes()).hexdigest() == 'b4d5c277a6bf548fefaaa5e2082864dfcd5eb944e91168a675782a53c6151a4e'
    assert execution['target_sha256'] == 'cbdc7cf4ddeacfb2b9bf50b3f9b97ec4d085378a1ce215893043f7275bd6977b'
    assert execution['requested_max_workers'] == execution['resolved_max_workers'] == 16
    assert execution['completed_source_count'] == execution['expected_source_count'] == 32
    assert execution['partial_source_count'] == 0
    assert execution['scientific_assessment_performed'] is execution['automatic_rerun_after_failure'] is False
    manifest = json.loads((RAW / 'artifact_manifest.json').read_text())
    expected = manifest.pop('manifest_sha256')
    assert _canonical_sha256(manifest) == expected == 'e86705a99bed790b9ab9bc332df9fe7a270958b32438ff3356c3287b1de93389'
    assert hashlib.sha256((RAW / 'artifact_manifest.json').read_bytes()).hexdigest() == '97e6f86ec4465909ab1d27f5686fc8fece536f8c2d4967bb6aebb2a9e9683436'
    assert len([x for x in manifest['artifacts'] if 'seed' in x]) == 32


def test_tracked_summary_is_checksum_bound_and_preserves_claim_boundary():
    summary = json.loads((HERE / 'result_summary.json').read_text())
    expected = summary.pop('summary_sha256')
    assert _canonical_sha256(summary) == expected == 'f57b3d852e4beaddbcd8be58f911fba7a9295219f40968c996f0f92a21f856ed'
    assert summary['common_exposure_source_count'] == summary['support_floor'] == 8
    assert summary['positive_primary_delta_source_count'] == 0
    assert summary['required_positive_primary_delta_source_count'] == 6
    assert summary['primary_delta_median'] == 0.0
    desc = summary['descriptive_decomposition']
    assert desc['zero_primary_delta_source_count'] == 7 and desc['negative_primary_delta_source_count'] == 1
    assert desc['founder_attributed_post_landmark_birth_seed_count_disabled'] == 3
    assert desc['founder_attributed_post_landmark_birth_seed_count_enabled'] == 3
    assert desc['enabled_subsequent_two_parent_birth_seed_count'] == 1
    assert desc['primary_diverged_by_256_source_count'] == 0
    assert desc['primary_diverged_by_512_source_count'] == 0
    assert desc['primary_diverged_by_1024_source_count'] == 1
    interpretation = summary['interpretation']
    assert interpretation['common_exposure_support_adequate'] is True
    assert interpretation['positive_descendant_ancestry_effect_qualified'] is False
    assert interpretation['negative_effect_claim_authorized'] is False
    assert interpretation['selection_qualification'] is interpretation['V7_authorized'] is False


def test_frozen_source_identity_is_recoverable_from_preregistration_commit():
    target = json.loads((HERE / 'target.json').read_text())
    assert target['canonical_sha256'] == 'cbdc7cf4ddeacfb2b9bf50b3f9b97ec4d085378a1ce215893043f7275bd6977b'
    for item in target['source_identity']:
        content = subprocess.check_output(['git', 'show', f"{PREREG}:{item['path']}"], cwd=ROOT)
        assert hashlib.sha256(content).hexdigest() == item['sha256'], item['path']
