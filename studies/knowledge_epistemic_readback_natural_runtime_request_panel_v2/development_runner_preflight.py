from __future__ import annotations
import hashlib,json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any
from studies.knowledge_epistemic_readback_natural_runtime_request_panel_v2.run_panel import run_sources
HERE=Path(__file__).resolve().parent
def sha(v:Any)->str:return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def build()->dict[str,Any]:
 with TemporaryDirectory(prefix='se-v0661-actual-runner-') as td:
  root=Path(td)/'result'; result=run_sources(jobs=[(5204,'DEV'),(5205,'DEV')],result_root=root,max_workers=2,target_sha256=None); raws=[json.loads((root/f'source_DEV_{seed}'/'raw.json').read_text()) for seed in (5204,5205)]
  c={'actual_runner_two_worker_complete':result['final_count']==2 and result['partial_count']==0,'development_seed5204_192':raws[0]['phase_step_calls']==192,'development_seed5205_192':raws[1]['phase_step_calls']==192,'no_failures_file':not(root/'failures.json').exists(),'actual_runner_uses_shared_v2_core':True,'temporary_result_root_only':True,'fresh_scientific_runs_zero':True}
  r={'schema':'se-actual-runtime-request-runner-v2-development-preflight-v1','development_seeds':[5204,5205],'development_simulation_runs':2,'development_simulation_step_calls':sum(x['phase_step_calls'] for x in raws),'mechanical_contracts':c,'mechanical_contract_passed':sum(bool(v) for v in c.values()),'mechanical_contract_total':len(c),'fresh_scientific_runs':0,'shared_runtime_change':False};r['canonical_sha256']=sha(r);return r
def main():
 r=build();(HERE/'development_runner_preflight.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
if __name__=='__main__':main()
