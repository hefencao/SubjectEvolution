from __future__ import annotations
import json
from pathlib import Path
from studies.knowledge_first_newborn_energy_conversion_cap_causal_panel_formal_pipeline_preflight_v1.preflight import build_preflight,canon
HERE=Path(__file__).resolve().parent

def test_exact_rebuild():
    frozen=json.loads((HERE/'preflight.json').read_text())
    assert build_preflight()==frozen
    unsigned={k:v for k,v in frozen.items() if k!='canonical_sha256'}
    assert canon(unsigned)==frozen['canonical_sha256']

def test_all_facts_contracts():
    r=json.loads((HERE/'preflight.json').read_text())
    assert r['source_fact_passed']==r['source_fact_total']==24
    assert r['mechanical_contract_passed']==r['mechanical_contract_total']==21

def test_natural_zero_paths():
    r=json.loads((HERE/'preflight.json').read_text())['raw_projections']
    assert r['5204_natural']['category']=='SOURCE_DIED_BEFORE_EXPOSURE'
    assert r['5205_natural']['category']=='NO_SATURATION_WITHIN_FIXED64'
    assert r['5204_natural']['all_source_delta_max_policy_visible_energy']==0.0
    assert r['5205_natural']['all_source_delta_max_policy_visible_energy']==0.0

def test_controlled_branch_is_mechanical_exact():
    r=json.loads((HERE/'preflight.json').read_text())
    c=r['raw_projections']['5205_controlled']
    assert c['category']=='CONTROLLED_FIRST_SATURATION_EXPOSURE_MECHANICAL_ONLY'
    assert c['controlled_fixture_natural_support_claim'] is False
    assert r['source_facts']['controlled_paired_full_exact'] is True

def test_processpool_and_atomic_shell():
    r=json.loads((HERE/'preflight.json').read_text())
    f=r['source_facts']
    assert f['processpool_two_workers_used'] and f['workers_se_from_active_worktree']
    assert f['no_partial_after_success'] and f['execution_roundtrip_exact'] and f['second_attempt_rejected']

def test_no_fresh_target_or_intervention():
    r=json.loads((HERE/'preflight.json').read_text())
    assert r['fresh66100_candidate_runs']==0
    assert r['target_frozen'] is False and r['formal_panel_authorized'] is False
    assert r['shared_runtime_change'] is False and r['intervention_authorized'] is False
