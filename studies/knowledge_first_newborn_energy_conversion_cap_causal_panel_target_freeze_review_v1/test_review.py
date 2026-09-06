from __future__ import annotations
import json
from pathlib import Path
from studies.knowledge_first_newborn_energy_conversion_cap_causal_panel_target_freeze_review_v1.review import build_review,canon
from studies.knowledge_first_newborn_energy_conversion_cap_causal_panel_v1.contract import RESULT_ROOT,TARGET_PATH,verify_target
HERE=Path(__file__).resolve().parent

def test_exact_rebuild():
 frozen=json.loads((HERE/'review.json').read_text());assert build_review()==frozen;u={k:v for k,v in frozen.items() if k!='canonical_sha256'};assert canon(u)==frozen['canonical_sha256']
def test_facts_contracts():
 r=json.loads((HERE/'review.json').read_text());assert r['source_fact_passed']==r['source_fact_total']==13;assert r['review_contract_passed']==r['review_contract_total']==21
def test_target_verify_and_root_absent():
 assert TARGET_PATH.is_file(); assert not RESULT_ROOT.exists(); v=verify_target(); assert v['independent_source_count']==64 and v['result_root_absent']
def test_no_candidate_outcome():
 r=json.loads((HERE/'review.json').read_text());assert r['candidate_jobs_executed']==0
