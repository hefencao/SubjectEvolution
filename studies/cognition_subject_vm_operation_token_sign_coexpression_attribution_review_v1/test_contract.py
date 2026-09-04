from pathlib import Path
import json
V=json.loads((Path(__file__).resolve().parent/'review.json').read_text())
def test_no_execution_or_cancellation_story():
 assert V['row_attribution']['all_families_structural_equal_executed'] is True
 assert V['row_attribution']['all_family_same_port_cancellation_zero'] is True
def test_action_sign_gap_exact():
 a=V['row_attribution']['family']['action'];assert a['negative_only_rows']==87562 and a['executed_zero_rows']==349709 and a['cancellation']==0
def test_entity_sign_gap_exact():
 e=V['row_attribution']['family']['entity'];assert e['negative_only_rows']==54633 and e['executed_zero_rows']==248715
def test_coexpression_exact():
 assert V['row_attribution']['coexpression_row_totals']=={'action_entity':3961,'action_argument':2198,'action_relation':0,'action_item':763,'action_entity_argument':0}
def test_component_owner_unidentified():
 i=V['identifiability'];assert i['negative_product_owner_identified'] is False and i['trace_gate_sign_persisted_in_raw'] is False and i['node_value_sign_persisted_in_raw'] is False
def test_next_is_observer_not_mechanism():
 d=V['decision'];assert d['bounded_sign_decomposition_observer_preflight_next'] is True and d['fresh_execution_authorized'] is False and d['rate_or_generation_change_supported'] is False
