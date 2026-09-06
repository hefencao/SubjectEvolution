from __future__ import annotations
import json
from pathlib import Path
from studies.knowledge_first_newborn_energy_flow_panel_v1.contract import TARGET_PATH, build_target, verify_target

def target(): return json.loads(TARGET_PATH.read_text())
def test_target_rebuild_exact(): assert build_target()==target()
def test_target_verifies_and_root_absent():
 v=verify_target(); assert v['independent_source_count']==64 and v['result_root_absent']
def test_source_absence_denominator():
 t=target(); assert t['source_contract']['source_absence_retained']; assert t['estimands']['flow_prevalence_denominator']=='source_present_worlds_only'; assert t['estimands']['source_absent_is_not_flow_negative']
def test_formal_authority_and_residual_boundary():
 t=target(); assert len(t['estimands']['fields'])==9; assert not t['estimands']['tracked_residual_component_exact']; assert t['estimands']['zero_positive_execution_valid'] and t['estimands']['support_floor'] is None
def test_execution_and_pipeline_pinned():
 t=target(); e=t['execution_contract']; r=t['runner_apparatus']; assert e['single_cli_invocation'] and e['max_workers']==16 and e['no_seed_replacement'] and not e['fresh_execution_before_prereg_commit']; assert r['development_contracts_complete'] and r['source_absence_typed_not_negative']
