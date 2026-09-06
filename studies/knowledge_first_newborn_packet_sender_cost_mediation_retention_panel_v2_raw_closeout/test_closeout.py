import json
from pathlib import Path
from studies.knowledge_first_newborn_packet_sender_cost_mediation_retention_panel_v2_raw_closeout.closeout import build_closeout

HERE = Path(__file__).resolve().parent


def test_exact_rebuild():
    assert build_closeout() == json.loads((HERE / 'closeout.json').read_text())


def test_integrity_contracts():
    result = build_closeout()
    assert result['source_fact_passed'] == result['source_fact_total'] == 13
    assert result['closeout_contract_passed'] == result['closeout_contract_total'] == 10
    assert result['scientific_assessment_performed'] is False
    assert result['raw_mutation'] is False
