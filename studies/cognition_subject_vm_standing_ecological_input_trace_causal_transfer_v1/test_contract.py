from pathlib import Path
import pytest,contract

def test_geometry(): assert contract.SOURCE_COUNT==32 and contract.STANDING_BIRTHS==2304 and contract.ECOLOGICAL_BIRTHS==1676 and contract.TOTAL_BIRTHS==3980 and contract.ENDPOINT_COUNT==768
def test_source_budgets(): assert contract.SOURCE_BUDGETS==tuple([53]*12+[52]*20)
def test_id_ranges(): assert contract.founder_identity(425101,0)==(425400001,425500001) and contract.founder_identity(425132,23)==(425400768,425500768) and contract.standing_identity(425132,3,23)==(425602304,425702304) and contract.ecological_identity(425132,51)==(425801676,425901676)
def test_target_paths_exist(): assert all((contract.PROJECT/p).exists() for p in contract.target_source_paths())
def test_target_contract():
 p=contract.STUDY/'target.json'
 if not p.exists():pytest.skip('target not frozen yet')
 v=contract.verify_target(p);assert v['standing_births']==2304 and v['ecological_births']==1676 and v['endpoint_count']==768
def test_result_root_absent_before_execution():
 if not (contract.STUDY/'target.json').exists(): assert not contract.RESULT_ROOT.exists()
