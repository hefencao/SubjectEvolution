from pathlib import Path
import importlib.util,json,math
HERE=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('r',HERE/'run_review.py');R=importlib.util.module_from_spec(s);s.loader.exec_module(R)

def test_review_exact_and_same_identity_cut():
    x=R.build(); assert all(v['exact'] for v in x['formal_nglk_on_digest_exact'].values()) and len(x['formal_nglk_on_digest_exact'])==8
    assert x['simulation_runs']==x['simulation_step_calls']==x['fresh_supply_runs']==0
    assert x['nglk_cut']['same_identities'] is x['nglk_cut']['disabled_linkage_exact_default'] is x['nglk_cut']['isolated_nglk_draw_removed_only'] is True

def test_nglk_causally_creates_downstream_but_not_joint():
    x=R.build(); assert x['on']['marginals']=={'query':94,'reader':48,'locus':22,'fact':668,'future':22,'downstream':9,'joint':0}
    assert x['off']['marginals']=={'query':78,'reader':52,'locus':6,'fact':260,'future':6,'downstream':0,'joint':0}
    assert x['causal_findings']['all_on_downstream_lost_under_off'] is True
    assert x['causal_findings']['on_downstream_query_writer_count']==x['causal_findings']['on_downstream_driven_query_writer_count']==0
    assert x['causal_findings']['on_query_rlu_count']==1

def test_zero_joint_not_hard_repulsion_evidence():
    x=R.build(); f=x['fixed_marginal_query_downstream']; assert math.isclose(f['expected_overlap'],0.4130859375,abs_tol=1e-15)
    assert math.isclose(f['p_zero_overlap'],0.6546108075702376,abs_tol=1e-15); assert f['observed_overlap']==0 and f['descriptive_only'] is True
    assert x['interpretation']['query_downstream_hard_incompatibility_supported'] is False
    assert x['interpretation']['new_runtime_mechanism_admitted'] is x['interpretation']['selection_qualification'] is x['interpretation']['V7_authorized'] is False
