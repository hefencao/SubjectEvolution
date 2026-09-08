import json
from pathlib import Path
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256


def test_fixed_integrated_panel_result_contract() -> None:
    p=Path('studies/knowledge_founder_activated_integrated_sender_content_paired_panel_v1/result.json')
    value=json.loads(p.read_text())
    body=dict(value); got=body.pop('canonical_sha256')
    assert got==canonical_sha256(body)
    assert value['execution_contract_passed']==value['execution_contract_total']==12
    assert value['panel']['seeds']==list(range(916101,916109))
    assert value['panel']['logical_world_steps']==4096
    assert len(value['pairs'])==8
    assert all(p['off']['ticks']==256 and p['on']['ticks']==256 for p in value['pairs'])
    assert value['default_change'] is False
