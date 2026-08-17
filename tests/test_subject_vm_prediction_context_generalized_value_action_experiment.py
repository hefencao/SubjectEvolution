from pathlib import Path
from se.experiments import subject_vm_prediction_context_generalized_value_action_psv2 as exp

PROJECT=Path(__file__).resolve().parents[1]

def test_psv2_nonformal_source0_negative_context_smoke():
    rec=exp._build_record(project=PROJECT,source_index=0,seed=999,target_sha256='SMOKE')
    assert rec['heldout_context']==[-1.0,-1.0]
    assert all(rec['gates'].values())
    assert rec['recodings']['a0_basis']['heldout_candidate_resource0'][0] < rec['recodings']['a0_basis']['heldout_candidate_resource0'][1]

def test_psv2_nonformal_source2_positive_context_smoke():
    rec=exp._build_record(project=PROJECT,source_index=2,seed=1001,target_sha256='SMOKE')
    assert rec['heldout_context']==[1.0,-1.0]
    assert all(rec['gates'].values())
    assert rec['recodings']['a0_basis']['heldout_candidate_resource0'][0] > rec['recodings']['a0_basis']['heldout_candidate_resource0'][1]

def test_psv2_reciprocal_and_mirror_preferences_are_not_fixed_action_labels():
    rec=exp._build_record(project=PROJECT,source_index=3,seed=1003,target_sha256='SMOKE')
    def mean_margin(name,arm):
        vals=[]
        for c in rec['recodings'][name]['carriers']:
            p=c[arm]['policy']['categorical_probabilities']; vals.append(float(p[exp.ACTION_A])-float(p[exp.ACTION_B]))
        return sum(vals)/len(vals)
    a0=mean_margin('a0_basis','intact'); a1=mean_margin('a1_basis','intact'); mirror=mean_margin('a0_basis','mirror_context')
    assert a0>0 and a1<0 and mirror<0
