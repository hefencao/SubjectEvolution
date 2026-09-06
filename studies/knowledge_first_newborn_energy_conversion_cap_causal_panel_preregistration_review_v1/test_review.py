from __future__ import annotations
import json
from pathlib import Path
from studies.knowledge_first_newborn_energy_conversion_cap_causal_panel_preregistration_review_v1.review import build_review, canon

HERE = Path(__file__).resolve().parent

def test_exact_rebuild():
    frozen=json.loads((HERE/'review.json').read_text())
    assert build_review()==frozen
    unsigned={k:v for k,v in frozen.items() if k!='canonical_sha256'}
    assert canon(unsigned)==frozen['canonical_sha256']

def test_all_facts_and_contracts_pass():
    r=json.loads((HERE/'review.json').read_text())
    assert r['source_fact_passed']==r['source_fact_total']==15
    assert r['review_contract_passed']==r['review_contract_total']==22

def test_target_freeze_is_blocked_not_causal_design():
    r=json.loads((HERE/'review.json').read_text())
    assert r['target_frozen'] is False
    assert r['formal_panel_authorized'] is False
    assert r['retained_design']['paired_followup']==24
    assert r['fresh_identity']['status']=='RESERVED_PRE_DESIGN_CLEAN_NOT_TARGET_FROZEN'

def test_formal_orchestration_gap_is_explicit():
    r=json.loads((HERE/'review.json').read_text())
    gap=r['apparatus_gap']
    assert gap['classification']=='FORMAL_ORCHESTRATION_NOT_YET_DEVELOPMENT_EXERCISED'
    assert any('ProcessPoolExecutor' in x for x in gap['what_is_not_yet_qualified'])

def test_no_candidate_or_intervention():
    r=json.loads((HERE/'review.json').read_text())
    assert r['candidate_simulation_runs']==0
    assert not r['intervention_authorized']
    assert not r['shared_runtime_change']
