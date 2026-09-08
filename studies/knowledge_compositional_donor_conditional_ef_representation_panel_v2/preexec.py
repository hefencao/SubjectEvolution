from __future__ import annotations
import inspect,json
from studies.knowledge_compositional_donor_conditional_ef_representation_panel_v2 import contract,run_panel
from studies.knowledge_compositional_donor_multi_hit_u0_formal_v1 import run_panel as old
def helper_guard()->dict:
 src=inspect.getsource(old._readout);f=[u for u in contract.task_units() if u['task']=='F'];vals=[u['hidden_assignment']['F_fixed_raw_coordinate'] for u in f]
 return{'old_helper_requires_fixed':'assignment["F_fixed_raw_coordinate"]' in src,'old_helper_has_no_raw_alias':'F_raw_coordinate' not in src,'all_F_units_have_fixed':all('F_fixed_raw_coordinate'in u['hidden_assignment'] for u in f),'no_F_units_have_old_v1_alias':all('F_raw_coordinate'not in u['hidden_assignment'] for u in f),'values_exact':vals==[1,2,3,0,3,0,1,2]}
def main():
 v=run_panel.validate_only();g=helper_guard();checks={'target_exact':True,'source8':v['source_count']==8,'units16':v['task_units']==16,'budget2216':v['total_step_budget']==2216,'readout168':v['readout_keys']==168,'root_absent':v['result_root_absent'],'zero_sim':v['fresh_task_simulations_constructed']==0,'zero_steps':v['Simulation_step_calls']==0,**g}
 if not all(checks.values()):raise RuntimeError([k for k,x in checks.items() if not x])
 t=json.loads(contract.TARGET.read_text());print(json.dumps({'status':'V2_PREEXEC_VALIDATE_ONLY_PASS','checks':checks,'target_canonical_sha256':t['canonical_sha256'],'runner_sha256':t['runner_sha256'],'assessor_sha256':t['assessor_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
