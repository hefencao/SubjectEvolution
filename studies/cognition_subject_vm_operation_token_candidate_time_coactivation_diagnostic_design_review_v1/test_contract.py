import hashlib,json
from pathlib import Path
H=Path(__file__).resolve().parent;V=json.loads((H/'review.json').read_text())
def c(v):return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def test_id():assert c({k:v for k,v in V.items() if k!='canonical_sha256'})==V['canonical_sha256']
def test_generic():assert V['estimand']['primary_scope'].startswith('all configured') and V['estimand']['fresh426_move_social_slice_secondary_only']
def test_stages():assert V['diagnostic_stage_order']==['structural_projection_present','projecting_host_executed','nonzero_token_contribution','aggregate_token_positive','consumer_group_exact_one','cross_group_coexpression','candidate_consumer_emitted']
def test_budget():
 b=V['candidate_budget'];assert (b['source_count'],b['world_steps_per_source'],b['maximum_world_steps'])==(32,256,8192);assert b['relative_world_step_cost']==0.25;assert b['fresh426_external_reference_first_hit_max']<=116;assert b['budget_not_selected_from_positive_threshold']
def test_value():assert V['decision_value']['same_next_action_for_all_results'] is False and V['decision_value']['dedicated_diagnostic_information_value_positive'] is True
def test_next():assert V['next_p0']=='PREFLIGHT_GENERIC_SUBJECT_VM_OPERATION_TOKEN_CANDIDATE_TIME_COACTIVATION_DIAGNOSTIC_RECORDER'
