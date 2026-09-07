import json
from pathlib import Path
from studies.knowledge_natural_horizontal_u0_source_health_development_world_observer_preflight_v1.run_preflight import build_preflight,DEVELOPMENT_SEED,DEVELOPMENT_TICKS
HERE=Path(__file__).resolve().parent
VALUE=build_preflight()
def test_exact():
 v=VALUE; assert v==json.loads((HERE/'preflight.json').read_text()); assert v['source_fact_passed']==v['source_fact_total']; assert v['preflight_contract_passed']==v['preflight_contract_total']
def test_pair_is_fixed_and_invisible():
 v=VALUE; r=v['development_pair']; assert r['seed']==DEVELOPMENT_SEED and r['ticks']==DEVELOPMENT_TICKS; assert r['checkpoint_exact_parity']; assert not r['window_extension_used'] and not r['seed_replacement_used'] and not r['run_until_positive']
def test_natural_counts_are_not_gate():
 v=VALUE; assert v['preflight_contracts']['natural_counts_not_prevalence']; assert v['preflight_contracts']['zero_stage_valid']; assert v['preflight_contracts']['no_broad_gate']; assert v['fresh_scientific_runs']==0
