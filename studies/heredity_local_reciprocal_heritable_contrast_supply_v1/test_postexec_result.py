from __future__ import annotations
import hashlib, json
from pathlib import Path
from studies.heredity_local_reciprocal_heritable_contrast_supply_v1.contract import canonical_sha256, verify_target

ROOT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
RAW = Path('/home/unkloser/projects/SubjectEvolution-results/heredity_local_reciprocal_heritable_contrast_supply_v1')
SUMMARY = STUDY / 'result_summary.json'
EXPECTED_EXECUTION_FILE_SHA256 = '1998ab4fd108d0b92ed6df76cd0c16c7c954a7bc4ca62e07da30cf4bc096fdbc'
EXPECTED_ASSESSMENT_CANONICAL_SHA256 = '2fc90215c10937438175720e1478e41eef80f28f14d12b1cfee3db9a7a92cdbc'
EXPECTED_ASSESSMENT_FILE_SHA256 = '5d647e0bb87b87edcade8213b82fed414224fa6c54d9054554f220350128494e'

def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def _summary() -> dict:
    payload=json.loads(SUMMARY.read_text())
    expected=payload.pop('summary_sha256')
    assert canonical_sha256(payload)==expected
    payload['summary_sha256']=expected
    return payload

def test_frozen_target_and_external_result_identity():
    info=verify_target(STUDY/'target.json', ROOT)
    s=_summary()
    assert s['target_canonical_sha256']==info['target_sha256']
    assert _sha(RAW/'execution.json')==EXPECTED_EXECUTION_FILE_SHA256
    assert _sha(RAW/'assessment.json')==EXPECTED_ASSESSMENT_FILE_SHA256
    assessment=json.loads((RAW/'assessment.json').read_text())
    assert assessment['assessment_sha256']==EXPECTED_ASSESSMENT_CANONICAL_SHA256
    assert len(list(RAW.glob('seed_*/seed_result.json')))==32
    assert not list(RAW.glob('_partial_seed_*'))

def test_result_is_body_nonzero_subject_vm_zero_without_adequacy_claim():
    s=_summary()
    assert s['classification']=='CANONICAL_PAIRING_OBSERVED_NONZERO_DIRECT_HERITABLE_CONTRAST_SUPPLY'
    assert s['canonical_pair_event_count']==7
    assert s['seeds_with_at_least_one_canonical_pair']==7
    assert s['body_nonzero_pair_count']==6
    assert s['body_differing_locus_distribution']['median']==2.0
    assert s['body_differing_locus_distribution']['max']==5
    assert s['subject_vm_nonzero_pair_count']==0
    assert s['subject_vm_structural_differing_element_distribution']['max']==0
    assert s['exact_clone_pair_count']==1
    assert s['same_legacy_lineage_pair_count_descriptive']==7
    assert s['adequacy_threshold'] is None and s['adequacy_claim'] is False
    assert s['fitness_effect_claim'] is False
    assert s['selection_qualification'] is False and s['V7_authorized'] is False

def test_execution_is_single_frozen_panel_without_rescue_metadata():
    s=_summary()
    execution=json.loads((RAW/'execution.json').read_text())
    assert s['formal_execution_invocations']==1
    assert execution['completed_source_count']==32 and execution['partial_source_count']==0
    assert execution['requested_max_workers']==16 and execution['resolved_max_workers']==16
    assert execution['automatic_resume_rerun_overwrite'] is False
    assert s['world_steps_observed']==32768==s['maximum_world_steps']
    assert s['next_p0']=='REVIEW_FRESH_LOCAL_RECIPROCAL_HERITABLE_CONTRAST_SUPPLY_RESULT'
