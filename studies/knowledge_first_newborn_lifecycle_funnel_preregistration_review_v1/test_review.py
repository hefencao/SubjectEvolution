import json
from pathlib import Path
from studies.knowledge_first_newborn_lifecycle_funnel_preregistration_review_v1.review import build_review,CLASSIFICATION,NEXT_COMPONENT
HERE=Path(__file__).resolve().parent
def frozen():return json.loads((HERE/'review.json').read_text())
def test_exact():assert frozen()==build_review()
def test_all():
 r=frozen();assert r['source_fact_passed']==r['source_fact_total']==8;assert r['review_contract_passed']==r['review_contract_total']==18
def test_target_boundary():
 t=frozen()['frozen_target_design'];assert t['independent_source_count']==64 and t['phase_horizon']==192;assert t['category_secondary_only'] and t['zero_positive_valid'] and t['support_floor'] is None
def test_execution_boundary():
 e=frozen()['execution_contract'];assert e['max_workers']==16 and e['single_cli_invocation'] and not e['automatic_resume_rerun_overwrite'] and not e['fresh_execution_before_prereg_commit']
def test_next():
 r=frozen();assert r['classification']==CLASSIFICATION and r['next_component']==NEXT_COMPONENT and r['fresh_scientific_runs']==0
