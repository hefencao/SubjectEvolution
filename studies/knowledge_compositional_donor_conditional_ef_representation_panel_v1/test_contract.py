import json
from studies.knowledge_compositional_donor_conditional_ef_representation_panel_v1 import contract, run_panel

def test_target_and_validate_only_contract():
 v=contract.verify_target(True); assert v['source_count']==8 and v['task_units']==16 and v['total_step_budget']==2216
 r=run_panel.validate_only(); assert r['readout_keys']==168 and r['Simulation_step_calls']==0
 t=json.loads(contract.TARGET.read_text()); assert t['typed_outcomes_in_precedence_order']==list(contract.OUTCOMES); assert t['execution_contract']['raw_runner_no_D_classification'] is True; assert t['execution_contract']['resume_forbidden'] is True
