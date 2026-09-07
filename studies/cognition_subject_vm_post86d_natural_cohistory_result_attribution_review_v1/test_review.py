from studies.cognition_subject_vm_post86d_natural_cohistory_result_attribution_review_v1.review import build_review

def test_review_contract():
    d=build_review()
    assert d['source_fact_passed']==d['source_fact_total']
    assert d['review_contract_passed']==d['review_contract_total']
    assert d['birth_order_capacity_audit']['early_gate_le18']=={'rows':30,'accepted':7,'formations':0}
    assert d['birth_order_capacity_audit']['late_gate_gt18']=={'rows':27,'accepted':0,'formations':18}
    assert d['u0_bootstrap_supply']['ordinary_input_action_or_query_bootstrap_motifs']==9
