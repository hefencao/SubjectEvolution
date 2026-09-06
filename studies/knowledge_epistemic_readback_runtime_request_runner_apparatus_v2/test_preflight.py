import inspect,json
from pathlib import Path
from studies.knowledge_epistemic_readback_runtime_request_runner_apparatus_v2.core import composed_cfg
HERE=Path(__file__).resolve().parent

def result(): return json.loads((HERE/'preflight.json').read_text())
def test_exact_callback_signature():
 s=inspect.signature(composed_cfg); assert tuple(s.parameters)==('seed','p'); assert all(x.kind is inspect.Parameter.KEYWORD_ONLY for x in s.parameters.values())
def test_preflight_facts():
 r=result(); assert r['source_fact_passed']==r['source_fact_total']==10
def test_preflight_contracts():
 r=result(); assert r['mechanical_contract_passed']==r['mechanical_contract_total']==12
def test_real_entry_and_pool_completed():
 r=result(); assert r['direct_record']['phase_step_calls']==192; assert [x['seed'] for x in r['process_pool_records']]==[5202,5203]; assert all(x['phase_step_calls']==192 for x in r['process_pool_records'])
