from studies.cognition_subject_vm_post86d_consumer_compatible_cohistory_result_review_v1.review import build_review, validate_review
def test_v0849_review():
 v=build_review(); validate_review(v)
 assert v['pair_witness_histories']['733']['first_SHARE_argument']['generation']==232
 assert v['pair_witness_histories']['841']['first_SHARE_target']['generation']==242
 assert v['pair_witness_histories']['859']['owner_hit_generations'][-2:]==[216,252]
 assert v['decision']['new_grid_authorized'] is False
