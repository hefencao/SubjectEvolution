from se.experiments.subject_vm_value_action_context_generalization_g4 import Parameters, SCHEMES, _expected
import numpy as np


def test_g4_action_recodings_are_disjoint_and_reversal_is_exact():
    Parameters().validate()
    a,b=SCHEMES['move-resource-social']
    cues=np.asarray([1.0,-1.0],dtype=np.float32)
    assert _expected(cues,a,b,False).tolist()==[a,b]
    assert _expected(cues,a,b,True).tolist()==[b,a]
    assert set(SCHEMES['move-resource-social']).isdisjoint(set(SCHEMES['rest-signal']))
