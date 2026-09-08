import json
from pathlib import Path
from studies.knowledge_integrated_sender_content_value_identity_causal_panel_v1.run import validate
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
def test_result():
 d=json.loads(Path('studies/knowledge_integrated_sender_content_value_identity_causal_panel_v1/result.json').read_text());sha=d.pop('canonical_sha256');assert canonical_sha256(d)==sha;d['canonical_sha256']=sha;validate(d)
