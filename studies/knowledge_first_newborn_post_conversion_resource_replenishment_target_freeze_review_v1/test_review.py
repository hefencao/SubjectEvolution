import json
from pathlib import Path
from studies.knowledge_first_newborn_post_conversion_resource_replenishment_target_freeze_review_v1.freeze import build_target
from studies.knowledge_first_newborn_post_conversion_resource_replenishment_panel_v1.run_panel import validate_target
HERE=Path(__file__).resolve().parent
def test_target_exact():
 t=json.loads(Path('studies/knowledge_first_newborn_post_conversion_resource_replenishment_panel_v1/target.json').read_text());assert build_target()==t;assert len(validate_target(t))==32
def test_review_contract():
 r=json.loads((HERE/'review.json').read_text());assert r['source_fact_passed']==r['source_fact_total']==6;assert r['review_contract_passed']==r['review_contract_total']==10;assert r['scientific_all32_runs']==0
