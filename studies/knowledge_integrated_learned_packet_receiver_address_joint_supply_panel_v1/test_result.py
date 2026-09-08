import json
from pathlib import Path
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
from studies.knowledge_integrated_learned_packet_receiver_address_joint_supply_panel_v1.run import validate
def test_result():
 v=json.loads(Path(__file__).with_name('result.json').read_text());got=v['canonical_sha256'];b=dict(v);b.pop('canonical_sha256');assert got==canonical_sha256(b);validate(v)
