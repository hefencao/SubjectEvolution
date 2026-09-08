from studies.knowledge_compositional_donor_conditional_ef_v1_invalid_source_review_v1.review import build,validate
def test_review():
 v=build();validate(v);assert v['v2_F_fixed_raw_coordinate_values']==[1,2,3,0,3,0,1,2]
