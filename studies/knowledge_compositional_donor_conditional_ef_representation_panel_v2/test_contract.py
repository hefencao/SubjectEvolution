from studies.knowledge_compositional_donor_conditional_ef_representation_panel_v2 import contract,run_panel,preexec
def test_v2_contract_and_ABI_guard():
 v=contract.verify_target(True);assert v['task_units']==16 and v['total_step_budget']==2216;g=preexec.helper_guard();assert all(g.values());r=run_panel.validate_only();assert r['readout_keys']==168 and r['Simulation_step_calls']==0
