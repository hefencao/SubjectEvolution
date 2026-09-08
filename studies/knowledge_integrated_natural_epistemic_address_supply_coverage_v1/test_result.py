import json
from pathlib import Path
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
from studies.knowledge_integrated_natural_epistemic_address_supply_coverage_v1.run import validate

def test_result():
    p=Path(__file__).with_name('result.json')
    v=json.loads(p.read_text())
    got=v.get('canonical_sha256')
    body=dict(v);body.pop('canonical_sha256',None)
    assert got==canonical_sha256(body)
    validate(v)
