import json
from pathlib import Path
from studies.knowledge_first_newborn_energy_readiness_zero_source_review_v1.review import build_review,CLASS,NEXT
HERE=Path(__file__).resolve().parent
def frozen():return json.loads((HERE/'review.json').read_text())
def test_exact():assert frozen()==build_review()
def test_all():
 r=frozen();assert r['source_fact_passed']==r['source_fact_total']==20;assert r['review_contract_passed']==r['review_contract_total']==17
def test_budget():
 b=frozen()['energy_budget_lower_bound'];assert b['birth_to_requirement_gap_at_allocation']==0.9;assert b['median_base_maintenance_lower_bound']>0.64;assert b['median_gross_income_needed_to_reach_requirement_ignoring_all_nonbase_costs']>1.57
def test_selection():
 o=frozen()['architecture_options'];assert o['F_study_local_energy_flow_observer']=='SELECT_LOWEST_DEBT';assert o['A_lower_reproduction_requirement'].startswith('REJECT');assert o['B_raise_newborn_endowment'].startswith('REJECT')
def test_boundary_next():
 r=frozen();assert r['classification']==CLASS and r['next_component']==NEXT;assert not r['energy_mechanism_identified'];assert not r['lifecycle_intervention_authorized'];assert r['fresh_scientific_runs']==0
