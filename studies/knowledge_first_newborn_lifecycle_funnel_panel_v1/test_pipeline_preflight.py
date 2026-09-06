import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def frozen():return json.loads((HERE/'development_runner_preflight.json').read_text())
def test_all_contracts():
 r=frozen();assert r['mechanical_contract_passed']==r['mechanical_contract_total']==16
def test_development_only():
 r=frozen();assert r['development_seeds']==[5204,5205];assert r['fresh_scientific_runs']==0;assert not r['shared_runtime_change']
def test_nonexclusive_formal_output():
 for x in frozen()['development_summaries']:
  for k in ('energy_ready_any','fertility_ready_any','eligible_any','attempt_any','success_any','direct_birth_any','max_energy_at_policy','max_fertility_at_policy_feature'):assert k in x
def test_expected_development_stage_split():
 rows={x['seed']:x for x in frozen()['development_summaries']};assert not rows[5204]['energy_ready_any'] and not rows[5204]['fertility_ready_any'];assert not rows[5205]['energy_ready_any'] and rows[5205]['fertility_ready_any'];assert not rows[5205]['eligible_any']
def test_runner_source_identity_frozen():
 r=frozen();assert r['classification']=='FIRST_NEWBORN_LIFECYCLE_FUNNEL_FORMAL_PIPELINE_MECHANICALLY_VALID_PREREGISTRATION_REVIEW_NEXT';assert r['next_component']=='REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_LIFECYCLE_FUNNEL_PREREGISTRATION'
