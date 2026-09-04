from pathlib import Path
import json
V=json.loads((Path(__file__).resolve().parent/'preflight.json').read_text())
def test_synthetic_component_signs():assert V['synthetic']['component_sign_cases_exact'] is True
def test_world_neutrality():assert V['world']['paired_world_state_exact_every_step'] is True
def test_world_observed():assert V['world']['observer_calls']>0 and V['world']['observer_rows']>0
def test_bounded():assert V['world']['bounded_payload'] is True and V['world']['full_node_tapes_persisted'] is False and V['world']['node_identity_lists_persisted'] is False
def test_component_surface():
 c=V['observer_contract'];assert c['node_value_sign'] and c['trace_gate_sign'] and c['product_sign'] and 'incoming_edge_contribution' in c['component_fields']
def test_no_science_or_mechanism():assert V['fresh_scientific_runs']==0 and V['shared_runtime_change'] is False and 'INFORMATION_VALUE_REVIEW_NEXT' in V['classification']
