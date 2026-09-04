from __future__ import annotations
import json
from pathlib import Path
import contract

def test_fresh_family_and_fixed_geometry():assert contract.SOURCE_SEEDS==(tuple(range(424101,424133))) and contract.TOTAL_BIRTHS==1676 and contract.ENDPOINT_COUNT==768 and contract.SOURCE_BUDGETS==tuple([53]*12+[52]*20)
def test_identity_ranges_are_exact():assert contract.founder_identity(424101,0)==(424400001,424500001) and contract.founder_identity(424132,23)==(424400768,424500768) and contract.descendant_identity(424101,0)==(424600001,424700001) and contract.descendant_identity(424132,51)==(424601676,424701676)
def test_target_contract_is_raw_assessment_separated():
 d=contract.build_target();assert d['raw_contract']['functional_replay_performed_in_raw'] is False and d['assessment_contract']['independent_assessor_only'] and d['assessment_contract']['minimum_positive_required']==0
def test_snapshot_contract_persists_all_endpoints():
 d=contract.build_target();assert d['raw_contract']['persist_all_endpoint_structural_snapshots'] and d['endpoint_count']==768 and d['raw_contract']['structural_arrays']==38
def test_no_task_or_selection_claim():
 d=contract.build_target();assert d['selection_qualification'] is False and d['V7_authorized'] is False and d['assessment_contract']['off_diagonal_reported']
def test_target_verify_when_frozen():
 p=contract.STUDY/'target.json'
 if p.exists():assert contract.verify_target(target=p)['fixed_births']==1676
