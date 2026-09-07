import json
from pathlib import Path
from studies.knowledge_natural_horizontal_u0_source_health_formal_panel_preregistration_v1.preregister import build_preregistration
HERE=Path(__file__).resolve().parent
def test_exact():
 v=build_preregistration();assert v==json.loads((HERE/'preregistration.json').read_text());assert v['source_fact_passed']==v['source_fact_total'];assert v['preregistration_contract_passed']==v['preregistration_contract_total']
def test_fresh_target_frozen_without_execution():
 v=build_preregistration();assert v['freshness_audit']['candidate_family']=='77100xxx';assert v['target']['seeds']==list(range(77100101,77100133));assert v['target']['source_count']==32 and v['target']['ticks_per_source']==1000;assert v['simulation_runs']==0 and v['candidate_outcome_reads']==0
def test_u0_and_zero_valid():
 t=build_preregistration()['target'];assert t['broad_gate'] is None and t['zero_positive_valid'];assert not t['U0']['NGLK_enabled'] and not t['U0']['schema_factorized_operations_enabled'];assert t['execution_contract']['run_panel_invocations_authorized']==1
