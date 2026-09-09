from studies.cognition_structured_field_selected_argument_consequence_feedback_factoring_review_v1.review import build

def test_review():
    v=build()
    assert all(v['facts'].values())
    assert v['selected_route']=='SELECTED_ARGUMENT_CONSEQUENCE_FEEDBACK_FACTORING'
    assert v['route_review']['REOPEN_EVENT_KEYED_DELAYED_ACTION_CONSUMER']['decision']=='REJECT_CURRENTLY'
    assert v['contracts']['graph_owned_modulation_retained'] is True
