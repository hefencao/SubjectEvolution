from __future__ import annotations
import json
from pathlib import Path
from studies.knowledge_first_newborn_energy_conversion_cap_causal_panel_v1_assessment.assessor import build_assessment,canon
HERE=Path(__file__).resolve().parent

def test_exact_rebuild():
 frozen=json.loads((HERE/'assessment.json').read_text());assert build_assessment()==frozen;u={k:v for k,v in frozen.items() if k!='canonical_sha256'};assert canon(u)==frozen['canonical_sha256']
def test_facts_contracts():
 r=build_assessment();assert r['source_fact_passed']==r['source_fact_total']==12;assert r['assessment_contract_passed']==r['assessment_contract_total']==16
def test_primary_causal_effect_positive():
 r=build_assessment();allp=r['panels']['ALL'];assert allp['primary_all_source_delta_max_policy_visible_energy']['student_t_95'][0]>0;assert allp['primary_exposed_conditional_delta_max_policy_visible_energy']['student_t_95'][0]>0;assert allp['exposed_delta_signs']=={'positive':32,'negative':0,'zero':0}
def test_not_sufficient_and_tradeoff_retained():
 r=build_assessment();i=r['predeclared_interpretation'];assert i['conversion_cap_is_causal_reserve_contributor'];assert not i['conversion_cap_removal_sufficient_for_1p8_within24'];assert i['reserve_gain_with_worse_endpoint_or_death_observed'];assert len(r['support']['treatment_only_deaths'])==2
def test_no_intervention_claim():
 r=build_assessment();assert not r['intervention_authorized'] and not r['selection_qualified'] and not r['V7_authorized']
