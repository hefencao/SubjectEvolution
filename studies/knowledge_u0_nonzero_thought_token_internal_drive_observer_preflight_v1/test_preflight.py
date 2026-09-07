import json
from pathlib import Path
from studies.knowledge_u0_nonzero_thought_token_internal_drive_observer_preflight_v1.preflight import build_preflight
HERE=Path(__file__).resolve().parent
def test_exact():
 v=build_preflight();assert v==json.loads((HERE/'preflight.json').read_text());assert v['source_fact_passed']==v['source_fact_total'];assert v['preflight_contract_passed']==v['preflight_contract_total']
def test_parity_and_trace_rows():
 v=build_preflight();o=v['observed']['observer'];assert v['source_facts']['checkpoint_exact_parity'];assert o['trace_node_records']>0;assert o['trace_nodes_with_nonzero_trace_contribution']==0
def test_no_assisted_change():
 v=build_preflight();assert not v['observed']['config_contract']['NGLK_enabled'];assert v['observed']['config_contract']['input_schema']=='legacy-flat-v1';assert not v['shared_runtime_change']
