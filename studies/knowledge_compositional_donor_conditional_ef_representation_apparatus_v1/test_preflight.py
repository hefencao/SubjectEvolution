import json
from studies.knowledge_compositional_donor_conditional_ef_representation_apparatus_v1.preflight import OUT,canonical_sha256,validate_preflight

def test_frozen_preflight_artifact()->None:
    v=json.loads(OUT.read_text()); body=dict(v); expected=body.pop('canonical_sha256'); assert canonical_sha256(body)==expected; validate_preflight(v)
    assert len(v['source_descriptors'])==8 and len(v['task_entry_records'])==16
