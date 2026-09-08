import json
from pathlib import Path
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

def test_result_contract():
 p=Path('studies/knowledge_integrated_sender_content_learned_write_causal_panel_v1/result.json');v=json.loads(p.read_text());b=dict(v);got=b.pop('canonical_sha256');assert got==canonical_sha256(b);assert v['execution_contract_passed']==v['execution_contract_total']==13;assert v['summary']['cut_node_l1_total']==0.0;assert v['summary']['cut_edge_l1_total']==0.0;assert v['summary']['cut_accounting_total']['prospective_updated_nodes']+v['summary']['cut_accounting_total']['prospective_updated_edges']>0;assert v['default_change'] is False
