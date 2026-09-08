import json
from pathlib import Path
from studies.knowledge_integrated_natural_receiver_addressability_attribution_v1.run import validate
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
def test_result():
 d=json.loads(Path('studies/knowledge_integrated_natural_receiver_addressability_attribution_v1/result.json').read_text());s=d.pop('canonical_sha256');assert canonical_sha256(d)==s;d['canonical_sha256']=s;validate(d)
