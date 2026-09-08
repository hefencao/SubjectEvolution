from __future__ import annotations
import json
from pathlib import Path
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

PATH=Path(__file__).with_name('result.json')

def test_frozen_result_contract():
    value=json.loads(PATH.read_text());body=dict(value);got=body.pop('canonical_sha256')
    assert canonical_sha256(body)==got
    assert value['execution_contract_passed']==value['execution_contract_total']
    assert value['panel']['total_births']==32768
    assert sorted(map(int,value['checkpoints']))==[0,2,4,8]
