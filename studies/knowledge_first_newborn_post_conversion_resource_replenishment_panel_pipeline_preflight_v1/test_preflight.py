import json
from pathlib import Path
from studies.knowledge_first_newborn_post_conversion_resource_replenishment_panel_pipeline_preflight_v1.preflight import build_preflight
HERE=Path(__file__).resolve().parent
def test_exact():assert build_preflight()==json.loads((HERE/'preflight.json').read_text())
def test_contract():
 r=build_preflight();assert r['source_fact_passed']==r['source_fact_total']==10;assert r['mechanical_contract_passed']==r['mechanical_contract_total']==10;assert r['scientific_all32_runs']==0
