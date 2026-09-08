from studies.knowledge_compositional_donor_conditional_ef_v2_assessment_closeout_v1.closeout import build,validate
def test_closeout():
 v=build();validate(v);assert v['training_attempt_total']==0;assert v['scientific_assessment_performed'] is True
