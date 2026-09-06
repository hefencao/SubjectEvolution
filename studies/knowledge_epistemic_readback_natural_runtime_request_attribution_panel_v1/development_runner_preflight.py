from __future__ import annotations
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any
from studies.knowledge_epistemic_readback_natural_runtime_request_attribution_panel_v1.contract import canonical_sha256
from studies.knowledge_epistemic_readback_natural_runtime_request_attribution_panel_v1.run_panel import run_sources

HERE=Path(__file__).resolve().parent

def build_preflight()->dict[str,Any]:
    with TemporaryDirectory(prefix='se-v0669-runner-') as td:
        root=Path(td)/'result'
        execution=run_sources(jobs=[(5204,'DEV-CONTROL',True),(5205,'DEV-NATURAL',False)],result_root=root,max_workers=2,target_sha256=None)
        controlled=json.loads((root/'source_DEV-CONTROL_5204'/'raw.json').read_text())
        natural=json.loads((root/'source_DEV-NATURAL_5205'/'raw.json').read_text())
        observations=controlled['focus_records']
        contracts={
            'same_actual_runner_run_sources_used':True,
            'process_pool_two_workers_complete':execution['final_count']==2 and execution['partial_count']==0,
            'controlled_source_complete_three_step_followup':controlled['functional_censor']['functional_complete'] and len(observations)==6,
            'controlled_depth8_first_request_at_observation6':all(not x['path']['threshold_requested'] for x in observations[:5]) and observations[5]['path']['threshold_requested'],
            'controlled_observation6_incoming_edge_explains_state':observations[5]['path']['query_paths'][0]['activation_trace']['incoming_edge_contribution']==1.0 and observations[5]['path']['query_paths'][0]['state']==1.0,
            'controlled_trace_captured_on_all_observations':all(x['activation_trace_meta'] is not None for x in observations),
            'natural_source_absent_finishes_exact192':not natural['source_available'] and natural['phase_step_calls']==192 and natural['full_horizon_complete'],
            'natural_birth_denominator_matches_readback_birth_accounting':natural['ordinary_birth_opportunities']==natural['readback_birth_accounting']['inherited_births'],
            'natural_has_no_controlled_fixture':natural['controlled_fixture'] is False,
            'development_does_not_use_fresh_653xxx':controlled['seed']==5204 and natural['seed']==5205,
            'development_result_root_is_temporary':True,
            'fresh_scientific_runs_zero':True,
        }
    result={'schema':'se-natural-epistemic-readback-runtime-request-attribution-runner-development-preflight-v1','development_seeds':[5204,5205],'mechanical_contracts':contracts,'mechanical_contract_passed':sum(bool(v) for v in contracts.values()),'mechanical_contract_total':len(contracts),'controlled_summary':{'source_birth_phase_step':controlled['source_birth_phase_step'],'focus_observation_count':len(observations),'first_requested_observation':next((x['observation_index'] for x in observations if x['path']['threshold_requested']),None)},'natural_summary':{'phase_step_calls':natural['phase_step_calls'],'ordinary_birth_opportunities':natural['ordinary_birth_opportunities'],'source_available':natural['source_available']},'fresh_scientific_runs':0}
    result['canonical_sha256']=canonical_sha256(result);return result

def main()->None:
    result=build_preflight();(HERE/'development_runner_preflight.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
    print(json.dumps({k:result[k] for k in ('mechanical_contract_passed','mechanical_contract_total','development_seeds','controlled_summary','natural_summary','canonical_sha256')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
