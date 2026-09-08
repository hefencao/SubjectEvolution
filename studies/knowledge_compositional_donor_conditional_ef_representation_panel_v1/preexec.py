from __future__ import annotations
import json
from studies.knowledge_compositional_donor_conditional_ef_representation_panel_v1 import contract, run_panel

def main()->None:
 v=run_panel.validate_only(); t=json.loads(contract.TARGET.read_text())
 checks={
  'target_exact':v['canonical_sha256']==t['canonical_sha256'],
  'source_count_8':v['source_count']==8,
  'task_units_16':v['task_units']==16,
  'budget_2216':v['total_step_budget']==2216,
  'readout_keys_168':v['readout_keys']==168,
  'result_root_absent':v['result_root_absent'],
  'zero_sim_constructed':v['fresh_task_simulations_constructed']==0,
  'zero_steps':v['Simulation_step_calls']==0,
 }
 if not all(checks.values()):raise RuntimeError([k for k,x in checks.items() if not x])
 print(json.dumps({'status':'PREEXEC_VALIDATE_ONLY_PASS','checks':checks,'target_canonical_sha256':t['canonical_sha256'],'runner_sha256':t['runner_sha256'],'assessor_sha256':t['assessor_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
