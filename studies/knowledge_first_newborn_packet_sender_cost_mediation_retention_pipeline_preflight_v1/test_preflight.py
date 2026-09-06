import json
from pathlib import Path
from studies.knowledge_first_newborn_packet_sender_cost_mediation_retention_pipeline_preflight_v1.preflight import build_preflight, canon

HERE=Path(__file__).resolve().parent

def frozen(): return json.loads((HERE/'preflight.json').read_text())

def test_exact_rebuild():
    a=frozen(); assert a==build_preflight(); assert canon({k:v for k,v in a.items() if k!='canonical_sha256'})==a['canonical_sha256']

def test_all():
    a=frozen(); assert a['source_fact_passed']==a['source_fact_total']; assert a['mechanical_contract_passed']==a['mechanical_contract_total']

def test_one_shot():
    a=frozen(); p=a['one_shot_probe']; assert p['first_call']==[True,False]; assert p['second_call']==[False,False]

def test_holdout_not_consumed_and_T_exact():
    a=frozen(); assert a['scientific_holdout_runs']==0; assert all(x['frozen_T_exact'] for x in a['development_results'])
