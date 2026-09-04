import hashlib,json
from pathlib import Path
H=Path(__file__).resolve().parent;V=json.loads((H/'review.json').read_text())
def c(v):return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def test_id():assert c({k:v for k,v in V.items() if k!='canonical_sha256'})==V['canonical_sha256']
def test_value():assert V['information_value']['dedicated_fresh_diagnostic_authorized'] and V['information_value']['same_next_action_across_results'] is False
def test_budget():assert V['selected_budget']=={'source_count':32,'world_steps_per_source':256,'maximum_world_steps':8192,'relative_world_step_budget_vs_fresh426':0.25,'standing_generations':3,'standing_owner_probability':0.75,'ecological_owner_probability':0.01,'no_window_extension':True,'no_source_replacement':True,'no_run_until_positive':True,'no_pass_fail_threshold':True}
def test_alternatives():assert [x['decision'] for x in V['budget_alternatives']].count('admit')==1
def test_separation():assert V['execution_governance']['raw_and_assessment_separate'] and V['execution_governance']['raw_does_not_classify_stage_loss']
def test_next():assert V['next_p0']=='PREREGISTER_GENERIC_SUBJECT_VM_OPERATION_TOKEN_CANDIDATE_TIME_COACTIVATION_DIAGNOSTIC' and V['future_fresh_family_selected'] is False
