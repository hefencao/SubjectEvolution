from __future__ import annotations
import json
from pathlib import Path
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
PATH=Path(__file__).with_name('result.json')
def test_frozen_result_contract():
 v=json.loads(PATH.read_text());b=dict(v);got=b.pop('canonical_sha256');assert canonical_sha256(b)==got;assert v['execution_contract_passed']==v['execution_contract_total'];assert v['panel']['simulation_runs']==32;assert v['panel']['simulation_step_calls']==8192
