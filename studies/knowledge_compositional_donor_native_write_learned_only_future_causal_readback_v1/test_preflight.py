import json
from studies.knowledge_compositional_donor_native_write_learned_only_future_causal_readback_v1.preflight import OUT, canonical_sha256, validate_preflight

def test_frozen_preflight_artifact() -> None:
    value=json.loads(OUT.read_text()); body=dict(value); expected=body.pop('canonical_sha256')
    assert canonical_sha256(body)==expected
    validate_preflight(value)
    assert value['aggregate']['descendants']==8
