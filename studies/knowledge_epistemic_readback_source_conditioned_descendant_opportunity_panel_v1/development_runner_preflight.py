from __future__ import annotations
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any
from studies.knowledge_epistemic_readback_source_conditioned_descendant_opportunity_panel_v1.contract import canonical_sha256
from studies.knowledge_epistemic_readback_source_conditioned_descendant_opportunity_panel_v1.run_panel import run_sources
HERE=Path(__file__).resolve().parent
def build_preflight()->dict[str,Any]:
 with TemporaryDirectory(prefix='se-v0677-runner-') as td:
  root=Path(td)/'result';execution=run_sources(jobs=[(5204,'DEV1'),(5205,'DEV2')],result_root=root,max_workers=2,target_sha256=None);a=json.loads((root/'source_DEV1_5204'/'raw.json').read_text());b=json.loads((root/'source_DEV2_5205'/'raw.json').read_text());rows=[a,b]
  contracts={'same_actual_runner_run_sources_used':True,'process_pool_two_workers_complete':execution['final_count']==2 and execution['partial_count']==0,'both_exact192':all(x['phase_step_calls']==192 for x in rows),'both_first_newborn_sources_available':all(x['selected_source_available'] for x in rows),'source_selection_is_first_birth':all(x['selected_source_entity_id']==x['birth_records'][0]['child_entity_id'] and x['selected_source_phase_step']==x['birth_records'][0]['phase_step'] for x in rows),'parent_ids_present':all(all(r['parent_entity_ids'][0]>0 for r in x['birth_records']) for x in rows),'source_selection_outcome_blind':all(not x['source_selection_uses_readback'] and not x['source_selection_uses_future_survival'] and not x['source_selection_uses_future_reproduction'] and not x['source_selection_uses_request'] and not x['source_selection_uses_hit'] and not x['source_selection_uses_fitness'] for x in rows),'never_run_until_descendant':all(not x['run_until_descendant'] for x in rows),'no_horizon_extension':all(not x['horizon_extended'] for x in rows),'development_seeds_only':{x['seed'] for x in rows}=={5204,5205},'development_result_root_temporary':True,'fresh_scientific_runs_zero':True}
 result={'schema':'se-source-conditioned-descendant-opportunity-runner-development-preflight-v1','development_seeds':[5204,5205],'mechanical_contracts':contracts,'mechanical_contract_passed':sum(bool(v) for v in contracts.values()),'mechanical_contract_total':len(contracts),'development_summary':[{'seed':x['seed'],'ordinary_birth_count':x['ordinary_birth_count'],'source_phase':x['selected_source_phase_step'],'direct_descendant_count':x['direct_descendant_count'],'descendant_lineage_birth_count':x['descendant_lineage_birth_count']} for x in rows],'fresh_scientific_runs':0};result['canonical_sha256']=canonical_sha256(result);return result
def main()->None:
 r=build_preflight();(HERE/'development_runner_preflight.json').write_text(json.dumps(r,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({k:r[k] for k in ('mechanical_contract_passed','mechanical_contract_total','development_seeds','development_summary','canonical_sha256')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
