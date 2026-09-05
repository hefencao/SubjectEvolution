from studies.knowledge_post_86d_epistemic_reservoir_associative_readback_design_v1.design import build_design


def test_source_facts() -> None:
    d=build_design(); assert d['source_fact_passed']==d['source_fact_total']==10


def test_design_contracts() -> None:
    d=build_design(); assert d['contract_passed']==d['contract_total']==26
    assert d['classification']=='GRAPH_QUERY_ASSOCIATIVE_RESERVOIR_READBACK_DESIGNED_MECHANICAL_PREFLIGHT_NEXT'


def test_cost_and_scheduler_are_frozen() -> None:
    d=build_design(); cost=d['design']['cost']; sched=d['design']['scheduler']
    assert cost['selected_fixed_units_excluding_search']==29
    assert cost['energy_per_cost_unit']==0.0000078125
    assert sched['no_second_scheduler'] is True
    assert d['design']['boundedness']['outer_cognition_microsteps']==2
