import json
from pathlib import Path
from studies.knowledge_first_newborn_packet_sender_cost_mediation_retention_checkpoint_binding_preflight_v1.preflight import build
H=Path(__file__).resolve().parent
def f():return json.loads((H/'preflight.json').read_text())
def test_exact():assert f()==build()
def test_all():a=f();assert a['source_fact_passed']==a['source_fact_total'];assert a['mechanical_contract_passed']==a['mechanical_contract_total'];assert a['holdout_scientific_runs']==0
