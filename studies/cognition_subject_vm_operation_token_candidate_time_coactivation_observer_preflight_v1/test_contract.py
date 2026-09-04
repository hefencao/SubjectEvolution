import hashlib,json
from pathlib import Path
H=Path(__file__).resolve().parent;V=json.loads((H/'preflight.json').read_text())
def c(v):return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def test_identity():assert c({k:v for k,v in V.items() if k!='canonical_sha256'})==V['canonical_sha256']
def test_synthetic():
 b={x['name']:x for x in V['synthetic']['cases']};assert b['single']['tokens'][8]==1.0;assert b['same-port-sum']['tokens'][8]==2.0;assert b['same-port-cancel']['tokens'][8]==0.0;assert b['action-entity-coexpression']['positive_ports']==[1,10]
def test_world_neutrality():assert V['world']['paired_prestate_exact'] and V['world']['paired_world_state_exact_every_step']
def test_real_integration():assert V['world']['observer_activation_calls']>0 and V['world']['observer_row_records']>0 and V['world']['all_operation_tokens_exactly_reconstructed']
def test_observer_scope():
 o=V['observer_contract'];assert o['uses_existing_contribution_trace_rows'] and o['wraps_runtime_activate_study_local_only'] and o['does_not_reexecute_graph'] and o['does_not_write_subject_vm_state']
def test_no_science_or_mechanism():assert V['fresh_scientific_runs']==0 and V['shared_runtime_change'] is False and V['next_p0']=='REVIEW_GENERIC_SUBJECT_VM_OPERATION_TOKEN_CANDIDATE_TIME_COACTIVATION_DIAGNOSTIC_DESIGN_SOURCE_FIRST'
