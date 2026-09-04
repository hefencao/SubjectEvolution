from review import build_review

def r(): return build_review()
def test_scope():
 v=r(); assert v['simulation_runs']==v['simulation_step_calls']==v['fresh_scientific_runs']==0 and not v['scope_boundary']['standing_variation_entry_included']
def test_endpoint_supply_absent():
 e=r()['endpoint_supply']; assert e['external_current_input_endpoints']==0 and e['entity_reference_trace_endpoints']==0 and e['active_input_bindings_total']==3075 and e['active_trace_bindings_total']==6
def test_birth_owner_active():
 b=r()['birth_supply']; assert b['operation_gate_hit_births']==9 and b['node_input_mutations']==5 and b['trace_mutations']==6 and b['same_birth_input_operation_plus_trace_births']==5
def test_presence_direction():
 b=r()['birth_supply']; assert (b['presence_on_inferred'],b['presence_off_inferred'],b['address_mutations'])==(4,1,0)
def test_reachability_not_identifiable(): assert not r()['attribution']['graph_reachability_identifiable']
def test_classification(): assert r()['decision']['classification']=='ECOLOGICAL_ONLY_FUNCTIONAL_ZERO_ATTRIBUTED_TO_REQUIRED_COORDINATE_SUPPLY_ABSENCE_REACHABILITY_NOT_IDENTIFIABLE'
