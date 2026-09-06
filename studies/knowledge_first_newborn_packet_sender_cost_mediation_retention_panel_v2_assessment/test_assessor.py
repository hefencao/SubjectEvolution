import json
from pathlib import Path
from studies.knowledge_first_newborn_packet_sender_cost_mediation_retention_panel_v2_assessment.assessor import build_assessment

HERE=Path(__file__).resolve().parent


def test_exact_rebuild():
    assert build_assessment() == json.loads((HERE/'assessment.json').read_text())


def test_frozen_primary_and_classification():
    r=build_assessment()
    assert r['source_fact_passed']==r['source_fact_total']==14
    assert r['assessment_contract_passed']==r['assessment_contract_total']==12
    a=r['primary']['aggregate']
    assert a['n']==29 and a['positive']==0 and a['zero']==29 and a['negative']==0
    assert a['mean']==a['median']==0.0 and a['ci95']==[0.0,0.0]
    assert r['holdout_support']['T_source_packet_positive_count']==0
    assert r['context32_packet_supply']['source_packet_positive_count']==2
    assert not r['packet_repricing_authorized']
