import json
from pathlib import Path
from studies.cognition_natural_protocol_founder_functional_causal_transfer_v1.run import validate
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
def test_frozen_result():
 p=Path('studies/cognition_natural_protocol_founder_functional_causal_transfer_v1/result.json');d=json.loads(p.read_text());b=dict(d);g=b.pop('canonical_sha256');assert canonical_sha256(b)==g;validate(d)
