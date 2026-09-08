from studies.knowledge_compositional_donor_conditional_ef_execution_invalid_closeout_v1.closeout import build,validate
def test_invalid_closeout():
 v=build();validate(v);assert v['status']=='EXECUTION_INVALID_F_KEY_ALIAS_NO_RERUN';assert v['observed_completed_logical_steps']==1048;assert v['scientific_assessment_performed'] is False
