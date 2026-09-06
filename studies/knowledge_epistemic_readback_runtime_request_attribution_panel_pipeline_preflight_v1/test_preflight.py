import json
from pathlib import Path
HERE=Path(__file__).resolve().parent

def r():return json.loads((HERE/'preflight.json').read_text())
def test_contracts():
 x=r();assert x['mechanical_contract_passed']==x['mechanical_contract_total']==22

def test_depth8_chain():
 x=r()['controlled_delay_chain'];assert len(x['observations'])==6;assert x['first_nonzero_query_projection']==6;assert x['first_requested_projection']==6

def test_first_five_zero_sixth_nonzero():
 o=r()['controlled_delay_chain']['observations'];assert all(v['query_value']==0.0 for v in o[:5]);assert o[5]['query_value']!=0.0 and o[5]['quantized_query_nonzero']

def test_late_sources_right_censored_without_environment_extension():
 c=r()['late_source_censor_controls'];assert c['phase189']['functional_complete'];assert c['phase190']['functional_right_censored'];assert c['phase191']['functional_right_censored'];assert all(v['observed_followup_end']==192 for v in c.values())

def test_no_fresh():
 x=r();assert x['fresh_scientific_runs']==0;assert x['next_component'].startswith('PREREGISTER_')
