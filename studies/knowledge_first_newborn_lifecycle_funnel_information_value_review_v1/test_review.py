import json
from pathlib import Path
from studies.knowledge_first_newborn_lifecycle_funnel_information_value_review_v1.review import build_review,CLASSIFICATION,NEXT_COMPONENT
HERE=Path(__file__).resolve().parent
def frozen():return json.loads((HERE/'review.json').read_text())
def test_rebuild_exact():assert frozen()==build_review()
def test_all_contracts():
 r=frozen();assert r['source_fact_passed']==r['source_fact_total'];assert r['review_contract_passed']==r['review_contract_total']
def test_sample_size_and_zero_boundary():
 r=frozen();assert r['sample_size_review']['worlds']==64;assert r['sample_size_review']['zero_of_64_wilson95'][1]<0.057;assert r['sample_size_review']['zero_of_32_wilson95'][1]>0.10
def test_estimands_are_nonexclusive_and_no_category_authority():
 r=frozen();assert r['review_contracts']['nonexclusive_stage_prevalence_primary'];assert r['review_contracts']['single_category_not_authority'];assert 'energy_and_fertility_each_any_without_overlap' in r['frozen_estimands']
def test_next_and_boundaries():
 r=frozen();assert r['classification']==CLASSIFICATION;assert r['next_component']==NEXT_COMPONENT;assert r['fresh_scientific_runs']==0;assert not r['natural_stage_prevalence_qualified'];assert not r['lifecycle_intervention_authorized']
