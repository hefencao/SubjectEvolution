import json
from pathlib import Path
from studies.cognition_packet_sender_receiver_hereditary_protocol_alignment_audit_v1.run import validate
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

def test_frozen_result():
    p=Path('studies/cognition_packet_sender_receiver_hereditary_protocol_alignment_audit_v1/result.json')
    d=json.loads(p.read_text()); body=dict(d); got=body.pop('canonical_sha256')
    assert canonical_sha256(body)==got
    validate(d)
