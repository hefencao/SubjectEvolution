from pathlib import Path
import json,sys,pytest
S=Path(__file__).resolve().parent;sys.path.insert(0,str(S));import contract,run_panel,independent_assessment,pipeline,recorder

def test_budget_and_family_contract():
 assert len(contract.SEEDS)==32 and contract.WORLD_STEPS==256 and contract.MAX_WORLD_STEPS==8192
 assert contract.FAMILIES==('entity','relation','item','action','argument','query')
def test_fresh_audit_selected_first_clean_family():
 a=json.loads((S/'fresh_identity_audit.json').read_text());assert a['selected_family']==428 and a['rejected_families'][0]['family']==427 and all(a[k]==0 for k in ('git_seed_text_hits','git_namespace_text_hits','git_path_hits','external_seed_text_hits','external_namespace_text_hits','external_path_hits'))
def test_observation_boundary():
 u=contract.unsigned_target();assert u['ordinary_world_no_bearing_intervention'] is True and u['raw_classifies_stage_loss'] is False and u['raw_persists_full_node_tape'] is False and u['no_pass_fail_threshold'] is True
def test_source_paths_exist_and_modules_import():
 u=contract.unsigned_target();assert len(u['source_identity'])>=20;assert run_panel.RESULT_ROOT==contract.RESULT_ROOT and independent_assessment.RESULT_ROOT==contract.RESULT_ROOT
def test_standing_identity_ranges():
 assert pipeline.standing_identity(0,1,0)==(428400001,428500001);assert pipeline.standing_identity(31,3,23)==(428402304,428502304)
def test_target_contract():
 p=S/'target.json'
 if not p.exists():pytest.skip('target not frozen yet')
 v=contract.verify_target(p);assert v['source_identity_count']>=20
