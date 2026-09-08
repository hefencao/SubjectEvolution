from studies.knowledge_compositional_donor_autonomous_parameter_credit_boundary_review_v1.review import build_review,validate_review

def test_review_contract():
 v=build_review();validate_review(v)
 assert v['v0884_role_supply_counts']['argument_role']>0
 assert v['v0884_role_supply_counts']['target_role']>0
 assert all(x['diff_ports']==[12] for x in v['v0890_operation_diff_records'])
