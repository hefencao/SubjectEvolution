import json
from studies.knowledge_compositional_donor_full_share_learning_colocation_envelope_v1.preflight import OUT,validate_preflight
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

def test_preflight_artifact_contract()->None:
 v=json.loads(OUT.read_text(encoding='utf-8'))
 body=dict(v); got=body.pop('canonical_sha256')
 assert canonical_sha256(body)==got
 validate_preflight(v)
 assert v['source_facts']['topology_nonregression_all_sources'] is True
