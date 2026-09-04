import hashlib,json
from pathlib import Path
H=Path(__file__).resolve().parent;V=json.loads((H/'preflight.json').read_text())
def c(v):return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def test_id():assert c({k:v for k,v in V.items() if k!='canonical_sha256'})==V['canonical_sha256']
def test_synthetic():
 b={x['name']:x for x in V['synthetic']['cases']};assert b['structural-not-executed']['payload']['families']['action']['structural']==1 and b['structural-not-executed']['payload']['families']['action']['executed']==0;assert b['cancel']['payload']['families']['action']['cancellation']==1;assert b['action-multi']['payload']['families']['action']['multi_positive']==1;assert b['action-entity']['payload']['coexpression']['action_entity']==1
def test_world():assert V['world']['paired_world_state_exact_every_step'] and V['world']['accumulator_calls']>0 and V['world']['accumulator_rows']>0
def test_bounded():assert V['world']['full_node_tapes_persisted'] is False and V['world']['bounded_aggregate_payload'] is True and V['recorder_contract']['source_row_lists_persisted'] is False
def test_generic():assert V['recorder_contract']['generic_families']==['entity','relation','item','action','argument','query']
def test_next():assert V['next_p0']=='REVIEW_GENERIC_SUBJECT_VM_OPERATION_TOKEN_CANDIDATE_TIME_COACTIVATION_FRESH_DIAGNOSTIC_INFORMATION_VALUE_SOURCE_FIRST' and V['fresh_scientific_runs']==0
